// Less frequent controls and research are kept behind one consistent sheet.
const dialog = $('modal');
const editionDate = cities.pa ? '30 December 2026' : '29 December 2026';
let activeModal = '',
  returnModal = null,
  filterDraft = null;
function showModal(id, title, content, opts = {}) {
  activeModal = id;
  returnModal = opts.back || null;
  dialog.className = opts.wide ? 'wide' : opts.compact ? 'compact' : '';
  $('heading').textContent = title;
  $('sheet').innerHTML = content;
  $('modalBack').hidden = !returnModal;
  $('modalFoot').hidden = !opts.footer;
  $('modalFoot').innerHTML = opts.footer || '';
  if (!dialog.open) dialog.showModal();
  $('sheet').scrollTop = 0;
  const focus = opts.focus ? $(opts.focus) : dialog.querySelector('[data-act="dismiss"]');
  focus?.focus({ preventScroll: true });
}
function dismiss() {
  if (dialog.open) dialog.close();
  if ($('announce').parentNode === dialog) root.append($('announce'));
  activeModal = '';
  returnModal = null;
  $('sheet').replaceChildren();
  $('modalFoot').replaceChildren();
}
function menuItem(icon, txt, act, description = '', color = 'var(--link)') {
  return (
    '<button class="menu-item" data-act="' +
    act +
    '"><span class="mini" style="--cat:' +
    color +
    '">' +
    ico(icon, 19) +
    '</span><span>' +
    esc(txt) +
    (description ? '<small>' + esc(description) + '</small>' : '') +
    '</span>' +
    ico('chev', 15) +
    '</button>'
  );
}
function menu() {
  const items = [
    menuItem('grid', 'Compare cities', 'compare', 'See all ' + Object.keys(cities).length + ' cities by trip length'),
    menuItem('changes', 'Selection history', 'changes', 'Additions, removals and research in ' + city.city),
    menuItem('book', 'About City Atlas', 'about', 'How places were chosen and ranked'),
    menuItem('layers', 'Map appearance', 'layers', 'Colors and labels'),
    cityPicker.active() ? '' : menuItem('nav', 'Map position', 'position', 'My location or city center'),
    menuItem('download', 'Export places', 'export', 'CSV of the current list or your saved places'),
    menuItem('heart', 'Manage saved places', 'backup', 'Back up or import favorites', 'var(--heart)'),
  ];
  showModal(
    'menu',
    'City Atlas',
    '<div class="menu">' + items.join('') + '</div><p class="fine">' +
      (typeof openPublishedAtlas === 'function' ? 'Web' : 'Offline') + ' edition · ' + editionDate + '</p>',
    { compact: true }
  );
}
function choice(k, title, sub, active, action) {
  return (
    '<button class="choice" ' +
    action +
    '="' +
    esc(k) +
    '" aria-pressed="' +
    active +
    '"><span>' +
    esc(title) +
    (sub ? '<small>' + esc(sub) + '</small>' : '') +
    '</span>' +
    (active ? ico('check', 19) : '') +
    '</button>'
  );
}
function sortDialog() {
  const detail = {
    rank: 'Our picks for a two- to four-week visit',
    stars: 'Highest rating on the leading platform',
    reviews: 'Largest review sample first',
    near: 'Distance from the center of the map',
    me: userPoint ? 'Distance from your last location' : 'Use your location once to find nearby places',
    name: 'By place name',
  };
  const rows = Object.entries(sortTitles)
    .map(([id, title]) =>
      choice(
        id,
        id === 'rank' && filters.q ? 'Relevance' : title,
        id === 'rank' && filters.q ? 'Closest matches first' : detail[id],
        filters.sort === id,
        'data-sort'
      )
    )
    .join('');
  showModal('sort', 'Sort by', rows, { compact: true });
}
function selectField(label, k, options, value) {
  return (
    '<label class="select-row"><span>' +
    esc(label) +
    '</span><span class="picker"><select data-filter="' +
    k +
    '">' +
    Object.entries(options)
      .map(
        ([key, v]) =>
          '<option value="' + esc(key) + '" ' + (value === key ? 'selected' : '') + '>' + esc(v) + '</option>'
      )
      .join('') +
    '</select>' +
    ico('chevDown', 15) +
    '</span></label>'
  );
}
function filterDialog(f = filters) {
  filterDraft = { ...f };
  const places = [...new Set(city.rows.map((p) => p.z).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  const evidence = { ...statFilter };
  if (code === 'sh') evidence.Added = 'Earlier additions';
  const field = (label, k, options) => selectField(label, k, options, f[k]);
  const controls =
    '<div class="filters">' +
    field('Trip length', 'stay', { all: 'All', two: periods.two, four: periods.four }) +
    field('District', 'district', { '': 'All districts', ...Object.fromEntries(places.map((v) => [v, v])) }) +
    field('Evidence', 'evidence', { '': 'All evidence', ...evidence }) +
    '<label class="select-row">Saved only<input type="checkbox" class="switch" data-filter="saved" ' +
    (f.saved ? 'checked' : '') +
    '></label>' +
    '<label class="select-row">Visible map area only<input type="checkbox" class="switch" data-filter="area" ' +
    (f.area ? 'checked' : '') +
    '></label></div>';
  showModal('filter', 'Filters', controls, {
    footer:
      '<button class="txt" data-act="clearDraft">Reset</button><button class="primary" id="applyFilters" data-act="apply"></button>',
  });
  syncDraft();
}
function syncDraft() {
  const n = matching(filterDraft).rows.length;
  $('applyFilters').textContent = n ? 'Show ' + counts(n) : 'No matches';
  $('applyFilters').disabled = n === 0;
}
function savedDialog(keep = false) {
  const offset = keep ? $('sheet').scrollTop : 0;
  const cityOrder = [code, ...Object.keys(cities).filter((k) => k !== code)];
  const n = cityOrder.reduce((total, k) => total + citySaves(k).length, 0);
  let content = cityOrder
    .map((c) => {
      const rows = citySaves(c);
      if (!rows.length) return '';
      return (
        '<section class="saved-group"><h3>' +
        esc(cities[c].city) +
        ' <small>' +
        rows.length +
        '</small><button class="txt" data-saved-city="' +
        c +
        '">' +
        ico('map', 16) +
        ' On map</button></h3>' +
        rows.map((p) => rowHTML(p)).join('') +
        '</section>'
      );
    })
    .join('');
  if (!n)
    content = blank(
      'heart',
      'Save your favorites',
      'Tap a heart beside any place. Your picks will appear here, grouped by city.',
      '<button class="secondary" data-act="dismiss">' +
        (cityPicker.active() ? 'Back to cities' : 'Explore ' + esc(city.city)) +
        '</button>'
    );
  showModal('saved', 'Saved places', content, {
    footer:
      '<button class="txt" data-act="backup">' +
      ico('download', 18) +
      ' Manage saved places</button>' +
      (n ? '<button class="primary" data-act="exportSaved">Export CSV</button>' : ''),
  });
  $('sheet').scrollTop = offset;
}
function layerDialog(back) {
  const choices = [
    ['auto', 'System'],
    ['sun', 'Light'],
    ['moon', 'Dark'],
  ]
    .map(
      ([k, t]) =>
        '<button data-theme-option="' +
        k +
        '" aria-pressed="' +
        (k === settings.theme) +
        '">' +
        ico(k, 17) +
        t +
        '</button>'
    )
    .join('');
  const labels = [
    ['all', 'Standard', 'Places, neighborhoods and streets'],
    ['quiet', 'Simple', 'Fewer labels and a quieter map'],
    ['none', 'Pins only', 'Hide all map text'],
  ]
    .map(([k, t, sub]) => choice(k, t, sub, k === settings.labels, 'data-labels'))
    .join('');
  showModal(
    'layers',
    'Map appearance',
    '<div class="skin"><h3>Appearance</h3><div class="segments">' +
      choices +
      '</div><h3>City map labels</h3>' +
      labels +
      '</div>',
    { compact: true, back }
  );
}
function comparison(category = '', mode = 'trip', fromPicker = activeModal === 'compareVisible') {
  const cols =
    mode === 'trip'
      ? ['essential', 'two_weeks', 'four_weeks', 'total']
      : ['previous', 'added', 'removed', 'total'];
  const header = mode === 'trip' ? ['Top', '2 wk', '4 wk', 'All'] : ['Before', 'Added', 'Cut', 'Now'];
  const sums = cols.map(() => 0);
  const compared = fromPicker ? cityPicker.visibleCities() : Object.entries(cities);
  const rows = compared
    .map(([k, v]) => {
      const vals = Object.values(v.balance).filter((t) => !category || t.category === cats[category]);
      return (
        '<tr><th>' +
        esc(v.city) +
        '</th>' +
        cols
          .map((col, i) => {
            const n = vals.reduce((sum, f) => sum + f[col], 0);
            sums[i] += n;
            const stay = mode === 'trip' ? ['ess', 'two', 'four', 'all'][i] : 'all';
            return (
              '<td>' +
              (mode === 'trip' || i === 3
                ? '<button data-jump="' +
                  k +
                  '" data-cut="' +
                  stay +
                  '" data-filter-cat="' +
                  category +
                  '" aria-label="' +
                  esc(v.city + ' · ' + periods[stay] + ' · ' + n) +
                  '">' +
                  n +
                  '</button>'
                : n) +
              '</td>'
            );
          })
          .join('') +
        '</tr>'
      );
    })
    .join('');
  const t =
    '<div class="segments">' +
    ['trip', 'changes']
      .map(
        (v) =>
          '<button data-compare="' +
          v +
          '" aria-pressed="' +
          (v === mode) +
          '">' +
          (v === 'trip' ? 'Trip length' : 'Changes') +
          '</button>'
      )
      .join('') +
    '</div>' +
    selectField('Category', 'compareCat', { '': 'All categories', ...cats }, category) +
    '<table class="matrix"><thead><tr><th>City</th>' +
    header.map((s) => '<th>' + s + '</th>').join('') +
    '</tr></thead><tbody>' +
    rows +
    '</tbody><tfoot><tr><th>Total</th>' +
    sums.map((n) => '<td>' + fmt(n) + '</td>').join('') +
    '</tr></tfoot></table>' +
    '<p class="fine">' +
    (mode === 'trip'
      ? 'Top includes just the Essentials. Select a number to open that list. The two-week and four-week selections are cumulative.'
      : 'Each city’s most recent review. Shanghai uses 214 as its starting point. Category transfers are excluded from additions and cuts. Choose a number in the last column to explore.') +
    '</p>';
  if (fromPicker) {
    showModal('compareVisible', 'Compare cities', t);
  } else {
    const breakdownLink =
      '<button class="detail-link" data-act="balance">' +
      ico('grid') +
      ' Breakdown for ' +
      esc(city.city) +
      ico('chev', 16) +
      '</button>';
    showModal('compare', 'Compare cities', t + breakdownLink, { back: menu });
  }
}
function breakdown() {
  const fields = ['essential', 'two_weeks', 'four_weeks', 'total'];
  const rows = Object.entries(cats)
    .map(([key, name]) => {
      const a = city.balance[name];
      return (
        '<tr><th>' +
        esc(name) +
        '</th>' +
        fields
          .map(
            (col, i) =>
              '<td><button data-jump="' +
              code +
              '" data-filter-cat="' +
              key +
              '" data-cut="' +
              Object.keys(periods)[i] +
              '">' +
              a[col] +
              '</button></td>'
          )
          .join('') +
        '</tr>'
      );
    })
    .join('');
  const priority = Object.values(city.balance).reduce((x, a) => x + a.highly_desirable, 0);
  showModal(
    'balance',
    city.city + ' by category',
    '<table class="matrix"><thead><tr><th>Category</th><th>Top</th><th>2 wk</th><th>4 wk</th><th>All</th></tr></thead><tbody>' +
      rows +
      '</tbody></table><div class="reading"><p>Top shows the Essentials. Select a number to open the list. Longer lists include all earlier choices.</p><p>' +
      counts(city.rows.filter((p) => p.level === 'Essential').length) +
      ' are Essential, ' +
      priority +
      ' are Highly desirable and ' +
      city.rows.filter((p) => p.level === 'Optional').length +
      ' are Optional.</p></div><button class="detail-link" data-act="changes">' +
      ico('changes') +
      ' Selection history ' +
      ico('chev', 16) +
      '</button>',
    { back: () => comparison() }
  );
}
function archiveMatches(q) {
  const words = searchInfo(q)?.words || [];
  return city.delta.filter((p) => {
    const names = [p.n, p.i, p.local, p.district, ...(p.aliases || [])].map(norm);
    return words.every((w) => names.some((n) => n.includes(w)));
  });
}
function logDialog(q = '', tab = 'changes', back = menu, category = '') {
  const a = city.summary;
  const mode = {
    changes: 'Latest changes',
    removed: 'Removed',
    added: 'Added or moved',
    kept: 'Kept',
    other: 'Other cases',
  };
  if (code === 'sh') {
    delete mode.added;
    mode.prior = 'Earlier additions';
  }
  const options = (list, value) =>
    Object.entries(list)
      .map(
        ([k, name]) =>
          '<option value="' + esc(k) + '" ' + (k === value ? 'selected' : '') + '>' + esc(name) + '</option>'
      )
      .join('');
  const content =
    '<label class="search">' +
    ico('search') +
    '<input aria-label="Search research" id="archiveQ" type="search" placeholder="Search the research" value="' +
    esc(q) +
    '"></label>' +
    '<div class="history-filters"><select id="decision" aria-label="Decision">' +
    options(mode, tab) +
    '</select>' +
    '<select id="archiveCat" aria-label="Category">' +
    options({ '': 'All categories', ...cats }, category) +
    '</select></div>' +
    '<p class="fine">' +
    a.previous +
    ' before · ' +
    a.additions +
    ' added · ' +
    a.retired +
    ' removed · ' +
    a.visits +
    ' now. Removal means a place lost its separate entry. It may still be open.</p>' +
    '<div id="archiveRows"></div>';
  showModal('changes', city.city + ' history', content, { back });
  $('archiveQ').oninput = updateLog;
  $('decision').onchange = updateLog;
  $('archiveCat').onchange = updateLog;
  updateLog();
}
function updateLog() {
  const q = $('archiveQ').value,
    tab = $('decision').value,
    category = $('archiveCat').value;
  const site = ['changes', 'removed', 'other'].includes(tab)
    ? archiveMatches(q).filter(
        (p) => (!category || p.c === cats[category]) && (tab === 'other' ? p.s !== 'Removed' : p.s === 'Removed')
      )
    : [];
  const term = searchInfo(q);
  const included = city.rows.filter((p) => {
    if ((category && category !== p.c) || (term && relevance(p, term) === Infinity)) return false;
    if (tab === 'prior') return p.priorAction === 'Added';
    if (tab === 'kept') return p.a === 'Kept';
    return ['changes', 'added'].includes(tab) && ['Added', 'Updated'].includes(p.a);
  });
  let content = included
    .map(
      (p) =>
        '<button class="detail-link" data-open="' +
        p.i +
        '"><span class="change-status">' +
        (tab === 'prior' ? 'Earlier' : p.a === 'Updated' ? 'Moved' : esc(p.a)) +
        '</span> ' +
        esc(p.n) +
        ico('chev', 16) +
        '</button>'
    )
    .join('');
  content += site
    .map(
      (p) =>
        '<details class="history" data-id="' +
        esc(p.i) +
        '"><summary><b>' +
        esc(p.n) +
        '</b><small>' +
        esc(p.c) +
        ' · ' +
        esc(p.s) +
        '</small></summary><div class="reading"></div></details>'
    )
    .join('');
  $('archiveRows').innerHTML =
    content || '<p class="fine">No matching decisions here. Try a different decision, category or name.</p>';
  for (const el of $$('#archiveRows details'))
    el.ontoggle = () => {
      if (!el.open || el.dataset.ready) return;
      const a = archiveById.get(el.dataset.id),
        parent = byId.get(a.to);
      const parts = [a.local, a.intro, a.d, a.why]
        .filter((s, i, x) => s && x.indexOf(s) === i)
        .map((x) => '<p>' + esc(x) + '</p>')
        .join('');
      el.querySelector('.reading').innerHTML =
        parts +
        (parent
          ? '<button class="txt" data-open="' + parent.i + '">See ' + esc(parent.n) + ico('chev', 14) + '</button>'
          : '') +
        (a.r?.length ? rateLine(a) : '') +
        (a.refs?.length ? evidenceLines(a.refs) : '') +
        '<p class="fine">' +
        esc(a.i) +
        '</p>';
      el.dataset.ready = '1';
    };
}

// Preserve the research or saved list that led to a visit, including scroll.
function rememberDialog() {
  if (!dialog.open) return null;
  const scroll = $('sheet').scrollTop;
  let reopen;
  if (activeModal === 'saved') reopen = () => savedDialog();
  if (activeModal === 'changes') {
    const options = [$('archiveQ').value, $('decision').value, returnModal, $('archiveCat').value];
    const expanded = $$('#archiveRows details[open]').map((el) => el.dataset.id);
    reopen = () => {
      logDialog(...options);
      for (const el of $$('#archiveRows details'))
        if (expanded.includes(el.dataset.id)) {
          el.open = true;
          el.ontoggle();
        }
    };
  }
  if (activeModal === 'nearby') reopen = nearbyDialog;
  if (activeModal === 'about') {
    const name = $('publisher')?.value;
    reopen = () => {
      about();
      if (name && $('publisher')) {
        $('publisher').closest('details').open = true;
        $('publisher').value = name;
        $('publisher').onchange();
      }
    };
  }
  if (reopen)
    return () => {
      reopen();
      $('sheet').scrollTop = scroll;
    };
}
function about() {
  const districtSource = districtSources[code];
  const coverage = {
    pa: 'Paris covers the 20 arrondissements, including the Bois de Boulogne and Bois de Vincennes. Versailles and Saint-Ouen are outside the guide.',
    rm: 'Rome covers Roma Capitale including Ostia. The guide also includes Vatican City. Tivoli and Fiumicino are outside the guide.',
    lo: 'London covers all 32 boroughs and the City of London. Windsor and Watford are outside the guide.',
    bc: 'Barcelona covers the city’s ten districts, including Montjuïc and the waterfront. Montserrat and Sitges are separate excursions.',
    am: 'Amsterdam follows the municipality, including Noord, Zuidoost and Weesp. Haarlem, Zaanse Schans and Keukenhof are outside the guide.',
    cp: 'Copenhagen includes Frederiksberg, the municipality surrounded by the city. Louisiana Museum of Modern Art is a separate trip to Humlebæk.',
    zh: 'Covers the city’s twelve districts and its lakeshore. Kilchberg and the summit of Uetliberg are outside the guide.',
  }[code];
  const rows = city.rows,
    guide = rows.filter((p) => p.e === 'Editorial');
  const originNames = [...new Set(rows.flatMap((p) => p.weak))].sort();
  const headers = [
    ['All', 'Every selected place, including seasonal and specialist options.'],
    ['Essentials', 'The places most worth protecting on a short trip.'],
    ['2 weeks', 'Essentials plus the strongest choices for a busy fortnight.'],
    ['4 weeks', 'More depth, with the two-week picks included.'],
  ];
  const all = Object.values(cities).flatMap((c) => c.rows);
  const groups = [
    ['Both', 'Both'],
    ['Guides', 'Editorial'],
    ['Reviews', 'Reviews'],
  ];
  const t =
    '<div class="reading"><div class="brand"><span class="brand-mark">' +
    ico('compass', 26) +
    '</span>City Atlas</div><p>' +
    counts(all.length) +
    ' in ' +
    Object.keys(cities).length +
    ' cities. Each city opens with every place. Check <b>Best</b> to see only the Essentials, or choose <b>Filters → Trip length</b> for a two- or four-week list. Choose the city name to open the globe. Tap a pin, browse by region or search for a city or country. <b>Compare</b> shows trip lists for the matching cities. Use the categories on the map to narrow your choices. Tap a place for tips, practical details and sources.</p>' +
    headers.map(([k, v]) => '<p><b>' + k + '</b> &nbsp;' + v + '</p>').join('') +
    '<h3>How the list was chosen</h3><p>We looked for places that reward a traveler’s limited time. Each one competes with similar options for the same walk, meal or evening. The aim is a distinct reason to go. There is no quota per category.</p>' +
    '<p>Places must pass the public review test, the independent guide test or both. These checks measure the evidence we recorded. They cannot prove coverage is complete.</p>' +
    '<table class="matrix"><thead><tr><th>Evidence</th><th>' +
    esc(city.city) +
    '</th><th>Atlas</th></tr></thead><tbody>' +
    groups
      .map(
        ([label, key]) =>
          '<tr><th>' +
          label +
          (key !== 'Both' ? ' only' : '') +
          '</th><td>' +
          fmt(rows.filter((p) => p.e === key).length) +
          '</td><td>' +
          fmt(all.filter((p) => p.e === key).length) +
          '</td></tr>'
      )
      .join('') +
    '</tbody></table>' +
    '<details><summary>Ratings and review counts</summary><p>The displayed rating comes from the largest comparable sample for that exact place. We weigh both popularity and satisfaction against similar places in that city. When combining ratings, each platform’s weight is the square root of its review count.</p><p>A score below 3.5 from 100 or more reviews blocks a place. So does a score below 3.9 from at least 100 people when that sample is at least a quarter as large as the leading one.</p></details>' +
    '<details><summary>Independent recommendations</summary><p>For the guide test, at least two independent editorial sources must recommend the same visit. One must be a strong, specific endorsement. Reprints, directory entries and casual mentions cannot supply that consensus.</p>' +
    '<p>Across ' +
    esc(city.city) +
    ', ' +
    guide.filter((p) => !p.r.length).length +
    ' of the ' +
    guide.length +
    ' editorial-only choices have no comparable rating on file. Other places have reviews that fell short of the review test.</p></details>' +
    (originNames.length
      ? '<details><summary>Does one publisher change the list?</summary><p>Remove a publisher from the calculation to see which entries would lose their qualifying pair. Entries supported by public reviews can still qualify.</p><select aria-label="Publisher" id="publisher">' +
        originNames.map((n) => '<option>' + esc(n) + '</option>').join('') +
        '</select><div id="impact"></div></details>'
      : '') +
    (code === 'sh'
      ? '<details><summary>Shanghai’s earlier cross-check</summary><p>Eight articles were held out for a separate test of an earlier list. This limited check cannot estimate completeness across the atlas.</p>' +
        D.test
          .map(
            (t) =>
              '<p><strong>' +
              esc(t.type) +
              '</strong> ' +
              esc(t.scope) +
              ' ' +
              esc(t.findings) +
              ' ' +
              ext('Article', t.url) +
              '</p>'
          )
          .join('') +
        '</details>'
      : '') +
    '<h3>Using the map</h3><p>Place names appear wherever they fit. Tap an icon or dot to open a place at the current zoom. Tap overlapping dots to choose from Places here. Tap empty map space or × to clear a map selection. The back arrow returns to the list or place you came from.</p>' +
    (walkUI.supports(code) ? '<p>Walks is on by default. Tap a green street to highlight its path in yellow at your current zoom. If walks share a street, the first match is highlighted. Tap a pin to read about a place, then use the back arrow to return to your walk. Tap another street to switch paths or use × to clear the selection. Show route fits the whole walk. Browse walks lets you search or plan your own.</p>' : '') +
    '<p>Pan or zoom, then choose Search this area to limit results to the visible map. Distances use straight lines between pins and can differ from a walking route.</p>' +
    '<p>Search includes local names and stops within a larger visit. Use / to search and Escape to go back. With the map focused, use the arrow keys to move and + or − to zoom.</p>' +
    (coverage ? '<h3>Where the guide ends</h3><p>' + coverage + '</p>' : '') +
    '<h3>About this edition</h3><p>' + editionDate +
    '. Hours, ratings, events and availability change. Check current information before traveling. Data for the guide and map stays on this device. External links and directions need a connection.</p>' +
    '<p>Map data © ' +
    ext('OpenStreetMap contributors', 'https://www.openstreetmap.org/copyright') +
    ', under the ' +
    ext('Open Database License', 'https://opendatacommons.org/licenses/odbl/1-0/') +
    '. Simplified for orientation. Globe geography by ' +
    ext('Natural Earth', 'https://www.naturalearthdata.com/') + '.</p>' +
    (code === 'pa'
      ? '<p>Some addresses use France’s ' + ext('Base Adresse Nationale', 'https://adresse.data.gouv.fr/') +
        ' (30 December 2026, ' + ext('Licence Ouverte 2.0', 'https://www.etalab.gouv.fr/licence-ouverte-open-licence/') + ').</p>'
      : '') +
    (districtSource ? '<p>District data from ' + ext(...districtSource) + '.</p>' : '') +
    '<button class="txt" data-act="geo">' +
    ico('download', 17) +
    ' Download ' +
    esc(city.city) +
    ' map data</button></div>';
  showModal('about', 'About the guide', t, { back: menu });
  if ($('publisher')) {
    $('publisher').onchange = () => {
      const affected = rows.filter((p) => p.weak.includes($('publisher').value)),
        lost = affected.filter((p) => p.e === 'Editorial');
      $('impact').innerHTML =
        '<p>' +
        counts(rows.length - lost.length) +
        ' would still qualify. ' +
        affected.length +
        ' would lose their editorial pair and ' +
        lost.length +
        ' would leave the list.</p>' +
        lost
          .map(
            (p) =>
              '<button class="foot-action" data-open="' + p.i + '">' + esc(p.n) + ico('chev', 15) + '</button>'
          )
          .join('');
    };
    $('publisher').onchange();
  }
}
function download(content, name, mime) {
  const a = document.createElement('a'),
    url = URL.createObjectURL(new Blob([content], { type: mime }));
  a.href = url;
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}
function exportDialog() {
  const total = [...saved].filter((i) => byId.has(i)).length;
  const count = results.length;
  showModal(
    'export',
    'Export places',
    '<p class="fine">CSV includes names, visit tips, coordinates, rankings, source links and saved status.</p>' +
      '<button class="detail-link" data-act="exportList" ' +
      (!count ? 'disabled' : '') +
      '>' +
      ico('download') +
      esc(city.city) +
      ' · ' +
      counts(count) +
      ' shown</button>' +
      '<button class="detail-link" data-act="exportCity">' +
      ico('download') +
      esc(city.city) +
      ' · All ' +
      city.rows.length +
      '</button>' +
      '<button class="detail-link" data-act="exportSaved" ' +
      (!total ? 'disabled' : '') +
      '>' +
      ico('heart') +
      'Saved across cities · ' +
      total +
      '</button>' +
      '<button class="detail-link" data-act="exportAll">' +
      ico('globe') +
      'All ' + Object.keys(cities).length + ' cities</button>',
    { back: menu, compact: true }
  );
}
function exportCSV(rows, name) {
  const lines = [
    [
      'City rank',
      'Category rank',
      'Two-week pick',
      'Four-week pick',
      'Why this priority',
      'Visit ID',
      'City',
      'Place',
      'Local name',
      'Category',
      'District',
      'Priority',
      'Action',
      'Evidence',
      'Rating',
      'Rating count',
      'Rating source',
      'Why go',
      'Tip',
      'Caution',
      'Calendar',
      'Address',
      'Pin type',
      'Pin note',
      'Latitude',
      'Longitude',
      'Map',
      'Public sources',
      'Editorial sources',
      'Saved',
      'First shortlist',
      'Included stops',
      'Visitor information',
      'Advisory',
      'Access note',
      'Google Maps',
    ],
  ];
  for (const p of rows) {
    const [source, stars, n] = p.r[0] || [];
    lines.push([
      p.rank,
      p.cr,
      p.two ? 'Yes' : 'No',
      p.four ? 'Yes' : 'No',
      p.reason,
      p.i,
      cities[cityOf(p)].city,
      p.n,
      p.l,
      cats[p.c],
      p.z,
      p.level,
      p.a,
      p.e,
      stars,
      n,
      source,
      p.w,
      p.p,
      p.b,
      p.h,
      p.d,
      p.pt,
      p.pn,
      p.y,
      p.x,
      p.m,
      p.r.map((r) => r[3]).join(' | '),
      p.s
        .filter((r) => r[0] === 'A' || r[0] === 'B')
        .map((r) => r[4])
        .join(' | '),
      saved.has(p.i) ? 'Yes' : 'No',
      p.band,
      p.within.join(' '),
      p.v,
      p.u,
      p.notice,
      p.gg,
    ]);
  }
  const safe = (x) =>
    '"' +
    String(x ?? '')
      .replace(/^\s*[=@+\-]/, (s) => "'" + s)
      .replace(/"/g, '""') +
    '"';
  download(
    '\ufeff' + lines.map((row) => row.map(safe).join(',')).join('\r\n'),
    name + '.csv',
    'text/csv;charset=utf-8'
  );
  dismiss();
}
function backupDialog(back) {
  showModal(
    'backup',
    'Manage saved places',
    '<div class="reading"><p>Hearts are saved in this browser when local storage is available. Use a backup before changing devices, moving the file or clearing your browser.</p></div><button class="detail-link" data-act="backupFile" ' +
      (!saved.size ? 'disabled' : '') +
      '>' +
      ico('download') +
      ' Back up saved places</button><button class="detail-link" data-act="importFile">' +
      ico('import') +
      ' Import backup</button><p class="fine">Only matching place IDs are imported. Your existing saved places stay intact.</p>',
    { compact: true, back }
  );
}
async function importSaved(file) {
  if (!file) return;
  try {
    if (file.size > 2000000) throw Error();
    const raw = JSON.parse(await file.text()),
      ids = Array.isArray(raw) ? raw : raw.visits;
    if (
      !Array.isArray(ids) ||
      !ids.every((x) => typeof x === 'string') ||
      (ids.length && !ids.some((id) => byId.has(id)))
    )
      throw Error();
    const before = saved.size;
    for (const id of ids) if (byId.has(id)) saved.add(id);
    const stored = persistSaved();
    dismiss();
    updateSaveUI();
    updateResults(false);
    if (selected) $$('#detail [data-save]').forEach((b) => updateSaveUI(b.dataset.save));
    announce('Imported ' + counts(saved.size - before) + (stored ? '' : ' for this session'));
  } catch {
    dismiss();
    announce('Choose a City Atlas saved places backup.');
  } finally {
    $('importSaved').value = '';
  }
}

// A location is requested only after a deliberate tap in this sheet. No
// coordinates are written to filenames, browser storage, exports, or links.
let userPoint = null,
  positionRequest = 0;
function clearPosition() {
  positionRequest++;
  userPoint = null;
  if (filters.sort === 'me') filters.sort = 'rank';
  if (searchBefore?.filters.sort === 'me') searchBefore.filters.sort = 'rank';
  document.querySelector('[data-act=position]').classList.remove('positioned');
}
function positionDialog(back = null) {
  const note = userPoint
    ? 'Last reading at ' +
      userPoint.time +
      (userPoint.accuracy ? ' · accurate to about ' + niceDistance(userPoint.accuracy) : '') +
      '.'
    : 'Use a single location reading to show your distance from places in ' + city.city + '.';
  const content =
    '<p class="fine position-note">' +
    esc(note) +
    '</p>' +
    menuItem(
      'nav',
      userPoint ? 'Update my location' : 'Use my location',
      'myLocation',
      'Find nearby places and sort by distance'
    ) +
    menuItem('locate', city.city + ' center', 'center', 'Return to the starting view') +
    (userPoint ? menuItem('x', 'Clear my location', 'forget') : '') +
    '<p class="fine">City Atlas keeps this reading in memory until you clear it, change cities or reload. Your browser may ask for permission. Distances are measured in a straight line.</p>';
  showModal('position', 'Map position', content, { back, compact: true });
}
function locateOnce() {
  const job = ++positionRequest;
  const available = () => job === positionRequest && activeModal === 'finding';
  const problem = (msg) => {
    if (!available()) return;
    showModal(
      'positionError',
      'Use the map instead',
      '<p class="fine">' +
        esc(msg) +
        ' Move the map to where you are, then sort by map center.</p>' +
        menuItem('locate', 'Sort by map center', 'useCenter') +
        menuItem('nav', 'Map position', 'position'),
      { compact: true }
    );
  };
  showModal(
    'finding',
    'Finding your location',
    '<p class="fine">Waiting for a location reading from your browser.</p><button class="detail-link" data-act="dismiss">Cancel</button>',
    { compact: true }
  );
  if (!navigator.geolocation) {
    problem('Location is unavailable in this browser.');
    return;
  }
  try {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        if (!available()) return;
        const { latitude, longitude, accuracy } = position.coords;
        const here = project(latitude, longitude);
        if (!Number.isFinite(here.x + here.y) || !city.rows.some((p) => distance(here, p.xy) < 35)) {
          problem('The reading is outside the ' + city.city + ' map.');
          return;
        }
        dismiss();
        if (selected) closeDetail(false);
        userPoint = {
          ...here,
          accuracy: accuracy / 1000,
          time: new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }),
        };
        document.querySelector('[data-act=position]').classList.add('positioned');
        setCollapsed(false);
        if (mobile.matches) setSheet('half');
        setFilters({ sort: 'me', area: false });
        fitPlaces([{ xy: userPoint }, ...results.slice(0, 3)], true, 280);
        announce('Sorted by distance from you');
      },
      (err) => problem(err.code === 1 ? 'Location access is off.' : 'The browser could not get a location.'),
      { maximumAge: 30000, timeout: 10000 }
    );
  } catch {
    problem('Location is unavailable in this browser.');
  }
}
