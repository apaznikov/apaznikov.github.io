/* Floorplan: draws the interconnect from every client block to the server core's single request port, and sends a
   request packet along it when a block is pointed at or focused. Without JavaScript the die is just a grid of blocks. */
(function () {
  var die = document.getElementById('die'), svg = document.getElementById('noc'), core = document.getElementById('core');
  if (!die || !svg || !core || !window.requestAnimationFrame) return;
  var NS = 'http://www.w3.org/2000/svg';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)');
  var blocks = Array.prototype.slice.call(die.querySelectorAll('.blk:not(.core)'));
  var routes = [];
  function el(n, a) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); return e; }
  function draw() {
    var d = die.getBoundingClientRect(), c = core.getBoundingClientRect();
    var gap = parseFloat(getComputedStyle(die).rowGap) || 16, pad = parseFloat(getComputedStyle(die).paddingLeft) || 20;
    svg.setAttribute('viewBox', '0 0 ' + d.width + ' ' + d.height);
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var cb = c.bottom - d.top, bus = cb + gap / 2;
    var portX = Math.round(c.left - d.left + Math.min(c.width * 0.3, 260));
    var chX = pad / 2;
    routes = blocks.map(function (b) {
      var r = b.getBoundingClientRect(), L = r.left - d.left, T = r.top - d.top, W = r.width, H = r.height, pts;
      if (T - cb <= gap + 1) {
        var x = Math.round(L + Math.min(W / 2, 36));
        pts = [[x, T], [x, bus], [portX, bus], [portX, cb]];
      } else {
        var y = Math.round(T + Math.min(H / 2, 28));
        pts = [[L, y], [chX, y], [chX, bus], [portX, bus], [portX, cb]];
      }
      var dstr = pts.map(function (p, i) { return (i ? 'L' : 'M') + p[0] + ' ' + p[1]; }).join('');
      var base = el('path', { d: dstr, class: 'trace' }), hot = el('path', { d: dstr, class: 'trace hot' });
      var pkt = el('path', { d: dstr, class: 'pkt' });
      svg.appendChild(base); svg.appendChild(hot); svg.appendChild(pkt);
      var len = hot.getTotalLength();
      hot.style.strokeDasharray = len; hot.style.strokeDashoffset = len;
      pkt.style.strokeDasharray = '10 ' + (len + 20); pkt.style.strokeDashoffset = 10;
      return { b: b, hot: hot, pkt: pkt, len: len };
    });
    svg.appendChild(el('rect', { x: portX - 5, y: cb - 3, width: 10, height: 6, class: 'port' }));
  }
  var anim = null;
  function send(rt) {
    routes.forEach(function (o) { o.b.classList.toggle('active', o === rt); o.hot.classList.toggle('on', o === rt); });
    if (!rt) return;
    if (reduce.matches || !rt.pkt.animate) { core.classList.add('served'); setTimeout(function () { core.classList.remove('served'); }, 500); return; }
    if (anim) anim.cancel();
    anim = rt.pkt.animate([{ strokeDashoffset: 10 }, { strokeDashoffset: -rt.len }], { duration: Math.max(450, rt.len * 1.1), easing: 'cubic-bezier(.4,0,.2,1)' });
    anim.onfinish = function () { core.classList.add('served'); setTimeout(function () { core.classList.remove('served'); }, 450); };
  }
  function bind() {
    routes.forEach(function (rt) {
      if (rt.b._bound) return; rt.b._bound = true;
      rt.b.addEventListener('pointerenter', function () { send(routes.filter(function (o) { return o.b === rt.b; })[0]); });
      rt.b.addEventListener('focusin', function () { send(routes.filter(function (o) { return o.b === rt.b; })[0]); });
      rt.b.addEventListener('pointerleave', function () { send(null); });
    });
  }
  function redraw() { draw(); bind(); die.classList.add('wired'); }
  redraw();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(redraw);
  if (window.ResizeObserver) new ResizeObserver(function () { requestAnimationFrame(redraw); }).observe(die);
  else addEventListener('resize', redraw);
})();
