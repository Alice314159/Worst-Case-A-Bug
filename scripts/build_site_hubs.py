"""Build the brand home page (hero, now, story, one featured product, links to the rest) and the redirect stubs for retired directory pages.

Home shows one introduction, two featured works (one app, one book) and the latest
published podcast episode, read from js/podcast-data.js. Re-run after
scripts/update_podcast.py so the latest episode stays current.
"""
import json,re
from datetime import datetime
from html import escape
from pathlib import Path
from bs4 import BeautifulSoup
from site_navigation import apply_navigation,update_all
ROOT=Path(__file__).resolve().parents[1]
# Retired directory pages: old links keep working by redirecting to the merged page.
REDIRECTS={'work.html':'products.html','stories.html':'writing.html','poems.html':'writing.html#poems'}
def bi(a,b):return '<span data-l="zh">'+a+'</span><span data-l="en">'+b+'</span>'
def make(path,route,zh,en,body):
 s=BeautifulSoup((ROOT/'writing.html').read_text(),'html.parser')
 s.html['data-current-page']=route;s.html['data-title-zh']=zh;s.html['data-title-en']=en;s.title.string=zh+' · Worst Case, a Bug'
 main=s.select_one('[data-main]');footer=main.select_one('footer').extract();main.clear()
 wrapper=s.new_tag('div');wrapper['class']=['focused-page'];wrapper.append(BeautifulSoup(body,'html.parser'));wrapper.append(footer);main.append(wrapper)
 for script in list(s.select('script[src*="legacy-routes.js"]')):script.decompose()
 if route=='home':s.head.append(s.new_tag('script',src='js/legacy-routes.js'))
 if route=='home':
  desc='A personal lab of real life, AI-built apps, quant research and exploration. Still curious. Still experimenting.'
  meta={'og:title':'worstCaseAbug · Still curious. Still experimenting.','og:description':desc,'og:url':'https://alice314159.github.io/Worst-Case-A-Bug/'}
  for prop,val in meta.items():
   tag=s.find('meta',attrs={'property':prop})
   if tag:tag['content']=val
  tag=s.find('meta',attrs={'name':'description'})
  if tag:tag['content']=desc
 apply_navigation(s)
 (ROOT/path).write_text(str(s))
def redirect(path,target):
 (ROOT/path).write_text('<!DOCTYPE html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  <meta http-equiv="refresh" content="0; url='+target+'">\n  <link rel="canonical" href="'+target.split('#')[0]+'">\n  <meta name="robots" content="noindex">\n  <title>Redirecting…</title>\n  <script>window.location.replace(\''+target+'\' + (location.hash && !\''+target+'\'.includes(\'#\') ? location.hash : \'\'));</script>\n</head>\n<body>\n  <p>This page has moved. <a href="'+target+'">Continue</a>.</p>\n</body>\n</html>\n')
def latest_episode():
 text=(ROOT/'js/podcast-data.js').read_text()
 episodes=json.loads(text[text.index('['):text.rindex(']')+1])
 ep=max(episodes,key=lambda e:datetime.strptime(e['date'],'%a, %d %b %Y %H:%M:%S %Z'))
 parts=re.split(r'[｜|]',ep['title'],maxsplit=1)
 number,title=(parts[0].strip(),parts[1].strip()) if len(parts)==2 else ('',ep['title'])
 day=datetime.strptime(ep['date'],'%a, %d %b %Y %H:%M:%S %Z')
 minutes=max(1,round(int(ep.get('duration') or 0)/60))
 art=json.loads('{'+(ROOT/'js/podcast-artwork.js').read_text().split('{',1)[1].rsplit('}',1)[0]+'}')
 return {'number':number,'title':title,'zh_meta':f'{day.year} 年 {day.month} 月 {day.day} 日 · {minutes} 分钟','en_meta':f'{day:%b} {day.day}, {day.year} · {minutes} min','art':art.get(ep['link'],'assets/podcast/podcast-cover.webp')}
# Abu, the site's character. Drop the approved artwork at this path (transparent PNG/WebP,
# portrait) and re-run this script. Currently a hand-drawn SVG; until then the hero shows the podcast cover photo.
ABU_ART='assets/brand/abu/abu-portrait.webp'
ABU_AVATAR='assets/brand/abu/abu-avatar.webp'
# Homepage banner: Abu above Yosemite (author-supplied watercolor).
BANNER='assets/brand/abu/abu-yosemite-banner.webp'
BANNER_SMALL='assets/brand/abu/abu-yosemite-banner-900.webp'
ARROW='<svg class="wc-annot-arrow" viewBox="0 0 60 40" aria-hidden="true"><path d="M4 6c18 2 34 10 44 26M48 32l-10-2M48 32l1-10"/></svg>'
def annot(zh,en,pos='tr'):return '<span class="wc-annot wc-annot--'+pos+'">'+bi(zh,en)+ARROW+'</span>'
def hero_art():
 if (ROOT/ABU_ART).exists():
  img='<div class="wc-portrait is-art"><img src="'+ABU_ART+'" width="1200" height="1200" alt="Watercolor portrait of Abu in a blue jacket, mountains behind" data-alt-zh="阿布的水彩画像：蓝色外套，背后是雪山" data-alt-en="Watercolor portrait of Abu in a blue jacket, mountains behind" fetchpriority="high"/></div>'
 else:
  img='<div class="wc-portrait is-photo"><img src="assets/podcast/podcast-cover.webp" width="800" height="800" alt="" fetchpriority="high"/></div>'
 return ('<figure class="wc-hero-art">'+img+
  '<p class="wc-sticker wc-sticker--a"><b>STATUS</b>'+bi('还在调试人生','debugging life')+'</p>'
  '<p class="wc-sticker wc-sticker--b"><b>WORST CASE</b>'+bi('出个 Bug 而已','it\'s just a bug')+'</p></figure>')
def build_now():
 """now.html: the fuller version of the homepage's Currently block. Edit NOW and re-run."""
 NOW=[('LEARNING','学英语和表达','English & communication','ESL 课堂之后，继续练听和说；把读到的句子拍下来复习。','After ESL class, still practising listening and speaking, and reviewing sentences I photograph.',[('products/readshot.html','ReadShot'),('products/sona.html','Sona')]),
  ('BUILDING','AI 驱动的小应用','Small AI-powered apps','ReadShot 在 Android 测试；StrideRead 和 MedTime 在开发中。','ReadShot is in Android beta; StrideRead and MedTime are being built.',[('products/strideread.html','StrideRead'),('products/medtime.html','MedTime')]),
  ('EXPLORING','加州的户外','California’s outdoors','红杉林、国家公园，还有路上的小发现。','Redwood forests, national parks and small finds along the way.',[('journal.html#trails','Trail notes'),('podcast/redwoods.html','Under the Redwoods')]),
  ('READING','正在读的书','On my reading pile','《Finding Your Element》《无国界病人》《投资最重要的事》《我看见的世界》《科学之路》。','Finding Your Element, 无国界病人, The Most Important Thing, The Worlds I See, 科学之路.',[]),
  ('THINKING','量化策略','Quantitative strategies','ETF 轮动、市场状态识别，以及模型什么时候会失效。','ETF rotation, regime detection, and when models stop working.',[('quant/etf-rotation.html','ETF Rotation'),('quant/market-regimes.html','Market Regimes')])]
 body='<section class="wc-nowpage"><p class="wc-kicker">Now · '+bi('更新于 2026 年 12 月','Updated Dec 2026')+'</p><h1>'+bi('最近，我在……','Currently, I’m…')+'</h1><p class="wc-hero-lede">'+bi('一个还在进行的实验的实时快照。不用等正式文章，这里会随时更新。','A living snapshot of an ongoing experiment, updated whenever something changes, no formal post needed.')+'</p><div class="wc-now-list">'
 for k,hz,he,pz,pe,links in NOW:
  body+='<article><p class="wc-now-key">'+k+'</p><h2>'+bi(hz,he)+'</h2><p>'+bi(pz,pe)+'</p>'+('<ul class="wc-tags">'+''.join('<li><a href="'+h+'">'+t+' ↗</a></li>' for h,t in links)+'</ul>' if links else '')+'</article>'
 body+='</div><p class="wc-now-foot"><span>'+bi('想法、反馈或者只是打个招呼：','Ideas, feedback, or just hello: ')+'<a href="mailto:hello.worstcaseabug@gmail.com">hello.worstcaseabug@gmail.com</a></span></p></section>'
 make('now.html','now','现在','Now',body)
def build():
 ep=latest_episode()
 h=['<div class="wc-home">']
 # 01 Hero: Abu's watercolor banner, then the real text (the banner's lettering is repeated in alt text).
 alt_en='Watercolor of Abu sitting on a granite ledge above Yosemite Valley with a backpack and a water bottle reading Build, Break, Learn, Repeat. Lettering: worstCaseAbug. Still curious. Still experimenting.'
 alt_zh='阿布坐在优胜美地山谷上方的花岗岩上，身边是背包和写着 Build Break Learn Repeat 的水壶。画上的字：worstCaseAbug. Still curious. Still experimenting.'
 h.append('<header class="wc-hero wc-hero--banner"><figure class="wc-banner"><img src="'+BANNER+'" srcset="'+BANNER_SMALL+' 900w, '+BANNER+' 1672w" sizes="(max-width: 1260px) 100vw, 1180px" width="1672" height="941" alt="'+alt_en+'" data-alt-en="'+alt_en+'" data-alt-zh="'+alt_zh+'" fetchpriority="high"/></figure>'
  '<div class="wc-hero-text"><div><p class="wc-kicker">'+bi('你好，我是阿布','Hello, I\'m Abu')+'</p>'
  '<h1>'+bi('生活<span class="wc-strike">没有</span>说明书。','Life doesn\'t come with a <span class="wc-strike">user manual.</span>')+'</h1></div>'
  '<div><p class="wc-hero-lede">'+bi('一个程序员的人生实验室。写代码，学英语，做研究，去远方。认真折腾，允许出错。','A programmer\'s life lab: writing code, learning English, doing research, heading somewhere far. Tinker seriously; mistakes allowed.')+'</p>'
  '<div class="wc-hero-actions"><a class="wc-button" href="#story">'+bi('走进我的世界','Explore my world')+' <span aria-hidden="true">→</span></a><a class="wc-more" href="book.html">'+bi('读那本书','Read the book')+'</a></div>'
  '<p class="wc-hero-meta"><span>'+bi('现居加州某处','Based somewhere in California')+'</span><span>'+bi('来自中国','Originally from China')+'</span><span>'+bi('程序员 · 探索者','Engineer · explorer')+'</span></p></div></div></header>')
 h.append('<p class="wc-motto" aria-label="Topics"><span>LIFE</span><span>LANGUAGE</span><span>AI</span><span>QUANT</span><span>CREATION</span><span>EXPLORATION</span></p>')
 # Right under the hero: what Abu is up to now (fuller list on now.html).
 recent=[('BUILDING','正在开发','Building',bi('ReadShot，Android 测试版','ReadShot, Android beta'),'products/readshot.html'),
  ('LEARNING','正在练习','Practising',bi('用英语生活，而不只是考试','Living in English, not just testing in it'),'field-notes/001-esl-level-1.html'),
  ('NEXT STOP','下一站','Next stop',bi('还没想好','Not decided yet'),'journal.html#map')]
 h.append('<section class="wc-recent" id="now"><div class="wc-recent-head"><img src="'+ABU_AVATAR+'" width="64" height="64" alt=""/><div><p class="wc-kicker">Now · '+bi('更新于 2026 年 12 月','Updated Dec 2026')+'</p><h2>'+bi('最近的阿布','Abu, lately')+'</h2></div><a class="wc-more" href="now.html">'+bi('更多近况','More on the Now page')+'</a></div><ul class="wc-recent-list">'+
  ''.join('<li><span class="wc-recent-what">'+bi(z,e)+'</span>'+('<a href="'+href+'">'+val+'</a>' if href else '<span>'+val+'</span>')+'</li>' for k,z,e,val,href in recent)+'</ul>'
  '<a class="wc-latest" href="podcast.html"><img src="'+escape(ep['art'])+'" width="72" height="72" alt="" loading="lazy"/><div><span class="eyebrow">'+bi('最新一期播客 · '+escape(ep['number']),'Latest episode · '+escape(ep['number']))+'</span><h3 lang="zh-CN">'+escape(ep['title'])+'</h3><p>'+bi(ep['zh_meta'],ep['en_meta'])+'</p></div><span aria-hidden="true">↗</span></a></section>')
 # 02 Story
 story=[('过去','BEFORE','软件工程师','Software engineer','在智能交通领域做了多年算法和工程。','Years of algorithms and engineering in intelligent transportation.',''),
  ('2023','2023','换一个国家','A new country','来到美国德州，语言、驾照、生活，全部从新手村开始。','Moved to Texas. Language, driving, daily life: all back to level one.',''),
  ('现在','NOW','学习、做东西、做研究','Learning, building, researching','学英语，探索美国生活，做 AI 小应用，研究量化投资。','Learning English, exploring life here, building small AI apps and researching quant strategies.',' data-now=""'),
  ('下一步','NEXT','继续实验','Keep experimenting','继续创造，继续尝试，继续发现。','Keep making, keep trying, keep finding out.',' data-next=""')]
 h.append('<section class="wc-story" id="story"><div class="wc-section-head"><p class="wc-kicker">02 · '+bi('我的故事','My story')+'</p><h2>'+bi('新的国家，新的语言，新版本的我。','A new country. A new language. A new version of me.')+'</h2><p>'+bi('不是一份成功人士的履历，而是一个还在更新的故事。','Not a success résumé. A story that is still being updated.')+'</p><p><a class="wc-more" href="about.html">'+bi('更多关于我','More about me')+'</a></p></div><ol class="wc-timeline">'+
  ''.join('<li'+attr+'><time>'+bi(tz,te)+'</time><h3>'+bi(hz,he)+'</h3><p>'+bi(pz,pe)+'</p></li>' for tz,te,hz,he,pz,pe,attr in story)+'</ol></section>')
 # 03 Build
 def project(cls,href,icon,name,status,status_zh,status_en,zh,en,tags,extra=''):
  return ('<a class="wc-project'+cls+'" href="'+href+'"><div class="wc-project-top"><img class="wc-icon" src="'+icon+'" width="88" height="88" alt="" loading="lazy"/><span class="wc-project-arrow" aria-hidden="true">↗</span></div>'
   '<div><span class="wc-status" data-status="'+status+'">'+bi(status_zh,status_en)+'</span></div><h3>'+name+'</h3><p>'+bi(zh,en)+'</p>'+extra+
   '<ul class="wc-tags">'+''.join('<li>'+t+'</li>' for t in tags)+'</ul></a>')
 loop='<ol class="wc-process"><li>'+bi('拍下来','Capture')+'</li><li>'+bi('读懂它','Understand')+'</li><li>'+bi('记住它','Remember')+'</li></ol>'
 h.append('<section id="build"><div class="wc-section-head"><div><p class="wc-kicker">03 · Build</p><h2>'+bi('我做的东西','Things I build')+'</h2></div><p>'+bi('从生活里的小麻烦出发的真实产品。每个都标明了现在走到哪一步。','Real products that started from small, everyday friction, each marked with where it stands today.')+'</p><a class="wc-more" href="products.html">'+bi('全部作品','All products')+'</a></div><div class="wc-build-grid wc-build-grid--single">'+
  project(' wc-project--lead','products/readshot.html','assets/icons/icon-readshot.webp','ReadShot','testing','测试中 · Android Beta','Testing · Android beta','把读到的英文拍下来，读懂、收藏，再慢慢复习。','Capture English worth keeping, understand it, save it and come back to it.',['Android','OCR','Language'],loop+annot('可以下载试用了','try the beta!','br'))+
  '</div></section>')
 # 04 More: the rest of the site, one row of doors (the full sections live on their own pages).
 doors=[('journal.html','生活','Life','徒步、地图和短片','Trails, the map and short films'),
  ('field-notes.html','Field Notes','Field Notes','踩过的坑和学到的东西','Bugs I hit and what I learned'),
  ('quant.html','研究','Think','Vesper 量化研究','Vesper quant research'),
  ('products.html','全部作品','All products','App、桌面工具和 AI 实验','Apps, desktop tools and AI experiments')]
 h.append('<nav class="wc-doors" aria-label="More of the site"><p class="wc-kicker">04 · '+bi('更多','More')+'</p><ul>'+
  ''.join('<li><a href="'+href+'"><h3>'+bi(tz,te)+'</h3><p>'+bi(pz,pe)+'</p><span aria-hidden="true">↗</span></a></li>' for href,tz,te,pz,pe in doors)+'</ul></nav>')
 h.append('</div>')
 make('index.html','home','首页','Home',''.join(h))
 build_now()
 for path,target in REDIRECTS.items():redirect(path,target)
 update_all()
if __name__=='__main__':build()
