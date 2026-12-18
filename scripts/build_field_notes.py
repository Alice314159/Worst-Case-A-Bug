"""Build Field Notes: field-notes.html (index) and field-notes/NNN-slug.html from content/field-notes.json.

Every note follows the site's four-part format: The idea, The experiment, The bug,
The discovery. Add an entry to the JSON (next id, zh and en text) and run:

    python3 scripts/build_field_notes.py
"""
import json
from datetime import date
from pathlib import Path
from bs4 import BeautifulSoup
from site_navigation import apply_navigation
ROOT=Path(__file__).resolve().parents[1]
AVATAR='assets/brand/abu/abu-avatar.webp'
PARTS=[('idea','The idea','想做什么'),('experiment','The experiment','试了什么'),('bug','The bug','出了什么 Bug'),('discovery','The discovery','学到了什么')]
def bi(a,b):return '<span data-l="zh">'+a+'</span><span data-l="en">'+b+'</span>'
def months(d):
 d=date.fromisoformat(d);return f'{d.year} 年 {d.month} 月',d.strftime('%b %Y').upper()
def page(path,depth,route,zh,en,body,desc):
 s=BeautifulSoup((ROOT/'writing.html').read_text(),'html.parser')
 s.html['data-current-page']=route;s.html['data-title-zh']=zh;s.html['data-title-en']=en;s.title.string=zh+' · Worst Case, a Bug'
 prefix='../'*depth
 for tag in s.head.find_all(['link','script']):
  attr='href' if tag.name=='link' else 'src'
  v=tag.get(attr)
  if v and not v.startswith(('http','/','#','data:')):tag[attr]=prefix+v
 for prop,val in {'og:title':en+' · worstCaseAbug','og:description':desc,'og:url':'https://alice314159.github.io/Worst-Case-A-Bug/'+path}.items():
  t=s.find('meta',attrs={'property':prop})
  if t:t['content']=val
 t=s.find('meta',attrs={'name':'description'})
 if t:t['content']=desc
 main=s.select_one('[data-main]');footer=main.select_one('footer').extract();main.clear()
 wrap=s.new_tag('div');wrap['class']=['focused-page'];wrap.append(BeautifulSoup(body,'html.parser'));wrap.append(footer);main.append(wrap)
 if route=='field-note':
  s.body.append(BeautifulSoup('<script>(function(){var b=document.querySelector("[data-read-progress]");if(!b)return;function u(){var h=document.documentElement,m=h.scrollHeight-h.clientHeight;b.style.transform="scaleX("+(m>0?Math.min(1,h.scrollTop/m):0)+")"}addEventListener("scroll",u,{passive:true});u()})();</script>','html.parser'))
 apply_navigation(s,depth)
 out=ROOT/path;out.parent.mkdir(exist_ok=True);out.write_text(str(s))
def link(h,p):return h if h.startswith('http') else p+h
def ext(h):return ' target="_blank" rel="noopener"' if h.startswith('http') else ''
def related(n,p):
 """'Keep following this story': links into Life, the book and the products it led to."""
 if not n.get('related'):return ''
 return ('<aside class="fn-related"><p class="fn-related-label">'+bi('顺着这个故事往下走','Keep following this story')+'</p><ul>'+
  ''.join('<li><a href="'+link(r['href'],p)+'">'+bi(r['zh'],r['en'])+' <span aria-hidden="true">→</span></a></li>' for r in n['related'])+'</ul></aside>')
def card(n,prefix=''):
 mz,me=months(n['date'])
 return ('<a class="fn-card" href="'+prefix+'field-notes/'+n['id']+'-'+n['slug']+'.html"><img src="'+prefix+n['cover']+'" width="160" height="160" alt="" loading="lazy"/>'
  '<div><p class="fn-id">FIELD NOTE / '+n['id']+' · '+n['section']+'</p><h2>'+bi(n['title']['zh'],n['title']['en'])+'</h2><p>'+bi(n['dek']['zh'],n['dek']['en'])+'</p>'
  '<p class="fn-meta">'+bi(mz+' · '+str(n['minutes'])+' 分钟',me+' · '+str(n['minutes'])+' MIN READ')+'</p></div><span aria-hidden="true">↗</span></a>')
def build():
 notes=json.loads((ROOT/'content/field-notes.json').read_text())
 notes.sort(key=lambda n:n['id'])
 for i,n in enumerate(notes):
  p='../';mz,me=months(n['date'])
  body=('<div class="fn-progress" data-read-progress="" aria-hidden="true"></div><article class="fn-article">'
   '<a class="fn-back" href="../field-notes.html">← '+bi('全部 Field Notes','All field notes')+'</a>'
   '<header class="fn-head"><p class="fn-id">FIELD NOTE / '+n['id']+'</p><h1>'+bi(n['title']['zh'],n['title']['en'])+'</h1><p class="fn-dek">'+bi(n['dek']['zh'],n['dek']['en'])+'</p>'
   '<div class="fn-byline"><img src="'+p+AVATAR+'" width="44" height="44" alt=""/><div><b>Abu</b><span>'+n['section']+' · '+bi(str(n['minutes'])+' 分钟阅读 · '+mz,str(n['minutes'])+' MIN READ · '+me)+'</span></div></div></header>'
   '<figure class="fn-cover"><img src="'+p+n['cover']+'" width="1000" height="1000" alt=""/></figure><ol class="fn-parts">')
  for key,en,zh in PARTS:
   body+='<li class="fn-part fn-part--'+key+'"><h2><span class="fn-part-label">'+en+'</span>'+bi(zh,'')+'</h2><p>'+bi(n[key]['zh'],n[key]['en'])+'</p></li>'
  body+=('</ol><p class="fn-source">'+bi('完整故事在','The full story is in ')+'<a href="'+link(n['source']['href'],p)+'"'+ext(n['source']['href'])+'>'+bi(n['source']['zh'],n['source']['en'])+' ↗</a></p>'+related(n,p)+
   '<p class="fn-strip">BUILD · BREAK · LEARN · REPEAT</p><nav class="fn-pager" aria-label="Field notes">')
  if i>0:body+='<a href="'+notes[i-1]['id']+'-'+notes[i-1]['slug']+'.html">← '+notes[i-1]['id']+'</a>'
  else:body+='<span></span>'
  if i<len(notes)-1:body+='<a href="'+notes[i+1]['id']+'-'+notes[i+1]['slug']+'.html">'+notes[i+1]['id']+' →</a>'
  body+='</nav></article>'
  page('field-notes/'+n['id']+'-'+n['slug']+'.html',1,'field-note','Field Note '+n['id'],'Field Note '+n['id'],body,n['dek']['en'])
 idx=('<section class="fn-index"><p class="wc-kicker">Field notes · My Bugs</p><h1>'+bi('我的翻车记录。','My bugs.')+'</h1><p class="fn-sub">'+bi('想做什么，出了什么 Bug，学到了什么。','What I wanted. What broke. What I learned.')+'</p>'
  '<p class="wc-hero-lede">'+bi('不完美，但真实。生活、代码和研究里的小实验，每篇都按同样的四段写：想法、尝试、Bug、发现。','Imperfect, but real. Small experiments from life, code and research, each written in the same four parts: the idea, the experiment, the bug, the discovery.')+'</p>'
  '<ol class="fn-format">'+''.join('<li><b>'+en+'</b>'+bi(zh,'')+'</li>' for _,en,zh in PARTS)+'</ol>'
  '<div class="fn-list">'+''.join(card(n) for n in reversed(notes))+'</div></section>')
 sitemap(['field-notes.html']+['field-notes/'+n['id']+'-'+n['slug']+'.html' for n in notes])
 page('field-notes.html',0,'field-notes','Field Notes','Field Notes',idx,'What I wanted, what broke, what I learned: numbered field notes from life, code and research.')
def sitemap(paths):
 """Add any missing field-note page to sitemap.xml."""
 f=ROOT/'sitemap.xml';t=f.read_text()
 for path in paths:
  loc='https://alice314159.github.io/Worst-Case-A-Bug/'+path
  if loc not in t:t=t.replace('</urlset>','  <url><loc>'+loc+'</loc></url>\n</urlset>')
 f.write_text(t)
if __name__=='__main__':build()
