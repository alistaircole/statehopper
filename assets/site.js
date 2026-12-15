(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
})();

window.ehMoney = function (n) {
  return '$' + Math.round(n).toLocaleString('en-US');
};
window.ehFlag = function (iso) {
  return iso ? '<img class="fl" src="/assets/flags/' + iso + '.webp" alt="" width="20" height="15">' : '';
};
window.ehEsc = function (s) {
  return String(s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
};

// Country pages: highlight the section chip for the part of the page you're reading.
(function () {
  var nav = document.querySelector('.c-nav');
  if (!nav || !('IntersectionObserver' in window)) return;
  var links = {};
  nav.querySelectorAll('a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      Object.keys(links).forEach(function (k) { links[k].classList.toggle('on', k === en.target.id); });
      var a = links[en.target.id];
      if (a && a.scrollIntoView) { var r = a.getBoundingClientRect(), w = nav.getBoundingClientRect(); if (r.left < w.left || r.right > w.right) nav.querySelector('.wrap').scrollLeft += r.left - w.left - 20; }
    });
  }, { rootMargin: '-140px 0px -60% 0px' });
  Object.keys(links).forEach(function (k) { var el = document.getElementById(k); if (el) io.observe(el); });
})();

// Shortlist: hearts saved in this browser only (localStorage), shown on the Shortlist page.
(function () {
  var KEY = 'eh-shortlist';
  function load() {
    try { var v = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(v) ? v.filter(function (s) { return typeof s === 'string'; }) : []; }
    catch (e) { return []; }
  }
  var mem = load();
  var HEART = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5l-1.3-1.2C5.6 14.7 2.5 11.9 2.5 8.4 2.5 5.6 4.7 3.5 7.4 3.5c1.6 0 3.4.8 4.6 2.2 1.2-1.4 3-2.2 4.6-2.2 2.7 0 4.9 2.1 4.9 4.9 0 3.5-3.1 6.3-8.2 10.9L12 20.5z"/></svg>';
  function emit() { try { document.dispatchEvent(new CustomEvent('eh-shortlist')); } catch (e) {} }
  function save(a) { mem = a; try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} refresh(); emit(); }
  window.ehShortlist = {
    get: function () { return mem.slice(); },
    has: function (s) { return mem.indexOf(s) >= 0; },
    toggle: function (s) { var a = mem.slice(), i = a.indexOf(s); if (i >= 0) a.splice(i, 1); else a.push(s); save(a); return i < 0; },
    remove: function (s) { save(mem.filter(function (x) { return x !== s; })); }
  };
  window.ehHeart = function (slug, name, big) {
    return '<button type="button" class="heart' + (big ? ' big' : '') + '" data-slug="' + slug + '" data-name="' + window.ehEsc(name) + '"></button>';
  };
  function paint(btn) {
    var on = mem.indexOf(btn.getAttribute('data-slug')) >= 0, name = btn.getAttribute('data-name') || 'this country';
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    btn.setAttribute('aria-label', on ? 'Remove ' + name + ' from your shortlist' : 'Add ' + name + ' to your shortlist');
    btn.title = on ? 'On your shortlist' : 'Add to your shortlist';
    btn.innerHTML = HEART + (btn.classList.contains('big') ? '<span>' + (on ? 'On your shortlist' : 'Add to shortlist') + '</span>' : '');
  }
  function refresh() {
    document.querySelectorAll('button.heart[data-slug]').forEach(paint);
    document.querySelectorAll('.sl-count').forEach(function (el) { el.textContent = mem.length || ''; el.hidden = !mem.length; });
  }
  window.ehRefreshHearts = refresh;
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('button.heart[data-slug]');
    if (!b) return;
    ev.preventDefault();
    window.ehShortlist.toggle(b.getAttribute('data-slug'));
  });
  window.addEventListener('storage', function (ev) { if (ev.key === KEY) { mem = load(); refresh(); emit(); } });
  refresh();
})();

// Sortable tables: click a column heading to sort; click again to reverse.
(function () {
  document.querySelectorAll('table.sortable').forEach(function (table) {
    var ths = table.querySelectorAll('thead th');
    var body = table.tBodies[0];
    ths.forEach(function (th, col) {
      var btn = th.querySelector('button.sort');
      if (!btn) return;
      btn.addEventListener('click', function () {
        var cur = th.getAttribute('aria-sort');
        var asc = cur === 'none' ? btn.getAttribute('data-first') !== 'descending' : cur !== 'ascending';
        var num = btn.getAttribute('data-kind') === 'num';
        var rows = Array.prototype.slice.call(body.rows);
        rows.sort(function (a, b) {
          var x = a.cells[col].getAttribute('data-v'), y = b.cells[col].getAttribute('data-v');
          var r = num ? (+x - +y) : x.localeCompare(y);
          if (r === 0) r = a.cells[0].getAttribute('data-v').localeCompare(b.cells[0].getAttribute('data-v'));
          return asc ? r : -r;
        });
        rows.forEach(function (r) { body.appendChild(r); });
        ths.forEach(function (o) { o.setAttribute('aria-sort', 'none'); });
        th.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
      });
    });
  });
})();

/* Find a place to live: the place picker swaps the three property links. */
(function () {
  document.querySelectorAll('select.homes-place').forEach(function (sel) {
    var box = sel.closest('.homes');
    sel.addEventListener('change', function () {
      var o = sel.options[sel.selectedIndex];
      var site = { rent: o.getAttribute('data-rs'), buy: o.getAttribute('data-bs') };
      var nr = box.querySelector('.norent');
      if (nr) nr.hidden = !!o.getAttribute('data-rent');
      box.querySelectorAll('a[data-home]').forEach(function (a) {
        var k = a.getAttribute('data-home');
        var href = o.getAttribute('data-' + k);
        a.hidden = !href;
        if (href) a.href = href;
        if (site[k]) a.querySelector('.hs').textContent = site[k];
      });
    });
  });
})();

// Region tabs on the homepage (no JS: every region shows, stacked)
(function () {
  var rb = document.querySelector('.rbrowser');
  if (!rb) return;
  rb.classList.add('js');
  var tabs = rb.querySelectorAll('[role="tab"]'), panels = rb.querySelectorAll('[role="tabpanel"]');
  function show(i, focus) {
    tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i ? 'true' : 'false'); t.tabIndex = k === i ? 0 : -1; });
    panels.forEach(function (p, k) { p.hidden = k !== i; });
    if (focus) tabs[i].focus();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { show(i); });
    t.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowRight') { ev.preventDefault(); show((i + 1) % tabs.length, true); }
      if (ev.key === 'ArrowLeft') { ev.preventDefault(); show((i - 1 + tabs.length) % tabs.length, true); }
    });
  });
  show(0);
})();

// Countries table: region buttons + search (the table still sorts as before)
(function () {
  var box = document.querySelector('.cfilter');
  if (!box) return;
  box.hidden = false;
  var rows = document.querySelectorAll('table.sortable tbody tr'), q = document.getElementById('cfSearch'), cnt = box.querySelector('.cf-count'), region = '';
  function apply() {
    var t = (q.value || '').trim().toLowerCase(), n = 0;
    rows.forEach(function (r) {
      var ok = (!region || r.getAttribute('data-region').split('|').indexOf(region) >= 0) && (!t || r.getAttribute('data-name').indexOf(t) >= 0);
      r.hidden = !ok; if (ok) n++;
    });
    cnt.textContent = n === rows.length ? '' : (n ? 'Showing ' + n + ' of ' + rows.length + ' countries' : 'No country matches. Try another spelling.');
  }
  box.querySelectorAll('[data-r]').forEach(function (b) {
    b.addEventListener('click', function () {
      region = b.getAttribute('data-r');
      box.querySelectorAll('[data-r]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      apply();
    });
  });
  q.addEventListener('input', apply);
})();
