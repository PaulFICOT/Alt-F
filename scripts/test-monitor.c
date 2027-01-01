/* Build on Linux with gcc -D_GNU_SOURCE -std=gnu99 scripts/test-monitor.c */
#include <assert.h>
#define main monitor_main
#include "../package/alt-f-utils/alt-f-utils-0.1.11/altf-monitor.c"
#undef main

int main(int argc, char **argv)
{
    FILE *tmp=tmpfile();
    int fd;
    unsigned slot;
    Record r;
    Counters a={.seconds=1,.total=100,.idle=10,.net=1,.disks=3};
    Counters b={.seconds=31,.total=200,.idle=80,.net=1,.disks=3,
                .rx=30720,.tx=61440,.read={60,120},.write={120,120}};
    assert(tmp && argc==2);
    fd=fileno(tmp);
    assert(sizeof(Record)==44 && SLOTS==20160);
    clear_record(&r,1);
    rates(&r,&a,&b);
    assert(r.v[CPU]==30 && r.v[RX]==1 && r.v[TX]==2);
    assert(r.v[RD]==3 && r.v[WR]==4);
    clear_record(&r,2);
    a.rx=b.rx+1; a.total=300; a.disks=1;
    rates(&r,&a,&b);
    assert(r.v[CPU]==MISSING && r.v[RX]==MISSING && r.v[RD]==MISSING);
    for (slot=1;slot<=SLOTS+97;slot++) {
        clear_record(&r,slot);
        r.v[CPU]=slot<=97?99:20;
        r.v[RAM]=slot==SLOTS+97?47:23;
        r.v[TEMP]=34;
        r.v[RPM]=3000;
        r.v[RX]=1024;
        r.v[TX]=2048;
        r.v[RD]=3072;
        r.v[WR]=4096;
        assert(!store_sample(fd,&r));
    }
    assert(lseek(fd,0,SEEK_END)==887040);
    dump(fd,(SLOTS+96)*STEP,(unsigned)atoi(argv[1]));
    fclose(tmp);
    return 0;
}
