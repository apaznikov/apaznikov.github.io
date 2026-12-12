/* Overprint: the second ink of the name drifts out of register as the pointer moves away and comes into register
   when the pointer reaches the name (or the name is tapped). Off under prefers-reduced-motion. */
(function () {
  var name = document.querySelector('.name .op');
  if (!name || !window.matchMedia) return;
  var rm = matchMedia('(prefers-reduced-motion: reduce)');
  if (rm.matches) return;
  var root = name, raf = 0, px = 0, py = 0, locked = false;
  function set(x, y) { root.style.setProperty('--mx', x.toFixed(2) + 'px'); root.style.setProperty('--my', y.toFixed(2) + 'px'); }
  function frame() {
    raf = 0;
    if (locked) { set(0, 0); return; }
    var r = name.getBoundingClientRect();
    var dx = px - Math.max(r.left, Math.min(px, r.right)), dy = py - Math.max(r.top, Math.min(py, r.bottom));
    var d = Math.sqrt(dx * dx + dy * dy), k = Math.min(1, d / 420);
    var ang = Math.atan2(py - (r.top + r.height / 2), px - (r.left + r.width / 2));
    set(-Math.cos(ang) * 4 * k, -Math.sin(ang) * 3 * k);
    root.classList.toggle('in-register', d === 0);
  }
  document.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse') return;
    px = e.clientX; py = e.clientY; if (!raf) raf = requestAnimationFrame(frame);
  }, { passive: true });
  name.addEventListener('click', function () { locked = !locked; root.classList.toggle('in-register', locked); set(locked ? 0 : 3, locked ? 0 : 2); });
})();
