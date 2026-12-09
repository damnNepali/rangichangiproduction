/* RangiChangi homepage: loader, hero slideshow, scroll effects, menus, lightbox, booking helpers. No dependencies. */
(function () {
  var doc = document, root = doc.documentElement, body = doc.body;
  var $ = function (s, r) { return (r || doc).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  root.classList.add('js');

  /* ---------- loader ---------- */
  var loader = $('#loader'), bar = loader && $('.loader-bar i', loader), started = false;
  function start() {
    if (started) return; started = true;
    if (bar) bar.style.setProperty('--load', '100%');
    setTimeout(function () { if (loader) loader.classList.add('done'); body.classList.add('loaded'); slideshow(); }, reduce ? 0 : 350);
  }
  if (bar) { var pct = 10; var grow = setInterval(function () { pct = Math.min(90, pct + Math.random() * 18); bar.style.setProperty('--load', pct + '%'); }, 160); }
  var first = $('.slide img');
  if (first && !first.complete) { first.addEventListener('load', function () { clearInterval(grow); start(); }); first.addEventListener('error', start); }
  else setTimeout(function () { clearInterval(grow); start(); }, 500);
  setTimeout(function () { clearInterval(grow); start(); }, 2600); // never keep anyone waiting

  /* ---------- hero slideshow ---------- */
  var slides = $$('.slide'), dots = $$('#dots button'), cur = 0, timer, DUR = 6500;
  function go(n) {
    if (!slides.length) return;
    slides[cur].classList.remove('on'); dots[cur] && dots[cur].classList.remove('on');
    dots.forEach(function (d, i) { d.classList.toggle('done', i < n); });
    cur = (n + slides.length) % slides.length;
    var img = $('img', slides[cur]); if (img.loading === 'lazy') img.loading = 'eager';
    slides[cur].classList.add('on');
    if (dots[cur]) { dots[cur].classList.remove('on'); void dots[cur].offsetWidth; dots[cur].classList.add('on'); }
    clearTimeout(timer); timer = setTimeout(function () { go(cur + 1); }, DUR);
  }
  function slideshow() {
    dots.forEach(function (d) { d.style.setProperty('--dur', DUR + 'ms'); d.addEventListener('click', function () { go(+d.dataset.go); }); });
    slides.slice(1).forEach(function (s) { var i = $('img', s); setTimeout(function () { i.loading = 'eager'; }, 1500); });
    if (!reduce) { timer = setTimeout(function () { go(1); }, DUR); }
  }
  doc.addEventListener('visibilitychange', function () { if (doc.hidden) clearTimeout(timer); else if (started && !reduce) { clearTimeout(timer); timer = setTimeout(function () { go(cur + 1); }, DUR); } });

  /* ---------- mobile menu ---------- */
  var menu = $('#menu'), burger = $('#burger');
  function setMenu(open) {
    if (!menu) return;
    burger.setAttribute('aria-expanded', open); burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    body.classList.toggle('menu-open', open);
    if (open) { menu.hidden = false; requestAnimationFrame(function () { menu.classList.add('open'); }); body.style.overflow = 'hidden'; }
    else { menu.classList.remove('open'); body.style.overflow = ''; setTimeout(function () { if (!menu.classList.contains('open')) menu.hidden = true; }, 800); }
  }
  if (burger) burger.addEventListener('click', function () { setMenu(!menu.classList.contains('open')); });
  if (menu) menu.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu && menu.classList.contains('open')) setMenu(false); });

  /* ---------- split the about text into words that light up ---------- */
  var lit = $('#lit'), litWords = [];
  if (lit) {
    var words = lit.textContent.trim().split(/\s+/); lit.textContent = '';
    words.forEach(function (w) { var s = doc.createElement('span'); s.textContent = w; lit.appendChild(s); lit.appendChild(doc.createTextNode(' ')); litWords.push(s); });
  }

  /* ---------- reveal on scroll, counters ---------- */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add('in'); io.unobserve(e.target);
      $$('[data-count]', e.target).forEach(count);
    });
  }, { rootMargin: '0px 0px -10% 0px' }) : null;
  function watch(scope) { $$('.rv:not(.in), .mtile:not(.in), .gph:not(.in), .xpacks .pack:not(.in)', scope).forEach(function (el, i) {
    if (el.classList.contains('pack')) el.style.transitionDelay = (i % 3) * 90 + 'ms';
    io ? io.observe(el) : el.classList.add('in');
  }); }
  watch(doc);
  function count(el) {
    var to = +el.dataset.count, from = +(el.dataset.from || 0), t0 = null;
    if (reduce) { el.textContent = to; return; }
    (function step(t) { t0 = t0 || t; var p = clamp((t - t0) / 1400, 0, 1); el.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(step); })(performance.now());
  }

  /* ---------- scroll-driven effects ---------- */
  var nav = $('#nav'), progress = $('#progress'), hero = $('#hero'), slidesBox = $('#slides'), heroCopy = $('#heroCopy'),
      marq = $('#marq'), pars = $$('[data-par]'), stories = $('#work'), track = $('#track'), cards = $$('.card-img img'),
      lastY = scrollY, vel = 0, tick = false, travel = 0, pinned = false;
  var pinQuery = matchMedia('(min-width: 901px)');
  function measure() {
    pinned = !reduce && pinQuery.matches && !!track;
    if (stories) stories.classList.toggle('pin-on', pinned);
    if (!pinned) { if (stories) stories.style.height = ''; if (track) track.style.transform = ''; return; }
    track.style.transform = '';
    travel = Math.max(0, track.scrollWidth - root.clientWidth);
    stories.style.height = (innerHeight + travel) + 'px';
  }
  function update() {
    tick = false;
    var y = scrollY, H = innerHeight, r, i;
    vel = vel * .8 + (y - lastY) * .2;
    if (nav) { nav.classList.toggle('scrolled', y > 40); nav.classList.toggle('away', y > lastY && y > 700 && !body.classList.contains('menu-open')); }
    lastY = y;
    if (progress) progress.style.setProperty('--p', (y / Math.max(1, root.scrollHeight - H)).toFixed(4));
    if (reduce) return;
    if (hero && y < H * 1.2) {
      var hp = clamp(y / H, 0, 1);
      slidesBox.style.setProperty('--hs', (1 + hp * .12).toFixed(4));
      heroCopy.style.setProperty('--ho', (1 - hp * 1.4).toFixed(3));
      heroCopy.style.setProperty('--hy', (hp * -80).toFixed(1) + 'px');
    }
    if (marq) marq.style.setProperty('--sk', clamp(vel * -.12, -10, 10).toFixed(2) + 'deg');
    for (i = 0; i < pars.length; i++) {
      r = pars[i].getBoundingClientRect(); if (r.bottom < -200 || r.top > H + 200) continue;
      var off = (r.top + r.height / 2 - H / 2) / H;
      pars[i].style.setProperty('--py', (off * +pars[i].dataset.par).toFixed(1) + 'px');
    }
    if (litWords.length) {
      r = lit.getBoundingClientRect();
      var lp = clamp((H * .85 - r.top) / (r.height + H * .35), 0, 1) * litWords.length * 1.1;
      for (i = 0; i < litWords.length; i++) litWords[i].style.opacity = (.18 + .82 * clamp(lp - i, 0, 1)).toFixed(2);
    }
    if (pinned) {
      r = stories.getBoundingClientRect();
      var g = clamp(-r.top / Math.max(1, r.height - H), 0, 1);
      track.style.transform = 'translate3d(' + (-g * travel).toFixed(1) + 'px,0,0)';
      for (i = 0; i < cards.length; i++) cards[i].style.setProperty('--cx', ((g - i / cards.length) * -40).toFixed(1) + 'px');
    }
  }
  function onScroll() { if (!tick) { tick = true; requestAnimationFrame(update); } }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', function () { measure(); onScroll(); });
  addEventListener('load', function () { measure(); update(); });
  if (!reduce) setInterval(function () { if (Math.abs(vel) > .05) { vel *= .85; onScroll(); } }, 60);
  measure(); update();

  /* ---------- services: hover a row to change the big photo ---------- */
  var svcItems = $$('#svcList li'), svcFigs = $$('.svc-view figure');
  function pickSvc(n) { svcItems.forEach(function (li, i) { li.classList.toggle('on', i === n); }); svcFigs.forEach(function (f, i) { f.classList.toggle('on', i === n); }); }
  svcItems.forEach(function (li, i) { li.addEventListener('mouseenter', function () { pickSvc(i); }); li.addEventListener('focusin', function () { pickSvc(i); }); });

  /* ---------- reel sound + pause when off screen ---------- */
  var vid = $('.phone video'), snd = $('#sound');
  if (vid) {
    if (snd) snd.addEventListener('click', function () { vid.muted = !vid.muted; if (!vid.muted) vid.play(); snd.classList.toggle('on', !vid.muted); snd.textContent = vid.muted ? '♪ Sound' : '♪ Sound on'; snd.setAttribute('aria-label', vid.muted ? 'Turn sound on' : 'Turn sound off'); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { var p = vid.play(); if (p && p.catch) p.catch(function () {}); } else vid.pause(); }); }).observe(vid);
  }

  /* ---------- lightbox for stories and moments ---------- */
  var lb = $('#lb');
  if (lb) {
    var big = $('img', lb), cap = $('.lb-cap', lb), at = 0, list = [];
    var show = function (i) { at = (i + list.length) % list.length; big.src = list[at].dataset.full; cap.textContent = list[at].dataset.cap || ''; big.style.animation = 'none'; void big.offsetWidth; big.style.animation = ''; };
    var close = function () { lb.hidden = true; body.style.overflow = ''; };
    doc.addEventListener('click', function (e) {
      var t = e.target.closest && e.target.closest('[data-full]'); if (!t) return;
      list = $$('[data-full]', t.closest('section') || doc).filter(function (x) { return !x.hidden; }); show(list.indexOf(t)); lb.hidden = false; body.style.overflow = 'hidden';
    });
    lb.addEventListener('click', function (e) {
      if (e.target.classList.contains('lb-p')) show(at - 1);
      else if (e.target.classList.contains('lb-n')) show(at + 1);
      else if (e.target !== big) close();
    });
    doc.addEventListener('keydown', function (e) { if (lb.hidden) return; if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') show(at - 1); else if (e.key === 'ArrowRight') show(at + 1); });
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(at + (dx < 0 ? 1 : -1)); x0 = null; });
  }

  /* ---------- mouse: cursor, magnetic buttons, tilting package cards ---------- */
  if (fine && !reduce) {
    var cursor = $('#cursor'), cx = innerWidth / 2, cy = innerHeight / 2, tx = cx, ty = cy;
    body.classList.add('has-cursor');
    doc.addEventListener('mousemove', function (e) {
      tx = e.clientX; ty = e.clientY;
      var t = e.target.closest ? e.target : null;
      var photo = t && t.closest('[data-full]'), link = t && t.closest('a,button,select,input,textarea,label');
      cursor.classList.toggle('big', !!photo); cursor.classList.toggle('link', !photo && !!link);
      $('span', cursor).textContent = photo ? 'View' : '';
      var m = t && t.closest('.magnet');
      if (m) { var q = m.getBoundingClientRect(); m.style.translate = ((e.clientX - q.left - q.width / 2) * .22).toFixed(1) + 'px ' + ((e.clientY - q.top - q.height / 2) * .3).toFixed(1) + 'px'; }
      var p = t && t.closest('.xpacks .pack');
      if (p) { var b = p.getBoundingClientRect(); p.style.setProperty('--ry', ((e.clientX - b.left) / b.width - .5) * 6 + 'deg'); p.style.setProperty('--rx', ((e.clientY - b.top) / b.height - .5) * -6 + 'deg'); }
    });
    doc.addEventListener('mouseout', function (e) {
      var m = e.target.closest && e.target.closest('.magnet'); if (m && !m.contains(e.relatedTarget)) m.style.translate = '';
      var p = e.target.closest && e.target.closest('.xpacks .pack'); if (p && !p.contains(e.relatedTarget)) { p.style.setProperty('--rx', '0deg'); p.style.setProperty('--ry', '0deg'); }
      if (!e.relatedTarget) cursor.classList.add('hide');
    });
    doc.addEventListener('mouseover', function () { cursor.classList.remove('hide'); });
    (function loop() { cx += (tx - cx) * .2; cy += (ty - cy) * .2; cursor.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)'; requestAnimationFrame(loop); })();
  }

  /* ---------- gallery page: filter chips, video player ---------- */
  $$('.chip').forEach(function (c) {
    c.addEventListener('click', function () {
      $$('.chip').forEach(function (x) { x.classList.toggle('on', x === c); });
      if (c.dataset.filter === undefined) return;
      $$('.gph').forEach(function (g) { g.hidden = !!c.dataset.filter && g.dataset.cat !== c.dataset.filter; });
    });
  });
  var vm = $('#vmodal');
  if (vm) {
    var frame = $('.frame', vm);
    var closeVideo = function () { vm.hidden = true; frame.innerHTML = ''; body.style.overflow = ''; };
    doc.addEventListener('click', function (e) {
      var card = e.target.closest && e.target.closest('.vcard'); if (!card) return;
      frame.innerHTML = '';
      if (card.dataset.embed) { var f = doc.createElement('iframe'); f.src = card.dataset.embed; f.allow = 'autoplay; fullscreen; picture-in-picture'; f.allowFullscreen = true; frame.appendChild(f); }
      else if (card.dataset.file) { var v = doc.createElement('video'); v.src = card.dataset.file; v.controls = true; v.autoplay = true; v.playsInline = true; frame.appendChild(v); }
      else return;
      vm.hidden = false; body.style.overflow = 'hidden';
    });
    vm.addEventListener('click', function (e) { if (e.target === vm || e.target.classList.contains('x')) closeVideo(); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !vm.hidden) closeVideo(); });
  }

  /* ---------- invitation preview: a countdown that ticks ---------- */
  var ic = $('#icCount');
  if (ic && !reduce) {
    var end = Date.now() + ((32 * 24 + 8) * 60 + 45) * 60000 + 12000, cells = $$('b', ic);
    setInterval(function () {
      var s = Math.max(0, Math.floor((end - Date.now()) / 1000)), v = [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
      cells.forEach(function (c, i) { c.textContent = (v[i] < 10 ? '0' : '') + v[i]; });
    }, 1000);
  }

  /* ---------- packages tabs, calendar, booking form ---------- */
  $$('.seg button').forEach(function (b) {
    b.addEventListener('click', function () { $$('.seg button').forEach(function (x) { x.setAttribute('aria-selected', x === b); }); });
  });
  body.addEventListener('htmx:afterSwap', function () { watch(doc); });
  doc.addEventListener('click', function (e) {
    var day = e.target.closest('.grid7 button'); if (day) { $$('.grid7 .on').forEach(function (x) { x.classList.remove('on'); }); day.classList.add('on'); }
    var row = e.target.closest('[data-type]');
    if (row) { var sel = $('#enquiry [name=event_type]'); if (sel) sel.value = row.dataset.type; }
    var pick = e.target.closest('[data-pick]'); if (!pick) return;
    var parts = pick.dataset.pick.split('-'), sels = [0, 1, 2].map(function (i) { return $('#enquiry [name=event_date_' + i + ']'); });
    if (!sels[0]) return;
    sels.forEach(function (s, i) { s.value = parts[i]; s.classList.remove('flash-in'); void s.offsetWidth; s.classList.add('flash-in'); });
    sels[2].dispatchEvent(new Event('change', { bubbles: true }));
    sels[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
  /* Nepali date picker: show the English date under it */
  doc.addEventListener('change', function (e) {
    var box = e.target.closest && e.target.closest('.bsdate'); if (!box) return;
    var s = box.querySelectorAll('select'), out = box.querySelector('.bsdate-ad');
    if (!s[0].value || !s[1].value || !s[2].value) { out.textContent = ''; return; }
    fetch('/p/bs/?y=' + s[0].value + '&m=' + s[1].value + '&d=' + s[2].value).then(function (r) { return r.text(); })
      .then(function (t) { out.textContent = t || 'That day does not exist in this month.'; });
  });
})();
