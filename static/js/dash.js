/* Studio dashboard helpers. HTMX does the server round-trips; this only handles what stays in the browser. */
(function () {
  function rupees(n) {                                   // Nepali grouping: 180000 -> Rs 1,80,000
    var s = String(Math.abs(Math.round(n))), tail = s.slice(-3), head = s.slice(0, -3);
    if (head) tail = head.replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + tail;
    return (n < 0 ? '-' : '') + 'Rs ' + tail;
  }

  // Booking form: live balance, and fill the total from the chosen package.
  var total = document.getElementById('id_total_cost'), advance = document.getElementById('id_advance'),
      out = document.getElementById('balance'), pack = document.getElementById('id_package');
  if (total && advance && out) {
    var show = function () {
      var b = (parseInt(total.value, 10) || 0) - (parseInt(advance.value, 10) || 0);
      out.textContent = rupees(b); out.style.color = b < 0 ? 'var(--red)' : '';
    };
    total.addEventListener('input', show); advance.addEventListener('input', show); show();
    if (pack) {
      var prices = {};
      (pack.form.dataset.prices || '').split(',').forEach(function (p) { var kv = p.split(':'); if (kv[1]) prices[kv[0]] = kv[1]; });
      pack.addEventListener('change', function () { if (prices[pack.value]) { total.value = prices[pack.value]; show(); } });
    }
  }

  // Delete buttons ask first.
  document.addEventListener('submit', function (e) {
    var msg = e.target.dataset && e.target.dataset.confirm;
    if (msg && !window.confirm(msg)) e.preventDefault();
  });

  // Media slots upload as soon as a file is chosen.
  document.addEventListener('change', function (e) {
    if (e.target.matches && e.target.matches('[data-autosubmit]') && e.target.files.length) e.target.form.submit();
  });
})();

/* Invitations: copy links, and build a personal link for one guest. */
(function () {
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-copy]'); if (!b) return;
    var input = document.querySelector(b.dataset.copy); input.select();
    var done = function () { var t = b.textContent; b.textContent = 'Copied'; setTimeout(function () { b.textContent = t; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(input.value).then(done, function () { document.execCommand('copy'); done(); });
    else { document.execCommand('copy'); done(); }
  });
  var guest = document.getElementById('guestName'), out = document.getElementById('guestUrl');
  if (guest && out) guest.addEventListener('input', function () {
    var n = guest.value.trim(); out.value = guest.dataset.base + (n ? '?to=' + encodeURIComponent(n) : '');
  });
})();

/* Quotations: picking a package fills "Package includes" (until you type your own). */
(function () {
  var data = document.getElementById('pkgdata'), pack = document.getElementById('id_package'),
      inc = document.getElementById('id_package_includes');
  if (!data || !pack || !inc) return;
  var map = JSON.parse(data.textContent), auto = !inc.value.trim();
  inc.addEventListener('input', function () { auto = false; });
  pack.addEventListener('change', function () { if ((auto || !inc.value.trim()) && map[pack.value]) { inc.value = map[pack.value]; auto = true; } });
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

/* Gallery manager: show the "Delete selected" bar when photos are ticked. */
(function () {
  var bar = document.querySelector('.bulkbar'), count = document.getElementById('selcount');
  if (!bar) return;
  document.addEventListener('change', function (e) {
    if (!e.target.matches('input[name=ids]')) return;
    var n = document.querySelectorAll('input[name=ids]:checked').length;
    count.textContent = n + ' selected'; bar.classList.toggle('on', n > 0);
  });
})();
