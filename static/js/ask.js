/* IP-SHAKTI Calm Ask Controller */
(() => {
  const form = document.getElementById('askForm');
  const input = document.getElementById('questionInput');
  const submitBtn = document.getElementById('submitBtn');
  const responseContainer = document.getElementById('responseContainer');
  const categoryBadge = document.getElementById('responseCategoryBadge');
  const confidenceBadge = document.getElementById('responseConfidenceBadge');
  const answerPaper = document.getElementById('answerPaper');
  const answerText = document.getElementById('answerText');
  const abstentionNotice = document.getElementById('abstentionNotice');
  const abstentionReason = document.getElementById('abstentionReason');
  const citationsList = document.getElementById('citationsList');
  const tkdlText = document.getElementById('tkdlText');
  const absList = document.getElementById('absList');
  const jurBtn = document.getElementById('jurisdictionToggleBtn');
  const jurText = document.getElementById('currentJurisdictionText');
  const feedbackStatus = document.getElementById('feedbackStatus');

  if (!form || !input) return;

  let currentMessageId = null;
  let currentJurisdiction = 'IN';

  function getCsrfToken() {
    const cookie = document.cookie.split('; ').find((r) => r.startsWith('csrftoken='));
    if (cookie) return cookie.split('=')[1];
    const tokenEl = document.querySelector('[name=csrfmiddlewaretoken]');
    return tokenEl ? tokenEl.value : '';
  }

  function formatMarkdown(text) {
    return text
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*([^*]+)\*/g, '<em>$1</em>')
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\n\n/g, '</p><p>')
      .replace(/\n- /g, '<br>&bull; ')
      .replace(/\n/g, '<br>');
  }

  function renderCitations(citations) {
    if (!citationsList) return;
    if (!citations || !citations.length) {
      citationsList.innerHTML = '<span class="mono" style="font-size: var(--text-xs); color: var(--text-muted);">No citations used (abstention).</span>';
      return;
    }
    citationsList.innerHTML = citations.map((c, i) => `
      <button type="button" class="citation-sidebar-item" data-idx="${i}"
        style="text-align: left; width: 100%; background: var(--surface-subtle); border: 1px solid var(--border-light); border-left: 3px solid var(--accent-green); padding: 0.75rem; cursor: pointer;">
        <div style="display: flex; justify-content: space-between; gap: 0.5rem;">
          <span class="mono" style="font-size: var(--text-xs); color: var(--accent-green-dark); font-weight: 700;">[${c.index}] ${c.section_ref}</span>
          <span class="mono" style="font-size: var(--text-xs); color: var(--text-muted);">Score: ${c.score}</span>
        </div>
        <div style="font-size: var(--text-xs); color: var(--text-main); margin-top: 0.25rem;">${c.title} (p.${c.page})</div>
      </button>
    `).join('');

    citationsList.querySelectorAll('.citation-sidebar-item').forEach((btn) => {
      btn.addEventListener('click', () => {
        const c = citations[Number(btn.dataset.idx)];
        if (window.showCitationModal && c) {
          window.showCitationModal({
            title: c.title,
            regime: c.regime,
            section: c.section_ref,
            page: String(c.page),
            effective: `${c.effective_from} to ${c.effective_to}`,
            text: c.full_text,
            source: c.source_url,
          });
        }
      });
    });
  }

  async function performQuery(queryText) {
    if (!queryText.trim()) return;
    submitBtn.disabled = true;
    submitBtn.textContent = 'Analyzing...';
    responseContainer.style.display = 'flex';
    answerPaper.style.display = 'block';
    abstentionNotice.style.display = 'none';
    if (feedbackStatus) feedbackStatus.textContent = '';
    answerText.innerHTML = '<span class="mono" style="font-size: var(--text-sm); color: var(--text-muted);">Classifying regime &amp; retrieving chunks...</span>';

    try {
      const resp = await fetch('/api/ask/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
        body: JSON.stringify({ query: queryText, jurisdiction: currentJurisdiction }),
      });
      const data = await resp.json();
      currentMessageId = data.message_id;

      if (categoryBadge) categoryBadge.textContent = data.assumed_category || 'CLASSICAL';
      if (confidenceBadge) {
        confidenceBadge.textContent = `${data.confidence || 'LOW'} CONFIDENCE`;
        confidenceBadge.className = `badge-confidence ${(data.confidence || 'low').toLowerCase()}`;
      }

      if (data.is_abstained) {
        answerPaper.style.display = 'none';
        abstentionNotice.style.display = 'block';
        if (abstentionReason) abstentionReason.textContent = data.abstention_reason;
      } else {
        answerPaper.style.display = 'block';
        abstentionNotice.style.display = 'none';
        answerText.innerHTML = `<p>${formatMarkdown(data.answer || '')}</p>`;
      }

      renderCitations(data.citations || []);
      if (tkdlText && data.tkdl_info) tkdlText.textContent = data.tkdl_info.summary;
      if (absList && data.abs_checklist) {
        absList.innerHTML = data.abs_checklist.map((item) => `<li>&bull; ${item}</li>`).join('');
      }
    } catch {
      answerText.innerHTML = '<span style="color: var(--ink);">Unable to complete request. Please try again.</span>';
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = 'Analyze ->';
    }
  }

  if (jurBtn && jurText) {
    jurBtn.addEventListener('click', () => {
      currentJurisdiction = currentJurisdiction === 'IN' ? 'INTL' : 'IN';
      jurText.textContent = currentJurisdiction === 'IN' ? 'NATIONAL (INDIA)' : 'INTERNATIONAL (WIPO/PCT/EMA)';
      if (input.value.trim()) performQuery(input.value);
    });
  }

  document.querySelectorAll('.quick-sample-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      input.value = btn.dataset.query || '';
      performQuery(input.value);
    });
  });

  document.querySelectorAll('.feedback-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      if (!currentMessageId) return;
      const isAccurate = btn.dataset.accurate === 'true';
      await fetch('/api/feedback/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
        body: JSON.stringify({ message_id: currentMessageId, is_accurate: isAccurate }),
      });
      if (feedbackStatus) feedbackStatus.textContent = 'Feedback recorded.';
    });
  });

  form.addEventListener('submit', (e) => { e.preventDefault(); performQuery(input.value); });
  if (input.value.trim()) performQuery(input.value);
})();
