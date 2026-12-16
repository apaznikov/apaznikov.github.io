/* Stack: the three-state colour theme (Auto / Light / Dark, remembered under "home-theme"), and on the homepage the
   list of selected work beside the stack of layers.
   - An entry opens in place (its text and its own link follow its button in tab order); one entry is open at a time.
   - Pointing at or focusing an entry only lights its layers in the stack; it never moves focus or changes the open entry.
   - A layer lists the entries that touch it under the stack, each a button that opens that entry.
   Without script every entry is open and the theme follows the system. */
(function () {
  var r = document.documentElement;
  var modes = Array.prototype.slice.call(document.querySelectorAll('#mode button'));
  function current() {
    var a = r.getAttribute('data-theme');
    return a === 'light' || a === 'dark' ? a : 'auto';
  }
  function paint() {
    var c = current();
    modes.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-v') === c ? 'true' : 'false'); });
  }
  modes.forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-v');
      // Auto forgets the choice: the stored key only ever holds 'light' or 'dark', as the live site expects
      if (v === 'auto') r.removeAttribute('data-theme'); else r.setAttribute('data-theme', v);
      try { if (v === 'auto') localStorage.removeItem('home-theme'); else localStorage.setItem('home-theme', v); } catch (e) {}
      paint();
    });
  });
  paint();
  addEventListener('beforeprint', function () {
    document.querySelectorAll('details').forEach(function (d) { d.open = true; });
  });

  var index = document.querySelector('.index');
  if (!index) return;
  var rows = Array.prototype.slice.call(index.querySelectorAll('li'));
  var slabs = Array.prototype.slice.call(document.querySelectorAll('.slab'));
  var cap = document.getElementById('cap');
  // wide screens: every entry starts open and each toggles on its own; phones: one open at a time, 01 first
  var wide = matchMedia('(min-width: 1000px)').matches;
  var opened = rows.map(function (_, i) { return wide || i === 0; });
  var open = 0, layer = null, preview = null, fresh = true;  // fresh: nothing chosen yet, so the stack stays whole

  function layersOf(li) { return li.getAttribute('data-l').split(' '); }
  function title(li) { return li.querySelector('.wt').textContent; }

  function show() {
    var at = preview !== null ? preview : (wide ? null : open);
    var on = layer ? [layer] : (at !== null ? layersOf(rows[at]) : null);
    if (preview !== null) on = layersOf(rows[preview]);
    slabs.forEach(function (s) {
      var k = s.getAttribute('data-l');
      s.classList.toggle('off', !fresh && !!on && on.indexOf(k) < 0);
      s.setAttribute('aria-pressed', layer === k ? 'true' : 'false');
    });
    rows.forEach(function (x, i) {
      x.classList.toggle('dim', !!layer && layersOf(x).indexOf(layer) < 0);
      x.classList.toggle('cur', i === at);
      x.classList.toggle('open', opened[i]);
      x.querySelector('.w').setAttribute('aria-expanded', opened[i] ? 'true' : 'false');
    });
  }

  function caption() {
    cap.textContent = '';
    if (!layer) return;
    var s = slabs.filter(function (x) { return x.getAttribute('data-l') === layer; })[0];
    var hits = rows.filter(function (x) { return layersOf(x).indexOf(layer) >= 0; });
    var h = document.createElement('p');
    h.className = 'ch';
    h.textContent = s.querySelector('.sn').textContent + ': ' + hits.length + (hits.length === 1 ? ' entry' : ' entries');
    var ul = document.createElement('ul');
    hits.forEach(function (x) {
      var li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button'; b.textContent = x.querySelector('.no').textContent + ' ' + title(x);
      b.addEventListener('click', function () {
        var j = rows.indexOf(x);
        layer = null; fresh = false; open = j; opened = opened.map(function (o, k) { return wide ? (o || k === j) : k === j; });
        preview = null; show(); caption();
        x.scrollIntoView({block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
        x.querySelector('.w').focus({preventScroll: true});
      });
      li.appendChild(b); ul.appendChild(li);
    });
    cap.appendChild(h); cap.appendChild(ul);
  }

  rows.forEach(function (li, i) {
    var b = li.querySelector('.w');
    b.addEventListener('click', function () {
      // keep the chosen entry where the reader's finger is: an entry closing above it would otherwise pull it up
      var before = b.getBoundingClientRect().top;
      fresh = false; layer = null; preview = null;
      if (wide) opened[i] = !opened[i];
      else { open = opened[i] ? null : i; opened = opened.map(function (_, k) { return k === open; }); }
      show(); caption();
      var after = b.getBoundingClientRect().top;
      if (Math.abs(after - before) > 1) scrollBy(0, after - before);
    });
    b.addEventListener('mouseenter', function () { fresh = false; preview = i; show(); });
    b.addEventListener('focus', function () { fresh = false; preview = i; show(); });
    b.addEventListener('blur', function () { if (preview === i) { preview = null; show(); } });
  });
  index.addEventListener('mouseleave', function () { preview = null; show(); });
  slabs.forEach(function (s) {
    s.addEventListener('click', function () {
      var k = s.getAttribute('data-l');
      fresh = false; layer = layer === k ? null : k; preview = null; show(); caption();
    });
  });
  r.classList.add('stack-on');
  show();
})();
