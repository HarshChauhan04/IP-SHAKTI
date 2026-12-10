/* IP-SHAKTI Category Slider, Clarifying Questions & Classifier API */
(() => {
  const tabs = document.querySelectorAll('.category-tab-btn');
  const rangeInput = document.getElementById('categoryRangeSlider');
  const codeEl = document.getElementById('regimeCode');
  const titleEl = document.getElementById('regimeTitle');
  const badgeEl = document.getElementById('patentabilityBadge');
  const defEl = document.getElementById('regimeDefinition');
  const ipEl = document.getElementById('regimeIpPathway');
  const regEl = document.getElementById('regimeRegulatory');
  const askBtn = document.getElementById('testCategoryAskBtn');
  const classifyForm = document.getElementById('clarifyForm');
  const productDescInput = document.getElementById('productDescInput');
  const classifyResultNote = document.getElementById('classifyResultNote');

  if (!tabs.length || !codeEl) return;

  const ORDER = ['CLASSICAL', 'PROPRIETARY', 'NEW_DRUG', 'PHYTOPHARMACEUTICAL', 'AAHAR', 'COSMETIC'];
  const DATA = {
    CLASSICAL: {
      code: 'REGIME: CLASSICAL',
      title: 'Classical ASU Medicine',
      badge: 'NON-PATENTABLE // SEC 3(p)',
      badgeClass: 'badge-confidence low',
      def: 'Formulated strictly per authoritative texts listed in the First Schedule of the Drugs and Cosmetics Act, 1940 (Charaka Samhita, Sushruta Samhita, AFI).',
      ip: 'Barred from patenting under Patents Act 1970 Section 3(p) as traditional knowledge. Protected defensively via TKDL prior-art documentation.',
      reg: 'Licensed under Rule 158 (Form 24D/25D) by State Licensing Authority. Exempt from human clinical trials; commercial sourcing checks NBA rules.',
      q: 'Can a classical churna from a First Schedule text be patented?',
    },
    PROPRIETARY: {
      code: 'REGIME: PROPRIETARY',
      title: 'Proprietary ASU Medicine',
      badge: 'CONDITIONAL // SEC 3(e) CHECK',
      badgeClass: 'badge-confidence medium',
      def: 'Uses First Schedule ingredients in novel ratios, combinations, or modern dosage forms not explicitly described in classical texts (Section 3(h)).',
      ip: 'Mere admixtures fail Section 3(e) and known aggregations fail Section 3(p). Unexpected technical synergy requires NBA Form III approval (Sec 6).',
      reg: 'Licensed in Form 25D under Rule 158B with published literature, safety data, and acute toxicity validation.',
      q: 'What licensing rules apply to patent and proprietary Ayurvedic medicines under Rule 158B?',
    },
    NEW_DRUG: {
      code: 'REGIME: NEW_DRUG',
      title: 'Ayurvedic New Drug',
      badge: 'PATENTABLE // CLINICAL TRIALS',
      badgeClass: 'badge-confidence high',
      def: 'Novel molecular derivatives, parenteral routes, or modified botanical compounds outside classical ASU definitions.',
      ip: 'Eligible for product/process patents under Section 2(1)(j) if inventive. Must disclose biological source origin under Section 10(4)(d).',
      reg: 'Requires full Phase I-III clinical trials and CDSCO/DCGI approval under New Drugs and Clinical Trials Rules.',
      q: 'Is disclosure of geographical origin of biological material mandatory in Indian patent applications?',
    },
    PHYTOPHARMACEUTICAL: {
      code: 'REGIME: PHYTOPHARMACEUTICAL',
      title: 'Phytopharmaceutical Drug',
      badge: 'PATENTABLE EXTRACT // CDSCO',
      badgeClass: 'badge-confidence high',
      def: 'Purified, standardized botanical fraction containing at least four defined bioactive/phytochemical markers.',
      ip: 'Novel extraction methods and standardized bioactive fractions are patentable subject to Section 10(4)(d) origin disclosure and NBA Form III.',
      reg: 'Regulated by CDSCO with chromatographic fingerprinting, animal toxicology, and IND/NDA clinical dossier.',
      q: 'Is NBA approval under Section 6 mandatory before applying for any intellectual property right based on Indian biological resources?',
    },
    AAHAR: {
      code: 'REGIME: AYUSH AAHAR',
      title: 'Ayush Aahar Food Supplement',
      badge: 'FOOD REGIME // FSSAI-AYUSH',
      badgeClass: 'badge-confidence medium',
      def: 'Dietary foods prepared from recipes in First Schedule Ayurvedic texts for nutrition/health promotion (FSSAI Ayush Aahar Regulations 2022).',
      ip: 'Recipes are traditional knowledge (non-patentable); brands rely on Trade Marks and packaging design.',
      reg: 'Requires FSSAI Ayush Aahar registration, mandatory logo, and strict prohibition on disease-cure claims.',
      q: 'What is the regulatory scope of Food Safety and Standards Ayush Aahar Regulations 2022?',
    },
    COSMETIC: {
      code: 'REGIME: COSMETIC',
      title: 'Ayurvedic Cosmetic',
      badge: 'TRADEMARK / DESIGN',
      badgeClass: 'badge-confidence medium',
      def: 'Topical personal-care products (creams, hair oils, face washes) using approved herbal ingredients for cleansing or appearance.',
      ip: 'Traditional herbal blends are barred under Section 3(p); protection centers on Trade Marks Act Class 3 and industrial design.',
      reg: 'Licensed under Drugs & Cosmetics Rules for cosmetics with strict heavy-metal and microbial testing.',
      q: 'What is the definition of a geographical indication under Section 2(1)(e) and how do Trade Marks apply to Ayush brands?',
    },
  };

  function selectCategory(catKey) {
    const d = DATA[catKey];
    const idx = ORDER.indexOf(catKey);
    if (!d) return;

    tabs.forEach((t) => {
      const active = t.dataset.category === catKey;
      t.classList.toggle('active', active);
      t.setAttribute('aria-selected', active ? 'true' : 'false');
    });
    if (rangeInput && idx >= 0) rangeInput.value = String(idx);

    codeEl.textContent = d.code;
    titleEl.textContent = d.title;
    badgeEl.textContent = d.badge;
    badgeEl.className = d.badgeClass;
    defEl.textContent = d.def;
    ipEl.textContent = d.ip;
    regEl.textContent = d.reg;
    if (askBtn) askBtn.href = `/ask/?q=${encodeURIComponent(d.q)}`;
  }

  tabs.forEach((t) => t.addEventListener('click', () => selectCategory(t.dataset.category)));
  if (rangeInput) {
    rangeInput.addEventListener('input', () => selectCategory(ORDER[Number(rangeInput.value)]));
  }

  const tabList = Array.from(tabs);
  tabList.forEach((tab, index) => {
    tab.addEventListener('keydown', (e) => {
      if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return;
      e.preventDefault();
      let next = index;
      if (e.key === 'ArrowRight') next = (index + 1) % tabList.length;
      if (e.key === 'ArrowLeft') next = (index - 1 + tabList.length) % tabList.length;
      if (e.key === 'Home') next = 0;
      if (e.key === 'End') next = tabList.length - 1;
      tabList[next].focus();
      selectCategory(tabList[next].dataset.category);
    });
  });

  if (classifyForm && productDescInput) {
    classifyForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const query = productDescInput.value.trim();
      if (!query) return;
      const cookie = document.cookie.split('; ').find((r) => r.startsWith('csrftoken='));
      const csrf = cookie ? cookie.split('=')[1] : (document.querySelector('[name=csrfmiddlewaretoken]')?.value || '');
      const resp = await fetch('/api/classify/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
        body: JSON.stringify({ query }),
      });
      const res = await resp.json();
      if (res.category) {
        selectCategory(res.category);
        if (classifyResultNote) {
          classifyResultNote.textContent = `Classified as ${res.category} (${Math.round((res.confidence || 0.8) * 100)}% match): ${res.reason}`;
        }
      }
    });
  }
})();
