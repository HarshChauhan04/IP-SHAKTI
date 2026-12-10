/* IP-SHAKTI Citation Pop-Up Modal */
(() => {
  const modal = document.getElementById('citationModal');
  const closeBtn = document.getElementById('modalCloseBtn');
  const titleEl = document.getElementById('modalCitationTitle');
  const regimeEl = document.getElementById('modalCitationRegime');
  const sectionEl = document.getElementById('modalCitationSection');
  const pageEl = document.getElementById('modalCitationPage');
  const datesEl = document.getElementById('modalCitationDates');
  const textEl = document.getElementById('modalCitationText');
  const sourceLinkEl = document.getElementById('modalCitationSourceLink');

  if (!modal || !closeBtn) return;
  let lastActive = null;

  function openCitation(data) {
    lastActive = document.activeElement;
    if (titleEl) titleEl.textContent = data.title || 'Statutory Provision';
    if (regimeEl) regimeEl.textContent = `REGIME: ${data.regime || 'STATUTE'}`;
    if (sectionEl) sectionEl.textContent = `SECTION: ${data.section || 'N/A'}`;
    if (pageEl) pageEl.textContent = `PAGE: ${data.page || 'N/A'}`;
    if (datesEl) datesEl.textContent = `EFFECTIVE: ${data.effective || 'ACTIVE'}`;
    if (textEl) textEl.textContent = data.text || 'No chunk text available.';
    if (sourceLinkEl) {
      sourceLinkEl.href = data.source || '#';
      sourceLinkEl.style.display = data.source ? 'inline-block' : 'none';
    }
    modal.classList.add('is-active');
    closeBtn.focus();
    document.body.style.overflow = 'hidden';
  }

  function closeCitation() {
    modal.classList.remove('is-active');
    document.body.style.overflow = '';
    if (lastActive && typeof lastActive.focus === 'function') lastActive.focus();
  }

  document.addEventListener('click', (e) => {
    const chip = e.target.closest('.citation-chip');
    if (!chip) return;
    e.preventDefault();
    openCitation({
      title: chip.dataset.title,
      regime: chip.dataset.regime,
      section: chip.dataset.section,
      page: chip.dataset.page,
      effective: chip.dataset.effective,
      text: chip.dataset.text,
      source: chip.dataset.source,
    });
  });

  closeBtn.addEventListener('click', (e) => { e.preventDefault(); closeCitation(); });
  modal.addEventListener('click', (e) => { if (e.target === modal) closeCitation(); });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.classList.contains('is-active')) closeCitation();
  });

  window.showCitationModal = openCitation;
})();
