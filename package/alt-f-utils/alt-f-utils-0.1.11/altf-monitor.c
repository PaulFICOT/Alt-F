/* Alt-F Home: one sample per monotonic 30 second slot, no persistent writes. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <time.h>
#include <fcntl.h>
#include <sys/file.h>
#include <sys/stat.h>
#include <sys/vfs.h>
#include <errno.h>

#define STEP 30
#define SLOTS (7 * 86400 / STEP)
#define MISSING INT32_MIN
#ifndef CACHE
#define CACHE "/tmp/altf-monitor-v1"
#endif
enum { CPU, RAM, TEMP, SDA, SDB, RPM, RX, TX, RD, WR, COUNT };
typedef unsigned long long U64;
typedef struct { uint32_t slot; int32_t v[COUNT]; } Record;
typedef struct {
    U64 total, idle, rx, tx, read[2], write[2];
    unsigned disks;
    int net;
    uint32_t seconds;
} Counters;

static uint32_t uptime_sec(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) exit(1);
    return (uint32_t)t.tv_sec;
}

static int scalar(const char *path)
{
    FILE *f = fopen(path, "r");
    int n = MISSING;
    if (f) { if (fscanf(f,"%d",&n)!=1) n=MISSING; fclose(f); }
    return n;
}

static int memory(void)
{
    char line[160], key[64];
    long total=0, spare=0, n;
    FILE *f=fopen("/proc/meminfo","r");
    if (!f) return MISSING;
    while (fgets(line,sizeof line,f)) {
        if (sscanf(line,"%63s %ld",key,&n)!=2) continue;
        if (!strcmp(key,"MemTotal:")) total=n;
        if (!strcmp(key,"MemFree:") || !strcmp(key,"Buffers:") ||
            !strcmp(key,"Cached:") || !strcmp(key,"SReclaimable:")) spare+=n;
    }
    fclose(f);
    if (!total || spare>total) return MISSING;
    return (int)(((U64)(total-spare)*100+total/2)/total);
}

static void counters(Counters *c)
{
    U64 u,n,s,i,w,h,soft,steal;
    char line[512], dev[32];
    FILE *f;
    memset(c,0,sizeof *c);
    c->seconds=uptime_sec();
    f=fopen("/proc/stat","r");
    if (f) {
        if (fscanf(f,"cpu %llu %llu %llu %llu %llu %llu %llu %llu",
                   &u,&n,&s,&i,&w,&h,&soft,&steal)==8) {
            c->total=u+n+s+i+w+h+soft+steal;
            c->idle=i+w;
        }
        fclose(f);
    }
    f=fopen("/proc/net/dev","r");
    if (f) {
        while (fgets(line,sizeof line,f)) {
            if (sscanf(line," eth0: %llu %*s %*s %*s %*s %*s %*s %*s %llu",
                       &c->rx,&c->tx)==2) c->net=1;
        }
        fclose(f);
    }
    f=fopen("/proc/diskstats","r");
    if (f) {
        while (fgets(line,sizeof line,f)) {
            U64 rd,wr;
            int k;
            if (sscanf(line,"%*s %*s %31s %*s %*s %llu %*s %*s %*s %llu",
                       dev,&rd,&wr)!=3) continue;
            if (strcmp(dev,"sda") && strcmp(dev,"sdb")) continue;
            k=dev[2]-'a';
            c->disks |= 1U<<k;
            c->read[k]=rd;
            c->write[k]=wr;
        }
        fclose(f);
    }
}

/* KiB/s. A missing baseline or reset is not a zero rate. */
static void rates(Record *r, const Counters *a, const Counters *b)
{
    unsigned dt=b->seconds-a->seconds;
    U64 rd=0,wr=0;
    int k;
    if (!dt || dt>STEP*2) return;
    if (a->total && b->total>a->total && b->idle>=a->idle) {
        U64 total=b->total-a->total, idle=b->idle-a->idle;
        if (idle<=total) r->v[CPU]=(int)(((total-idle)*100+total/2)/total);
    }
    if (a->net && b->net && b->rx>=a->rx && b->tx>=a->tx) {
        r->v[RX]=(b->rx-a->rx)/dt/1024;
        r->v[TX]=(b->tx-a->tx)/dt/1024;
    }
    if (!a->disks || a->disks!=b->disks) return;
    for (k=0;k<2;k++) {
        if (b->read[k]<a->read[k] || b->write[k]<a->write[k]) return;
        rd+=b->read[k]-a->read[k];
        wr+=b->write[k]-a->write[k];
    }
    r->v[RD]=rd/dt/2; /* diskstats sectors are 512 bytes */
    r->v[WR]=wr/dt/2;
}

static int disk_temp(int k)
{
    char line[512];
    int value=MISSING, id, v;
    FILE *f;
    if (access(k?"/dev/sdb":"/dev/sda",F_OK)) return MISSING;
    f=popen(k?"smartctl -n standby -A /dev/sdb 2>/dev/null":
              "smartctl -n standby -A /dev/sda 2>/dev/null","r");
    if (!f) return MISSING;
    while (fgets(line,sizeof line,f)) {
        if (sscanf(line,"%d %*s %*s %*s %*s %*s %*s %*s %*s %d",&id,&v)==2 &&
            (id==194 || (id==190 && value==MISSING)) && v>=0 && v<120) value=v;
    }
    pclose(f);
    return value;
}

static void clear_record(Record *r, uint32_t slot)
{
    int j;
    r->slot=slot;
    for (j=0;j<COUNT;j++) r->v[j]=MISSING;
}

static int store_sample(int fd, const Record *r)
{
    off_t pos=(r->slot%SLOTS)*sizeof *r;
    return pwrite(fd,r,sizeof *r,pos)==sizeof *r ? 0 : -1;
}

static int collect(int fd)
{
    Counters previous={0},current;
    int disk[2]={MISSING,MISSING};
    uint32_t next_smart=0;
    for (;;) {
        Record r;
        int t;
        uint32_t next,now;
        counters(&current);
        clear_record(&r,current.seconds/STEP+1);
        if (previous.total || previous.net || previous.disks) rates(&r,&previous,&current);
        previous=current;
        r.v[RAM]=memory();
        t=scalar("/tmp/sys/temp1_input");
        if (t!=MISSING) r.v[TEMP]=t/1000;
        r.v[RPM]=scalar("/tmp/sys/fan1_input");
        if (current.seconds>=next_smart) {
            disk[0]=disk_temp(0);
            disk[1]=disk_temp(1);
            next_smart=current.seconds+300;
        }
        r.v[SDA]=(current.disks&1)?disk[0]:MISSING;
        r.v[SDB]=(current.disks&2)?disk[1]:MISSING;
        if (store_sample(fd,&r)) return 1;
        next=r.slot*STEP;
        while ((now=uptime_sec())<next) sleep(next-now);
    }
}

/* The last point is raw. A bucket crossing the ring boundary is split. */
static void dump(int fd, uint32_t now, unsigned seconds)
{
    uint32_t last=now/STEP+1, count=seconds/STEP;
    uint32_t first=last>count?last-count+1:1, slot=first;
    unsigned width=(count+479)/480;
    int comma=0;
    Record buf[64];
    printf("{\"step\":%u,\"rows\":[",width*STEP);
    while (slot<=last) {
        int64_t sums[COUNT]={0};
        unsigned valid[COUNT]={0}, n=last-slot, k,j, found=0;
        uint32_t stamp=0;
        if (!n) n=1;
        if (n>width) n=width;
        if (n>SLOTS-slot%SLOTS) n=SLOTS-slot%SLOTS;
        if (pread(fd,buf,n*sizeof(Record),(slot%SLOTS)*sizeof(Record))!=(ssize_t)(n*sizeof(Record))) break;
        for (k=0;k<n;k++) {
            if (buf[k].slot!=slot+k) continue;
            stamp=slot+k;
            found++;
            for (j=0;j<COUNT;j++) if (buf[k].v[j]!=MISSING) {
                sums[j]+=buf[k].v[j];
                valid[j]++;
            }
        }
        if (found) {
            printf("%s[%u",comma?",":"",now-(stamp-1)*STEP);
            for (j=0;j<COUNT;j++) {
                if (!valid[j]) printf(",null");
                else printf(",%d",(int)(sums[j]/valid[j]));
            }
            putchar(']');
            comma=1;
        }
        slot+=n;
    }
    puts("]}");
}

int main(int argc,char **argv)
{
    int reader=argc==3 && !strcmp(argv[1],"--json");
    int fd;
    struct stat st;
    struct statfs fs;
    unsigned seconds=0;
    const off_t size=SLOTS*sizeof(Record);
    if (reader) {
        seconds=(unsigned)strtoul(argv[2],NULL,10);
        if (seconds!=900 && seconds!=3600 && seconds!=21600 &&
            seconds!=86400 && seconds!=604800) return 2;
    } else if (argc!=1) return 2;
    umask(077);
    fd=open(CACHE,O_NOFOLLOW|O_CLOEXEC|O_NONBLOCK|(reader?O_RDONLY:O_RDWR|O_CREAT),0600);
    if (fd<0 || fstat(fd,&st) || !S_ISREG(st.st_mode) || st.st_uid!=geteuid() ||
        st.st_nlink!=1 || (st.st_mode&077) || fstatfs(fd,&fs) || fs.f_type!=0x01021994)
        return 1; /* tmpfs only */
    if (!reader) {
        if (flock(fd,LOCK_EX|LOCK_NB) || ftruncate(fd,size)) return 1;
        return collect(fd);
    }
    if (st.st_size!=size) return 1;
    dump(fd,uptime_sec(),seconds);
    return 0;
}
