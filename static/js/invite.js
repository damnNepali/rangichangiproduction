/* Wedding card: doors, music, petals, toran, mandalas, countdown, album. No dependencies besides HTMX for RSVP. */
(function () {
  var $ = function (s) { return document.querySelector(s); }, body = document.body;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- mandala line-work, drawn once into every [data-mandala] ---- */
  function ring(n, fn) { var s = ''; for (var i = 0; i < n; i++) s += fn(i * 360 / n); return s; }
  var M = '<svg viewBox="-100 -100 200 200" aria-hidden="true">' +
    '<circle class="mandala-line" r="14"/><circle class="mandala-line" r="20"/>' +
    ring(12, function (a) { return '<path class="mandala-line" transform="rotate(' + a + ')" d="M0,-22C8,-32 8,-44 0,-56C-8,-44 -8,-32 0,-22Z"/>'; }) +
    ring(12, function (a) { return '<path class="mandala-line" transform="rotate(' + (a + 15) + ')" d="M0,-30C5,-38 5,-44 0,-50C-5,-44 -5,-38 0,-30Z"/>'; }) +
    '<circle class="mandala-line" r="60"/>' +
    ring(24, function (a) { return '<circle class="mandala-dot" transform="rotate(' + a + ')" cy="-64" r="2"/>'; }) +
    ring(24, function (a) { return '<path class="mandala-line" transform="rotate(' + a + ')" d="M0,-68C6,-76 6,-86 0,-94C-6,-86 -6,-76 0,-68Z"/>'; }) +
    ring(48, function (a) { return '<circle class="mandala-dot" transform="rotate(' + a + ')" cy="-97" r="1"/>'; }) +
    '<circle class="mandala-line" r="99"/></svg>';
  document.querySelectorAll('[data-mandala]').forEach(function (el) { el.innerHTML = M; });

  /* ---- toran: strands of marigold with a mango leaf at the end ---- */
  var toran = $('#toran');
  function buildToran() {
    if (!toran) return;
    var n = Math.max(8, Math.round(toran.clientWidth / 34)), html = '', lens = [5, 3, 4, 3, 6, 3, 4, 3];
    for (var i = 0; i < n; i++) {
      var len = lens[i % lens.length], balls = '';
      for (var k = 0; k < len; k++) balls += '<i' + (k === len - 1 && i % 3 === 0 ? ' class="rose"' : '') + ' style="--s:' + (13 + (k % 2) * 3) + 'px"></i>';
      html += '<div class="strand" style="--t:' + (2.6 + (i % 5) * .3) + 's;--dl:-' + (i * .37 % 3).toFixed(2) + 's">' + balls + '<b></b></div>';
    }
    toran.innerHTML = html;
  }
  buildToran();

  /* ---- falling petals (canvas) ---- */
  var cv = $('#petals'), ctx = cv.getContext('2d'), P = [], dpr = Math.min(devicePixelRatio || 1, 2), W, H, running = false;
  var COLORS = ['#f59e0b', '#fbbf24', '#ea580c', '#e11d48', '#fde68a', '#f97316'];
  function size() { W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }
  function petal(burst) {
    var r = Math.random;
    return { x: burst ? W / 2 + (r() - .5) * 160 : r() * W, y: burst ? H * .5 : -20 - r() * H * .5,
      vx: burst ? (r() - .5) * 11 : (r() - .5) * .5, vy: burst ? -(4 + r() * 9) : .6 + r() * 1.1,
      s: 5 + r() * 6, rot: r() * 6.3, vr: (r() - .5) * .06, flip: r() * 6.3, sw: r() * 6.3,
      c: COLORS[(r() * COLORS.length) | 0], burst: burst };
  }
  function frame() {
    ctx.clearRect(0, 0, W, H);
    for (var i = P.length - 1; i >= 0; i--) {
      var p = P[i];
      if (p.burst) { p.vy = Math.min(p.vy + .16, 1.8); p.vx *= .985; }
      p.sw += .02; p.flip += .06; p.rot += p.vr;
      p.x += p.vx + Math.sin(p.sw) * .7; p.y += p.vy;
      if (p.y > H + 30) { if (p.burst) { P.splice(i, 1); continue; } p.y = -20; p.x = Math.random() * W; }
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.scale(Math.cos(p.flip), 1);
      ctx.fillStyle = p.c; ctx.globalAlpha = .9;
      ctx.beginPath(); ctx.ellipse(0, 0, p.s, p.s * .6, 0, 0, 6.283); ctx.fill();
      ctx.restore();
    }
    requestAnimationFrame(frame);
  }
  function startPetals() {
    if (reduce || running) return; running = true; size();
    var ambient = W < 600 ? 14 : 24;
    for (var i = 0; i < 70; i++) P.push(petal(true));
    for (i = 0; i < ambient; i++) P.push(petal(false));
    frame();
  }
  addEventListener('resize', function () { if (running) size(); });

  /* ---- music ---- */
  var audio = $('#music'), mbtn = $('#musicBtn');
  function play() { if (!audio) return; audio.volume = .7; var pr = audio.play(); if (pr && pr.then) pr.then(function () { mbtn.classList.add('playing'); }, function () {}); }
  if (mbtn) mbtn.addEventListener('click', function () {
    if (audio.paused) play(); else { audio.pause(); mbtn.classList.remove('playing'); }
  });
  document.addEventListener('visibilitychange', function () {
    if (!audio || !mbtn.classList.contains('playing')) return;
    if (document.hidden) audio.pause(); else audio.play().catch(function () {});
  });

  /* ---- open the doors ---- */
  var gate = $('#gate');
  function open() {
    if (body.classList.contains('open')) return;
    play();
    gate.classList.add('opening'); body.classList.add('open');
    setTimeout(startPetals, reduce ? 0 : 500);
    setTimeout(function () { gate.classList.add('gone'); body.classList.remove('locked'); }, reduce ? 0 : 1700);
  }
  $('#openBtn').addEventListener('click', open);

  /* ---- reveal on scroll ---- */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px' }) : null;
  function watch(root) { (root || document).querySelectorAll('[data-r]:not(.in)').forEach(function (el) { io ? io.observe(el) : el.classList.add('in'); }); }
  watch();

  /* ---- countdown ---- */
  var cd = $('#countdown');
  if (cd) {
    var at = new Date(cd.dataset.at).getTime(), cells = {}, last = {};
    cd.querySelectorAll('[data-u]').forEach(function (b) { cells[b.dataset.u] = b; });
    var tickTimer = setInterval(update, 1000); update();
    function update() {
      var ms = at - Date.now();
      if (ms <= 0) { clearInterval(tickTimer); cd.querySelector('.cd').hidden = true; cd.querySelector('.cd-done').hidden = false; return; }
      var v = { d: Math.floor(ms / 864e5), h: Math.floor(ms / 36e5) % 24, m: Math.floor(ms / 6e4) % 60, s: Math.floor(ms / 1e3) % 60 };
      for (var k in v) {
        var txt = k === 'd' ? String(v[k]) : ('0' + v[k]).slice(-2);
        if (last[k] !== txt) { cells[k].textContent = txt; cells[k].classList.remove('flip'); void cells[k].offsetWidth; cells[k].classList.add('flip'); last[k] = txt; }
      }
    }
  }

  /* ---- album lightbox ---- */
  var lb = $('#lb');
  if (lb) {
    var imgs = Array.prototype.slice.call(document.querySelectorAll('#album img')), cur = 0, big = lb.querySelector('img');
    var show = function (i) { cur = (i + imgs.length) % imgs.length; big.src = imgs[cur].src; big.style.animation = 'none'; void big.offsetWidth; big.style.animation = ''; };
    document.querySelectorAll('#album .ph').forEach(function (b, i) { b.addEventListener('click', function () { show(i); lb.hidden = false; }); });
    lb.addEventListener('click', function (e) {
      if (e.target.classList.contains('lb-p')) show(cur - 1);
      else if (e.target.classList.contains('lb-n')) show(cur + 1);
      else if (e.target !== big) lb.hidden = true;
    });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') lb.hidden = true; if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1);
    });
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1)); x0 = null; });
  }

  /* ---- after an RSVP is sent: a small petal burst ---- */
  document.body.addEventListener('htmx:afterSwap', function (e) {
    if (e.detail.target && e.detail.target.id === 'rsvp' || document.querySelector('.rsvp-done')) {
      if (running) for (var i = 0; i < 40; i++) P.push(petal(true));
    }
  });
})();
