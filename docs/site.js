// Pupitre: the section menu, the screenshots that loop, the version and the download links, read from the latest release.
{
  // ---- Section menu: marks the section being read ----
  const menu = document.querySelector('#menu'), bar = menu.querySelector('.items');
  const items = [...bar.querySelectorAll('a')].map((a) => [a, document.querySelector(a.hash)]);
  let current = null, waiting = false;
  function mark() {
    waiting = false;
    menu.classList.toggle('stuck', menu.getBoundingClientRect().top <= 0);
    const line = innerHeight * 0.35, page = document.documentElement;
    let now = null;
    for (const [a, section] of items) if (section.getBoundingClientRect().top <= line) now = a;
    if (scrollY > 0 && scrollY + innerHeight >= page.scrollHeight - 2) now = items.at(-1)[0];
    if (now === current) return;
    current?.removeAttribute('aria-current');
    now?.setAttribute('aria-current', 'true');
    current = now;
    // On a phone the menu is wider than the screen: keep the current item in view.
    if (now) bar.scrollTo({ left: now.offsetLeft - (bar.clientWidth - now.offsetWidth) / 2, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  const ask = () => { if (!waiting) { waiting = true; requestAnimationFrame(mark); } };
  addEventListener('scroll', ask, { passive: true });
  addEventListener('resize', ask);
  mark();

  // ---- Theme: follows the system until the button is used; the choice is then kept. ----
  const root = document.documentElement, toggle = document.querySelector('.theme');
  const system = matchMedia('(prefers-color-scheme: dark)');
  const dark = () => (root.dataset.theme ? root.dataset.theme === 'dark' : system.matches);
  const label = () => { toggle.title = dark() ? toggle.dataset.light : toggle.dataset.dark;
    toggle.setAttribute('aria-label', toggle.title); };
  toggle.addEventListener('click', () => {
    root.dataset.theme = dark() ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch {}
    label();
  });
  system.addEventListener('change', label);
  toggle.hidden = false;
  label();

  // ---- Enlarged screenshot: opens over the page. Click, Esc or the button closes it. ----
  const zoom = document.querySelector('#zoom'), pan = zoom.querySelector('.pan'), big = zoom.querySelector('img');
  document.querySelectorAll('figure a, .hero a').forEach((a) => a.addEventListener('click', (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return; // still opens a new tab on request
    e.preventDefault();
    const shown = [...a.querySelectorAll('img')].find((i) => getComputedStyle(i).display !== 'none');
    big.src = shown.src;
    big.alt = shown.alt;
    zoom.showModal();
    // Wider than the screen on a phone: start on the score, past the app's side menu.
    big.decode().catch(() => {}).then(() => { pan.scrollLeft = big.offsetWidth * 0.14; });
  }));
  zoom.addEventListener('click', () => zoom.close());

  // ---- Screenshots: each series advances every 5 seconds (see "fill" in
  // style.css) and loops. It waits while off screen, under the mouse or enlarged. ----
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.series').forEach((strip) => {
    const shots = [...strip.querySelectorAll('figure')];
    const names = document.createElement('div');
    names.className = 'names';
    const buttons = shots.map((f, i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = f.querySelector('h3').textContent;
      b.addEventListener('click', () => go(i));
      return b;
    });
    names.append(...buttons);
    strip.before(names);
    strip.classList.add('js');

    let at = -1, seen = false, over = false;
    const run = () => names.classList.toggle('run', seen && !over && !zoom.open);
    zoom.addEventListener('toggle', run);
    zoom.addEventListener('close', run);
    const show = (i) => {
      if (i === at) return;
      at = i;
      buttons.forEach((b, k) => (k === i ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
    };
    const left = (i) => shots[i].offsetLeft - shots[0].offsetLeft;
    function go(i) {
      strip.scrollTo({ left: left(i), behavior: calm ? 'instant' : 'smooth' });
    }
    // From the last one back to the first: a short fade, not a long rewind.
    function next() {
      if (at < shots.length - 1) return go(at + 1);
      strip.classList.add('fade');
      setTimeout(() => {
        strip.scrollTo({ left: 0, behavior: 'instant' });
        strip.classList.remove('fade');
      }, 250);
    }
    names.addEventListener('animationend', next);
    strip.addEventListener('scroll', () => {
      show(Math.round(strip.scrollLeft / (shots[0].offsetWidth + 16)));
    }, { passive: true });
    strip.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { over = true; run(); } });
    strip.addEventListener('pointerleave', () => { over = false; run(); });
    strip.addEventListener('focusin', () => { over = strip.matches(':focus-visible') || !!strip.querySelector(':focus-visible'); run(); });
    strip.addEventListener('focusout', () => { over = false; run(); });
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; run(); }, { threshold: 0.4 }).observe(strip);
    show(0);
    run();
  });

  // ---- Downloads: links go straight to the files of the latest release.
  // If GitHub does not answer, they keep opening the release page. ----
  fetch('https://api.github.com/repos/jerome-jouvie/pupitre/releases/latest')
    .then((r) => (r.ok ? r.json() : Promise.reject()))
    .then((rel) => {
      document.querySelectorAll('[data-f]').forEach((a) => {
        const f = rel.assets.find((x) => x.name.endsWith('-' + a.dataset.f));
        if (f) a.href = f.browser_download_url;
      });
      document.querySelector('#ver').textContent = `${document.body.dataset.ver} ${rel.tag_name.replace(/^v/, '')}`;
    })
    .catch(() => {});
}
