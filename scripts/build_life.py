"""Build the top of journal.html (Life): exploration map and photo diary.

The map is drawn from Natural Earth 1:50m admin-1 states and countries (public domain),
projected and simplified into inline SVG. Places and diary entries live below;
edit them and run:

    python3 scripts/build_life.py [folder with ne_50m_admin_1_states_provinces.geojson and ne_50m_admin_0_countries.geojson]

Without a path the cached outline in assets/life/us-states.json is used.
The trail details (#trails) are left as they are; the film section (#film) is kept and moved to just after the map.
"""
import json,math,sys
from pathlib import Path
from bs4 import BeautifulSoup
from site_navigation import apply_navigation
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'assets/life/us-states.json'
VISITED={'California','Arizona','Texas'}
# Lower 48 in a simple equal-ratio projection (lon scaled by cos 38°).
LON0,LON1,LAT0,LAT1=-125.5,-66.0,23.8,49.8
K=math.cos(math.radians(38))
W=960;H=round(W*(LAT1-LAT0)/((LON1-LON0)*K))
def proj(lon,lat):
 s=W/((LON1-LON0)*K)
 return round((lon-LON0)*K*s,1),round((LAT1-lat)*s,1)
# Places: (key, name, lat, lon, date label, label side)
PLACES=[('houston','Houston, TX',29.76,-95.37,'2023','right'),
 ('bigbend','Big Bend',29.25,-103.25,'2024.05','left'),
 ('grandcanyon','Grand Canyon',36.06,-112.11,'2025.07','right'),
 ('yosemite','Yosemite',37.74,-119.59,'2026.07','right'),
 ('bigbasin','Big Basin Redwoods',37.17,-122.22,'','below')]
ROUTE=['houston','bigbend','grandcanyon','yosemite']
def bi(a,b):return '<span data-l="zh">'+a+'</span><span data-l="en">'+b+'</span>'
def simplify(ring,tol=0.06):
 out=[ring[0]]
 for pt in ring[1:]:
  if abs(pt[0]-out[-1][0])+abs(pt[1]-out[-1][1])>=tol:out.append(pt)
 return [[round(x,2),round(y,2)] for x,y in out]
def polys(geom):
 ps=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
 return [simplify(p[0]) for p in ps if len(simplify(p[0]))>3]
def load_states(src=None):
 """src: folder holding ne_50m_admin_1_states_provinces.geojson and ne_50m_admin_0_countries.geojson."""
 if src:
  src=Path(src)
  st=json.loads((src/'ne_50m_admin_1_states_provinces.geojson').read_text())
  keep={'states':{f['properties']['name']:polys(f['geometry']) for f in st['features'] if f['properties'].get('iso_a2')=='US' and f['properties']['name'] not in ('Alaska','Hawaii')}}
  co=json.loads((src/'ne_50m_admin_0_countries.geojson').read_text())
  keep['neighbours']={f['properties']['NAME']:[p for p in polys(f['geometry']) if any(LON0-8<x<LON1+8 and LAT0-8<y<LAT1+8 for x,y in p)] for f in co['features'] if f['properties']['ADM0_A3'] in ('CAN','MEX','CUB','BHS')}
  CACHE.parent.mkdir(parents=True,exist_ok=True);CACHE.write_text(json.dumps(keep,separators=(',',':')))
 return json.loads(CACHE.read_text())
def path_of(rings):
 return ''.join('M'+' L'.join(f'{x},{y}' for x,y in (proj(lon,lat) for lon,lat in ring))+'Z' for ring in rings)
def map_svg(data):
 states=data['states']
 out=[f'<svg class="life-map-svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="life-map-title life-map-desc"><title id="life-map-title">Exploration map</title><desc id="life-map-desc">Map of the contiguous United States. Places visited: Houston, Texas 2023; Big Bend, Texas 2024; Grand Canyon, Arizona 2025; Yosemite, California 2026; Big Basin Redwoods, California.</desc>']
 out.append('<defs><pattern id="life-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="6" stroke="#A9C4DD" stroke-width="2"/></pattern></defs>')
 for name,geom in states.items():
  cls='life-state is-visited' if name in VISITED else 'life-state'
  out.append(f'<path class="{cls}" d="{path_of(geom)}"><title>{name}</title></path>')
 out.insert(2,''.join(f'<path class="life-neighbour" d="{path_of(r)}"/>' for r in data['neighbours'].values()))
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
  out.append(f'<a class="life-pin" data-place="{k}" href="#pc-{k}" aria-label="{name}"><circle cx="{pts[k][0]}" cy="{pts[k][1]}" r="9"/><circle class="life-pin-dot" cx="{pts[k][0]}" cy="{pts[k][1]}" r="3.5"/>'
   f'<text x="{x+dx}" y="{y-4}" text-anchor="{anchor}" class="life-pin-name">{name}</text>'+(f'<text x="{x+dx}" y="{y+14}" text-anchor="{anchor}" class="life-pin-date">{date}</text>' if date else '')+'</a>')
 out.append('</svg>')
 return ''.join(out)
# Photo diary, oldest first. kind: photo (author's own) or illustration (to be swapped for photos).
DIARY=[
 {'date':'2023','place':'Houston, TX','kind':'illustration','img':'assets/podcast/episodes/e01-texas-arrival.webp','zh':'落地德州：热浪、行李和一个重启的人生。','en':'Landing in Texas: heat, luggage and a life on restart.','href':'books/restart/chapter-01.html','note':None},
 {'date':'2023','place':'ESL · Level 1','kind':'illustration','img':'assets/podcast/episodes/e08-placement.webp','zh':'四六级都过了，ESL 却从 Level 1 开始。','en':'Passed every exam, placed into ESL Level 1.','href':'field-notes/001-esl-level-1.html','note':('从这里重新开始','back to level one')},
 {'date':'2024.05','place':'Big Bend, TX','kind':'illustration','img':'assets/podcast/episodes/e21-big-bend.webp','zh':'床垫漏气的夜里，看见了满天银河。','en':'A leaking air mattress and a sky full of stars.','href':'#pc-bigbend','note':None},
 {'date':'2025.07','place':'Grand Canyon, AZ','kind':'illustration','img':'assets/journal/grand-canyon.webp','zh':'往下望，是一层层时间。','en':'Looking down into layers of time.','href':'#trails','note':None},
 {'date':'2026.07','place':'Yosemite, CA','kind':'illustration','img':'assets/journal/yosemite.webp','zh':'花岗岩与水声之间。','en':'Between granite and falling water.','href':'#trails','note':None},
 {'date':'2026','place':'Big Basin Redwoods, CA','kind':'photo','img':'assets/podcast/redwoods/new-shoot.webp','zh':'烧黑的树皮上，冒出一簇新绿。','en':'A green shoot on blackened bark.','href':'podcast/redwoods.html','note':('烧过了，还在长','burnt, still growing')},
]
# Postcards behind each map pin. Every line comes from the book (books/restart),
# the podcast or the trail notes; places with no written story yet say so.
EP21='https://open.firstory.me/story/cmstiqy560ewk01uh19vvd400'
POSTCARDS=[
 {'key':'bigbend','date':'2024.05','place':'Big Bend, Texas',
  'title':('如果床垫没有漏气，我可能就不会抬头。','If the mattress hadn\'t leaked, I might never have looked up.'),
  'body':[('穷游露营，半夜充气床垫漏了气。没有电，也没有信号，只听得见风声和虫声。','Budget camping. Around midnight the air mattress went flat. No power, no signal, just wind and insects.'),
          ('抬头的时候，我看见了满天银河。它没有替我修好床垫，可那些不舒服，忽然不再占满整个夜晚。','Then I looked up and saw the Milky Way. It didn\'t fix the mattress, but the discomfort stopped filling the whole night.'),
          ('有时候，生活里的 Bug，也会带来意想不到的惊喜。','Sometimes a bug in life comes with a surprise attached.')],
  'bug':('充气床垫漏气了','The air mattress leaked'),'found':('满天银河，还远远看见了一只山狮','A sky full of stars, and a mountain lion in the distance'),
  'imgs':[('assets/podcast/episodes/e21-big-bend.webp','illustration')],
  'links':[(EP21,'收听播客 E21','Listen: podcast E21'),('field-notes/003-big-bend-mattress.html','Field Note 003','Field Note 003'),('books/restart/chapter-15.html','书里的这一章','Read the chapter'),('#hike-big-bend','徒步资料','Trail notes')]},
 {'key':'houston','date':'2023','place':'Houston, Texas',
  'title':('连空气，都是新的。','Even the air was new.'),
  'body':[('飞机降落休斯顿，长途飞行的疲惫还留在身上。直到那股湿热空气贴住皮肤，我才对抵达有了一个具体的感觉。','The plane landed in Houston, the long flight still in my body. Only when the humid heat wrapped around me did arriving feel real.'),
          ('我不是换了一个城市生活，而是像被放进了一套完全陌生的操作系统里。','It wasn\'t a new city. It was like being dropped into an operating system I had never used.')],
  'bug':('所有小事都暂时失去了熟练感','Every small task suddenly needed thought'),'found':('英语不再是考试，而是必须当场接住的话','English stopped being an exam and became words I had to catch live'),
  'imgs':[('assets/podcast/episodes/e01-texas-arrival.webp','illustration')],
  'links':[('books/restart/chapter-01.html','书里的第一章','Read chapter 1'),('field-notes/001-esl-level-1.html','Field Note 001：ESL Level 1','Field Note 001: ESL Level 1')]},
 {'key':'grandcanyon','date':'2025.07','place':'Grand Canyon, Arizona',
  'title':('往下望，是一层层时间。','Looking down into layers of time.'),
  'body':[('这一站的故事还没写下来。','The story for this stop isn\'t written yet.')],
  'imgs':[('assets/journal/grand-canyon.webp','illustration')],
  'links':[('#hike-grand-canyon','徒步资料','Trail notes')]},
 {'key':'yosemite','date':'2026.07','place':'Yosemite, California',
  'title':('花岗岩与水声之间。','Between granite and falling water.'),
  'body':[('这一站有一段影像，文字还在路上。','There is film from this stop; the words are still on their way.')],
  'imgs':[('assets/journal/yosemite.webp','illustration')],
  'links':[('#hike-yosemite','影像和徒步资料','Film and trail notes')]},
 {'key':'bigbasin','date':'','place':'Big Basin Redwoods, California',
  'title':('烧黑的树皮上，冒出一簇新绿。','A green shoot on blackened bark.'),
  'body':[('山火烧过的红杉林里，树干还是黑的，新枝已经长出来了。','In the burnt redwood forest the trunks are still black, and new growth is already coming through.')],
  'bug':('一场山火','A wildfire'),'found':('烧过了，还在长','Burnt, and still growing'),
  'imgs':[('assets/podcast/redwoods/new-shoot.webp','photo'),('assets/podcast/redwoods/forest-recovery-ai.webp','illustration')],
  'links':[('podcast/redwoods.html','红杉林之下','Under the Redwoods')]},
]
def tabs():
 order=['houston','bigbend','grandcanyon','yosemite','bigbasin']
 by={c['key']:c for c in POSTCARDS}
 return '<nav class="life-pc-tabs" aria-label="Postcards">'+''.join('<a class="life-pc-tab" data-place="'+k+'" href="#pc-'+k+'">'+(by[k]['date']+' ' if by[k]['date'] else '')+'<b>'+by[k]['place'].split(',')[0]+'</b></a>' for k in order)+'</nav>'
def postcards():
 out=''
 for c in POSTCARDS:
  figs=''
  for i,(src,kind) in enumerate(c['imgs']):
   tag=bi('我拍的','MY PHOTO') if kind=='photo' else bi('插画','ILLUSTRATION')
   figs+='<figure data-kind="'+kind+'"'+(' hidden=""' if i else '')+'><img src="'+src+'" width="480" height="360" alt="" loading="lazy"/><figcaption>'+tag+'</figcaption></figure>'
  if len(c['imgs'])>1:figs+='<button type="button" class="life-pc-flip">'+bi('换成插画记忆','Show the illustrated memory')+'</button>'
  meta='<p class="life-pc-meta">'+(c['date']+' · ' if c['date'] else '')+c['place'].upper()+'</p>'
  body=''.join('<p>'+bi(z,e)+'</p>' for z,e in c['body'])
  bugs=''
  if c.get('bug'):bugs='<dl class="life-pc-bugs"><div><dt>Today\'s Bug</dt><dd>'+bi(*c['bug'])+'</dd></div><div><dt>Unexpected discovery</dt><dd>'+bi(*c['found'])+'</dd></div></dl>'
  links='<p class="life-pc-links">'+''.join('<a href="'+h+'"'+(' target="_blank" rel="noopener"' if h.startswith('http') else '')+'>'+bi(z,e)+'</a>' for h,z,e in c['links'])+'</p>'
  out+='<article class="life-postcard" id="pc-'+c['key']+'" data-place="'+c['key']+'"><div class="life-pc-media">'+figs+'</div><div class="life-pc-text">'+meta+'<h3>'+bi(*c['title'])+'</h3>'+body+bugs+links+'</div></article>'
 return out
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
 # The film section (Sea lions, Yosemite, Through a Screen) is hand-written; keep it and show it right after the map.
 film=s.select_one('section#film');film=film.extract() if film else None
 for old in sec.select('[data-life-top]'):old.decompose()
 opening=sec.select_one('header.journal-opening')
 if opening:opening.decompose()
 top=('<div data-life-top=""><header class="life-hero"><div><p class="wc-kicker">Life &amp; beyond</p><h1>'+bi('关掉电脑，去看看世界。','Close the laptop. Go see the world.')+'</h1>'
  '<p class="wc-hero-lede">'+bi('写代码的时候，我试图理解机器。<br/>走进山里的时候，我试图理解自己。','When I code, I try to understand machines.<br/>When I walk into the mountains, I try to understand myself.')+'</p>'
  '<p class="life-hero-sub">'+bi('这里记着我走过的路、闹过的笑话，以及那些计划之外的惊喜。','The roads I walked, the times I got it wrong, and the surprises nobody planned.')+'</p>'
  '<nav class="life-jump" aria-label="Life sections"><a href="#map">'+bi('足迹地图','Map')+'</a><a href="#diary">'+bi('照片日记','Photo diary')+'</a><a href="#trails">'+bi('山路','Trails')+'</a><a href="#film">'+bi('影像','Film')+'</a></nav></div>'
  '<figure class="life-hero-art"><img src="assets/brand/abu/scene-hiking.webp" width="720" height="753" alt="Watercolor: Abu hiking a coastal trail in an orange jacket" data-alt-en="Watercolor: Abu hiking a coastal trail in an orange jacket" data-alt-zh="水彩：穿橙色外套的阿布走在海岸山路上" fetchpriority="high"/></figure></header>'
  '<section class="life-map" id="map"><div class="life-map-head"><p class="wc-kicker">'+bi('人生足迹','Footprints')+'</p><p class="life-map-hint">'+bi('点地图上的地点，翻开那一站的明信片。','Tap a place on the map to turn over its postcard.')+'</p><p class="life-map-legend"><span class="is-visited"></span>'+bi('去过的州','States visited')+'<span class="is-route"></span>'+bi('按时间走过的路','Route in time order')+'</p></div>'
  '<figure class="life-map-figure">'+map_svg(states)+annot('下一站？','next stop?','bl')+'<figcaption>'+bi('地图数据：Natural Earth（公有领域）。','Map data: Natural Earth (public domain).')+'</figcaption></figure><div class="life-postcards" data-postcards="">'+tabs()+postcards()+'</div></section>'
  '<section class="life-diary" id="diary"><div class="wc-section-head"><div><p class="wc-kicker">'+bi('照片日记','Photo diary')+'</p><h2>'+bi('一页一页，往回翻。','Page by page, newest first.')+'</h2></div>'
  '<p>'+bi('标着「插画」的几张，会陆续换成我自己拍的照片。','Entries marked “illustration” will be swapped for my own photos.')+'</p></div><ol class="life-timeline">'+diary()+'</ol></section></div>')
 sec.insert(0,BeautifulSoup(top,'html.parser'))
 if film:s.select_one('section#diary').insert_before(film)
 for old in s.select('script[src*="js/life.js"]'):old.decompose()
 s.body.append(BeautifulSoup('<script defer src="js/life.js?v=20261218b"></script>','html.parser'))
 p.write_text(str(s))
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else None)
