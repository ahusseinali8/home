/* Progressive enhancement: every employer and article exists in the HTML. */
(() => {
  const results = document.querySelector('#firm-results');
  if (!results) return;
  const cards = [...results.querySelectorAll('[data-firm]')];
  const search = document.querySelector('#firm-search');
  const city = document.querySelector('#firm-city');
  const type = document.querySelector('#firm-type');
  const collection = document.querySelector('#firm-list');
  const savedOnly = document.querySelector('#saved-only');
  const status = document.querySelector('#shortlist-status');
  const storageKey = 'aness-career-shortlist-v1';
  const valid = new Set(cards.map(card => card.dataset.firm));
  let saved = new Set();
  let persistent = true;
  try {
    const previous = JSON.parse(localStorage.getItem(storageKey) || '[]');
    if (Array.isArray(previous)) saved = new Set(previous.filter(id => valid.has(id)));
  } catch { persistent = false; }
  const query = new URLSearchParams(location.search);
  const initialCity = query.get('city');
  if ([...city.options].some(option => option.value === initialCity)) city.value = initialCity;
  const initialList = query.get('list');
  if ([...collection.options].some(option => option.value === initialList)) collection.value = initialList;
  const update = () => {
    let visible = 0;
    const term = search.value.toLocaleLowerCase().trim();
    for (const card of cards) {
      const isSaved = saved.has(card.dataset.firm);
      const match = (!term || card.dataset.search.includes(term)) && (!city.value || (city.value === 'united-states' ? card.dataset.region.split(' ').includes('us') : card.dataset.city.split(' ').includes(city.value))) && (!type.value || card.dataset.type === type.value) && (!collection.value || card.dataset.collection.split(' ').includes(collection.value)) && (!savedOnly.checked || isSaved);
      card.hidden = !match;
      if (match) visible++;
      const button = card.querySelector('[data-save]');
      button.setAttribute('aria-pressed', String(isSaved));
      button.textContent = isSaved ? 'Saved' : 'Save';
      button.setAttribute('aria-label', `${isSaved ? 'Remove' : 'Save'} ${card.querySelector('h3').textContent}${isSaved ? ' from shortlist' : ''}`);
    }
    document.querySelector('#saved-count').textContent = `(${saved.size})`;
    document.querySelector('#firm-count').textContent = `${visible} ${visible === 1 ? 'employer' : 'employers'}`;
    document.querySelector('#empty-results').hidden = visible !== 0;
    status.textContent = persistent ? 'Saved firms stay in this browser. No account needed.' : 'Browser storage is unavailable. Your shortlist lasts for this page visit; export it before leaving.';
  };
  for (const control of [search, city, type, collection, savedOnly]) control.addEventListener('input', update);
  results.addEventListener('click', event => {
    const button = event.target.closest('[data-save]');
    if (!button) return;
    const id = button.dataset.save;
    if (saved.has(id)) saved.delete(id); else saved.add(id);
    try { localStorage.setItem(storageKey, JSON.stringify([...saved])); } catch { persistent = false; }
    update();
  });
  document.querySelector('#reset-filters').addEventListener('click', () => {
    search.value = ''; city.value = ''; type.value = ''; collection.value = ''; savedOnly.checked = false; update();
  });
  document.querySelector('#export-shortlist').addEventListener('click', () => {
    if (!saved.size) { status.textContent = 'Save at least one firm, then export your shortlist.'; return; }
    const quote = value => `"${String(value).replaceAll('"', '""')}"`;
    const rows = [['Firm', 'Cities', 'Business', 'Official careers URL', 'Role', 'Deadline', 'Status', 'Next action']];
    for (const card of cards.filter(card => saved.has(card.dataset.firm))) rows.push([card.querySelector('h3').textContent, [...card.querySelectorAll('.firm-cities span')].map(span => span.textContent).join('; '), card.dataset.type, card.querySelector('[data-outbound]').href, '', '', 'Research', 'Check current roles and eligibility']);
    const blob = new Blob(['\uFEFF' + rows.map(row => row.map(quote).join(',')).join('\r\n')], {type:'text/csv;charset=utf-8'});
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a'); anchor.href = url; anchor.download = 'finance-firm-shortlist.csv';
    document.body.append(anchor); anchor.click(); anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = `Exported ${saved.size} ${saved.size === 1 ? 'firm' : 'firms'}.`;
  });
  update();
})();
