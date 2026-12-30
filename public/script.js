// Nav: phone menu
// ===============
// Phones only (see CSS): the section links hide behind a "Menu" button.
(() => {
  const nav = document.querySelector('.nav'), btn = nav.querySelector('.nav-toggle');
  const setOpen = (open) => { nav.classList.toggle('is-open', open); btn.setAttribute('aria-expanded', open); };
  btn.hidden = false;
  btn.addEventListener('click', () => setOpen(!nav.classList.contains('is-open')));
  nav.querySelector('ul').addEventListener('click', (e) => { if (e.target.closest('a')) setOpen(false); });
  nav.addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('is-open')) { setOpen(false); btn.focus(); } });
})();

// Trailer: click-to-load
// ======================
// The video ID comes from the link; the YouTube embed loads only when play is pressed.
(() => {
  const box = document.getElementById('trailer-video');
  if (!box) return;
  const link = box.querySelector('a'), btn = box.querySelector('button');
  const img = box.querySelector('img'), poster = img.src, id = new URL(link.href).searchParams.get('v');
  link.hidden = true; btn.hidden = false;
  // YouTube's own poster when it exists; its 120px "missing" image or an error falls back to the local photo
  img.onload = () => { if (img.naturalWidth <= 120) img.src = poster; };
  img.onerror = () => { img.onerror = null; img.src = poster; };
  img.src = `https://i.ytimg.com/vi/${id}/maxresdefault.jpg`;
  btn.addEventListener('click', () => {
    const f = document.createElement('iframe');
    f.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0`;
    f.title = 'EuroPython 2026 trailer';
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    box.replaceChildren(f);
    f.focus();
  });
})();

// Testimonials: "Show more"
// =========================
// Phones only (see CSS): collapse the quotes to six; without JS all twelve stay visible.
(() => {
  const list = document.getElementById('quote-list');
  if (!list) return;
  const btn = list.nextElementSibling;
  list.classList.add('is-collapsed'); btn.hidden = false;
  btn.addEventListener('click', () => {
    const open = !list.classList.toggle('is-collapsed');
    btn.setAttribute('aria-expanded', open);
    btn.textContent = open ? 'Show fewer quotes' : 'Show 6 more quotes';
    if (open) { const li = list.children[6]; li.tabIndex = -1; li.focus(); }
  });
})();

// Footer reels: pause button
// ==========================
(() => {
  const footer = document.querySelector('.footer'), btn = footer.querySelector('.ft-pause');
  if (!btn) return;
  const label = btn.querySelector('.ft-pause-label');
  btn.addEventListener('click', () => {
    const paused = footer.classList.toggle('is-paused');
    label.textContent = paused ? 'Play the photos' : 'Pause the photos';
  });
})();

// Newsletter: subscribe through the blog's Ghost members API
// ==========================================================
// Ghost wants a fresh integrity token per signup. Without JS the form opens the blog's signup page.
(() => {
  const form = document.getElementById('news-form');
  if (!form) return;
  const api = new URL('/members/api/', form.action), msg = form.querySelector('.news-msg');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    msg.textContent = 'Sending…';
    try {
      const integrityToken = await (await fetch(new URL('integrity-token/', api))).text();
      const res = await fetch(new URL('send-magic-link/', api), {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({email: form.elements.email.value, emailType: 'subscribe', integrityToken}),
      });
      if (!res.ok) throw new Error(res.status);
      form.reset();
      msg.textContent = 'Check your inbox to confirm your subscription.';
    } catch {
      msg.textContent = 'That did not work. Try again, or subscribe on the blog.';
    }
  });
})();
