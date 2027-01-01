// Drawn at a common 24-point grid. Glyphs in pins are filled for legibility on small screens.
const glyph = {
  walk: '<circle cx="13.9" cy="3.35" r="2.1" fill="currentColor" stroke="none"/><path stroke-width="2.25" d="m5 12 1.5-3.9 5-1.9 3.9 4.3 3.7 1M11.6 6.5l-1.5 6.3 4.4 3 2 5.4M10 13l-1.5 4.5-4 3.7"/>',
  path: '<circle cx="5" cy="18.5" r="2.6"/><circle cx="19" cy="5.5" r="2.6"/><path d="M8 18.5h9a3.25 3.25 0 0 0 0-6.5H7a3.25 3.25 0 0 1 0-6.5h9"/>',
  clock: '<circle cx="12" cy="12" r="9.25"/><path d="M12 6.8V12l3.8 2.2"/>',
  loop: '<path d="M20.5 12a8.5 8.5 0 1 1-3.1-6.5l2.3 2M14 8h6V2"/>',
  moreCircle:
    '<circle cx="12" cy="12" r="9.4" stroke-width="1.7"/><g fill="currentColor" stroke="none"><circle cx="7.4" cy="12" r="1.1"/><circle cx="12" cy="12" r="1.1"/><circle cx="16.6" cy="12" r="1.1"/></g>',
  outgoing: '<path d="M14 4h6v6m0-6L10 14M10 5H6a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-4"/>',
  search: '<circle cx="10.25" cy="10.25" r="6.85"/><path d="m15.5 15.5 5.55 5.55"/>',
  heart:
    '<path d="M20.45 5.15C18 2.63 14.4 3 12 5.77 9.6 3 6 2.63 3.55 5.15 1 7.77 1.7 11.24 3.6 13.65c1.78 2.26 5.04 5.06 7.56 6.76.53.36 1.15.36 1.68 0 2.52-1.7 5.78-4.5 7.56-6.76 1.9-2.41 2.6-5.88.05-8.5Z"/>',
  star: '<path fill="currentColor" stroke-width="1.3" d="m11.14 2.65-2.78 5.7-6.2.93q-1 .16-.34 1.02l4.53 4.4-1.06 6.16q-.12 1 .86.57L12 18.4l5.85 3.03q.98.43.86-.57l-1.06-6.16 4.53-4.4q.66-.86-.34-1.02l-6.2-.93-2.78-5.7q-.88-1.35-1.72 0Z"/>',
  more: '<g fill="currentColor" stroke="none"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></g>',
  chevDown: '<path d="m5.5 9 6.5 6.5L18.5 9" stroke-width="2.5"/>',
  chev: '<path d="m9.5 5.8 6.2 6.2-6.2 6.2" stroke-width="2.2"/>',
  back: '<path d="M15 4 7.3 12 15 20" stroke-width="2.35"/>',
  minus: '<path d="M5 12h14"/>',
  plus: '<path d="M5 12h14M12 5v14"/>',
  tune: '<path d="M3 7h4m5 0h9M3 17h9m5 0h4"/><circle cx="9.5" cy="7" r="2.5"/><circle cx="14.5" cy="17" r="2.5"/>',
  sort: '<path d="M7 20V4l-4 4m4-4 4 4M17 4v16l-4-4m4 4 4-4"/>',
  list: '<path d="M9 6h12M9 12h12M9 18h12M3 6h.3M3 12h.3M3 18h.3" stroke-width="2.4"/>',
  layers: '<path d="m3 8 9-5 9 5-9 5-9-5zm0 4.2 9 5 9-5m-18 4.3 9 5 9-5"/>',
  fit: '<path d="M3 9V5q0-2 2-2h4M3 15v4q0 2 2 2h4M15 3h4q2 0 2 2v4m0 6v4q0 2-2 2h-4"/><circle cx="12" cy="12" r="2.6" fill="currentColor" stroke="none"/>',
  nav: '<path fill="currentColor" stroke-width="1" d="M2.6 11.1 20 3q1.58-.7.9.95l-8.13 17.3q-.8 1.42-1.3-.22l-1.94-6.46-6.8-2.09q-1.63-.5-.13-1.38Z"/>',
  locate:
    '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.3"/><path d="M12 4V2m0 20v-2m8-8h2M2 12h2"/>',
  sidebar: '<rect x="2.4" y="4" width="19.2" height="16" rx="3"/><path d="M9 4v16M5.7 8h.2m-.2 4h.2"/>',
  x: '<path d="m6 6 12 12M18 6 6 18" stroke-width="2.25"/>',
  clear:
    '<circle cx="12" cy="12" r="10.25" fill="currentColor" stroke="none"/><path d="m8.5 8.5 7 7m0-7-7 7" stroke="var(--panel)" stroke-width="2.3"/>',
  check: '<path d="m4 12.3 5 5L20 6.8" stroke-width="2.6"/>',
  copy: '<rect x="8" y="8" width="13" height="13" rx="2.5"/><path d="M15.7 5V4.8C15.7 3.25 14.4 2.5 13 2.5H5.8c-2 0-3.1 1.1-3.1 3.1v7.7q0 2.5 2.6 2.5"/>',
  share: '<path d="M8 9H5q-2 0-2 2v8q0 2 2 2h14q2 0 2-2v-8q0-2-2-2h-3M12 15V2.5M7.5 7 12 2.5 16.5 7"/>',
  download: '<path d="M3 16v3q0 2 2 2h14q2 0 2-2v-3M12 15V3m-5 8 5 5 5-5"/>',
  pin: '<path d="M19 10c0 5-7 11.5-7 11.5S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2.4"/>',
  map: '<path d="m2.5 5.7 6.3-3.1 6.4 3.1 6.3-3.1v15.7l-6.3 3.1-6.4-3.1-6.3 3.1V5.7ZM8.8 2.6v15.7m6.4-12.6v15.7"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  book: '<path d="M12 6C9 3.2 5 3.6 2 4.8v14.5c3-1.2 7-1.6 10 1.2 3-2.8 7-2.4 10-1.2V4.8c-3-1.2-7-1.6-10 1.2Zm0 0v14"/>',
  info: '<circle cx="12" cy="12" r="9.4"/><path d="M12 11v6m0-10v.2" stroke-width="2.3"/>',
  link: '<path d="M10 14a4.8 4.8 0 0 0 6.7 0l3.5-3.5a4.8 4.8 0 0 0-6.8-6.8l-2 2m2.6 4.2a4.8 4.8 0 0 0-6.7.2l-3.5 3.4a4.8 4.8 0 0 0 6.8 6.8l2-2"/>',
  external: '<path d="M6 18 18 6H7m11 0v11"/>',
  changes: '<path d="M4 8h16l-4-4M20 16H4l4 4"/>',
  globe:
    '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4.5" ry="9.5"/><path d="M3 9h18M3 15h18"/>',
  train:
    '<rect x="5" y="2.5" width="14" height="15" rx="4"/><path d="m6 21 3-3m9 3-3-3M6 10.5h12M9 14h.1m6 0h.1M10 6h4"/>',
  sun: '<circle cx="12" cy="12" r="4.4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
  moon: '<path d="M20.5 14A9 9 0 0 1 10 3.5 9 9 0 1 0 20.5 14Z"/>',
  auto: '<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 1 0 18Z" fill="currentColor"/>',
  import: '<path d="M12 4v11m-5-6 5-5 5 5M4 15v4q0 2 2 2h12q2 0 2-2v-4"/>',
  compass:
    '<circle cx="12" cy="12" r="11" fill="currentColor" stroke="none"/><g stroke="white" stroke-width=".9" opacity=".7"><path d="M12 3v1.5m0 15V21M3 12h1.5m15 0H21"/></g><path d="m6 18 3.8-8.2L18 6l-3.8 8.2Z" stroke="#fff" stroke-width=".8" fill="#fff"/><path d="m7.2 16.8 3-6.1 3.1 3.1Z" fill="currentColor" stroke="none"/>',
  A: '<path fill="currentColor" stroke="none" fill-rule="evenodd" d="M3 7.6Q3 6.5 4 6l4-2v15L4.2 21Q3 21.5 3 20.2Zm6.6-3.8 5 2.1v14.9l-5-2Zm6.6 2.1 3.7-1.8Q21 3.5 21 5v12.8q0 .8-.9 1.2l-3.9 1.9Z"/>',
  S: '<path fill="currentColor" stroke="none" d="M11.45 2.4q.55-.3 1.1 0l9.1 4.7q.5.25.5.95v.22q0 .62-.77.62H2.62q-.77 0-.77-.62v-.22q0-.7.5-.95ZM3.3 18.4h17.4q.6 0 .85.65l.7 1.35q.45 1-.65 1H2.4q-1.1 0-.65-1l.7-1.35q.25-.65.85-.65Zm.54-8.2h3.2v7h-3.2Zm6.56 0h3.2v7h-3.2Zm6.56 0h3.2v7h-3.2Z"/>',
  F: '<path stroke-width="2.2" d="M4 3v5.4A3.5 3.5 0 0 0 7.5 12a3.5 3.5 0 0 0 3.5-3.6V3M7.5 3v18M18.9 3v18"/><path d="M18.8 3.2c-3.1 2.1-3.9 5.7-3.9 10h4Z" stroke-width="1.65" fill="currentColor"/>',
  R: '<path d="M5 7.6h14l1 12q.13 1.4-1.5 1.4h-13Q3.9 21 4 19.6Z" stroke-width="1.35" fill="currentColor"/><path d="M8.3 8V6.3a3.7 3.7 0 0 1 7.4 0V8" stroke-width="1.8"/>',
  E: '<g transform="rotate(-32,12,12)"><path d="M3.4 5h17.2q1.4 0 1.4 1.4v3q-2.6 0-2.6 2.6t2.6 2.6v3q0 1.4-1.4 1.4H3.4Q2 19 2 17.6v-3q2.6 0 2.6-2.6T2 9.4v-3Q2 5 3.4 5Z" stroke-width="1.1" fill="currentColor"/><path d="M14.5 6.2v1.55m0 3.45v1.6m0 3.45v1.55" stroke="var(--punch,#fff)" stroke-width="1.45"/></g>',
};
function ico(name, size = 20, cls = '') {
  return (
    '<svg class="ico ' +
    cls +
    '" aria-hidden="true" width="' +
    size +
    '" height="' +
    size +
    '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' +
    (glyph[name] || '') +
    '</svg>'
  );
}
const $ = (id) => document.getElementById(id);
const $$ = (sel, base = document) => Array.from(base.querySelectorAll(sel));
const esc = (s) =>
  String(s ?? '').replace(
    /[<>&"']/g,
    (c) => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;', "'": '&#39;' })[c]
  );
const fmt = (n) => n.toLocaleString('en-US');
const clamp = (x, min, max) => Math.min(max, Math.max(min, x));
const norm = (s) =>
  String(s || '')
    .normalize('NFKD')
    .toLowerCase()
    .replace(/ø/g, 'o')
    .replace(/æ/g, 'ae')
    .replace(/œ/g, 'oe')
    .replace(/ß/g, 'ss')
    .replace(/[^\p{L}\p{N}]/gu, '');
const validURL = (u) => /^https?:\/\//i.test(u || '');
const ext = (label, url, cls = '') =>
  validURL(url)
    ? '<a class="' +
      cls +
      '" href="' +
      esc(url) +
      '" target="_blank" rel="noopener noreferrer">' +
      esc(label) +
      ico('external', 14) +
      '</a>'
    : '';
const motion = matchMedia('(prefers-reduced-motion:reduce)'),
  mobile = matchMedia('(max-width: 760px)');
const D = JSON.parse($('data').textContent),
  { cities, cats, layers } = D;
$('data').remove();
const root = $('atlas');
const colors = { A: '#12876f', S: '#136fe4', F: '#dd651c', R: '#dc4b79', E: '#8556d7' };
const categoryInk = { A: '#087763', S: '#095fd5', F: '#b44b0c', R: '#b43461', E: '#7240c2' };
const categoryLight = { A: '#55dfbd', S: '#7cbbff', F: '#ffa769', R: '#ff8ab2', E: '#bd9aff' };
function categoryStyle(k) {
  return '--cat:' + colors[k] + ';--tint:' + categoryInk[k] + ';--bright:' + categoryLight[k];
}
const singular = { A: 'Area', S: 'Sight', F: 'Food & Drink', R: 'Shop', E: 'Experience' };
const periods = { ess: 'Essentials', two: '2 weeks', four: '4 weeks', all: 'All places' };
const isIn = (p, t) =>
  t === 'ess' ? p.level === 'Essential' : t === 'two' ? !!p.two : t === 'four' ? !!p.four : true;
const counts = (n, unit = 'place') => fmt(n) + ' ' + unit + (n === 1 ? '' : 's');
