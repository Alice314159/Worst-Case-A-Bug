"""Build the top of journal.html (Life): exploration map and photo diary.

The map is drawn from Natural Earth 1:110m admin-1 states (public domain),
projected and simplified into inline SVG. Places and diary entries live below;
edit them and run:

    python3 scripts/build_life.py [path/to/ne_110m_admin_1_states_provinces.geojson]

Without a path the cached outline in assets/life/southwest-states.json is used.
The trail details (#trails) and film (#film) sections are left as they are.
"""
import json,math,sys
from pathlib import Path
from bs4 import BeautifulSoup
from site_navigation import apply_navigation
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'assets/life/southwest-states.json'
STATES=['California','Nevada','Oregon','Arizona','Utah','Idaho','New Mexico','Colorado','Texas','Oklahoma','Louisiana','Kansas','Arkansas','Wyoming','Nebraska','Washington','Montana']
VISITED={'California','Arizona','Texas'}
# lon/lat box and output size
LON0,LON1,LAT0,LAT1=-125.5,-92.0,25.0,43.5
W,H=960,560
K=math.cos(math.radians(34))
def proj(lon,lat):
 x=(lon-LON0)*K;y=(LAT1-lat)
 sx=W/((LON1-LON0)*K);sy=H/(LAT1-LAT0);s=min(sx,sy)
 return round(x*s,1),round(y*s,1)
# Places: (key, name, lat, lon, date label, label side)
PLACES=[('houston','Houston, TX',29.76,-95.37,'2023','right'),
 ('bigbend','Big Bend',29.25,-103.25,'2024.05','left'),
 ('grandcanyon','Grand Canyon',36.06,-112.11,'2025.07','right'),
 ('yosemite','Yosemite',37.74,-119.59,'2026.07','right'),
 ('bigbasin','Big Basin Redwoods',37.17,-122.22,'','below')]
ROUTE=['houston','bigbend','grandcanyon','yosemite']
def bi(a,b):return '<span data-l="zh">'+a+'</span><span data-l="en">'+b+'</span>'
def rnd(g):
 r=lambda c:[rnd_c(x) for x in c]
 def rnd_c(c):return [round(c[0],2),round(c[1],2)] if isinstance(c[0],(int,float)) else [rnd_c(x) for x in c]
 return {'type':g['type'],'coordinates':rnd_c(g['coordinates'])}
def load_states(src=None):
 if src:
  data=json.loads(Path(src).read_text())
  keep={f['properties']['name']:rnd(f['geometry']) for f in data['features'] if f['properties']['name'] in STATES}
  CACHE.parent.mkdir(parents=True,exist_ok=True);CACHE.write_text(json.dumps(keep,separators=(',',':')))
 return json.loads(CACHE.read_text())
def path_of(geom):
 polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
 d=''
 for poly in polys:
  ring=poly[0];pts=[proj(lon,lat) for lon,lat in ring]
  d+='M'+' L'.join(f'{x},{y}' for x,y in pts)+'Z'
 return d
def map_svg(states):
 out=[f'<svg class="life-map-svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="life-map-title life-map-desc"><title id="life-map-title">Exploration map</title><desc id="life-map-desc">Places visited in the US Southwest and California: Houston 2023, Big Bend 2024, Grand Canyon 2025, Yosemite 2026 and Big Basin Redwoods.</desc>']
 out.append('<defs><pattern id="life-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="6" stroke="#A9C4DD" stroke-width="2"/></pattern></defs>')
 for name,geom in states.items():
  cls='life-state is-visited' if name in VISITED else 'life-state'
  out.append(f'<path class="{cls}" d="{path_of(geom)}"><title>{name}</title></path>')
 pts={k:proj(lon,lat) for k,_,lat,lon,_,_ in PLACES}
 route=' '.join(f'{pts[k][0]},{pts[k][1]}' for k in ROUTE)
 # gentle curve through the route points
 d='M'+f'{pts[ROUTE[0]][0]},{pts[ROUTE[0]][1]}'
 for a,b in zip(ROUTE,ROUTE[1:]):
  (x1,y1),(x2,y2)=pts[a],pts[b];mx,my=(x1+x2)/2,(y1+y2)/2-abs(x2-x1)*.18
  d+=f' Q{round(mx,1)},{round(my,1)} {x2},{y2}'
 out.append(f'<path class="life-route" d="{d}"/>')
 for k,name,lat,lon,date,side in PLACES:
  x,y=pts[k];anchor='start' if side in ('right','below') else 'end';dx=14 if side=='right' else (-10 if side=='below' else -14)
  if side=='below':y+=30
  out.append(f'<g class="life-pin" data-place="{k}"><circle cx="{pts[k][0]}" cy="{pts[k][1]}" r="9"/><circle class="life-pin-dot" cx="{pts[k][0]}" cy="{pts[k][1]}" r="3.5"/>'
   f'<text x="{x+dx}" y="{y-4}" text-anchor="{anchor}" class="life-pin-name">{name}</text>'+(f'<text x="{x+dx}" y="{y+14}" text-anchor="{anchor}" class="life-pin-date">{date}</text>' if date else '')+'</g>')
 out.append('</svg>')
 return ''.join(out)
# Photo diary, oldest first. kind: photo (author's own) or illustration (to be swapped for photos).
DIARY=[
 {'date':'2023','place':'Houston, TX','kind':'illustration','img':'assets/podcast/episodes/e01-texas-arrival.webp','zh':'落地德州：热浪、行李和一个重启的人生。','en':'Landing in Texas: heat, luggage and a life on restart.','href':'books/restart/chapter-01.html','note':None},
 {'date':'2023','place':'ESL · Level 1','kind':'illustration','img':'assets/podcast/episodes/e08-placement.webp','zh':'四六级都过了，ESL 却从 Level 1 开始。','en':'Passed every exam, placed into ESL Level 1.','href':'field-notes/001-esl-level-1.html','note':('从这里重新开始','back to level one')},
 {'date':'2024.05','place':'Big Bend, TX','kind':'illustration','img':'assets/podcast/episodes/e21-big-bend.webp','zh':'床垫漏气的夜里，看见了满天银河。','en':'A leaking air mattress and a sky full of stars.','href':'podcast.html','note':None},
 {'date':'2025.07','place':'Grand Canyon, AZ','kind':'illustration','img':'assets/journal/grand-canyon.webp','zh':'往下望，是一层层时间。','en':'Looking down into layers of time.','href':'#trails','note':None},
 {'date':'2026.07','place':'Yosemite, CA','kind':'illustration','img':'assets/journal/yosemite.webp','zh':'花岗岩与水声之间。','en':'Between granite and falling water.','href':'#trails','note':None},
 {'date':'2026','place':'Big Basin Redwoods, CA','kind':'photo','img':'assets/podcast/redwoods/new-shoot.webp','zh':'烧黑的树皮上，冒出一簇新绿。','en':'A green shoot on blackened bark.','href':'podcast/redwoods.html','note':('烧过了，还在长','burnt, still growing')},
]
ARROW='<svg class="wc-annot-arrow" viewBox="0 0 60 40" aria-hidden="true"><path d="M4 6c18 2 34 10 44 26M48 32l-10-2M48 32l1-10"/></svg>'
def annot(zh,en,pos='tr'):
 return '<span class="wc-annot wc-annot--'+pos+'">'+bi(zh,en)+ARROW+'</span>'
def diary():
 items=''
 for e in reversed(DIARY):
  tag=bi('我拍的','MY PHOTO') if e['kind']=='photo' else bi('插画','ILLUSTRATION')
  note=annot(*e['note']) if e['note'] else ''
  items+=('<li class="life-entry" data-kind="'+e['kind']+'"><time>'+e['date']+'</time><a class="life-entry-card" href="'+e['href']+'">'
   '<figure><img src="'+e['img']+'" width="400" height="300" alt="" loading="lazy"/><figcaption>'+tag+'</figcaption>'+note+'</figure>'
   '<div><p class="life-entry-place">'+e['place']+'</p><p>'+bi(e['zh'],e['en'])+'</p></div></a></li>')
 return items
def build(src=None):
 states=load_states(src)
 p=ROOT/'journal.html';s=BeautifulSoup(p.read_text(),'html.parser')
 sec=s.select_one('section#journal')
 for old in sec.select('[data-life-top]'):old.decompose()
 opening=sec.select_one('header.journal-opening')
 if opening:opening.decompose()
 top=('<div data-life-top=""><header class="life-hero"><div><p class="wc-kicker">Life &amp; beyond</p><h1>'+bi('屏幕之外的世界。','The world beyond the screen.')+'</h1>'
  '<p class="wc-hero-lede">'+bi('美国日常、ESL 课堂、文化差异、徒步和摄影。地图上是去过的地方，下面是按时间排的照片日记。','Daily life in the US, ESL class, culture shock, trails and photos. The map shows where I have been; below is a photo diary in time order.')+'</p>'
  '<nav class="life-jump" aria-label="Life sections"><a href="#map">'+bi('探索地图','Map')+'</a><a href="#diary">'+bi('照片日记','Photo diary')+'</a><a href="#trails">'+bi('山路','Trails')+'</a><a href="#film">'+bi('影像','Film')+'</a></nav></div></header>'
  '<section class="life-map" id="map"><div class="life-map-head"><p class="wc-kicker">'+bi('探索地图','Exploration map')+'</p><p class="life-map-legend"><span class="is-visited"></span>'+bi('去过的州','States visited')+'<span class="is-route"></span>'+bi('按时间走过的路','Route in time order')+'</p></div>'
  '<figure class="life-map-figure">'+map_svg(states)+annot('下一站？','next stop?','bl')+'<figcaption>'+bi('地图数据：Natural Earth（公有领域）。','Map data: Natural Earth (public domain).')+'</figcaption></figure></section>'
  '<section class="life-diary" id="diary"><div class="wc-section-head"><div><p class="wc-kicker">'+bi('照片日记','Photo diary')+'</p><h2>'+bi('一页一页，往回翻。','Page by page, newest first.')+'</h2></div>'
  '<p>'+bi('标着「插画」的几张，会陆续换成我自己拍的照片。','Entries marked “illustration” will be swapped for my own photos.')+'</p></div><ol class="life-timeline">'+diary()+'</ol></section></div>')
 sec.insert(0,BeautifulSoup(top,'html.parser'))
 p.write_text(str(s))
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else None)
