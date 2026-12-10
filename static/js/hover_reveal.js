/* IP-SHAKTI Library Hover & Keyboard Snippet Reveal */
(() => {
  const rows = document.querySelectorAll('.statute-row');
  if (!rows.length) return;

  rows.forEach((row) => {
    row.addEventListener('click', (e) => {
      if (e.target.closest('a')) return;
      row.classList.toggle('is-expanded');
    });
  });
})();
