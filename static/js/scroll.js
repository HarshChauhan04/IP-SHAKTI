/* IP-SHAKTI Throttled Directional Marquee */
(() => {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const marquees = document.querySelectorAll('.marquee-content');
  if (!marquees.length) return;

  let lastScrollY = window.scrollY;
  let ticking = false;

  window.addEventListener('scroll', () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      const currentY = window.scrollY;
      const direction = currentY < lastScrollY ? 'reverse' : 'normal';
      lastScrollY = currentY;
      marquees.forEach((m) => {
        if (m.style.animationDirection !== direction) m.style.animationDirection = direction;
      });
      ticking = false;
    });
  }, { passive: true });
})();
