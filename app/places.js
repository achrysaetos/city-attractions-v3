// The dialog resets only its own controls. Map categories and Best stay independent.
const menuDefaults = () => ({ stay: 'all', district: '', evidence: '', saved: false, area: false });
const defaultFilters = () => ({
  ...menuDefaults(),
  q: '',
  category: '',
  priority: false,
  sort: 'rank',
  wide: false,
});
let code = '',
  city = null,
  filters = defaultFilters(),
  results = [],
  selected = null,
  searchBefore = null,
  detailStack = [],
  beforeDetail = null;
const byId = new Map(),
  archiveById = new Map(),
  storageKey = 'travel.editorial';
const sortTitles = {
  rank: 'Ranked',
  stars: 'Rating',
  reviews: 'Most reviewed',
  name: 'A to Z',
  near: 'Map center',
  me: 'My location',
};
const searchFields = new Map();
const statFilter = {
  Both: 'Reviews and guides',
  Reviews: 'Reviews only',
  Editorial: 'Guides only',
  Public: 'All review picks',
  Guide: 'All guide picks',
  Robust: 'Survives loss of one guide',
  NoSample: 'No public rating',
  Added: 'New additions',
};
for (const [id, c] of Object.entries(cities)) {
  for (const p of c.rows) byId.set(p.i, p);
  for (const p of c.delta) archiveById.set(p.i, p);
}
// Index a city's search fields when it is first visited.
function indexCity(c) {
  if (searchFields.has(c.rows[0].i)) return;
  for (const p of c.rows) {
    const names = [p.n, p.l, p.i].map(norm).filter(Boolean),
      aliases = p.aliases.map(norm).filter(Boolean);
    const main = [
      ...names,
      norm(p.t),
      norm(p.z),
      norm(p.st),
      norm(p.d),
      norm(p.w),
      norm(p.p),
      norm(p.reason),
      norm(p.level),
      norm(p.notice),
      norm(cats[p.c]),
      ...p.f.map(norm),
    ];
    const extended = [...aliases, ...p.within.map(norm)];
    searchFields.set(p.i, { names, aliases, main, all: [...main, ...extended] });
  }
}
function loadLocal(key, otherwise) {
  try {
    const data = localStorage.getItem(key);
    return data ? JSON.parse(data) : otherwise;
  } catch {
    return otherwise;
  }
}
const oldSaves = loadLocal(storageKey, []);
const saved = new Set(Array.isArray(oldSaves) ? oldSaves.filter((x) => typeof x === 'string') : []);
const cityOf = (place) => place.i.slice(0, 2);
const citySaves = (id) => cities[id].rows.filter((p) => saved.has(p.i));
const compactCount = (value) =>
  new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: value > 9999 ? 0 : 1 }).format(
    value
  );
function heart(p, cls = 'save') {
  return (
    '<button type="button" class="' +
    cls +
    '" data-save="' +
    p.i +
    '" aria-label="' +
    esc((saved.has(p.i) ? 'Unsave ' : 'Save ') + p.n) +
    '" aria-pressed="' +
    saved.has(p.i) +
    '" title="' +
    (saved.has(p.i) ? 'Remove from saved' : 'Save place') +
    '">' +
    ico('heart', 21) +
    '</button>'
  );
}
function updateSaveUI(id) {
  const count = [...saved].filter((key) => byId.has(key)).length;
  for (const el of $$('[data-act="saved"]')) {
    el.classList.toggle('has-saves', count > 0);
    el.setAttribute('aria-label', 'Saved places' + (count ? ', ' + count : ''));
  }
  const item = byId.get(id);
  if (item)
    for (const el of $$('[data-save="' + id + '"]')) {
      const on = saved.has(id);
      el.setAttribute('aria-pressed', on);
      el.setAttribute('aria-label', (on ? 'Unsave ' : 'Save ') + item.n);
      el.title = on ? 'Remove from saved' : 'Save place';
      if (on) {
        el.classList.add('just-saved');
        setTimeout(() => el.classList.remove('just-saved'), 500);
      }
    }
}
function persistSaved() {
  try {
    localStorage.setItem(storageKey, JSON.stringify([...saved]));
    return true;
  } catch {
    return false;
  }
}
function toggleSave(id) {
  if (!byId.has(id)) return;
  const adding = !saved.has(id);
  if (adding) saved.add(id);
  else saved.delete(id);
  const stored = persistSaved();
  updateSaveUI(id);
  if (filters.saved) updateResults(false);
  else scheduleMap();
  if (activeModal === 'saved') savedDialog(true);
  announce(
    !stored
      ? 'Saved for this session only. Export to keep a copy.'
      : adding
        ? 'Saved to ' + cities[id.slice(0, 2)].city
        : 'Removed from saved',
    stored && !adding ? id : ''
  );
}
// Treat a lower-case subtitle as a description. Keep branch names and other
// proper nouns in the title so nearby places with similar names stay distinct.
const shortTitle = (p) => p.n.split(/ · (?=\p{Ll})/u)[0];
function preview(p) {
  const subtitle = p.n.slice(shortTitle(p).length + 3);
  if (subtitle) return subtitle[0].toUpperCase() + subtitle.slice(1);
  // Prefer the place description to comparative or logistical advice.
  // Keep the excerpt verbatim, letting the layout trim overlong sentences.
  const sentences = p.w.split(/(?<=[?!.])\s+(?=[A-Z0-9])/);
  const standalone = sentences.find(
    (sentence) =>
      sentence.length >= 22 &&
      sentence.length <= 102 &&
      !/^(It|This|That|There|They|Then|Its|Their|Also|I|If|Here|Use the|Check|Ask|Book|Arrive|Allow)\b/.test(
        sentence
      )
  );
  if (standalone) return standalone;
  if (p.t?.length >= 10 && sentences[0].length > 102) return p.t;
  return sentences[0] || p.t;
}
const bandNames = {
  Essential: 'Essentials',
  'Two weeks': 'More for two weeks',
  'Four weeks': 'More for four weeks',
  Optional: 'Optional',
};
const choiceNames = {
  Essential: 'Essential',
  'Two weeks': 'Two-week pick',
  'Four weeks': 'Four-week pick',
  Optional: 'Optional',
};
const ranked = () => filters.sort === 'rank' && !filters.q.trim();
const numbered = (p) => ranked() && p.c === filters.category;
const guideText = (p) => (p.guides?.length ? counts(p.guides.length, 'guide') : '');
const meta = (...parts) => parts.filter(Boolean).join('<span class="sep" aria-hidden="true">·</span>');
function scoreTag(p, long = false) {
  const r = p.r[0];
  if (!r) return '';
  const [source, rating, count] = r;
  const sign = r[5] ? '≈' : '';
  const label = source + ' · ' + rating.toFixed(1) + ' out of 5 · ' + sign + fmt(count) + ' ratings';
  return (
    '<span title="' +
    esc(label) +
    '" class="rating">' +
    ico('star', 13) +
    '<strong>' +
    rating.toFixed(1) +
    '</strong><em>(' +
    sign +
    (long ? fmt(count) : compactCount(count)) +
    ')</em></span>'
  );
}
function symbol(p, cls = 'thumb') {
  return '<span class="' + cls + '" style="' + categoryStyle(p.c) + '">' + ico(p.c, 18) + '</span>';
}
function rowHTML(p, opts = {}) {
  const q = filters.q.trim(),
    h = searchFields.get(p.i);
  const stop =
    opts.search &&
    q &&
    p.within.length &&
    !h.main.some((x) => x.includes(norm(q))) &&
    [...h.aliases, ...p.within.map(norm)].some((x) => x.includes(norm(q)));
  const position = opts.search && numbered(p) ? '<span class="rank">' + p.cr + '</span>' : symbol(p);
  const distanceText = opts.dist != null ? '<span class="dist">' + niceDistance(opts.dist) + '</span>' : '';
  const place = stop ? 'Included stop' : !opts.search || !ranked() ? choiceNames[p.band] : p.z;
  const current = !opts.search && selected === p;
  const blurb = p.notice || preview(p);
  return (
    '<div style="' +
    categoryStyle(p.c) +
    '" class="row' +
    (current ? ' current' : '') +
    '"><button type="button" class="open-place" data-open="' +
    p.i +
    '"' +
    (current ? ' aria-current="true"' : '') +
    ' aria-label="' +
    esc([p.n, cats[p.c], p.z, choiceNames[p.band], blurb].filter(Boolean).join(', ')) +
    '">' +
    position +
    '<span class="copy"><span class="name">' +
    esc(shortTitle(p)) +
    '</span>' +
    (p.notice ? '<span class="excerpt access">' + ico('info', 14) + ' ' : '<span class="excerpt">') +
    esc(blurb) +
    '</span><span class="score-line">' +
    meta(
      distanceText,
      scoreTag(p),
      guideText(p),
      place ? '<span class="district">' + esc(place) + '</span>' : ''
    ) +
    '</span></span></button>' +
    heart(p) +
    '</div>'
  );
}
function resultRows() {
  const sections = new Map();
  const origin = filters.sort === 'near' ? visibleCenter() : filters.sort === 'me' ? userPoint : null;
  if (ranked() && !filters.priority && filters.stay !== 'ess') {
    for (const p of results) sections.set(p.band, (sections.get(p.band) || 0) + 1);
  }
  return results
    .map((p, i) => {
      const heading =
        sections.has(p.band) && results[i - 1]?.band !== p.band
          ? '<h3 class="band">' + bandNames[p.band] + ' <span>' + sections.get(p.band) + '</span></h3>'
          : '';
      return heading + rowHTML(p, { search: true, dist: origin && distance(p.xy, origin) });
    })
    .join('');
}
function searchInfo(q) {
  if (!norm(q)) return null;
  return { phrase: norm(q), words: q.split(/\s+/).map(norm).filter(Boolean) };
}
function relevance(p, t) {
  const h = searchFields.get(p.i),
    q = t.phrase;
  if (h.names.includes(q)) return 0;
  if (h.names.some((x) => x.startsWith(q))) return 1;
  if (h.aliases.includes(q)) return 2;
  if (h.names.some((x) => x.includes(q))) return 3;
  if (h.aliases.some((x) => x.includes(q))) return 4;
  if (h.main.some((x) => x.includes(q)) || h.all.some((x) => x.includes(q))) return 5;
  return t.words.every((w) => h.all.some((x) => x.includes(w))) ? 6 : Infinity;
}
function evidenceMatches(p, k) {
  if (!k || p.e === k) return true;
  if (k === 'Added') return code === 'sh' ? p.priorAction === 'Added' : p.a === 'Added';
  if (k === 'Public') return p.e !== 'Editorial';
  if (k === 'Guide') return p.e !== 'Reviews';
  if (k === 'NoSample') return !p.r.length;
  return k === 'Robust' && p.e !== 'Reviews' && !p.weak.length;
}
function matching(f) {
  const term = searchInfo(f.q),
    scores = new Map();
  let rows = city.rows.filter(
    (p) =>
      isIn(p, f.stay) &&
      (!f.priority || isIn(p, 'ess')) &&
      (!f.category || p.c === f.category) &&
      (!f.district || p.z === f.district) &&
      (!f.saved || saved.has(p.i)) &&
      (!f.area || inArea(p)) &&
      evidenceMatches(p, f.evidence)
  );
  let other = 0;
  if (term) {
    rows = rows.filter((p) => {
      const rank = relevance(p, term);
      scores.set(p, rank);
      return rank !== Infinity;
    });
    if (term.words.length > 1 && rows.some((p) => scores.get(p) <= 4)) {
      other = rows.filter((p) => scores.get(p) === 6).length;
      if (!f.wide) rows = rows.filter((p) => scores.get(p) !== 6);
    }
  }
  const center = visibleCenter();
  const contrast = {
    name: (p, r) => p.n.localeCompare(r.n, 'en'),
    near: (p, r) => distance(center, p.xy) - distance(center, r.xy),
    me: (p, r) => distance(userPoint || center, p.xy) - distance(userPoint || center, r.xy),
    reviews: (p, r) => (r.r[0]?.[2] || 0) - (p.r[0]?.[2] || 0),
    stars: (p, r) => (r.r[0]?.[1] || 0) - (p.r[0]?.[1] || 0),
    rank: (p, r) => (term ? scores.get(p) - scores.get(r) : p.rank - r.rank),
  }[f.sort];
  rows.sort((a, b) => contrast(a, b) || a.rank - b.rank);
  return { rows, other };
}
function nearby(p) {
  return cities[cityOf(p)].rows
    .filter((x) => x !== p && distance(x.xy, p.xy) < 2)
    .sort((a, b) => distance(a.xy, p.xy) - distance(b.xy, p.xy));
}
function blank(icon, title, reason, extra = '') {
  return (
    '<div class="blank"><span class="blank-icon">' +
    ico(icon, 28) +
    '</span><h3>' +
    esc(title) +
    '</h3><p>' +
    esc(reason) +
    '</p>' +
    extra +
    '</div>'
  );
}
const menuFiltered = (f) => f.stay !== 'all' || f.district || f.area || f.saved || f.evidence;
const filtered = (f) => f.priority || f.category || menuFiltered(f);
function emptyResults() {
  if (filters.priority) {
    const n = matching({ ...filters, priority: false }).rows.length;
    if (n)
      return blank(
        'tune',
        'No Essentials match',
        'Uncheck Best to see more places with your current filters.',
        '<button class="secondary" data-act="clearPriority">Show ' + counts(n) + '</button>'
      );
  }
  const wider = matching({
    ...defaultFilters(),
    q: filters.q,
    wide: filters.wide,
    category: filters.category,
  }).rows;
  if (wider.length) {
    return blank(
      'tune',
      'No places match',
      'Try the full ' + city.city + ' list or change your filters.',
      '<button class="secondary" data-act="widen">Show ' + counts(wider.length) + '</button>'
    );
  }
  if (filters.q && filters.category) {
    const other = matching({ ...defaultFilters(), q: filters.q }).rows;
    if (other.length)
      return blank(
        'search',
        'No matches in ' + cats[filters.category],
        'Other categories have matching places.',
        '<button class="secondary" data-act="searchAll">Show ' + counts(other.length) + '</button>'
      );
  }
  if (filters.q && archiveMatches(filters.q).length)
    return blank(
      'book',
      'Found in the research',
      'We checked similar places outside the published list.',
      '<button class="secondary" data-act="lookup">See research</button>'
    );
  return blank(
    'search',
    'No places found',
    'Check the spelling, try another name or clear your filters.',
    '<button class="secondary" data-act="reset">Clear search and filters</button>'
  );
}
function updateResults(top = true) {
  const r = matching(filters);
  results = r.rows;
  const f = filters,
    query = $('query');
  if (query.value !== f.q) query.value = f.q;
  const limited = f.stay !== 'all';
  query.setAttribute('aria-label', 'Search places in ' + city.city);
  $$('[data-act=clearSearch]').forEach((el) => (el.hidden = !query.value));
  $('categories')
    .querySelectorAll('button')
    .forEach((el) => el.setAttribute('aria-pressed', el.dataset.category === f.category));
  const hasOptions = Boolean(menuFiltered(f));
  const tune = document.querySelector('.tune');
  tune.classList.toggle('on', hasOptions);
  tune.classList.toggle('limited', limited);
  $('tripLabel').textContent = limited ? periods[f.stay] : '';
  $('tripLabel').hidden = !limited;
  const filterName = limited
    ? 'Filters, trip length ' + periods[f.stay]
    : hasOptions
      ? 'Edit active filters'
      : 'Filters';
  tune.setAttribute('aria-label', filterName);
  tune.title = filterName;
  $('areaButton').innerHTML = f.area ? ico('x', 16) + ' Clear area' : ico('search', 16) + ' Search this area';
  $('areaButton').classList.toggle('on', f.area);
  if (f.area && !beforeDetail) $('areaButton').hidden = false;
  $('priority').checked = f.priority;
  $('count').textContent = f.saved
    ? results.length + ' saved'
    : counts(
        results.length,
        f.priority
          ? 'Essential'
          : f.category && f.category !== 'F'
            ? singular[f.category].toLowerCase()
            : 'place'
      );
  const sortTitle = f.q && f.sort === 'rank' ? 'Relevance' : sortTitles[f.sort];
  $('sorting').textContent = f.sort === 'reviews' ? 'Reviews' : sortTitle;
  const compact = { near: 'Center', me: 'Nearby', reviews: 'Reviews' };
  $('shortSort').textContent = f.q && f.sort === 'rank' ? 'Match' : compact[f.sort] || sortTitle;
  const sortName = 'Sort by, ' + sortTitle;
  $('sortButton').setAttribute('aria-label', sortName);
  $('sortButton').title = sortName;
  $('reset').hidden = !menuFiltered(f) && !f.priority && !f.q && f.sort === 'rank';
  let html = resultRows();
  if (!html) html = emptyResults();
  else if (r.other)
    html +=
      '<button class="foot-action" data-act="words">' +
      (f.wide ? 'Only exact phrases' : 'Show ' + r.other + ' more word matches') +
      '</button>';
  if (results.length && f.q && archiveMatches(f.q).length)
    html +=
      '<button class="foot-action" data-act="lookup">Also in the research ' + ico('chev', 15) + '</button>';
  const y = top ? 0 : $('results').scrollTop;
  $('results').innerHTML = html;
  $('results').scrollTop = y;
  clearMapHover();
  scheduleMap();
}
function setFilters(change, refocus = false) {
  walkUI.leave();
  closeDetail(true);
  if (root.classList.contains('collapsed')) setCollapsed(false);
  Object.assign(filters, change);
  if ('area' in change) $('areaButton').hidden = !filters.area;
  updateResults();
  if (!filters.area && refocus && results.length && !(walkUI.enabled() && 'category' in change)) {
    if (results.length <= 5 || !results.some(inArea)) fitPlaces();
    else if (!filters.q && !filters.category && !filtered(filters)) cityCenter();
  }
}
function search(q) {
  closeDetail(true);
  if (q.trim() && !filters.q.trim()) {
    searchBefore = { filters: { ...filters }, view: viewState(), scroll: $('results').scrollTop };
    if (filtered(filters)) filters = { ...filters, sort: 'rank' };
    else {
      filters = defaultFilters();
      $('areaButton').hidden = true;
    }
  }
  if (!q.trim() && searchBefore) {
    const old = searchBefore;
    searchBefore = null;
    filters = old.filters;
    updateResults();
    animateTo(old.view);
    $('results').scrollTop = old.scroll;
    $('areaButton').hidden = !filters.area;
    return;
  }
  setFilters({ q, wide: false }, true);
}
function reset() {
  closeDetail(false);
  filters = defaultFilters();
  $('areaButton').hidden = true;
  searchBefore = null;
  updateResults();
  cityCenter();
}
function chooseCity(id, options = {}, record = true) {
  if (!cities[id]) return;
  if (walkUI.active()) walkUI.close(false);
  dismiss();
  cityPicker.close();
  closeDetail(false);
  if (code !== id) clearPosition();
  searchBefore = null;
  detailStack = [];
  code = id;
  city = cities[id];
  filters = { ...defaultFilters(), ...options };
  root.dataset.city = code;
  walkUI.selectCity(code);
  $('walkButton').hidden = !walkUI.supports(code);
  $('cityName').textContent = city.city;
  $('cityButton').setAttribute('aria-label', 'Switch city, ' + city.city);
  $('cityButton').classList.toggle('long', city.city.length > 9);
  $('areaButton').hidden = true;
  setCollapsed(false);
  setSheet('half');
  indexCity(city);
  loadGeography();
  updateResults();
  updateSaveUI();
  document.title = city.city + ' · City Atlas';
  if (record) updateFragment(id);
}
function setPriority(priority) {
  if (searchBefore) {
    searchBefore.filters.priority = priority;
    searchBefore.scroll = 0;
  }
  setFilters({ priority }, true);
}
function setCategory(k) {
  const next = k === filters.category ? '' : k;
  if (walkUI.active()) {
    filters.category = next;
    updateResults();
    return;
  }
  setFilters({ category: next }, true);
  if (mobile.matches && root.dataset.sheet === 'peek' && !walkUI.enabled()) setSheet('half');
}
function rateLine(p) {
  const rows = p.r
    .map(
      ([host, stars, n, url, date, rounded]) =>
        '<div class="review"><div><strong>' +
        ico('star', 14) +
        ' ' +
        stars.toFixed(1) +
        '</strong> ' +
        (rounded ? '≈' : '') +
        fmt(n) +
        ' ratings</div>' +
        (ext(host, url) || esc(host)) +
        '<small>' +
        esc(date) +
        '</small></div>'
    )
    .join('');
  return (
    rows ||
    '<p>We have no comparable public rating for this visit. It qualified through independent guides.</p>'
  );
}
function evidenceLines(list) {
  const grades = { A: 'Primary', B: 'Supporting', C: 'Context', O: 'Practical', X: 'Mismatch' };
  return list
    .map(
      ([grade, publisher, year, assessment, url, passage, via, title]) =>
        '<div class="source"><strong>' +
        (ext(publisher, url) || esc(publisher)) +
        '</strong><small>' +
        esc([grades[grade], year, via ? 'via ' + via : ''].filter(Boolean).join(' · ')) +
        '</small><p>' +
        esc(assessment) +
        '</p>' +
        (title || passage
          ? '<details><summary>Source details</summary><p>' +
            esc(title) +
            '</p>' +
            (passage ? '<blockquote>' + esc(passage) + '</blockquote>' : '') +
            '</details>'
          : '') +
        '</div>'
    )
    .join('');
}
function evidenceDialog(p) {
  const method = {
    Both: 'Both public reviews and independent guides qualified this place.',
    Reviews: 'This place qualified on public reviews. Guide support alone was insufficient.',
    Editorial: 'This place qualified on independent guides. Public reviews alone were insufficient.',
  };
  const credits = new Set(p.guides || []);
  const guides = [...credits].map((i) => p.s[i]);
  const other = p.s.filter((_, i) => !credits.has(i));
  const content =
    '<div class="reading"><h3>' +
    esc(p.n) +
    '</h3><div class="pills"><span>' +
    esc(choiceNames[p.band]) +
    '</span><span>#' +
    p.rank +
    ' in ' +
    esc(city.city) +
    '</span><span>#' +
    p.cr +
    ' in ' +
    esc(cats[p.c]) +
    '</span></div><p>' +
    esc(p.reason) +
    '</p><p>' +
    method[p.e] +
    '</p>' +
    (guides.length
      ? '<h3>' + counts(guides.length, 'independent guide') + '</h3>' + evidenceLines(guides)
      : '') +
    '<h3>Public reviews</h3>' +
    rateLine(p) +
    (other.length
      ? '<details class="references"' +
        (guides.length ? '' : ' open') +
        '><summary>' +
        (guides.length ? 'Other references' : 'References') +
        ' (' +
        other.length +
        ')</summary>' +
        evidenceLines(other) +
        '</details>'
      : '') +
    (p.j || p.rn
      ? '<details class="references"><summary>Research notes</summary>' +
        [p.j, p.rn]
          .filter(Boolean)
          .map((note) => '<p>' + esc(note) + '</p>')
          .join('') +
        '</details>'
      : '') +
    '<p class="fine">Ratings and sources reflect the research snapshot. Each rating comes from one platform. Place ID ' +
    esc(p.i) +
    '.</p></div>';
  showModal('evidence', 'Why we picked it', content);
}
function stopDialog() {
  const entries = selected.within
    .map((item) => {
      const [name, ...rest] = item.split(' · ');
      // Some earlier visits have a paragraph instead of a separate stop name.
      if (!rest.length) return '<li><p>' + esc(item) + '</p></li>';
      return '<li><h3>' + esc(name) + '</h3>' + '<p>' + esc(rest.join(' · ')) + '</p>' + '</li>';
    })
    .join('');
  showModal(
    'stops',
    'Included in this visit',
    '<div class="reading"><p>' + esc(selected.n) + '</p><ul class="stops">' + entries + '</ul></div>'
  );
}
function nearbyDialog() {
  const p = selected;
  showModal(
    'nearby',
    'Nearby',
    '<p class="caption">Places within 2 km of ' +
      esc(shortTitle(p)) +
      ', by straight-line distance across the full city list.</p>' +
      nearby(p)
        .map((q) => rowHTML(q, { dist: distance(p.xy, q.xy) }))
        .join('')
  );
}
function nearSection(p) {
  const rows = nearby(p);
  if (!rows.length) return '';
  return (
    '<section class="nearby"><div class="near-head"><h3>Nearby</h3>' +
    (rows.length > 3 ? '<button data-act="nearby">See all ' + ico('chev', 14) + '</button>' : '') +
    '</div>' +
    rows
      .slice(0, 3)
      .map(
        (q) =>
          '<button class="open-place" data-open="' +
          q.i +
          '">' +
          symbol(q, 'mini') +
          '<span class="name">' +
          esc(shortTitle(q)) +
          '</span><span class="dist">' +
          niceDistance(distance(p.xy, q.xy)) +
          '</span>' +
          ico('chev', 14) +
          '</button>'
      )
      .join('') +
    '<p class="caption">Straight-line distances from this pin.</p></section>'
  );
}
function tipHeading(p) {
  if (p.c === 'A') {
    if (/^(walk|start at|begin at|head north|follow)\b/i.test(p.p)) return 'Walking route';
    if (/\b(dusk|morning|nightfall|afternoon|evening|sunset|sunrise)\b/i.test(p.p)) return 'When to go';
  }
  if (p.c === 'F' && /^(order|try|ask for|start with|go for)\b/i.test(p.p)) return 'What to order';
  if (p.c === 'R' && /^(follow|look for|enter|find|take the lift|use the entrance)\b/i.test(p.p))
    return 'Finding the store';
  if (p.c === 'E' && /\bferry\b/i.test(p.n) && /^(board|take|use|catch)\b/i.test(p.p))
    return 'Taking the ferry';
  return 'Before you go';
}
function detailLink(key, icon, title) {
  return (
    '<button class="detail-link" data-act="' +
    key +
    '">' +
    ico(icon, 19) +
    '<span>' +
    esc(title) +
    '</span>' +
    ico('chev', 15) +
    '</button>'
  );
}
function placeNavigation(back, closeLabel = 'Close place') {
  const label = esc(back || closeLabel);
  return '<button type="button" class="circle" data-act="' + (back ? 'back' : 'close') +
    '" aria-label="' + label + '" title="' + label + '">' + ico(back ? 'back' : 'x', 19) + '</button>';
}
function detailHTML(p) {
  const title = shortTitle(p);
  const stop = walkUI.stopInfo(p.i);
  const loc =
    p.l && norm(p.l) !== norm(title) && norm(p.l) !== norm(p.n)
      ? '<div class="local">' + esc(p.l) + '</div>'
      : '';
  const notes = [p.b, p.h].filter(
    (x, i, xs) => x && xs.indexOf(x) === i && x !== 'None' && x !== p.p && x !== p.notice
  );
  const station = p.st
    ? '<div class="info-line" title="Straight-line distance from the pin">' +
      ico('train', 18) +
      '<span>' +
      esc(p.st) +
      (p.di > 0 ? ' · ' + niceDistance(p.di / 1000) + ' away' : '') +
      '</span></div>'
    : '';
  const secondary = validURL(p.v)
    ? '<a class="secondary" href="' +
      esc(p.v) +
      '" target="_blank" rel="noopener noreferrer">' +
      ico('outgoing', 17) +
      ' Visitor info</a>'
    : '';
  const extra = p.within.length
    ? detailLink(
        'stops',
        'map',
        p.within.length === 1
          ? p.within[0].includes(' · ')
            ? p.within[0].split(' · ')[0]
            : 'Included in this visit'
          : counts(p.within.length, 'stop') + ' along the way'
      )
    : '';
  const byline = meta(
    '<strong>' + ico(p.c, 16) + esc(cats[p.c]) + '</strong>',
    '<span class="place-district" title="' +
      esc(p.z || city.city) +
      '">' +
      esc(p.z || city.city) +
      '</span><span class="place-city">' +
      esc(city.city) +
      '</span>'
  );
  const guide = guideText(p);
  const facts = meta(
    '<span class="desirability">' + esc(choiceNames[p.band]) + '</span>',
    scoreTag(p, true),
    guide && '<span class="guide-count">' + guide + ico('chev', 14) + '</span>'
  );
  const back = detailStack.length
    ? 'Back to ' + shortTitle(detailStack.at(-1).p)
    : beforeDetail?.back;
  return (
    '<div id="placeBody" class="scroll" tabindex="-1" aria-labelledby="placeName" style="' +
    categoryStyle(p.c) +
    '">' +
    '<div class="detail-bar">' + placeNavigation(back) + '<div class="eyebrow">' +
    byline +
    '</div><div class="inline">' +
    heart(p, 'circle') +
    '<button type="button" data-act="share" class="circle" title="Share or copy" aria-label="Share or copy">' +
    ico('share', 18) +
    '</button></div></div>' +
    '<div class="detail-heading"><h2 id="placeName">' +
    esc(title) +
    '</h2>' +
    loc +
    '<button type="button" class="detail-score" data-act="evidence" title="See ratings and sources">' +
    facts +
    '</button>' +
    (p.notice
      ? '<aside class="notice access">' + ico('info', 17) + '<span>' + esc(p.notice) + '</span></aside>'
      : '<p class="place-blurb">' + esc(preview(p)) + '</p>') +
    '</div>' +
    '<div class="action-row"><button class="primary" data-act="directions">' +
    ico('nav', 17) +
    ' Directions</button>' +
    (stop?.add || secondary) +
    '</div>' +
    '<button class="place-tab" data-act="size" aria-label="Place details"><span class="tab-label">Place details</span><span class="peek-title">' +
    esc(title) +
    '</span>' +
    ico('chevDown', 14) +
    '</button>' +
    '<div class="full-content">' +
    (stop?.where || '') +
    (walkUI.supports(cityOf(p)) ? walkUI.placeLink(p) : '') +
    '<section class="why"><h3>Why go</h3><p>' +
    esc(p.w) +
    '</p></section>' +
    '<section class="visit"><h3>' +
    tipHeading(p) +
    '</h3><p>' +
    esc(p.p) +
    '</p>' +
    notes
      .map((text) => '<aside class="notice">' + ico('info', 17) + '<span>' + esc(text) + '</span></aside>')
      .join('') +
    ext('Advisory', p.u, 'advisory') +
    '<div class="location"><button class="address" data-act="address" title="Copy ' +
    (p.d ? 'address' : 'place name') +
    '">' +
    ico('pin', 18) +
    '<span>' +
    esc(p.d || p.l || p.n) +
    '</span>' +
    ico('copy', 16) +
    '</button>' +
    station +
    '</div></section><section class="learn">' +
    (stop?.add ? ext('Visitor info', p.v, 'detail-link') : '') +
    extra +
    detailLink('evidence', 'book', 'Why we picked it') +
    '</section>' +
    nearSection(p) +
    '<button class="map-link" data-act="locate">' +
    ico('locate', 17) +
    ' Show on map</button></div></div>'
  );
}
// The main list, a shared pin's choices and a place all use the same frame.
// Keep the original list state until the last step back to it.
function openGuide(title) {
  if (!beforeDetail) {
    beforeDetail = {
      scroll: $('results').scrollTop,
      sheet: root.dataset.sheet,
      collapsed: root.classList.contains('collapsed'),
      hadArea: !$('areaButton').hidden,
      focus: document.activeElement,
    };
  }
  clearMapHover();
  cancelAnimationFrame(glide);
  zoomTarget = null;
  // A visible walk already has a safe side for the pin just tapped.
  if (!walkUI.inspecting() || root.classList.contains('collapsed')) root.classList.remove('pin-right');
  root.classList.add('has-place');
  setCollapsed(false);
  $('areaButton').hidden = true;
  $('browse').hidden = true;
  $('detail').setAttribute('aria-label', title);
  $('detail').hidden = false;
}
function positionGuide(pin, sheet, fromHeight) {
  // Only change sides if the guide would cover the tapped point.
  if (pin && !mobile.matches) {
    const card = $('guide').getBoundingClientRect();
    if (pin.x < V.w / 2 && (pin.x <= card.right + 23 || blocked(pin, mapObstacles(), 21)))
      root.classList.add('pin-right');
  }
  setSheet(sheet, fromHeight);
  if (
    pin && mobile.matches && sheet !== 'full' &&
    (shortScreen.matches || pin.y > viewBox().b - 22 || blocked(pin, mapObstacles(), 21))
  )
    setSheet('peek', fromHeight);
}
// A walk can itself have been opened from a place or a list of shared
// pins. Keep that guide intact while the walk borrows the place card.
function borrowGuide() {
  const previous = { selected, beforeDetail, detailStack, detail: $('detail') };
  previous.detail.replaceWith(previous.detail.cloneNode(false));
  selected = beforeDetail = null;
  detailStack = [];
  return () => {
    ({ selected, beforeDetail, detailStack } = previous);
    $('detail').replaceWith(previous.detail);
    $('browse').hidden = !!beforeDetail;
    root.classList.toggle('has-place', !!beforeDetail);
    for (const button of $$('#detail [data-save]')) {
      if (button.getAttribute('aria-pressed') !== String(saved.has(button.dataset.save)))
        updateSaveUI(button.dataset.save);
    }
  };
}
function presentPlace(p, opts, oldSheet, fromHeight) {
  selected = p;
  openGuide('Place details');
  beforeDetail.back = opts.back;
  beforeDetail.group = null;
  $('detail').innerHTML = detailHTML(p);
  positionGuide(
    opts.fromMap && screenXY(p.xy),
    opts.sheet || (mobile.matches && oldSheet === 'full' && opts.fromList ? 'full' : 'half'),
    fromHeight
  );
  $('placeBody').scrollTop = opts.top || 0;
  if (!mobile.matches || oldSheet === 'full') $('placeBody').focus({ preventScroll: true });
  document.title = p.n + ' · ' + city.city + ' · City Atlas';
}
function openPlace(id, opts = {}) {
  const p = byId.get(id);
  if (!p) return;
  walkUI.leave();
  if (cityOf(p) !== code) chooseCity(cityOf(p));
  dismiss();
  cityPicker.close();
  const oldSheet = root.dataset.sheet;
  const fromHeight = mobile.matches && (opts.fromMap || opts.fromList) ? $('panel').offsetHeight : 0;
  const replace = !!selected && opts.sibling;
  if (replace) {
    detailStack = [];
    beforeDetail.reopen = null;
  } else if (selected && selected !== p && opts.track !== false) {
    detailStack.push({
      p: selected,
      top: $('placeBody').scrollTop,
      sheet: oldSheet,
      fromMap: root.classList.contains('pin-right'),
    });
    if (detailStack.length > 30) detailStack.shift();
  }
  // A pin or a direct link is a selection. Only an explicit list choice
  // has a parent to go back to. Keep that distinction through Nearby.
  let back = beforeDetail?.back;
  if (!detailStack.length && opts.track !== false) {
    back = opts.fromList ? (beforeDetail?.group ? 'Back to places here' : 'Back to places') : '';
  }
  presentPlace(p, { ...opts, back }, oldSheet, fromHeight);
  if (!opts.fromMap) focusPlace(p);
  updateFragment(id, opts.record !== false && opts.track !== false, replace);
}
function dismissPlace() {
  // A map dismissal clears the selection without reopening a shared
  // pin or dialog. Consume a direct visit's history entry just once.
  if (detailStack.length) return closeDetail(true);
  if (beforeDetail) beforeDetail.reopen = null;
  stepBack();
}
function stepBack() {
  if (walkUI.inspecting()) return walkUI.back();
  if (!selected) return closeDetail();
  const parent = detailStack.at(-1)?.p.i || code;
  if (history.state?.visit === selected?.i && history.state?.parent === parent) {
    history.back();
    return;
  }
  restorePrevious();
}
function restorePrevious() {
  const last = detailStack.pop();
  const reopen = (last || beforeDetail)?.reopen;
  if (last) openPlace(last.p.i, { track: false, fromMap: last.fromMap, top: last.top, sheet: last.sheet });
  else closeDetail(true);
  reopen?.();
}
function closeDetail(restore = true) {
  if (!beforeDetail) return;
  const fromHeight = restore && mobile.matches ? $('panel').offsetHeight : 0;
  const prev = beforeDetail;
  selected = null;
  detailStack = [];
  beforeDetail = null;
  clearMapHover();
  $('detail').hidden = true;
  $('detail').replaceChildren();
  $('browse').hidden = false;
  root.classList.remove('has-place', 'pin-right');
  setCollapsed(restore && !!prev?.collapsed);
  setSheet(restore && prev ? prev.sheet : 'half', fromHeight);
  $('areaButton').hidden = !(filters.area || prev?.hadArea);
  scheduleMap();
  if (filters.saved || filters.sort === 'near' || filters.area) updateResults(false);
  if (prev) {
    $('results').scrollTop = prev.scroll;
    if (
      restore &&
      document.activeElement !== $('query') &&
      prev.focus?.isConnected &&
      prev.focus?.tagName === 'BUTTON'
    )
      prev.focus.focus({ preventScroll: true });
  }
  document.title = city.city + ' · City Atlas';
  updateFragment(code);
}
function showGroup(rows, top = 0, sheet = 'half', back = '', height = mobile.matches ? $('panel').offsetHeight : 0) {
  if (selected && !back) closeDetail();
  selected = null;
  openGuide('Places here');
  beforeDetail.group = rows;
  $('detail').innerHTML =
    '<div class="choice-heading">' + placeNavigation(back, 'Close places here') + '<h2>Places here</h2>' +
    '<button type="button" class="only-mobile" data-act="size" aria-label="Show places">' +
    ico('chevDown', 16) + '</button></div>' +
    '<div id="placeChoices" class="scroll" tabindex="-1" aria-label="Places here">' +
    rows.map((p) => rowHTML(p)).join('') +
    '</div>';
  positionGuide(screenXY(rows[0].xy), sheet, height);
  $('placeChoices').scrollTop = top;
  if (!mobile.matches) $('detail').querySelector('.choice-heading button').focus({ preventScroll: true });
}
function rememberGroup() {
  const rows = beforeDetail.group, top = $('placeChoices').scrollTop, sheet = root.dataset.sheet;
  return () => showGroup(rows, top, sheet);
}
function directions() {
  const p = selected;
  const name = p.l || p.n;
  const query = validURL(p.gg) ? new URL(p.gg).searchParams : null;
  const placeId = query?.get('query_place_id');
  const target = encodeURIComponent(query?.get('query') || name + ', ' + city.city);
  const apple = 'https://maps.apple.com/?daddr=' + target;
  const google =
    'https://www.google.com/maps/dir/?api=1&destination=' +
    target +
    (placeId ? '&destination_place_id=' + encodeURIComponent(placeId) : '');
  const local = p.m && p.m !== p.gg ? ext('Open in Amap', p.m, 'menu-link') : '';
  const t =
    '<div class="reading"><h3>' +
    esc(p.n) +
    '</h3><p>' +
    esc(p.d || name) +
    '</p><p class="caption">' +
    esc(p.pn && p.pn !== p.d ? p.pn : '') +
    '</p>' +
    (walkUI.supports(cityOf(p)) ? walkUI.placeLink(p) : '') +
    '<div class="link-stack">' +
    local +
    ext('Directions in Apple Maps', apple, 'menu-link') +
    ext('Directions in Google Maps', google, 'menu-link') +
    ext('Look up place', p.gg, 'menu-link') +
    ext('Pin source', p.pu, 'menu-link') +
    '</div><button class="detail-link" data-act="address">' +
    ico('copy') +
    ' Copy ' +
    (p.d ? 'address' : 'place name') +
    '</button><button class="detail-link" data-act="coords">' +
    ico('pin') +
    ' Copy pin coordinates</button><p class="fine">Directions open in another app and need a connection. Confirm the address, especially for entrances and meeting points.</p></div>';
  showModal('directions', 'Directions', t, { compact: true });
}
function sharePlace() {
  const p = selected;
  const sameLink = location.protocol.startsWith('http') ? location.href.split('#')[0] + '#' + p.i : '';
  const text = [p.n, p.l !== p.n ? p.l : '', city.city, p.d, p.gg || p.m, sameLink]
    .filter(Boolean)
    .join('\n');
  showModal(
    'share',
    'Share place',
    '<div class="reading"><h3>' +
      esc(p.n) +
      '</h3><p>' +
      esc(p.d || p.z) +
      '</p></div><div id="shareMenu"></div>',
    { compact: true }
  );
  const target = $('shareMenu');
  const add = (ic, title, fn) => {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = 'detail-link';
    el.innerHTML = ico(ic) + esc(title);
    el.onclick = fn;
    target.append(el);
  };
  if (navigator.share)
    add('share', 'Share…', async () => {
      try {
        await navigator.share({ title: p.n, text });
      } catch (err) {
        if (err.name !== 'AbortError') copyText(text);
      }
    });
  add('copy', 'Copy place and map link', () => copyText(text));
  if (p.gg || p.m) add('link', 'Copy map link', () => copyText(p.gg || p.m));
  if (sameLink) add('book', 'Copy atlas link', () => copyText(sameLink));
  if (p.l) add('copy', 'Copy local name', () => copyText(p.l));
  add('pin', 'Copy coordinates', () => copyText(p.y + ', ' + p.x));
}
async function copyText(value) {
  if (!value) return;
  const prior = $('modal').open;
  try {
    await navigator.clipboard.writeText(value);
  } catch {
    const input = document.createElement('textarea');
    input.value = value;
    input.style.cssText = 'position:fixed;top:0;left:-9999px';
    (prior ? $('modal') : document.body).append(input);
    input.select();
    let copied = false;
    try {
      copied = document.execCommand('copy');
    } catch {}
    input.remove();
    if (!copied) {
      showModal(
        'copy',
        'Select and copy',
        '<textarea readonly aria-label="Text to copy">' + esc(value) + '</textarea>',
        { compact: true }
      );
      $('sheet').querySelector('textarea').select();
      return;
    }
  }
  if (prior) dismiss();
  announce('Copied');
}
