/* IP-SHAKTI Pull-Down Menu */
(() => {
  const panel = document.getElementById('navPanel');
  const openBtn = document.getElementById('openNavBtn');
  const closeBtn = document.getElementById('closeNavBtn');
  if (!panel || !openBtn || !closeBtn) return;

  function openMenu() {
    panel.classList.add('is-open');
    openBtn.setAttribute('aria-expanded', 'true');
    closeBtn.focus();
    document.body.style.overflow = 'hidden';
  }

  function closeMenu() {
    panel.classList.remove('is-open');
    openBtn.setAttribute('aria-expanded', 'false');
    openBtn.focus();
    document.body.style.overflow = '';
  }

  openBtn.addEventListener('click', (e) => { e.preventDefault(); openMenu(); });
  closeBtn.addEventListener('click', (e) => { e.preventDefault(); closeMenu(); });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && panel.classList.contains('is-open')) closeMenu();
  });

  panel.querySelectorAll('.nav-link-card').forEach((link) => {
    link.addEventListener('click', closeMenu);
  });
})();
