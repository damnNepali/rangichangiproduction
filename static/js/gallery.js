/* Gallery page: entrance, photo unveil, filters, lightbox with swipe, video player. */
(function () {
  var root = document.documentElement, $ = function (s) { return document.querySelector(s); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  root.classList.add('js');
  requestAnimationFrame(function () { root.classList.add('ready'); });

  var nav = $('#nav'), lastY = 0;
  addEventListener('scroll', function () { var y = scrollY; nav.classList.toggle('away', y > lastY && y > 300); lastY = y; }, { passive: true });

  /* photos and video cards unveil as they scroll in */
  var io = 'IntersectionObserver' in window && !reduce ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('shown', 'in'); e.target.classList.remove('pre'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -6% 0px' }) : null;
  function prep() {
    document.querySelectorAll('.gph:not(.shown)').forEach(function (t) { if (io) { t.classList.add('pre'); io.observe(t); } });
    document.querySelectorAll('.vcard[data-r]:not(.in)').forEach(function (t) { if (io) io.observe(t); else t.classList.add('in'); });
  }
  prep();
  document.body.addEventListener('htmx:afterSwap', prep);
  document.querySelectorAll('.chip').forEach(function (c) {
    c.addEventListener('click', function () { document.querySelectorAll('.chip').forEach(function (x) { x.classList.toggle('on', x === c); }); });
  });

  /* lightbox */
  var lb = $('#lb'), big = lb.querySelector('img'), cap = lb.querySelector('.lb-cap'), cur = 0;
  var list = function () { return Array.prototype.slice.call(document.querySelectorAll('.gph[data-full]')); };
  function show(i) {
    var all = list(); if (!all.length) return; cur = (i + all.length) % all.length;
    big.src = all[cur].dataset.full; cap.textContent = all[cur].dataset.cap || '';
    big.style.animation = 'none'; void big.offsetWidth; big.style.animation = '';
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.gph[data-full]');
    if (t) { show(list().indexOf(t)); lb.hidden = false; return; }
    var v = e.target.closest && e.target.closest('.vcard');
    if (v) openVideo(v);
  });
  lb.addEventListener('click', function (e) {
    if (e.target.classList.contains('lb-p')) show(cur - 1);
    else if (e.target.classList.contains('lb-n')) show(cur + 1);
    else if (e.target !== big) lb.hidden = true;
  });
  var x0 = null;
  lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1)); x0 = null; });

  /* video player */
  var vm = $('#vmodal'), frame = vm.querySelector('.frame');
  function openVideo(card) {
    frame.innerHTML = '';
    if (card.dataset.embed) {
      var f = document.createElement('iframe'); f.src = card.dataset.embed; f.allow = 'autoplay; fullscreen; picture-in-picture'; f.allowFullscreen = true; frame.appendChild(f);
    } else if (card.dataset.file) {
      var v = document.createElement('video'); v.src = card.dataset.file; v.controls = true; v.autoplay = true; v.playsInline = true; frame.appendChild(v);
    } else return;
    vm.hidden = false;
  }
  function closeVideo() { vm.hidden = true; frame.innerHTML = ''; }
  vm.addEventListener('click', function (e) { if (e.target === vm || e.target.classList.contains('x')) closeVideo(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { lb.hidden = true; if (!vm.hidden) closeVideo(); }
    if (!lb.hidden && e.key === 'ArrowLeft') show(cur - 1);
    if (!lb.hidden && e.key === 'ArrowRight') show(cur + 1);
  });
})();
