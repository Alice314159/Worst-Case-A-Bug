# 网站内容层级

品牌标识（worstCaseAbug.）返回首页。首页由 scripts/build_site_hubs.py 生成，五个区块：Hero（阿布与品牌故事）、近况（三行，附最新一期播客）、My Story 时间线、一个主打作品（ReadShot）、「更多」入口（生活、Field Notes、研究、全部作品）。AI 实验、量化研究和照片墙在各自的页面里。

顶部导航（6 个入口）：

- Home 首页（index.html）
- Life 生活（journal.html）：徒步（#trails）与短片（#film）。
- Build 作品（products.html）：主力产品和小工具。
- Think 研究（quant.html）：Vesper 量化研究；Strata、ParquetViewer 在「数据与工具」组。
- Create 创作（podcast.html；书与写作 writing.html 在页脚和侧链）。
- About 关于（about.html）。

页脚统一为深色区块（探索 / 创作 / 关注与联系）。样式在 css/brand.css，品牌规范见 docs/BRAND.md。

已退役的目录页保留为跳转页，旧链接不会失效：
work.html → products.html，stories.html → writing.html，poems.html → writing.html#poems。

窄屏（≤980px）时导航变成标识下方一行可横向滑动的入口。

共享静态导航由 scripts/site_navigation.py 维护；scripts/build_site_hubs.py 生成首页和跳转页，并统一更新导航。
首页的「最新一期播客」读取 js/podcast-data.js，运行 scripts/update_podcast.py 之后也要重新运行：

    python3 scripts/build_site_hubs.py

只需统一导航时运行：

    python3 scripts/site_navigation.py

内容精简前的完整备份在项目文件 backups/wcab-before-ia-20261031-1638.tgz。
