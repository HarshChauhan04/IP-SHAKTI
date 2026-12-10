/* IP-SHAKTI Main Initialization (zero continuous RAF loops) */
(() => {
  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const footerMarquee = document.getElementById('footerMarquee');

  if (footerMarquee && !prefersReduced) {
    let ticking = false;
    window.addEventListener('mousemove', (e) => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(() => {
        const offset = ((e.clientX / window.innerWidth) - 0.5) * 28;
        footerMarquee.style.transform = `translate3d(${offset}px, 0, 0)`;
        ticking = false;
      });
    }, { passive: true });
  }
})();
