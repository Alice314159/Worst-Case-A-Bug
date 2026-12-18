"""Life Changelog on about.html: life events written like software release notes.

Each entry is backed by the book (books/restart), the podcast or the trail notes.
Edit LOG and run:  python3 scripts/build_changelog.py
Tags: added, fixed, learning, known (Known issues).
"""
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
def bi(a,b):return '<span data-l="zh">'+a+'</span><span data-l="en">'+b+'</span>'
TAGS={'added':('新增','Added'),'fixed':('已修复','Fixed'),'learning':('学习中','Learning'),'known':('已知问题','Known issue')}
LOG=[
 ('v2026.10','2026.10',('ReadShot 测试版与书稿','ReadShot beta and the book draft'),[('added',('第一个 App 发布 Android 测试版','First app released as an Android beta'),'products/readshot.html'),('added',('书稿整理成中英文草稿','The book drafted in Chinese and English'),'book.html')]),
 ('v2026.7','2026.07',('优胜美地','Yosemite'),[('added',('花岗岩与水声之间','Granite and falling water'),'journal.html#pc-yosemite')]),
 ('v2026.6','2026.06',('开始录播客','Started a podcast'),[('added',('《大不了就出个 Bug》第一期上线','Episode 1 of Worst Case, a Bug goes live'),'podcast.html')]),
 ('v2025.7','2025.07',('从德州迁移到加州','Migrated from Texas to California'),[('added',('告别德州，从小镇出发去加州','Left a small Texas town for California'),'books/restart/chapter-16.html'),('added',('大峡谷：往下望，是一层层时间','Grand Canyon: layers of time below the rim'),'journal.html#pc-grandcanyon')]),
 ('v2024.5','2024.05',('解锁露营和国家公园','Camping and national parks unlocked'),[('added',('Big Bend 的满天银河','The Milky Way over Big Bend'),'field-notes/003-big-bend-mattress.html'),('known',('充气床垫会在半夜漏气','Air mattresses leak at midnight'),'')]),
 ('v2023.12','2023.12',('开始独立开发','Started building independently'),[('added',('从软件工程师到独立开发者','From software engineer to independent developer'),'products.html')]),
 ('v2023.2','2023',('驾照模块','Driving module'),[('fixed',('路考第三次通过','Road test passed on the third try'),'field-notes/002-road-test-three-tries.html')]),
 ('v2023.1','2023',('英语模块重新初始化','English module re-initialised'),[('learning',('ESL 从 Level 1 读起：从会考试到会交流','ESL from Level 1: from passing tests to actually talking'),'field-notes/001-esl-level-1.html')]),
 ('v2023.0','2023',('切换运行环境：从中国来到美国','New runtime: from China to the US'),[('added',('落地休斯顿，连空气都是新的','Landed in Houston; even the air was new'),'journal.html#pc-houston'),('known',('所有小事都暂时失去了熟练感','Every small task needs thought again'),'')]),
 ('v1.x',('过去','Before'),('软件工程师','Software engineer'),[('added',('在智能交通领域做了多年算法和工程实践','Years of algorithms and engineering in intelligent transportation'),'')]),
]
def entry(ver,date,title,items):
 d=bi(*date) if isinstance(date,tuple) else date
 li=''.join('<li class="cl-item cl-item--'+t+'"><span class="cl-tag">'+bi(*TAGS[t])+'</span>'+(('<a href="'+h+'">'+bi(*txt)+'</a>') if h else bi(*txt))+'</li>' for t,txt,h in items)
 return '<li class="cl-release"><div class="cl-ver"><code>'+ver+'</code><time>'+d+'</time></div><div><h3>'+bi(*title)+'</h3><ul>'+li+'</ul></div></li>'
def build():
 p=ROOT/'about.html';s=BeautifulSoup(p.read_text(),'html.parser')
 sec=s.select_one('section.about-timeline')
 sec.clear();sec['id']='changelog'
 sec.append(BeautifulSoup('<p class="wc-kicker">Life changelog</p><h2 id="about-timeline-title">'+bi('人生更新日志','Life changelog')+'</h2>'
  '<p class="cl-lede">'+bi('用写软件版本记录的方式，记下生活的每一次更新。','Life, written up the way I write release notes.')+'</p>'
  '<div class="cl-current"><code>HEAD</code><span>'+bi('当前版本：还在调试','Current build: still debugging')+'</span><span class="cl-tag cl-tag--known">'+bi('已知问题','Known issue')+'</span>'+bi('越来越多的兴趣，越来越少的时间','More and more interests, less and less time')+'</div>'
  '<ol class="cl-log">'+''.join(entry(*e) for e in LOG)+'</ol>','html.parser'))
 p.write_text(str(s))
if __name__=='__main__':build()
