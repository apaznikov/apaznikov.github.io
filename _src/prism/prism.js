/* Prism: a working diffracting tree. Every balancer holds one bit; a token goes left on 0, right on 1, and flips it,
   so successive tokens spread evenly over the eight leaves. Click (or Enter/Space) sends a token; on first view eight
   tokens fall, one per leaf. Under prefers-reduced-motion tokens land without travelling and nothing plays by itself. */
(function () {
  var fig = document.getElementById('tree'); if (!fig) return;
  var svg = fig.querySelector('svg'), layer = svg.querySelector('.tokens'), NS = 'http://www.w3.org/2000/svg';
  var reduce = matchMedia('(prefers-reduced-motion: reduce)');
  function xy(g) { var m = /translate\(([-\d.]+) ([-\d.]+)\)/.exec(g.getAttribute('transform')); return [+m[1], +m[2]]; }
  var bal = {}, bits = {};
  Array.prototype.forEach.call(svg.querySelectorAll('.bal'), function (g) { var k = g.dataset.d + ':' + g.dataset.i; bal[k] = g; bits[k] = 0; });
  var bins = Array.prototype.slice.call(svg.querySelectorAll('.bin')), fill = bins.map(function () { return 0; });
  var MAX = 4, inflight = 0;
  function send() {
    if (fill.every(function (f) { return f >= MAX; }) && !inflight) {
      Array.prototype.forEach.call(svg.querySelectorAll('.grain'), function (c) { c.remove(); }); fill = fill.map(function () { return 0; });
    }
    var pts = [[160, -6]], i = 0;
    for (var d = 0; d < 3; d++) {
      var k = d + ':' + i, g = bal[k], b = bits[k];
      pts.push(xy(g)); bits[k] = 1 - b; g.classList.toggle('r', bits[k] === 1);
      i = 2 * i + b;
    }
    var leaf = i, bin = bins[leaf], p = xy(bin), slot = fill[leaf]++;
    if (slot >= MAX) { fill[leaf]--; return; }
    var end = [p[0], p[1] + 11 + slot * 9.5];
    pts.push([p[0], p[1]]); pts.push(end);
    var grain = document.createElementNS(NS, 'circle');
    grain.setAttribute('r', '4.2'); grain.setAttribute('class', 'grain'); grain.style.setProperty('--c', 'var(--h' + leaf + ')');
    layer.appendChild(grain);
    if (reduce.matches || !grain.animate) { grain.setAttribute('cx', end[0]); grain.setAttribute('cy', end[1]); grain.classList.add('in'); return; }
    var lens = [0], tot = 0;
    for (var j = 1; j < pts.length; j++) { tot += Math.hypot(pts[j][0] - pts[j - 1][0], pts[j][1] - pts[j - 1][1]); lens.push(tot); }
    var frames = pts.map(function (q, j) { return { transform: 'translate(' + q[0] + 'px,' + q[1] + 'px)', offset: lens[j] / tot }; });
    inflight++;
    var a = grain.animate(frames, { duration: 900, easing: 'cubic-bezier(.45,0,.35,1)', fill: 'forwards' });
    a.onfinish = function () { inflight--; grain.classList.add('in'); };
  }
  fig.setAttribute('tabindex', '0'); fig.setAttribute('role', 'button');
  fig.setAttribute('aria-label', 'Diffracting tree. Press to send a token through it.');
  fig.classList.add('live');
  fig.addEventListener('click', send);
  fig.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); send(); } });
  if (!reduce.matches && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return; io.disconnect();
      for (var n = 0; n < 8; n++) setTimeout(send, 500 + n * 260);
    }, { threshold: 0.6 });
    io.observe(svg);
  }
})();
