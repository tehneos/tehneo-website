// TEHNEO — small progressive enhancements; the page works without JS.
(() => {
  const root = document.documentElement;
  root.classList.add('js');

  // Mobile menu
  const toggle = document.querySelector('.top__toggle');
  const nav = document.getElementById('nav');
  if (toggle && nav) {
    const set = (open) => { toggle.setAttribute('aria-expanded', String(open)); nav.classList.toggle('is-open', open); };
    toggle.addEventListener('click', () => set(toggle.getAttribute('aria-expanded') !== 'true'));
    nav.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
  }

  // Reveal on scroll. Content is hidden only once the observer is running
  // (class reveal-ready); without JS or IntersectionObserver it stays visible.
  const items = document.querySelectorAll('.reveal');
  const showAll = () => items.forEach((el) => el.classList.add('is-in'));
  if ('IntersectionObserver' in window && items.length) {
    try {
      const io = new IntersectionObserver((entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          const siblings = [...e.target.parentElement.children];
          e.target.style.transitionDelay = `${siblings.indexOf(e.target) * 70}ms`;
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        });
      }, { rootMargin: '0px 0px -8% 0px' });
      items.forEach((el) => io.observe(el));
      root.classList.add('reveal-ready');
      // Safety net in case the observer never reports: anything in view that
      // is still hidden is shown after load and while scrolling.
      let pending = false;
      const check = () => {
        pending = false;
        let left = 0;
        items.forEach((el) => {
          if (el.classList.contains('is-in')) return;
          const r = el.getBoundingClientRect();
          if (r.top < window.innerHeight && r.bottom > 0) el.classList.add('is-in');
          else left += 1;
        });
        if (!left) window.removeEventListener('scroll', onScroll);
      };
      const onScroll = () => { if (!pending) { pending = true; setTimeout(check, 400); } };
      window.addEventListener('scroll', onScroll, { passive: true });
      window.addEventListener('load', () => setTimeout(check, 1500));
    } catch (_) {
      root.classList.remove('reveal-ready');
      showAll();
    }
  } else {
    showAll();
  }

  // Copy e-mail address
  document.querySelectorAll('.copy[data-copy]').forEach((btn) => {
    if (!navigator.clipboard) return;
    btn.hidden = false;
    const text = btn.querySelector('.copy__text');
    const label = text.textContent;
    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy);
        text.textContent = btn.dataset.done;
        btn.classList.add('is-done');
        setTimeout(() => { text.textContent = label; btn.classList.remove('is-done'); }, 2200);
      } catch (_) { /* clipboard refused: the mailto link still works */ }
    });
  });

  // Insights: category filter (the list works without it)
  document.querySelectorAll('.filter').forEach((bar) => {
    const cards = document.querySelectorAll('.cards .card');
    bar.hidden = false;
    bar.addEventListener('click', (ev) => {
      const btn = ev.target.closest('button[data-filter]');
      if (!btn) return;
      const cat = btn.dataset.filter;
      bar.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
      cards.forEach((c) => { c.hidden = !!cat && c.dataset.category !== cat; });
    });
  });

  // Year
  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = new Date().getFullYear(); });
})();
