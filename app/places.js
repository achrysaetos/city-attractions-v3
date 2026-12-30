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
function scoreTag(p, long = false) {
  const r = p.r[0];
  if (!r) return '<span class="rating edit">' + ico('book', 15) + 'Guide pick</span>';
  const [source, rating, count] = r;
  const sign = r[5] ? '≈' : '';
  return (
    '<span title="' +
    esc(source + ' · ' + rating.toFixed(1) + ' out of 5 · ' + sign + fmt(count) + ' ratings') +
    '" class="rating">' +
    ico('star', 15) +
    rating.toFixed(1) +
    '<em> (' +
    sign +
    (long ? fmt(count) : compactCount(count)) +
    ')</em></span>'
  );
}
function symbol(p, cls = 'thumb') {
  return '<span class="' + cls + '" style="--cat:' + colors[p.c] + '">' + ico(p.c, 24) + '</span>';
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
  const band = { Essential: 'Essential', 'Two weeks': '2 weeks', 'Four weeks': '4 weeks', Optional: 'Optional' }[
    p.band
  ];
  const showBand = !opts.search || !filters.priority || filters.saved;
  const distanceText =
    opts.dist != null
      ? '<span class="dist">' + niceDistance(opts.dist) + '</span>'
      : showBand && band
        ? '<span class="shortlist">' + band + '</span>'
        : '';
  return (
    '<div class="row"><button type="button" class="open-place" data-open="' +
    p.i +
    '" aria-label="' +
    esc(p.n + ', ' + cats[p.c] + ', ' + p.z + ', ' + p.level) +
    '">' +
    symbol(p) +
    '<span class="copy"><span class="name">' +
    esc(p.n) +
    '</span>' +
    '<span class="meta">' +
    esc(singular[p.c]) +
    (p.z ? '<span class="sep">·</span>' + esc(p.z) : '') +
    '</span>' +
    '<span class="score-line">' +
    scoreTag(p) +
    (stop ? '<span class="dist">Included stop</span>' : distanceText) +
    '</span></span></button>' +
    heart(p) +
    '</div>'
  );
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
  const contrast = {
    name: (p, r) => p.n.localeCompare(r.n, 'en'),
    near: (p, r) => distance(V, p.xy) - distance(V, r.xy),
    me: (p, r) => distance(userPoint || V, p.xy) - distance(userPoint || V, r.xy),
    reviews: (p, r) => (r.r[0]?.[2] || 0) - (p.r[0]?.[2] || 0),
    stars: (p, r) => (r.r[0]?.[1] || 0) - (p.r[0]?.[1] || 0),
    rank: (p, r) => (term ? scores.get(p) - scores.get(r) : p.rank - r.rank),
  }[f.sort];
  rows.sort((a, b) => contrast(a, b) || a.rank - b.rank);
  return { rows, other };
}
function mapPlaces() {
  if (selected) return [...results, ...nearby(selected).filter((x) => !results.includes(x))];
  return results;
}
function nearby(p) {
  return cities[cityOf(p)].rows
    .filter((x) => x !== p && distance(x.xy, p.xy) < 2)
    .sort((a, b) => distance(a.xy, p.xy) - distance(b.xy, p.xy))
    .slice(0, 5);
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
  query.placeholder = limited ? 'Search' : filtered(f) ? 'Search this list' : 'Search ' + city.city;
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
  if (f.area && !selected) $('areaButton').hidden = false;
  $('priority').checked = f.priority;
  $('count').textContent = f.saved
    ? results.length + ' saved'
    : counts(results.length, f.priority ? 'Essential' : 'place');
  const sortTitle = f.q && f.sort === 'rank' ? 'Relevance' : sortTitles[f.sort];
  $('sorting').textContent = f.sort === 'reviews' ? 'Reviews' : sortTitle;
  const compact = { near: 'Center', me: 'Nearby', reviews: 'Reviews' };
  $('shortSort').textContent = f.q && f.sort === 'rank' ? 'Match' : compact[f.sort] || sortTitle;
  const sortName = 'Sort by, ' + sortTitle;
  $('sortButton').setAttribute('aria-label', sortName);
  $('sortButton').title = sortName;
  $('reset').hidden = !filtered(f) && !f.q && f.sort === 'rank';
  let html = results
    .map((p) =>
      rowHTML(p, {
        search: true,
        dist:
          f.sort === 'near' ? distance(p.xy, V) : f.sort === 'me' && userPoint ? distance(p.xy, userPoint) : null,
      })
    )
    .join('');
  if (!html) html = emptyResults();
  else if (r.other)
    html +=
      '<button class="foot-action" data-act="words">' +
      (f.wide ? 'Only exact phrases' : 'Show ' + r.other + ' more word matches') +
      '</button>';
  if (results.length && f.q && archiveMatches(f.q).length)
    html += '<button class="foot-action" data-act="lookup">Also in the research ' + ico('chev', 15) + '</button>';
  const y = top ? 0 : $('results').scrollTop;
  $('results').innerHTML = html;
  $('results').scrollTop = y;
  clearMapHover();
  scheduleMap();
}
function setFilters(change, refocus = false) {
  if (selected) closeDetail(true);
  Object.assign(filters, change);
  if ('area' in change) $('areaButton').hidden = !filters.area;
  updateResults();
  if (!filters.area && refocus && results.length) {
    if (results.length <= 5 || !results.some(inArea)) fitPlaces();
    else if (!filters.q && !filters.category && !filtered(filters)) cityCenter();
  }
}
function search(q) {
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
  if (selected) closeDetail(false);
  filters = defaultFilters();
  $('areaButton').hidden = true;
  searchBefore = null;
  updateResults();
  cityCenter();
}
function chooseCity(id, options = {}) {
  if (!cities[id]) return;
  dismiss();
  cityPicker.close();
  if (selected) closeDetail(false);
  if (code !== id) clearPosition();
  searchBefore = null;
  detailStack = [];
  code = id;
  city = cities[id];
  filters = { ...defaultFilters(), ...options };
  root.dataset.city = code;
  $('cityName').textContent = $('mCity').textContent = city.city;
  $('cityButton').setAttribute('aria-label', 'Switch city, ' + city.city);
  $('cityButton').classList.toggle('long', city.city.length > 9);
  $('skyline').innerHTML = skyline(code, 'hero');
  $('areaButton').hidden = true;
  setCollapsed(false);
  setSheet('half');
  indexCity(city);
  loadGeography();
  updateResults();
  updateSaveUI();
  document.title = city.city + ' · City Atlas';
  updateFragment(id);
}
function setPriority(priority) {
  if (searchBefore) {
    searchBefore.filters.priority = priority;
    searchBefore.scroll = 0;
  }
  setFilters({ priority }, true);
}
function setCategory(k) {
  if (selected) closeDetail(true);
  const next = k === filters.category ? '' : k;
  setFilters({ category: next }, true);
  if (mobile.matches && root.dataset.sheet === 'peek') setSheet('half');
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
    rows || '<p>We have no comparable public rating for this visit. It qualified through independent guides.</p>'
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
    Both: 'Both public reviews and independent recommendations cleared the selection thresholds.',
    Reviews: 'Public reviews cleared the selection thresholds. Guide support was insufficient on its own.',
    Editorial:
      'Independent recommendations cleared the selection thresholds. Public reviews alone were insufficient.',
  };
  const t =
    '<div class="reading"><h3>' +
    esc(p.n) +
    '</h3><p>' +
    method[p.e] +
    '</p><p>' +
    esc(p.j) +
    '</p><h3>Public reviews</h3>' +
    rateLine(p) +
    (p.rn ? '<p>' + esc(p.rn) + '</p>' : '') +
    '<h3>Guides and references</h3>' +
    (evidenceLines(p.s) || '<p>No individual guide citation is recorded for this place.</p>') +
    '<p class="fine">Ratings and guide coverage reflect the research snapshot. They can change. Place ID ' +
    esc(p.i) +
    '.</p></div>';
  showModal('evidence', 'Why it made the list', t);
}

function detailHTML(p) {
  const loc = p.l && norm(p.l) !== norm(p.n) ? '<div class="local">' + esc(p.l) + '</div>' : '';
  const alert = [p.notice, p.h, p.b].filter((x, i, xs) => x && xs.indexOf(x) === i && x !== 'None');
  const extra = p.within.length
    ? '<section><h3>Along the way</h3>' +
      p.within.map((x) => '<p class="waypoint">' + esc(x) + '</p>').join('') +
      '</section>'
    : '';
  const station = p.st
    ? '<p class="info-line">' +
      ico('train') +
      '<span>' +
      esc(p.st) +
      (p.di > 0 ? ' · ' + niceDistance(p.di / 1000) + ' in a straight line' : '') +
      '</span></p>'
    : '';
  const specific = p.pn && p.pn !== p.d ? '<p class="caption">' + esc(p.pn) + '</p>' : '';
  const info = [ext('Visitor information', p.v), ext('Advisory', p.u), ext('Pin source', p.pu)]
    .filter(Boolean)
    .join('');
  const closeBy = nearby(p);
  const local = p.d || p.l || p.n;
  const back = detailStack.length ? 'Back' : esc(city.city);
  const support = !p.r.length
    ? 'Why we picked it'
    : p.e === 'Both'
      ? 'Reviews & guides'
      : p.e === 'Editorial'
        ? 'Guides'
        : 'Reviews';
  return (
    '<div class="detail-bar"><button type="button" class="back" data-act="back" aria-label="' +
    (detailStack.length ? 'Back' : 'Back to ' + back) +
    '">' +
    ico('back') +
    ' <span>' +
    back +
    '</span></button>' +
    '<button type="button" class="place-tab" data-act="size"><span>' +
    esc(p.n) +
    '</span>' +
    ico('chevDown') +
    '</button>' +
    '<div class="inline"><button type="button" data-act="viewMap" class="circle detail-map" aria-label="Show map">' +
    ico('map', 18) +
    '</button><button type="button" data-act="share" class="circle" title="Share or copy" aria-label="Share or copy">' +
    ico('share', 18) +
    '</button>' +
    heart(p, 'circle') +
    '</div></div>' +
    '<div id="placeBody" class="scroll" tabindex="-1"><div class="detail-heading">' +
    '<div class="eyebrow" style="--cat:' +
    colors[p.c] +
    '">' +
    symbol(p, 'mini') +
    esc(cats[p.c]) +
    '<span>·</span>' +
    esc(p.z) +
    '</div>' +
    '<h2>' +
    esc(p.n) +
    '</h2>' +
    loc +
    '<button type="button" class="detail-score" data-act="evidence">' +
    scoreTag(p, true) +
    '<span class="sep">·</span>' +
    support +
    ico('chev', 13) +
    '</button></div>' +
    '<div class="action-row"><button class="primary" data-act="directions">' +
    ico('nav', 18) +
    ' Directions</button><button class="secondary" data-act="locate">' +
    ico('pin', 18) +
    ' Show on map</button></div>' +
    '<section class="opening"><p>' +
    esc(p.w) +
    '</p><p>' +
    esc(p.p) +
    '</p></section>' +
    (alert.length
      ? '<aside class="notice"><h4>' +
        ico('info', 17) +
        ' Before you go</h4>' +
        alert.map((x) => '<p>' + esc(x) + '</p>').join('') +
        '</aside>'
      : '') +
    extra +
    '<section><h3>Why we picked it</h3><div class="pills"><span>' +
    esc(p.level) +
    '</span>' +
    (p.level === 'Highly desirable' ? '<span>' + esc(p.two ? '2 and 4 weeks' : '4 weeks') + '</span>' : '') +
    '<span>#' +
    p.rank +
    ' in ' +
    esc(city.city) +
    '</span><span>#' +
    p.cr +
    ' in ' +
    esc(cats[p.c]) +
    '</span></div><p>' +
    esc(p.reason) +
    '</p></section>' +
    '<section><h3>Getting there</h3><button class="address" data-act="address" title="Copy address">' +
    ico('pin') +
    '<span>' +
    esc(local) +
    '</span>' +
    ico('copy', 17) +
    '</button>' +
    station +
    specific +
    '<div class="link-row">' +
    info +
    '</div></section>' +
    '<button class="detail-link" data-act="evidence">' +
    ico('book') +
    ' Ratings and sources ' +
    ico('chev', 16) +
    '</button>' +
    (closeBy.length
      ? '<section class="nearby"><h3>Nearby</h3><p class="caption">From the full city list, by straight-line distance.</p>' +
        closeBy.map((x) => rowHTML(x, { dist: distance(x.xy, p.xy) })).join('') +
        '</section>'
      : '') +
    '</div>'
  );
}
function openPlace(id, opts = {}) {
  const p = byId.get(id);
  if (!p) return;
  if (cityOf(p) !== code) chooseCity(cityOf(p));
  dismiss();
  cityPicker.close();
  clearMapHover();
  if (!selected) {
    beforeDetail = {
      scroll: $('results').scrollTop,
      view: viewState(),
      sheet: root.dataset.sheet,
      collapsed: root.classList.contains('collapsed'),
      hadArea: !$('areaButton').hidden,
      focus: document.activeElement,
    };
  } else if (selected !== p && opts.track !== false) {
    detailStack.push({ p: selected, top: $('placeBody').scrollTop, view: viewState(), sheet: root.dataset.sheet });
    if (detailStack.length > 30) detailStack.shift();
  }
  setCollapsed(false);
  selected = p;
  $('areaButton').hidden = true;
  $('browse').hidden = true;
  $('detail').innerHTML = detailHTML(p);
  $('detail').hidden = false;
  const oldSheet = root.dataset.sheet;
  setSheet(opts.sheet || (mobile.matches && oldSheet === 'full' && opts.fromList ? 'full' : 'half'));
  $('placeBody').scrollTop = opts.top || 0;
  if (!mobile.matches || oldSheet === 'full') $('placeBody').focus({ preventScroll: true });
  if (opts.view) animateTo(opts.view);
  else focusPlace(p);
  document.title = p.n + ' · ' + city.city + ' · City Atlas';
  updateFragment(id, opts.record !== false && opts.track !== false);
}
function stepBack() {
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
  if (last) openPlace(last.p.i, { track: false, view: last.view, top: last.top, sheet: last.sheet });
  else closeDetail(true);
  reopen?.();
}
function closeDetail(restore = true) {
  if (!selected) return;
  const prev = beforeDetail;
  selected = null;
  detailStack = [];
  beforeDetail = null;
  clearMapHover();
  $('detail').hidden = true;
  $('detail').replaceChildren();
  $('browse').hidden = false;
  setCollapsed(restore && !!prev?.collapsed);
  setSheet(restore && prev ? prev.sheet : 'half');
  $('areaButton').hidden = !(filters.area || prev?.hadArea);
  if (restore && prev) animateTo(prev.view);
  else scheduleMap();
  if (filters.saved || filters.sort === 'near' || filters.area) updateResults(false);
  if (prev) {
    $('results').scrollTop = prev.scroll;
    if (restore && prev.focus?.isConnected && prev.focus?.tagName === 'BUTTON')
      prev.focus.focus({ preventScroll: true });
  }
  document.title = city.city + ' · City Atlas';
  updateFragment(code);
}
function showGroup(list) {
  showModal('group', 'Places here', list.map((p) => rowHTML(p)).join(''));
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
    esc(p.pn) +
    '</p><div class="link-stack">' +
    local +
    ext('Directions in Apple Maps', apple, 'menu-link') +
    ext('Directions in Google Maps', google, 'menu-link') +
    ext('Look up place', p.gg, 'menu-link') +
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
  const text = [p.n, p.l !== p.n ? p.l : '', city.city, p.d, p.gg || p.m, sameLink].filter(Boolean).join('\n');
  showModal(
    'share',
    'Share place',
    '<div class="reading"><h3>' + esc(p.n) + '</h3><p>' + esc(p.d || p.z) + '</p></div><div id="shareMenu"></div>',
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
