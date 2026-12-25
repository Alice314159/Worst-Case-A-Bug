/* Small, optional home-page interactions: active chapter marker and Bugi note. */
(() => {
  const chapterLinks = [...document.querySelectorAll('.home-contents a[href^="#"]')];
  const sections = chapterLinks.map(link => document.querySelector(link.getAttribute('href'))).filter(Boolean);
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      const visible = entries.filter(entry => entry.isIntersecting).sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (!visible) return;
      chapterLinks.forEach(link => {
        const current = link.hash === `#${visible.target.id}`;
        if (current) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }, { rootMargin: '-20% 0px -60% 0px', threshold: [0, .2, .5] });
    sections.forEach(section => observer.observe(section));
  }

  const widget = document.querySelector('[data-bugi]');
  if (!widget) return;
  const toggle = widget.querySelector('[data-bugi-toggle]');
  const note = widget.querySelector('.home-bugi-note');
  const close = widget.querySelector('[data-bugi-close]');
  const setOpen = (open, restoreFocus = true) => {
    note.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    if (open) close.focus(); else if (restoreFocus) toggle.focus();
  };
  toggle.addEventListener('click', () => setOpen(note.hidden));
  close.addEventListener('click', () => setOpen(false));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !note.hidden) setOpen(false);
  });
  document.addEventListener('click', event => {
    if (!note.hidden && !widget.contains(event.target)) setOpen(false, false);
  });
})();
