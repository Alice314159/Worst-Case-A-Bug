/* Bugi, Abu's little orange travel buddy. Now and then (about one page view in three)
   it hides beside a section heading; one always sits in the footer. Click it for a line,
   often one that fits the page you are on. */
(() => {
  const root = document.documentElement;
  const main = document.querySelector('[data-main]');
  if (!main) return;
  const src = (document.querySelector('.site-brand-mark') || {}).getAttribute?.('src') || 'assets/brand/bug.svg';
  const lines = [
    ['这不是 Bug，这是特性。', "It's not a bug, it's a feature."],
    ['在我电脑上是好的。', 'Works on my machine.'],
    ['大不了就出个 Bug。', 'Worst case? Just a bug.'],
    ['重启试过了吗？', 'Have you tried turning it off and on again?'],
    ['代码里还有 99 个小 Bug……修掉一个，还有 100 个。', '99 little bugs in the code… patch one, 100 bugs in the code.'],
    ['被你找到了！', 'You found me!'],
    ['还在好奇，还在实验。', 'Still curious. Still experimenting.'],
    ['今天也在学习如何做人类。', 'Still learning how to human today.'],
    ['我只是路过，别 debug 我。', "Just passing through. Please don't debug me."]
  ];
  // Lines for particular pages (matched against the path); used about half the time.
  const pageLines = [
    [/journal|life/, [['先去山里走走，回来再改。', "Going for a hike. I'll fix it when I'm back."], ['这不是迷路，这是探索。', "We're not lost. We're exploring."]]],
    [/products|projects|work/, [['这不是 Bug，这是一次意外发现。', "It's not a bug. It's an unexpected discovery."], ['我从代码行里探个头，就走。', 'Just peeking out between the lines of code.']]],
    [/quant/, [['回测看起来不错，现实就不一定了。', 'The backtest looks great. Reality may disagree.'], ['我在沿着收益曲线爬，有点陡。', "Crawling along the equity curve. It's steep."]]],
    [/writing|book|poem|essay/, [['我藏在书签里，被你发现了。', 'You found me hiding in the bookmark.'], ['再读一章就睡。', 'Just one more chapter.']]],
    [/podcast/, [['嘘，在录音。', 'Shh, we are recording.'], ['我戴着耳机呢，听不见 Bug。', "I've got headphones on. Can't hear any bugs."]]],
    [/field-note/, [['这个问题，我和 AI 都没想明白。', "Neither the AI nor I could figure this one out."], ['又一个 Bug，又一条笔记。', 'Another bug, another note.']]],
    [/about|now/, [['今天也在学习如何做人类。', 'Still learning how to human today.']]]
  ];
  const local = (pageLines.find(([re]) => re.test(location.pathname)) || [null, []])[1];
  let last = -1;
  function say(button) {
    let i;
    do { i = Math.floor(Math.random() * lines.length); } while (i === last && lines.length > 1);
    last = i;
    let found = 0;
    try { found = Number(localStorage.getItem('wcab-bugs') || 0) + 1; localStorage.setItem('wcab-bugs', String(found)); } catch { /* optional */ }
    const zh = root.dataset.lang === 'zh';
    let text = (local.length && Math.random() < 0.5 ? local[Math.floor(Math.random() * local.length)] : lines[i])[zh ? 0 : 1];
    if (found === 5) text = zh ? '你已经抓到 5 只 Bug 了，要不要来当测试？' : "That's 5 bugs caught. Want a job in QA?";
    let bubble = button.querySelector('.wc-egg-bubble');
    if (!bubble) { bubble = document.createElement('span'); bubble.className = 'wc-egg-bubble'; bubble.setAttribute('role', 'status'); button.append(bubble); }
    bubble.innerHTML = '<b>Bugi</b> ';
    bubble.append(text);
    button.classList.remove('is-talking'); void button.offsetWidth; button.classList.add('is-talking');
    clearTimeout(button._t); button._t = setTimeout(() => button.classList.remove('is-talking'), 3600);
  }
  function make(extra) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'wc-egg ' + (extra || '');
    b.setAttribute('aria-label', root.dataset.lang === 'zh' ? '小 Bug：Bugi' : 'Bugi, the little bug');
    const img = document.createElement('img'); img.src = src; img.alt = ''; img.width = 18; img.height = 18;
    b.append(img);
    b.addEventListener('click', () => say(b));
    return b;
  }
  const foot = document.querySelector('.site-footer-bottom');
  if (foot) (foot.querySelector('span') || foot).prepend(make('wc-egg--foot'));
  if (Math.random() < 0.35) {
    const heads = [...main.querySelectorAll('h2')].filter(h => h.offsetParent && !h.closest('.site-footer'));
    if (heads.length) heads[Math.floor(Math.random() * heads.length)].append(make('wc-egg--hide'));
  }
})();
