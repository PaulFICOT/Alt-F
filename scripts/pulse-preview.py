"""Build the optional theme and an offline, read-only example in the current directory."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json

www = Path(__file__).resolve().parents[1] / 'customroot/usr/www'
assets = www / 'scripts'
cgi = www / 'cgi-bin'


def read(path):
    return path.read_text(encoding='utf-8')


with ZipFile('pulse.zip', 'w', ZIP_DEFLATED) as archive:
    for name in ['pulse.thm', 'pulse/pulse.css', 'pulse/pulse.js']:
        archive.writestr(name, read(assets / name).encode())

menu = [dict(label='Logout', url='/cgi-bin/logout.cgi'),
        dict(label='Status', url='/cgi-bin/status.cgi')]
for name in ['Shortcuts'] + read(cgi / 'Main.men').split():
    items = []
    for path in sorted(cgi.glob(name + '*.men')):
        for line in read(path).splitlines():
            item, url = line.split('|', 1)
            items.append(dict(item=item, url=url.strip().replace(r'\"', '"')))
    menu.append(dict(label=name, smenu=items))

# Snapshot only. Never copy disk identifiers or live URLs from a diagnostic file.
meters = [('Temperature', '33 °C', 61), ('Fan speed', '3 000 tr/min', 50),
          ('Load', '—', 0), ('CPU', '—', 0), ('Memory', '22% of 248MB', 22),
          ('Swap', '0% of 511MB', 0)]
cells = ''.join(f'<td><div class="bgl">{name}</div><div class="meter-wrap">'
                f'<div class="meter-value" style="background-color: #6F6; width: {pct}%">'
                f'<div class="meter-text">{value}</div></div></div></td>'
                for name, value, pct in meters)
html = f"""<!doctype html><html lang="fr" data-preview><meta charset="utf-8">
<title>Alt-F Pulse · Aperçu</title>
<style>{read(assets/'dull/dull.css')}
{read(assets/'pulse/pulse.css')}
body.home-side {{background:var(--bg);padding:12px 16px 12px 234px}}
.home-side .home-nav {{position:fixed;inset:0 auto 0 0;width:218px;overflow:auto}}
aside {{color:var(--accent);font-weight:600}}
@media(max-width:850px) {{
 body.home-side {{padding:14px}}
 .home-side .home-nav {{position:static;width:auto;min-height:0;border-radius:12px}}
 .home-side .home-nav:not(:has(details[open])) {{flex-direction:row;flex-wrap:wrap}}
}}
</style>
<script>{read(assets/'dull/dull.js')}</script>
<script>{read(assets/'pulse/pulse.js')}</script>
<body><script>
var menu={json.dumps(menu)};
if (matchMedia('(max-width:850px)').matches) document.documentElement.removeAttribute('data-preview');
menuSetup('top','yes');
document.addEventListener('click',function(e){{
  var a=e.target.closest('a');
  if (!a) return;
  e.preventDefault(); e.stopPropagation();
  if(a.classList.contains('home-brand')) {{
    document.querySelector('aside').textContent='Aperçu hors ligne · DNS-320LW A2 · Historique simulé · Aucune action sur le NAS';
    window.scrollTo(0,0);
    return;
  }}
  document.querySelector('aside').textContent='Aperçu hors ligne · '+a.textContent+' — navigation désactivée';
}},true);
</script>
<aside>Aperçu hors ligne · DNS-320LW A2 · Historique simulé · Aucune action sur le NAS</aside>
<h2 class="title">Alt-F 1.0 Status Page</h2>
<form>Autorefresh <input type="checkbox" name="arefresh"></form>
<div id="systems_st"><fieldset><legend>System</legend><table><tr>{cells}</tr>
<tr><td><strong>Name:</strong> NAS</td><td><strong>Model:</strong> DNS-320L-Ax</td></tr></table></fieldset></div>
<div id="disks_st"><fieldset><legend>Disks</legend><table>
<tr><th>Dev.</th><th>Temp</th><th>Health</th></tr>
<tr><td>sda</td><td id="sda_temp_id">34 °C</td><td id="sda_health_id">PASSED</td></tr>
<tr><td>sdb</td><td id="sdb_temp_id">34 °C</td><td id="sdb_health_id">PASSED</td></tr></table></fieldset></div>
<div id="raid_st"><fieldset><legend>RAID</legend><table>
<tr><th>Dev.</th><th>Capacity</th><th>Level</th><th>State</th><th>Status</th></tr>
<tr><td>md0</td><td>—</td><td>RAID 1</td><td>active</td><td>OK</td></tr>
<tr><td>md1</td><td>—</td><td>RAID 1</td><td>clean</td><td>OK</td></tr></table></fieldset></div>
<div id="mounted_filesystems_st"><fieldset><legend>Mounted Filesystems</legend>
<table><tr><th>Dev.</th><th>Capacity</th><th>Available</th></tr>
<tr><td>/dev/md1</td><td>914,3 Gio</td><td><div class="meter-wrap"><div class="meter-value" style="background-color:#6F6;width:1%"><div class="meter-text">914,2 Gio</div></div></div></td></tr></table></fieldset></div>
<script>
function testLanguages() {{
  const select=document.querySelector('.pulse-language select');
  const original=select.value;
  const change=value=>{{select.value=value;select.dispatchEvent(new Event('change'));}};
  const text=selector=>document.querySelector(selector).textContent;
  let ok=true;
  for(const [lang,name,help,card] of [['fr','Tableau de bord','Aide','Mémoire utilisée'],['en','Dashboard','Help','Memory used']]) {{
    change(lang);
    ok=ok && document.documentElement.lang===lang && text('h2.title').includes(name) &&
      text('.home-guide-button')===help && text('.home-board').includes(card) &&
      text('.home-nav').includes(name) && text('.home-guide p').length>40 &&
      (!document.querySelector('.monitor-tools') || text('.monitor-tools').includes(lang==='fr'?'Supervision':'Monitoring'));
    if(location.protocol==='file:') ok=ok && localStorage.getItem('altf.language')===lang;
  }}
  change('auto');
  ok=ok && document.documentElement.lang===(/^fr(-|$)/i.test(navigator.language)?'fr':'en');
  change(original);
  return ok;
}}
// Exercise the same DOM replacements as status.cgi without contacting a server.
window.addEventListener('load',function(){{
  var section=document.getElementById('systems_st'), initial=section.innerHTML;
  if (location.hash==='#test') {{
    var button=document.querySelector('.home-switch');
    var refresh=document.querySelector('[name=arefresh]');
    function visiblePlots() {{
      return Array.from(document.querySelectorAll('.home-plot')).filter(p=>p.parentNode.offsetWidth).length;
    }}
    var plotsOK=testLanguages() && visiblePlots()===0;
    refresh.click();
    plotsOK=plotsOK && visiblePlots()===2;
    refresh.click();
    plotsOK=plotsOK && visiblePlots()===0;
    refresh.click();
    var initialTheme=document.documentElement.dataset.palette;
    button.click();
    var changed=initialTheme!==document.documentElement.dataset.palette;
    if(document.documentElement.dataset.palette!=='light') button.click();
    if(innerWidth>850) document.querySelectorAll('nav details')[2].open=true;
    var volume=document.getElementById('mounted_filesystems_st'), original=volume.innerHTML;
    document.querySelector('.home-guide-button').click();
    var guide=document.querySelector('dialog.home-help');
    var guideOK=guide.open && guide.querySelectorAll('details').length===8;
    guide.querySelector('.home-close').click();
    section.closest('details').open=true;
    var brand=document.querySelector('a.home-brand');
    var flagsOK=guideOK && !guide.open && brand.getAttribute('href')==='/cgi-bin/status.cgi' &&
      !brand.hasAttribute('aria-current') && brand.querySelector('svg') &&
      (window===top || brand.target==='content');
    ['warn','critical','unknown','ok'].forEach(function(level,index){{
      setTimeout(function(){{
        volume.innerHTML=original.replace('#6F6',['#FF5','#F66','#6F6','#6F6'][index])
          .replace('914,2 Gio',index===2?'—':'914,2 Gio');
        queueMicrotask(function(){{
          flagsOK=flagsOK && document.querySelectorAll('.home-flag')[3].dataset.level===level;
        }});
      }},index*100);
    }});
    setTimeout(function(){{
      var passed=plotsOK && section.closest('details').open && document.querySelectorAll('.home-detail').length===4 &&
        (innerWidth>850 || document.querySelector('nav').getBoundingClientRect().bottom<=section.getBoundingClientRect().top) && changed && flagsOK && document.querySelectorAll('.home-storage th').length===3 &&
        document.querySelectorAll('.home-row .home-ok').length===4 &&
        document.querySelector('.home-plot linearGradient') &&
        document.querySelectorAll('.home-legend span').length===3 && document.querySelectorAll('.home-plot svg').length===2 &&
        document.querySelectorAll('.home-links a').length===6 &&
        document.querySelectorAll('.home-row').length===4 &&
        document.querySelector('.home-stat b').textContent==='33 °C' &&
        document.querySelector('nav a[href="raid.cgi"]') &&
        document.documentElement.scrollWidth<=innerWidth;
      document.title=passed?'HOME-PASS':'HOME-FAIL';
    }},2400);
  }}
  if(location.hash==='#aide') document.querySelector('.home-guide-button').click();
  var i=0;
  var tick=setInterval(function(){{
    i++;
    section.innerHTML=initial.replace('33 °C',(33+Math.round(Math.sin(i/3)*3))+' °C')
      .replace('22% of',(22+Math.round(Math.cos(i/2)*5))+'% of');
    if(i===28){{clearInterval(tick);section.innerHTML=initial;}}
  }},70);
}});
</script></body></html>"""
Path('Alt-F-Pulse.html').write_text(html, encoding='utf-8')

# This fixture is never included in the ZIP or on the NAS.
fixture = """
<div id="home-monitor" hidden data-demo="yes"></div>
<script>
window.homeDemo=function(range) {
  const step=Math.ceil(range/30/480)*30, rows=[];
  for(let age=range-step;age>=0;age-=step) {
    const x=(range-age)/range;
    const load=Math.exp(-Math.pow((x-.28)*15,2))*.5+Math.exp(-Math.pow((x-.7)*12,2))*.8;
    const heat=Math.round(load*7);
    rows.push([age, Math.round(14+load*80+4*Math.sin(x*223)),Math.round(22+load*24),
      33+heat,34+Math.floor(heat/2),33+Math.floor(heat/3),heat>3?3900:3000,
      2400+load*43000,850+load*22000,4500+load*61000,1300+load*35000]);
  }
  return {step,rows};
};
if(location.hash==='#test') window.addEventListener('load',async function(){
  const buttons=document.querySelectorAll('.monitor-ranges button');
  if(document.querySelector('[data-palette="dark"]')) document.querySelector('.home-switch').click();
  let ok=buttons.length===5 && testLanguages();
  for(const b of buttons) {
    b.click();
    await Promise.resolve();
    ok=ok && b.getAttribute('aria-pressed')==='true' &&
      document.querySelectorAll('.monitor-grid .home-plot svg').length===6 &&
      document.querySelectorAll('.monitor-grid path[stroke-width]').length===10 &&
      document.documentElement.scrollWidth<=innerWidth;
    const plot=document.querySelector('.monitor-grid .home-plot');
    const box=plot.querySelector('svg').getBoundingClientRect();
    plot.dispatchEvent(new PointerEvent('pointermove',{clientX:box.left+box.width/2}));
    ok=ok && document.querySelectorAll('.monitor-cursor').length===6;
    plot.dispatchEvent(new PointerEvent('pointerleave'));
    ok=ok && !document.querySelector('.monitor-cursor');
  }
  document.title=ok?'MONITOR-PASS':'MONITOR-FAIL';
});
</script>
"""
preview = html.split('// Exercise the same DOM replacements')[0] + '</script></body></html>'
preview = preview.replace('<h2 class="title">',fixture+'<h2 class="title">')
Path('Alt-F-Supervision.html').write_text(preview, encoding='utf-8')
