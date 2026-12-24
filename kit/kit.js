/* ─────────────────────────────────────────────────────────────
   Social kit — runtime helpers. No dependencies.
   (The wordmark is inlined by build.py from the brand's wordmark file.)

   1. Slide isolation for export. A carousel file holds several .canvas
      blocks. With no hash they stack vertically for review; with #2 the
      body switches to export mode and only the second canvas renders,
      so a headless screenshot at 1080x1350 is pixel-exact. build.py
      drives this.

   2. Overflow check, read by build.py.
   ───────────────────────────────────────────────────────────── */

(function () {
  function applySlide() {
    var slides = document.querySelectorAll('.canvas');
    var n = parseInt((location.hash || '').replace('#', ''), 10);
    if (!n || n < 1 || n > slides.length) {
      document.body.classList.remove('export');
      slides.forEach(function (c) { c.hidden = false; });
      return;
    }
    document.body.classList.add('export');
    slides.forEach(function (c, i) { c.hidden = (i !== n - 1); });
  }

  applySlide();
  window.addEventListener('hashchange', applySlide);
})();

/* Overflow check, read by build.py: flags any text block that leaves its
   canvas or runs into the footer, chip or wordmark. */
document.fonts.ready.then(function () {
  var bad = [];
  document.querySelectorAll('.canvas').forEach(function (c, i) {
    var box = c.getBoundingClientRect();
    var t = c.querySelector('.content, .reel-text');
    if (parseFloat(getComputedStyle(c).marginTop)) bad.push(i + 1);  /* shifted canvas */
    if (!t || !box.height) return;
    var r = t.getBoundingClientRect(), reel = c.classList.contains('reel');
    var top = r.top - box.top, bottom = r.bottom - box.top;
    var floor = reel ? 1501 : (c.querySelector('.footer, .chip') ?
      c.querySelector('.footer, .chip').getBoundingClientRect().top - box.top - 24 : 1254);
    if (top < (reel ? 220 : 150) || bottom > floor || t.scrollWidth > t.clientWidth + 1) bad.push(i + 1);
  });
  document.body.setAttribute('data-overflow', bad.join(',') || 'none');
});
