"""Shared header (worstCaseAbug wordmark, Home / Life / Build / Think / Create / About, language toggle),
site footer, brand fonts and the brand.css link, applied to every page."""
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
SECTIONS={'create':[('podcast','播客','Podcast','podcast.html'),('writing','书与写作','Books & writing','writing.html'),('field-notes','Field Notes','Field Notes','field-notes.html')]}
SECTION_OF={}
MAIN=[('home','首页','Home','index.html'),('life','生活','Life','journal.html'),('build','作品','Build','products.html'),('think','研究','Think','quant.html'),('create','创作','Create','podcast.html'),('about','关于','About','about.html')]
ICONS={'rss':'<path d="M4 11a9 9 0 0 1 9 9M4 4a16 16 0 0 1 16 16"/><circle cx="5" cy="19" r="1.2" fill="currentColor" stroke="none"/>',
 'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6 8.5 7 8.5-7"/>',
 'code':'<path d="m8 7-5 5 5 5M16 7l5 5-5 5"/>'}
FOLLOW=[('rss','订阅播客','Podcast RSS','https://feed.firstory.me/rss/user/cmq5jhwm702rk01zl3m029l0a'),
 ('mail','写信给我','Email me','mailto:hello.worstcaseabug@gmail.com'),
 ('code','GitHub','GitHub','https://github.com/Alice314159')]
def label(zh,en):return BeautifulSoup('<span data-l="zh">'+zh+'</span><span data-l="en">'+en+'</span>','html.parser')
def icon(name):return BeautifulSoup('<svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+ICONS[name]+'</svg>','html.parser')
# Cache-busting query strings; bump one when its file changes.
VERSIONS={'style':'20261218-brand','nav':'20261218-brand','site':'20261102-placeholders','brand':'20261221-home5','notebook':'20261219-v1'}
# Brand fonts, all SIL OFL 1.1. Chinese sans-serif text uses the reader's system font
# (PingFang, Hiragino, Microsoft YaHei; see css/brand.css), so no Chinese web font loads on
# most pages. Noto Serif SC loads only on reading pages: books, writing, poems, podcast scripts
# and ReadShot, which set Chinese headings in serif.
FONTS='https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&family=Caveat:wght@500;600&display=swap'
FONTS_READING=FONTS.replace('&display=swap','&family=Noto+Serif+SC:wght@400;500;600&display=swap')
SERIF_ROUTES=('books','writing','poems')
SERIF_CSS='link[href*="css/book.css"],link[href*="css/podcast-draft.css"],link[href*="css/readshot.css"]'
# Abu pose per section page. Shown only once the file exists in assets/brand/abu/ (see docs/ABU_POSES.md).
POSES={'products':('scene-coding.webp',720,770,'Watercolor: Abu coding by a sunny window','水彩：阿布在洒满阳光的窗边写代码'),'writing':('scene-reading.webp',720,753,'Watercolor: Abu reading in a library','水彩：阿布在图书馆读书'),'now':('scene-smile.webp',720,720,'Watercolor: Abu smiling, snowy mountains behind','水彩：阿布在微笑，背后是雪山'),'field-notes':('scene-debugging.webp',720,691,'Watercolor: Abu puzzling over a bug with an AI assistant','水彩：阿布和 AI 助手一起对着一个 Bug 发愣')}
CREATE_PAGES=('podcast','writing','field-notes')
GROUPS={'home':'home','work':'build','products':'build','quant':'think','stories':'create','podcast':'create','books':'create','writing':'create','poems':'create','journal':'life','about':'about','now':'about','field-notes':'create','field-note':'create'}
WORDMARK='<span class="site-wordmark">worstCase<b>Abug</b><i>.</i></span>'
def brand(soup,prefix):
 """Bug mark, worstCaseAbug wordmark and language toggle at the start of the header."""
 return BeautifulSoup(
  '<div class="site-brand-bar">'
  f'<a aria-label="worstCaseAbug home" class="site-brand" href="{prefix}index.html">'
  f'<img alt="" class="site-brand-mark" decoding="async" height="34" src="{prefix}assets/brand/bug.svg" width="34"/>'
  +WORDMARK+
  '</a>'
  '<button aria-label="Switch to Chinese" class="site-lang-toggle" data-lang-toggle="" type="button">中文</button>'
  '</div>','html.parser')
FOOTER_LINKS=[
 ('探索','Explore',[('生活','Life','journal.html'),('作品','Build','products.html'),('量化研究','Think','quant.html'),('现在','Now','now.html'),('关于','About','about.html')]),
 ('创作','Create',[('播客','Podcast','podcast.html'),('书与写作','Writing','writing.html'),('Field Notes','Field Notes','field-notes.html'),('书：大不了就出个 Bug','The book','book.html')]),
]
def site_footer(prefix):
 """Shared dark footer; replaces each page's own footer line."""
 cols=''
 for zh,en,links in FOOTER_LINKS:
  cols+='<div><h2>'+str(label(zh,en))+'</h2><ul>'+''.join(f'<li><a href="{prefix}{href}">'+str(label(lz,le))+'</a></li>' for lz,le,href in links)+'</ul></div>'
 follow=''.join(f'<li><a href="{href}"'+(' rel="noopener"' if href.startswith('http') else '')+'>'+str(label(zh,en))+'</a></li>' for _,zh,en,href in FOLLOW)
 cols+='<div><h2>'+str(label('关注与联系','Follow'))+'</h2><ul>'+follow+'</ul></div>'
 return BeautifulSoup('<footer class="site-footer" data-site-footer=""><div class="site-footer-top"><div class="site-footer-brand">'+WORDMARK+'<p>'+str(label('一个程序员的个人实验室：真实生活、技术创造和持续探索。大不了就出个 Bug。','A personal lab for real life, things I build and ongoing experiments. Worst case, a bug.'))+'</p></div>'+cols+'</div><div class="site-footer-bottom"><span>'+str(label('© 2026 worstCaseAbug · 托管于 GitHub Pages','© 2026 worstCaseAbug · Hosted on GitHub Pages'))+'</span><span>Still curious. Still experimenting.</span></div></footer>','html.parser')
def apply_navigation(soup, depth=0):
 sidebar=soup.select_one('[data-sidebar]')
 if not sidebar:return
 nav=sidebar.find('nav')
 if not nav:return
 route=soup.html.get('data-current-page','home');group=GROUPS.get(route,route)
 soup.html['data-nav-section']=group
 prefix='../'*depth
 # Every sidebar style lives in css/nav.css; the markup carries classes only.
 if sidebar.has_attr('style'):del sidebar['style']
 sidebar['class']=['site-sidebar']
 brand_bar=sidebar.find('div',recursive=False)
 if brand_bar and not brand_bar.has_attr('data-side-foot'):brand_bar.replace_with(brand(soup,prefix))
 else:sidebar.insert(0,brand(soup,prefix))
 nav.clear();nav['aria-label']='Main navigation';nav['class']=['site-main-nav']
 if nav.has_attr('style'):del nav['style']
 for key,zh,en,file in MAIN:
  a=soup.new_tag('a',href=prefix+file);a['data-nav']=key
  if group==key:a['aria-current']='page' if depth==0 and file==('index.html' if route=='home' else route+'.html') else 'true'
  a.append(label(zh,en));nav.append(a)
  if key not in SECTIONS:continue
  sub=soup.new_tag('div');sub['class']=['site-sub-nav']
  for skey,szh,sen,sfile in SECTIONS[key]:
   b=soup.new_tag('a',href=prefix+sfile);b['data-subnav']=skey
   if SECTION_OF.get(route,route)==skey:b['aria-current']='page' if route==skey and depth==0 else 'true'
   b.append(label(szh,sen));sub.append(b)
  nav.append(sub)
 foot=sidebar.select_one('[data-side-foot]')
 if foot:foot.decompose()
 foot=soup.new_tag('div');foot['data-side-foot']='';foot['class']=['site-follow']
 heading=soup.new_tag('p');heading['class']=['site-follow-label'];heading.append(label('关注与联系','Follow & contact'));foot.append(heading)
 for name,zh,en,href in FOLLOW:
  a=soup.new_tag('a',href=href)
  if href.startswith('http'):a['rel']='noopener'
  a.append(icon(name));a.append(label(zh,en));foot.append(a)
 sidebar.append(foot)
 for css in soup.select('link[href*="css/nav.css"],link[href*="css/brand.css"],link[href*="css/notebook.css"]'):css.decompose()
 main_css=soup.select_one('link[href*="css/style.css"]')
 if main_css:
  brand_css=soup.new_tag('link',href=prefix+'css/brand.css?v='+VERSIONS['brand'],rel='stylesheet')
  main_css.insert_after(brand_css)
  brand_css.insert_after(soup.new_tag('link',href=prefix+'css/notebook.css?v='+VERSIONS['notebook'],rel='stylesheet'))
  main_css.insert_after(soup.new_tag('link',href=prefix+'css/nav.css?v='+VERSIONS['nav'],rel='stylesheet'))
 for style in soup.select('link[href*="css/style.css"]'):style['href']=prefix+'css/style.css?v='+VERSIONS['style']
 for js in soup.select('script[src*="js/site.js"]'):js['src']=prefix+'js/site.js?v='+VERSIONS['site']
 for egg in soup.select('script[src*="js/bug-egg.js"]'):egg.decompose()
 site_js=soup.select_one('script[src*="js/site.js"]')
 if site_js:
  egg=soup.new_tag('script',src=prefix+'js/bug-egg.js?v=20261218b');egg['defer']='';site_js.insert_after(egg)
 serif=route in SERIF_ROUTES or soup.select_one(SERIF_CSS) is not None
 for font in soup.select('link[href*="fonts.googleapis.com/css2"]'):font['href']=FONTS_READING if serif else FONTS
 svg_icon=soup.select_one('link[rel="icon"][type="image/svg+xml"]')
 if not svg_icon:
  svg_icon=soup.new_tag('link',rel='icon',type='image/svg+xml');ico=soup.select_one('link[rel="icon"]')
  (ico.insert_after(svg_icon) if ico else soup.head.append(svg_icon))
 svg_icon['href']=prefix+'assets/brand/bug.svg'
 main=soup.select_one('[data-main]')
 # Create covers two pages; a switch at the top of each moves between them (same look as Build's).
 for sw in main.select('[data-section-switch]'):sw.decompose()
 if route in CREATE_PAGES and depth==0:
  sw=soup.new_tag('nav');sw['class']=['work-switch'];sw['data-section-switch']='';sw['aria-label']='Create sections'
  for key,zh,en,file in SECTIONS['create']:
   b=soup.new_tag('a',href=file)
   if key==route:b['aria-current']='page'
   b.append(label(zh,en));sw.append(b)
  main.find('div').insert(0,sw)
 for fig in main.select('[data-abu-pose]'):fig.decompose()
 if route in POSES and depth==0 and (ROOT/'assets/brand/abu'/POSES[route][0]).exists():
  f,w,h,en,zh=POSES[route]
  fig=BeautifulSoup(f'<figure class="wc-pose wc-pose--{route}" data-abu-pose=""><img src="assets/brand/abu/{f}" width="{w}" height="{h}" alt="{en}" data-alt-en="{en}" data-alt-zh="{zh}" decoding="async"/></figure>','html.parser')
  main.find('div').insert(0,fig)
 old=main.select_one('[data-site-footer]') or next((f for f in main.find_all('footer') if '©' in f.get_text()),None)
 if old:old.replace_with(site_footer(prefix))
# The story behind a page: a small link from a product back into the life story it belongs to.
STORY_LINKS={'products/readshot.html':('../field-notes/001-esl-level-1.html','四六级都过了，ESL 却从 Level 1 开始','Passed every English exam, placed into ESL Level 1'),
 'products/strideread.html':('../field-notes/001-esl-level-1.html','四六级都过了，ESL 却从 Level 1 开始','Passed every English exam, placed into ESL Level 1'),
 'products/lexigo.html':('../field-notes/001-esl-level-1.html','四六级都过了，ESL 却从 Level 1 开始','Passed every English exam, placed into ESL Level 1'),
 'products/campground.html':('../journal.html#pc-bigbend','Big Bend：床垫漏气的那一夜','Big Bend: the night the mattress leaked')}
def story_link(soup,rel):
 main=soup.select_one('[data-main]')
 for old in main.select('[data-story-link]'):old.decompose()
 if rel not in STORY_LINKS:return
 href,zh,en=STORY_LINKS[rel];label=lambda a,b:'<span data-l="zh">'+a+'</span><span data-l="en">'+b+'</span>'
 aside=BeautifulSoup('<aside class="wc-story-link" data-story-link=""><img src="../assets/brand/bug.svg" width="22" height="22" alt=""/><p><span class="wc-story-link-label">'+label('相关的生活故事','A related story from life')+'</span><a href="'+href+'">'+label(zh,en)+' →</a></p></aside>','html.parser')
 foot=main.select_one('[data-site-footer]') or main.select_one('footer')
 (foot.insert_before(aside) if foot else main.append(aside))
def update_all():
 for p in ROOT.rglob('*.html'):
  if any(part in ['.git','node_modules','admin'] for part in p.relative_to(ROOT).parts):continue
  soup=BeautifulSoup(p.read_text(),'html.parser')
  if not soup.select_one('[data-main]'):continue
  if soup.select_one('meta[http-equiv="refresh"]'):continue
  apply_navigation(soup,len(p.relative_to(ROOT).parent.parts));story_link(soup,p.relative_to(ROOT).as_posix());p.write_text(str(soup))
if __name__=='__main__':update_all()
