/* RangiChangi public site: hero entrance, scroll-driven kit, gallery, small interactions. No dependencies. */
(function () {
  var root = document.documentElement, $ = function (s) { return document.querySelector(s); };
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; }, lerp = function (a, b, t) { return a + (b - a) * t; };
  var eo = function (t) { return 1 - Math.pow(1 - clamp(t), 3); }, ei = function (t) { t = clamp(t); return t * t * t; };
  root.classList.add('js');

  /* ---- split text into words so each can animate ---- */
  function split(el, mark) {
    var words = el.textContent.trim().split(/\s+/); el.textContent = '';
    words.forEach(function (w, i) {
      var s = document.createElement('span'); s.textContent = w; s.style.setProperty('--i', i);
      if (mark && mark(w)) s.className = 'grad';
      el.appendChild(s); el.appendChild(document.createTextNode(' '));
    });
    return el.querySelectorAll('span');
  }
  var introText = $('#introText'), introWords = introText ? split(introText) : [];

  /* ---- headings: wrap each word so it can rise out of a mask (keeps <em> words intact) ---- */
  document.querySelectorAll('[data-split]').forEach(function (h) {
    var n = 0, nodes = Array.prototype.slice.call(h.childNodes); h.textContent = '';
    nodes.forEach(function (node) {
      var parts = node.nodeType === 3 ? node.textContent.split(/(\s+)/) : [node];
      parts.forEach(function (part) {
        if (typeof part === 'string' && !part.trim()) { if (part) h.appendChild(document.createTextNode(' ')); return; }
        var w = document.createElement('span'), inner = document.createElement('span');
        w.className = 'w'; inner.style.setProperty('--wi', n++);
        if (typeof part === 'string') inner.textContent = part; else inner.appendChild(part);
        w.appendChild(inner); h.appendChild(w);
      });
    });
  });
  requestAnimationFrame(function () { root.classList.add('ready'); });   // hero rises in on load

  /* ---- reveal on scroll ---- */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px' }) : null;
  document.querySelectorAll('[data-reveal]').forEach(function (el) { io ? io.observe(el) : el.classList.add('in'); });

  /* ---- scroll-driven: showreel, gimbal, drone, gallery, light, nav ---- */
  var reel = $('#reel'), intro = $('#work'), gimbal = $('#gimbal'), fan = $('#fan'), events = $('#events'),
      drone = $('#drone'), light = $('#light'), gal = $('#gallery'), track = $('#galTrack'), nav = $('#nav'),
      shots = track ? track.querySelectorAll('img') : [], travel = 0, lastY = 0, tick = false;
  function measure() {
    if (reduce || !gal) return;
    travel = Math.max(0, track.scrollWidth - root.clientWidth);
    gal.style.height = (innerHeight + travel) + 'px';
  }
  function update() {
    tick = false;
    var y = scrollY; nav.classList.toggle('away', y > lastY && y > 400); lastY = y;
    if (reduce) return;
    var H = innerHeight, W = root.clientWidth, r;

    if (reel) { r = reel.getBoundingClientRect(); reel.style.setProperty('--s', lerp(.9, 1, eo((H - r.top) / (H * .75)))); }

    if (fan) { r = fan.getBoundingClientRect(); fan.style.setProperty('--p', eo((H * .95 - r.top) / (H * .55)).toFixed(3)); }
    if (intro && gimbal) {
      r = intro.getBoundingClientRect(); var gp = clamp((H - r.top) / (H + r.height)), sway = Math.sin(gp * Math.PI * 3);
      gimbal.style.setProperty('--gx', (gp - .5) * 40 + 'px'); gimbal.style.setProperty('--gr', sway * 11 + 'deg'); gimbal.style.setProperty('--gc', -sway * 1.5 + 'deg');
    }
    var i;
    if (introText) { r = introText.getBoundingClientRect(); var wp = clamp((H * .82 - r.top) / (H * .5 + r.height)) * introWords.length * 1.15;
      for (i = 0; i < introWords.length; i++) introWords[i].style.opacity = .16 + .84 * clamp(wp - i); }

    // drone: in from the left, hover top centre for the whole Events section, out to the right
    r = events.getBoundingClientRect(); var p = clamp((H - r.top) / (H + r.height)), dw = drone.offsetWidth, top = 70, x, yy, rot;
    if (p <= .02 || p >= .99) drone.style.opacity = 0;
    else {
      var a = eo((p - .03) / .2), b = ei((p - .76) / .22);
      x = lerp(-.25, .5, a) * W; yy = lerp(H * .72, top, a) - Math.sin(a * Math.PI) * H * .12; rot = (1 - a) * 14;
      if (b > 0) { x = lerp(.5, 1.25, b) * W; yy = top - b * 30 + Math.sin(b * Math.PI) * 24; rot = b * 16; }
      drone.style.opacity = 1; drone.style.transform = 'translate(' + (x - dw / 2) + 'px,' + yy + 'px) rotate(' + rot + 'deg)';
    }

    // gallery: vertical scroll becomes sideways travel, photos drift inside their frames
    if (gal) {
      r = gal.getBoundingClientRect(); var g = clamp(-r.top / Math.max(1, r.height - H));
      track.style.transform = 'translateX(' + (-g * travel) + 'px)';
      for (var k = 0; k < shots.length; k++) shots[k].style.setProperty('--px', (g - .5) * -30 + 'px');
    }

    // studio light flickers on, then holds
    r = light.getBoundingClientRect(); var lit = clamp((H * .72 - r.top) / (H * .42));
    lit = lit < .08 ? 0 : (lit < .2 && Math.floor(lit * 60) % 2 ? lit * .3 : lit);
    light.style.setProperty('--lit', lit.toFixed(3));
  }
  function onScroll() { if (!tick) { tick = true; requestAnimationFrame(update); } }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', function () { measure(); onScroll(); });
  addEventListener('load', function () { measure(); update(); });
  measure(); update();

  if (fine && !reduce) {
    /* ---- event rows: a photo follows the pointer ---- */
    var peek = $('#peek');
    document.querySelectorAll('.rows li[data-img]').forEach(function (li) {
      li.addEventListener('mouseenter', function () { peek.src = li.dataset.img; peek.hidden = false; requestAnimationFrame(function () { peek.classList.add('on'); }); });
      li.addEventListener('mouseleave', function () { peek.classList.remove('on'); });
      li.addEventListener('mousemove', function (e) { peek.style.setProperty('--x', e.clientX + 24 + 'px'); peek.style.setProperty('--y', e.clientY - 160 + 'px'); });
    });
    /* ---- tilt cards toward the pointer, and pull buttons slightly ---- */
    document.addEventListener('mousemove', function (e) {
      var t = e.target.closest ? e.target.closest('.tilt') : null;
      if (t) { var r = t.getBoundingClientRect(); t.style.setProperty('--ry', ((e.clientX - r.left) / r.width - .5) * 8 + 'deg'); t.style.setProperty('--rx', ((e.clientY - r.top) / r.height - .5) * -8 + 'deg'); }
      var m = e.target.closest ? e.target.closest('.magnet') : null;
      if (m) { var q = m.getBoundingClientRect(); m.style.translate = ((e.clientX - q.left - q.width / 2) * .25) + 'px ' + ((e.clientY - q.top - q.height / 2) * .35) + 'px'; }
    });
    document.addEventListener('mouseout', function (e) {
      var t = e.target.closest ? e.target.closest('.tilt') : null; if (t && !t.contains(e.relatedTarget)) { t.style.setProperty('--rx', '0deg'); t.style.setProperty('--ry', '0deg'); }
      var m = e.target.closest ? e.target.closest('.magnet') : null; if (m && !m.contains(e.relatedTarget)) m.style.translate = '';
    });
  }

  /* ---- package tabs, and "Request this date" from the calendar ---- */
  document.querySelectorAll('.seg button').forEach(function (b) {
    b.addEventListener('click', function () { document.querySelectorAll('.seg button').forEach(function (x) { x.setAttribute('aria-selected', x === b); }); });
  });
  document.addEventListener('click', function (e) {
    var day = e.target.closest('.grid7 button'); if (day) { document.querySelectorAll('.grid7 .on').forEach(function (x) { x.classList.remove('on'); }); day.classList.add('on'); }
    var rowCta = e.target.closest('.row-cta');
    if (rowCta) { var sel = document.querySelector('#enquiry [name=event_type]'); if (sel) sel.value = rowCta.dataset.type; }
    var pick = e.target.closest('[data-pick]'); if (!pick) return;
    var parts = pick.dataset.pick.split('-'), sels = [0, 1, 2].map(function (i) { return document.querySelector('#enquiry [name=event_date_' + i + ']'); });
    if (!sels[0]) return;
    sels.forEach(function (sel, i) { sel.value = parts[i]; sel.classList.remove('flash-in'); void sel.offsetWidth; sel.classList.add('flash-in'); });
    sels[2].dispatchEvent(new Event('change', { bubbles: true }));
    sels[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
  });

  /* ---- sample gallery: tiles unveil as they enter, chips filter, lightbox ---- */
  var tileIO = 'IntersectionObserver' in window && !reduce ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('shown'); e.target.classList.remove('pre'); tileIO.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -6% 0px' }) : null;
  function prepTiles(root) {
    if (!tileIO) return;
    root.querySelectorAll('.gph:not(.shown)').forEach(function (t) { t.classList.add('pre'); tileIO.observe(t); });
  }
  prepTiles(document);
  document.body.addEventListener('htmx:afterSwap', function (e) { prepTiles(document); measure(); });
  document.querySelectorAll('.chip').forEach(function (c) {
    c.addEventListener('click', function () { document.querySelectorAll('.chip').forEach(function (x) { x.classList.toggle('on', x === c); }); });
  });
  var lb = $('#lb');
  if (lb) {
    var big = lb.querySelector('img'), cap = lb.querySelector('.lb-cap'), cur = 0;
    var list = function () { return Array.prototype.slice.call(document.querySelectorAll('.gph[data-full]')); };
    var show = function (i) {
      var all = list(); if (!all.length) return; cur = (i + all.length) % all.length;
      big.src = all[cur].dataset.full; cap.textContent = all[cur].dataset.cap || '';
      big.style.animation = 'none'; void big.offsetWidth; big.style.animation = '';
    };
    document.addEventListener('click', function (e) {
      var t = e.target.closest && e.target.closest('.gph[data-full]'); if (!t) return;
      show(list().indexOf(t)); lb.hidden = false;
    });
    lb.addEventListener('click', function (e) {
      if (e.target.classList.contains('lb-p')) show(cur - 1);
      else if (e.target.classList.contains('lb-n')) show(cur + 1);
      else if (e.target !== big) lb.hidden = true;
    });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') lb.hidden = true; else if (e.key === 'ArrowLeft') show(cur - 1); else if (e.key === 'ArrowRight') show(cur + 1);
    });
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1)); x0 = null; });
  }
})();

/* Nepali date picker: show the English date under it as you choose. */
(function () {
  document.addEventListener("change", function (e) {
    var box = e.target.closest && e.target.closest(".bsdate"); if (!box) return;
    var s = box.querySelectorAll("select"), out = box.querySelector(".bsdate-ad");
    if (!s[0].value || !s[1].value || !s[2].value) { out.textContent = ""; return; }
    fetch("/p/bs/?y=" + s[0].value + "&m=" + s[1].value + "&d=" + s[2].value).then(function (r) { return r.text(); })
      .then(function (t) { out.textContent = t || "That day does not exist in this month."; });
  });
})();
