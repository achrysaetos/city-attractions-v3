// Geographic coordinates stay in city-local kilometres. The encoded map and all
// place coordinates come straight from the original offline OSM export.
const V = { w: 0, h: 0, ratio: 1, x: 0, y: 0, z: 68, min: 0.2, max: 865, ox: 0, oy: 0, lat: 0, lon: 0, factor: 1 };
const canvas = $('canvas'),
  ctx = canvas.getContext('2d');
const terrain = $('terrain'),
  base = terrain.getContext('2d', { alpha: false });
let texture = null,
  refineTimer,
  zoomTarget = null;
let chart = {},
  districts = [],
  stations = [],
  streets = [],
  groups = [],
  drawn = new Map(),
  mapFrame = 0,
  glide = 0,
  hoverKey = '',
  boundsTimer;
const project = (lat, lon) => ({ x: (lon - V.lon) * V.factor, y: (V.lat - lat) * 111.195 });
const screenXY = (p) => ({ x: V.ox + (p.x - V.x) * V.z, y: V.oy + (p.y - V.y) * V.z });
const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const niceDistance = (n) =>
  n < 1 ? Math.max(1, Math.round(n * 1000)) + ' m' : Number(n.toFixed(n >= 10 ? 0 : 1)) + ' km';
const viewState = () => ({ x: V.x, y: V.y, z: V.z });
const defaultViews = {
  sh: [31.228, 121.48, 10.8],
  ty: [35.688, 139.746, 15],
  ky: [35.003, 135.759, 10.6],
  os: [34.679, 135.504, 9.4],
  bj: [39.921, 116.396, 14.5],
  sz: [22.55, 114.035, 24],
  tw: [25.06, 121.534, 13.5],
  hk: [22.301, 114.167, 9.5],
  sg: [1.295, 103.85, 9.2],
};
function loadGeography() {
  cancelAnimationFrame(glide);
  clearTimeout(boundsTimer);
  clearMapHover();
  texture = null;
  zoomTarget = null;
  clearTimeout(refineTimer);
  $('pins').replaceChildren();
  drawn.clear();
  groups = [];
  [V.lat, V.lon] = city.center;
  V.factor = Math.cos((V.lat * Math.PI) / 180) * 111.195;
  for (const p of city.rows) p.xy = project(p.y, p.x);
  const raw = atob(city.geo);
  let cursor = 0;
  function unsigned() {
    let value = 0,
      shift = 0,
      word = 0;
    do {
      word = raw.charCodeAt(cursor++);
      value |= (word & 127) << shift;
      shift += 7;
    } while (word & 128);
    return value >>> 0;
  }
  function delta() {
    const value = unsigned();
    return (value >>> 1) ^ -(value & 1);
  }
  chart = {};
  for (const [index, key] of layers.entries()) {
    const bins = new Map(),
      featureCount = unsigned(),
      polygon = index < 3;
    for (let feature = 0; feature < featureCount; feature++) {
      let l = Infinity,
        t = Infinity,
        r = -Infinity,
        b = -Infinity;
      const parts = [];
      for (let part = 0, n = unsigned(); part < n; part++) {
        const len = unsigned(),
          points = new Float32Array(len * 2);
        let longitude = 0,
          latitude = 0,
          area = 0;
        for (let j = 0; j < points.length; j += 2) {
          longitude += delta();
          latitude += delta();
          const x = (longitude / 50000 - V.lon) * V.factor,
            y = (V.lat - latitude / 50000) * 111.195;
          l = Math.min(x, l);
          t = Math.min(t, y);
          r = Math.max(x, r);
          b = Math.max(y, b);
          points[j] = x;
          points[j + 1] = y;
          if (polygon && j) area += points[j - 2] * y - points[j - 1] * x;
        }
        if (polygon) area += points[points.length - 2] * points[1] - points[points.length - 1] * points[0];
        parts.push([points, polygon && (part === 0 ? area < 0 : area > 0)]);
      }
      const span = Math.max(r - l, b - t);
      const cell = span > 10 ? 'big' : Math.floor(l / 2) + ',' + Math.floor(t / 2) + (span > 0.4 ? 'L' : 'S');
      if (!bins.has(cell)) bins.set(cell, { path: new Path2D(), l, t, r, b, small: span < 0.4 });
      const tile = bins.get(cell),
        path = tile.path;
      tile.l = Math.min(tile.l, l);
      tile.t = Math.min(tile.t, t);
      tile.r = Math.max(tile.r, r);
      tile.b = Math.max(tile.b, b);
      for (const [pts, reverse] of parts) {
        const start = reverse ? pts.length - 2 : 0,
          step = reverse ? -2 : 2;
        path.moveTo(pts[start], pts[start + 1]);
        for (let j = start + step; j >= 0 && j < pts.length; j += step) path.lineTo(pts[j], pts[j + 1]);
        if (polygon) path.closePath();
      }
    }
    chart[key] = [...bins.values()];
  }
  if (cursor !== raw.length) throw Error('Map file is incomplete');
  districts = city.labels
    .map(([name, y, x, area]) => ({ ...project(y, x), name, area }))
    .sort((a, b) => b.area - a.area);
  stations = city.stations.map(([y, x, name, id, local]) => ({ ...project(y, x), name, id, local }));
  streets = city.roads.map(([y, x, a, len, kind, name]) => ({
    ...project(y, x),
    a: (a * Math.PI) / 180,
    len,
    kind,
    name,
  }));
  resizeMap();
  cityCenter(false);
}
// The invisible CSS viewport tracks the sheet's destination during a transition.
// Both the fit calculation and the area filter must use the same rectangle.
const viewBox = () => V.box;
function resizeMap() {
  const w = canvas.clientWidth,
    h = canvas.clientHeight;
  if (!w || !h) return;
  const ratio = Math.min(clamp(devicePixelRatio || 1, 1.2, 2.5), Math.sqrt(8000000 / (w * h)));
  if (w !== V.w || h !== V.h || V.ratio !== ratio) {
    V.w = w;
    V.h = h;
    V.ratio = ratio;
    canvas.width = Math.round(w * ratio);
    canvas.height = Math.round(h * ratio);
    texture = null;
  }
  const rect = $('viewport').getBoundingClientRect();
  const l = rect.left,
    t = rect.top,
    r = rect.right,
    b = Math.max(rect.bottom, t + 56);
  const changed = V.box?.w !== r - l || V.box?.h !== b - t;
  V.box = { l, t, r, b, w: r - l, h: b - t };
  V.ox = (l + r) / 2;
  V.oy = (t + b) / 2;
  const points = city.rows.map((p) => p.xy);
  const dx = Math.max(...points.map((p) => p.x)) - Math.min(...points.map((p) => p.x));
  const dy = Math.max(...points.map((p) => p.y)) - Math.min(...points.map((p) => p.y));
  V.min = Math.min(2.8, (V.box.w - 20) / (dx + 0.1), Math.max(30, V.box.h - 20) / (dy + 0.1));
  scheduleMap();
  if (changed && filters.area && !selected) refreshBounds();
}
function inArea(p) {
  const q = screenXY(p.xy),
    b = viewBox();
  return q.x >= b.l && q.x <= b.r && q.y >= b.t + 20 && q.y <= b.b;
}
function scheduleMap() {
  if (!mapFrame) mapFrame = requestAnimationFrame(drawMap);
}
function animateTo(target, animate = true) {
  cancelAnimationFrame(glide);
  clearMapHover();
  zoomTarget = null;
  if (!selected && (filters.area || filters.sort === 'near')) refreshBounds(animate);
  const from = viewState(),
    z = clamp(target.z, V.min, V.max);
  const t0 = performance.now();
  const jump = distance(from, target) * Math.min(z, from.z) > V.w * 2;
  if (!animate || motion.matches || jump) {
    Object.assign(V, { x: target.x, y: target.y, z });
    scheduleMap();
    return;
  }
  if (z < from.z) zoomTarget = { x: target.x, y: target.y, z };
  const step = (t) => {
    const fraction = clamp((t - t0) / 350, 0, 1),
      f = 1 - (1 - fraction) ** 3;
    V.x = from.x + f * (target.x - from.x);
    V.y = from.y + f * (target.y - from.y);
    V.z = from.z * (z / from.z) ** f;
    scheduleMap();
    if (fraction < 1) glide = requestAnimationFrame(step);
    else zoomTarget = null;
  };
  glide = requestAnimationFrame(step);
}
function cityCenter(smooth = true) {
  const [lat, lon, span] = defaultViews[code] || city.center;
  const b = viewBox(),
    km = span * (mobile.matches ? 0.73 : 1);
  const z = Math.min(b.w * 1.015, b.h * 1.13, mobile.matches ? 560 : 1250) / km;
  const center = project(lat, lon),
    first = city.rows[0].xy;
  // Keep the leading visit clear of the toolbar and the edge of the sheet.
  if (mobile.matches && code === 'sh') center.x -= 0.39;
  const margin = mobile.matches ? 82 : 84;
  center.x = clamp(center.x, first.x - (b.w / 2 - margin) / z, first.x + (b.w / 2 - margin) / z);
  center.y = clamp(center.y, first.y - (b.h / 2 - 49) / z, first.y + (b.h / 2 - 71) / z);
  animateTo({ ...center, z }, smooth);
}
function focusPlace(p, animate = true) {
  resizeMap();
  const b = viewBox();
  animateTo(
    { ...p.xy, z: Math.min(510, Math.max(V.z, Math.min(b.w, b.h) / (mobile.matches ? 1.55 : 2.9))) },
    animate
  );
}
function fitPlaces(rows = results, animate = true, maxZoom = 355) {
  if (!rows.length) return cityCenter(animate);
  resizeMap();
  const b = viewBox(),
    xs = rows.map((p) => p.xy.x),
    ys = rows.map((p) => p.xy.y);
  const l = Math.min(...xs),
    r = Math.max(...xs),
    t = Math.min(...ys),
    bottom = Math.max(...ys);
  const side = mobile.matches ? 65 : 94;
  const scale = clamp(
    Math.min(
      Math.max(60, b.w - 2 * side) / (r - l + 0.001),
      Math.max(60, b.h - 125) / (bottom - t + 0.001),
      maxZoom
    ),
    V.min,
    V.max
  );
  animateTo({ x: (l + r) / 2, y: (t + bottom) / 2 - 9 / scale, z: scale }, animate);
}
function zoomBy(f, x = V.ox, y = V.oy, smooth = true) {
  const z = clamp(V.z * f, V.min, V.max);
  animateTo({ x: V.x + (x - V.ox) * (1 / V.z - 1 / z), y: V.y + (y - V.oy) * (1 / V.z - 1 / z), z }, smooth);
  cameraChanged(smooth);
}
function refreshBounds(smooth = false) {
  clearTimeout(boundsTimer);
  boundsTimer = setTimeout(
    () => {
      if (!selected && (filters.area || filters.sort === 'near')) updateResults(false);
    },
    smooth && !motion.matches ? 380 : 115
  );
}
function cameraChanged(smooth = false) {
  if (!selected) {
    $('areaButton').hidden = false;
    if (filters.area || filters.sort === 'near') refreshBounds(smooth);
  }
}
const palettes = {
  day: {
    paper: '#efeee9',
    sea: '#a5d7fa',
    green: '#c5e6c2',
    street: '#fff',
    road: '#fff',
    major: '#fff1c9',
    edge: '#e3ddcd',
    majorEdge: '#ebd9a9',
    rail: '#c7c7c3',
    type: '#7c8390',
    place: '#63728b',
    halo: '#ffffffed',
    wave: '#408ac0',
    station: '#7b8291',
    pin: '#25334a',
  },
  dark: {
    paper: '#222933',
    sea: '#102235',
    green: '#243e38',
    street: '#343d49',
    road: '#48515f',
    major: '#726147',
    edge: '#242c3b',
    majorEdge: '#352f2a',
    rail: '#535965',
    type: '#929bad',
    place: '#a0b0c7',
    halo: '#19222eea',
    wave: '#69a9e2',
    station: '#9dacbf',
    pin: '#f4f6ff',
  },
};
function basemap(c, v, full = true) {
  const { x, y, z, w, h, ox, oy } = v;
  const ink = palettes[isDark() ? 'dark' : 'day'];
  c.save();
  c.fillStyle = chart.land.length ? ink.sea : ink.paper;
  c.fillRect(0, 0, w, h);
  c.translate(ox - x * z, oy - y * z);
  c.scale(z, z);
  c.lineJoin = 'round';
  c.lineCap = 'round';
  const l = x - ox / z - 0.06,
    r = x + (w - ox) / z + 0.06,
    t = y - oy / z - 0.06,
    b = y + (h - oy) / z + 0.06;
  const layer = (name, fill, line = 0) => {
    if (line) {
      c.lineWidth = line / z;
      c.strokeStyle = fill;
    } else c.fillStyle = fill;
    for (const k of chart[name]) {
      if (k.l > r || k.r < l || k.t > b || k.b < t || (z < 6 && k.small)) continue;
      if (line) c.stroke(k.path);
      else c.fill(k.path);
    }
  };
  layer('land', ink.paper);
  layer('park', ink.green);
  layer('water', ink.sea);
  if (z > 1.2) layer('river', ink.sea, clamp(z * 0.032, 0.7, 5.7));
  if (z > 3) {
    const sc = clamp(Math.sqrt(z / 83), 0.4, 3.8);
    if (z > 64) layer('street', ink.street, 1.1 * sc);
    if (z > 23) layer('small', ink.street, 1.7 * sc);
    if (z > 10) layer('mid', ink.road, 2.35 * sc);
    if (z > 36) layer('main', ink.edge, 4.1 * sc);
    layer('main', ink.road, 3 * sc);
    layer('major', ink.majorEdge, 5 * sc);
    layer('major', ink.major, 3.7 * sc);
    if (z > 33 && full) {
      layer('rail', ink.rail, 1.3 * sc);
      c.setLineDash([4 / z, 3 / z]);
      layer('rail', ink.street, 0.85 * sc);
      c.setLineDash([]);
    }
  } else layer('major', ink.street, 1.25);
  c.restore();
}
// Reuse a padded map bitmap while panning and zooming. Labels and controls
// can change independently without redrawing thousands of road segments.
function paintTerrain() {
  const theme = isDark();
  let scale, tx, ty;
  function place() {
    scale = V.z / texture.z;
    tx = V.ox + (texture.x - V.x) * V.z - texture.ox * scale;
    ty = V.oy + (texture.y - V.y) * V.z - texture.oy * scale;
    return tx < 0.4 && ty < 0.4 && tx + texture.w * scale > V.w - 0.4 && ty + texture.h * scale > V.h - 0.4;
  }
  if (!texture || texture.theme !== theme || !place() || scale > 3.5) {
    const pad = Math.min(200, Math.round(Math.min(V.w, V.h) * 0.23));
    const w = V.w + pad * 2,
      h = V.h + pad * 2,
      ratio = Math.min(V.ratio, Math.sqrt(8000000 / (w * h)));
    texture = { ...viewState(), ox: V.ox + pad, oy: V.oy + pad, w, h, theme };
    if (zoomTarget) {
      Object.assign(texture, zoomTarget);
      if (!place()) Object.assign(texture, viewState());
    }
    place();
    const nw = Math.round(w * ratio),
      nh = Math.round(h * ratio);
    if (terrain.width !== nw || terrain.height !== nh) {
      terrain.width = nw;
      terrain.height = nh;
      terrain.style.width = w + 'px';
      terrain.style.height = h + 'px';
    }
    base.setTransform(nw / w, 0, 0, nh / h, 0, 0);
    basemap(base, texture);
  }
  terrain.style.transform = 'translate3d(' + tx + 'px,' + ty + 'px,0) scale(' + scale + ')';
  clearTimeout(refineTimer);
  if (Math.abs(scale - 1) > 0.0002)
    refineTimer = setTimeout(() => {
      texture = null;
      scheduleMap();
    }, 90);
}
function makeGroups() {
  const b = viewBox(),
    bins = [],
    active = selected;
  const candidates = [];
  for (const p of mapPlaces()) {
    if (p === active) continue;
    const { x, y } = screenXY(p.xy);
    if (x < b.l - 6 || x > b.r + 6 || y < b.t + 20 || y > b.b + 4) continue;
    candidates.push({ p, x, y });
  }
  const density = (candidates.length * 1850) / (b.w * b.h);
  const span = clamp(42 + (density - 0.16) * 56, 43, mobile.matches ? 57 : 65);
  for (const { p, x, y } of candidates) {
    const earlier = bins.find(
      (m) => Math.abs(m.x - x) < span && Math.abs(m.y - y) < span && Math.hypot(m.x - x, m.y - y) < span
    );
    if (earlier) {
      earlier.rows.push(p);
      continue;
    }
    bins.push({ x, y, rows: [p] });
  }
  if (active) {
    const q = screenXY(active.xy);
    if (q.x >= b.l - 15 && q.x <= V.w + 15 && q.y >= 0 && q.y <= V.h + 18) {
      for (const m of bins) if (distance(q, m) < 42) m.behind = true;
      bins.push({ ...q, rows: [active], selected: true });
    }
  }
  return bins;
}
function markerPart(m) {
  const p = m.rows[0],
    n = m.rows.length,
    group = n > 1;
  const multi = group && m.rows.some((x) => x.c !== p.c);
  const compact = n >= 100 || (n > 3 && p.rank > 2);
  const title = group ? counts(n) + ' near ' + p.n : p.n;
  const main = compact ? '<b>' + n + '</b>' : ico(p.c);
  const key = [p.i, n, Boolean(m.selected), multi, saved.has(p.i)].join('.');
  let el = drawn.get(key);
  if (!el) {
    el = document.createElement('button');
    el.type = 'button';
    el.tabIndex = -1;
    el.className =
      'marker' +
      (compact ? ' group' : '') +
      (m.selected ? ' active' : '') +
      (saved.has(p.i) && !group ? ' is-saved' : '');
    el.setAttribute('aria-label', title);
    el.style.setProperty('--cat', compact && multi ? '#4f668d' : colors[p.c]);
    el.innerHTML =
      '<span class="drop">' + main + '</span>' + (group && !compact ? '<span class="badge">' + n + '</span>' : '');
    el.onmouseenter = () => hoverMarker(el.group);
    el.onmouseleave = () => clearMapHover();
    el.onclick = (event) => {
      if (!event.detail) openMarker(el.group);
    };
    $('pins').append(el);
  }
  m.compact = compact;
  el.group = m;
  el.style.transform = 'translate3d(' + m.x.toFixed(2) + 'px,' + m.y.toFixed(2) + 'px,0)';
  el.style.zIndex = m.behind ? 0 : m.selected ? 10 : Math.min(8, Math.max(1, 9 - p.rank));
  el.style.visibility = m.behind ? 'hidden' : '';
  el.classList.toggle('over', !!hoverKey && m.rows.some((p) => p.i === hoverKey));
  m.el = el;
  return [key, el];
}

const districtSources = {
  am: ['Gemeente Amsterdam', 'https://data.amsterdam.nl/datasets/gebieden/'],
  cp: ['Københavns Kommune', 'https://data.kk.dk/'],
};

// Water labels and broad neighborhood anchors supplement the administrative centroids.
const geography = {
  sh: [
    ['river', 'Huangpu River', 31.2111, 121.5039, 87],
    ['area', 'Pudong', 31.2264, 121.5238],
    ['area', 'Hongkou', 31.2636, 121.4904],
    ['area', 'Jing’an', 31.2395, 121.44],
    ['area', 'Huangpu', 31.209, 121.469],
    ['area', 'Xuhui', 31.1994, 121.435],
    ['local', 'People’s Square', 31.2312, 121.4712],
    ['local', 'Old City', 31.2224, 121.4867],
    ['local', 'North Bund', 31.2524, 121.5031],
    ['local', 'People’s Park', 31.2334, 121.4697],
    ['local', 'Century Park', 31.216, 121.548],
  ],
  ty: [
    ['river', 'Tokyo Bay', 35.624, 139.799, 0],
    ['river', 'Sumida River', 35.6942, 139.7909, 85],
  ],
  ky: [['river', 'Kamo River', 34.999, 135.7695, 78]],
  os: [['river', 'Yodo River', 34.7096, 135.4716, 20]],
  hk: [
    ['river', 'Victoria Harbour', 22.2919, 114.176, 3],
    ['area', 'Kowloon', 22.325, 114.18],
    ['area', 'Hong Kong Island', 22.257, 114.178],
  ],
  sz: [['river', 'Shenzhen Bay', 22.4907, 113.965, 0]],
  sg: [['river', 'Marina Bay', 1.2833, 103.8565, 5]],
  bk: [
    ['river', 'Chao Phraya', 13.766, 100.49518, -51],
    ['river', 'Chao Phraya', 13.715, 100.51015, -59],
  ],
  se: [['river', 'Han River', 37.5108, 126.975, 12]],
  gz: [['river', 'Pearl River', 23.11332, 113.279, 20]],
  pa: [
    ['river', 'Seine', 48.86376, 2.3171, 5],
    ['river', 'Seine', 48.84334, 2.36839, 48],
    ['local', 'Le Marais', 48.859, 2.3598],
    ['local', 'Montmartre', 48.8865, 2.339],
    ['local', 'Latin Quarter', 48.8479, 2.346],
  ],
  rm: [
    ['river', 'Tiber', 41.8913, 12.47746, 23],
    ['local', 'Trastevere', 41.8879, 12.4686],
    ['local', 'Monti', 41.8961, 12.4945],
    ['local', 'Testaccio', 41.8792, 12.475],
  ],
  lo: [
    ['river', 'Thames', 51.50978, -0.11127, -6],
    ['river', 'Thames', 51.50611, -0.07746, 23],
    ['local', 'Soho', 51.5136, -0.1336],
    ['local', 'South Bank', 51.505, -0.1148],
    ['local', 'Shoreditch', 51.5249, -0.0777],
  ],
  bc: [
    ['river', 'Mediterranean Sea', 41.3784, 2.2044, -39],
    ['local', 'El Born', 41.3852, 2.1831],
    ['local', 'Barri Gòtic', 41.3823, 2.1769],
    ['local', 'La Barceloneta', 41.3792, 2.1889],
  ],
  am: [
    ['river', 'IJ', 52.3821, 4.9023, 28],
    ['river', 'Amstel', 52.35822, 4.90513, 74],
    ['local', 'Jordaan', 52.3753, 4.88],
    ['local', 'De Pijp', 52.3545, 4.8954],
  ],
  cp: [
    ['river', 'Inderhavnen', 55.6776, 12.5943, -44],
    ['river', 'Øresund', 55.692, 12.633, 69],
    ['local', 'Christianshavn', 55.6732, 12.5924],
    ['local', 'Frederiksstaden', 55.6849, 12.5894],
  ],
  zh: [
    ['river', 'Zürichsee', 47.3521, 8.5485, -61],
    ['river', 'Limmat', 47.38207, 8.53992, 53],
    ['local', 'Niederdorf', 47.3751, 8.5445],
    ['local', 'Langstrasse', 47.3797, 8.5276],
  ],
};
const shortNames = {
  'Former French Concession': 'French Concession',
  'Dongjin ferry across the Huangpu': 'Dongjin Ferry',
  'Top of Shanghai Observatory': 'Shanghai Tower',
  'Da Hu Chun, Middle Sichuan Road': 'Da Hu Chun',
  'Jia Jia Tangbao, Liyuan Road': 'Jia Jia Tangbao',
  'East Nanjing Road pedestrian street': 'East Nanjing Rd',
  'Suzhou Creek waterfront': 'Suzhou Creek',
  'ERA at Shanghai Circus World': 'Shanghai Circus World',
  'Shanghai Jewish Refugees Museum': 'Jewish Refugees Museum',
  'Marina Bay Waterfront Promenade': 'Marina Bay',
  'Sannenzaka to Ninenzaka': 'Sannenzaka',
  'Gion and Hanamikoji': 'Gion',
  'Forbidden City and Palace Museum': 'Forbidden City',
  'Sham Shui Po, Apliu Street and the fabric lanes': 'Sham Shui Po',
  'Free Sky at Ping An Finance Center': 'Free Sky',
  'Umeda Sky Building observatory': 'Umeda Sky Building',
};
function mapLabels() {
  const b = viewBox(),
    ink = palettes[isDark() ? 'dark' : 'day'],
    boxes = [];
  const font = '-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif';
  const occupy = (x, y, w, h) => boxes.push([x - w / 2, y - h / 2, x + w / 2, y + h / 2]);
  const fits = (x, y, w, h, pad = 4) => {
    if (x - w / 2 < b.l + 5 || x + w / 2 > b.r - 5 || y - h / 2 < b.t + 5 || y + h / 2 > b.b - 5) return false;
    return !boxes.some(
      ([l, t, r, d]) => x + w / 2 + pad > l && x - w / 2 - pad < r && y + h / 2 + pad > t && y - h / 2 - pad < d
    );
  };
  const label = (name, x, y, col, angle = 0) => {
    ctx.save();
    ctx.translate(x, y);
    if (angle) ctx.rotate(angle);
    ctx.strokeStyle = ink.halo;
    ctx.lineWidth = 3.6;
    ctx.strokeText(name, 0, 0);
    ctx.fillStyle = col;
    ctx.fillText(name, 0, 0);
    ctx.restore();
  };
  ctx.lineJoin = 'round';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'center';
  for (const m of groups) if (!m.behind) occupy(m.x, m.y - 20, m.rows.length > 1 ? 49 : 38, 44);
  occupy(b.r - 38, b.b - (mobile.matches ? 56 : 110), 62, mobile.matches ? 112 : 230);
  if (mobile.matches) {
    occupy(b.r - 33, b.t + 27, 56, 57);
    occupy(75, b.b - 21, 150, 44);
  }
  if (!mobile.matches) occupy(b.l + 25, b.b - 27, 58, 62);
  if (!$('areaButton').hidden) occupy(V.ox, b.b - (mobile.matches ? 42 : 25), 205, 58);
  if (userPoint) {
    const { x, y } = screenXY(userPoint);
    const circle = (radius, color) => {
      ctx.beginPath();
      ctx.arc(x, y, radius, 0, 2 * Math.PI);
      ctx.fillStyle = color;
      ctx.fill();
    };
    circle(clamp(userPoint.accuracy * V.z || 16, 16, 115), '#047aff29');
    circle(9, '#fff');
    circle(6.5, '#0077fa');
    occupy(x, y, 20, 20);
  }
  if (settings.labels !== 'none') {
    let left = mobile.matches ? 6 : Math.max(8, Math.round(b.w / 90));
    for (const m of [...groups].sort((a, b) => Number(!!b.selected) - Number(!!a.selected))) {
      const p = m.rows[0];
      if (m.behind || (!m.selected && (!left || (m.compact && p.rank > 2) || settings.labels === 'quiet')))
        continue;
      if (!m.selected && m.rows.length > 1 && V.z < 26 && p.rank > 3) continue;
      let name = shortNames[p.n] || p.n;
      if (name.length > 25) name = name.split(/ · |, | at | and | – | from /)[0];
      if (name.length > 28 && !m.selected) continue;
      ctx.font = (m.selected ? '700 14px ' : '620 13px ') + font;
      const lines = [name];
      if (ctx.measureText(name).width > 139) {
        const words = name.split(' ');
        if (words.length > 1) {
          let i = 1;
          for (let j = 2; j < words.length; j++)
            if (
              Math.abs(words.slice(0, j).join(' ').length - name.length / 2) <
              Math.abs(words.slice(0, i).join(' ').length - name.length / 2)
            )
              i = j;
          lines.splice(0, 1, words.slice(0, i).join(' '), words.slice(i).join(' '));
        }
      }
      const w = Math.max(...lines.map((v) => ctx.measureText(v).width)) + 4,
        h = lines.length * 15;
      const offsets = [
        [0, 10 + h / 2],
        [32 + w / 2, -20],
        [-30 - w / 2, -20],
        [0, -49 - h / 2],
      ];
      if (p.rank === 1 && m.rows.length > 1) offsets.unshift(offsets.splice(2, 1)[0]);
      if (p.rank % 3 === 0 && !m.selected) offsets.unshift(offsets.splice(2, 1)[0]);
      // On a crowded overview, try sliding the name along the top or bottom of its pin.
      if (m.selected || p.rank <= 2) {
        const slide = Math.min(25, w / 3);
        for (const dx of [-slide, slide]) offsets.push([dx, 10 + h / 2], [dx, -49 - h / 2]);
      }
      for (const [dx, dy] of offsets) {
        const x = m.x + dx,
          y = m.y + dy;
        if (fits(x, y, w, h, 3)) {
          m.label = { x, y, w, h };
          if (p.i !== hoverKey)
            lines.forEach((s, i) => label(s, x, y - (lines.length - 1) * 7.5 + i * 15, ink.pin));
          occupy(x, y, w + 13, h + 7);
          left--;
          break;
        }
      }
    }
  }
  if (settings.labels === 'none') return;
  const used = new Set(),
    anchors = geography[code] || [];
  function baseLabel(pos, name, style = 'area', angle = 0) {
    const { x, y } = screenXY(pos);
    if (y < b.t || x < b.l || y > b.b || x > b.r || used.has(name) || !name) return;
    const large = style === 'area',
      water = style === 'river',
      local = style === 'local';
    if ((large && V.z > 260) || (water && V.z > 190) || (local && V.z < 65)) return;
    const string = large ? name.toUpperCase() : name;
    ctx.font = (large ? '665 13px ' : water ? 'italic 600 12px ' : local ? '575 11.5px ' : '530 11px ') + font;
    if (large) ctx.letterSpacing = '1.65px';
    const w = ctx.measureText(string).width + 4,
      ww = Math.abs(w * Math.cos(angle)) + 13,
      hh = Math.abs(w * Math.sin(angle)) + 14;
    if (fits(x, y, ww, hh, large ? 12 : 8)) {
      label(string, x, y, large ? ink.place : water ? ink.wave : ink.station, angle);
      occupy(x, y, ww + 16, hh + 8);
      used.add(name);
    }
    if (large) ctx.letterSpacing = '0px';
  }
  if (V.z > 37)
    for (const [kind, name, y, x, angle] of anchors)
      baseLabel(project(y, x), name, kind, ((angle || 0) * Math.PI) / 180);
  if (V.z < 260)
    for (const s of districts) if (!anchors.some((a) => a[1] === s.name && V.z > 37)) baseLabel(s, s.name);
  if (V.z > 68 && settings.labels !== 'quiet') {
    let n = Math.floor((b.w * b.h) / (mobile.matches ? 12900 : 17300));
    for (const s of stations) {
      if (!n || s.name.length > 29) continue;
      const { x, y } = screenXY(s);
      if (x < b.l || x > b.r || y < b.t || y > b.b) continue;
      ctx.font = '525 11.2px ' + font;
      const w = ctx.measureText(s.name).width;
      const tx = x + 11 + w / 2;
      if (!used.has(s.name) && fits(tx - 6, y, w + 16, 14, 10)) {
        ctx.beginPath();
        ctx.arc(x, y, 3.1, 0, Math.PI * 2);
        ctx.fillStyle = ink.station;
        ctx.fill();
        ctx.lineWidth = 1.4;
        ctx.strokeStyle = ink.halo;
        ctx.stroke();
        label(s.name, tx, y, ink.station);
        occupy(tx - 6, y, w + 25, 23);
        used.add(s.name);
        n--;
      }
    }
    if (V.z > 106) {
      let count = 0;
      for (const s of streets) {
        if (count > 68 || used.has(s.name) || (s.len * V.z) / 1000 < 53) continue;
        const { x, y } = screenXY(s);
        if (x < b.l || x > b.r || y < b.t || y > b.b) continue;
        ctx.font = '510 10.5px ' + font;
        const w = ctx.measureText(s.name).width + 7,
          a = Math.abs(w * Math.cos(s.a)) + 8,
          h = Math.abs(w * Math.sin(s.a)) + 13;
        if (fits(x, y, a, h, 5)) {
          label(s.name, x, y, ink.type, s.a);
          occupy(x, y, a, h);
          count++;
          used.add(s.name);
        }
      }
    }
  }
}
function drawMap() {
  mapFrame = 0;
  if (!city || !V.w || !chart.land) return;
  ctx.setTransform(V.ratio, 0, 0, V.ratio, 0, 0);
  paintTerrain();
  ctx.clearRect(0, 0, V.w, V.h);
  groups = makeGroups();
  const next = new Map(groups.map(markerPart));
  for (const [k, el] of drawn) if (!next.has(k)) el.remove();
  drawn = next;
  mapLabels();
  const km =
    [0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500].filter((n) => n * V.z < 87).pop() || 0.02;
  const b = viewBox();
  $('scale').hidden = mobile.matches && groups.some((m) => m.x < km * V.z + 32 && m.y > b.b - 50);
  $('scale').style.width = km * V.z + 'px';
  $('scale').innerHTML = '<span>' + niceDistance(km) + '</span>';
}
function clearMapHover() {
  if (hoverKey) {
    const row = $('results').querySelector('.highlight');
    if (row) row.classList.remove('highlight');
    hoverKey = '';
    scheduleMap();
  }
  $('tip').hidden = true;
}
function hoverMarker(m, fromList = false) {
  if (!m || mobile.matches || pointers.size || (selected && fromList) || !matchMedia('(hover:hover)').matches)
    return;
  const p = m.rows.find((x) => x.i === fromList) || m.rows[0],
    tip = $('tip');
  clearMapHover();
  hoverKey = p.i;
  const row = document.querySelector('#results [data-open="' + p.i + '"]');
  if (!fromList && row) row.closest('.row')?.classList.add('highlight');
  scheduleMap();
  if (m.behind || m.x < viewBox().l || m.x > V.w || m.y < viewBox().t || m.y > V.h) return;
  tip.innerHTML =
    esc(p.n) +
    '<small>' +
    esc(m.rows.length > 1 && !fromList ? counts(m.rows.length) + ' here' : cats[p.c] + ' · ' + p.z) +
    '</small>';
  tip.hidden = false;
  const x = clamp(m.x - tip.offsetWidth / 2, viewBox().l + 3, V.w - tip.offsetWidth - 7);
  const below = m.y - tip.offsetHeight < viewBox().t + 60;
  tip.classList.toggle('below', below);
  tip.style.setProperty('--tip-x', m.x - x + 'px');
  tip.style.left = x + 'px';
  tip.style.top = (below ? m.y + 15 : m.y - tip.offsetHeight - 60) + 'px';
}
function openMarker(m) {
  if (!m) return;
  clearMapHover();
  if (m.rows.length === 1) {
    openPlace(m.rows[0].i);
    return;
  }
  const spread = Math.max(...m.rows.map((p) => distance(m.rows[0].xy, p.xy)));
  if (spread * V.max < 55 || V.z > V.max * 0.91) {
    showGroup(m.rows);
    return;
  }
  fitPlaces(m.rows, true, Math.min(V.max, Math.max(220, V.z * 3.5)));
  cameraChanged(true);
}
const pointers = new Map();
let drag = null;
function anchorGesture() {
  const [a, b] = pointers.values();
  if (!a) return;
  drag.view = viewState();
  drag.anchor = b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } : a;
  drag.span = b ? Math.max(1, distance(a, b)) : 0;
}
function namedPlace(x, y) {
  return groups.find(
    (m) => m.label && Math.abs(m.label.x - x) < m.label.w / 2 + 3 && Math.abs(m.label.y - y) < m.label.h / 2 + 5
  );
}
function setupMapEvents() {
  const surface = $('map');
  canvas.addEventListener('pointermove', (e) => {
    if (!drag) canvas.style.cursor = namedPlace(e.clientX, e.clientY) ? 'pointer' : '';
  });
  surface.addEventListener('pointerdown', (e) => {
    if ((e.target !== canvas && !e.target.closest('.marker')) || e.button !== 0) return;
    clearMapHover();
    cancelAnimationFrame(glide);
    zoomTarget = null;
    const point = { x: e.clientX, y: e.clientY };
    pointers.set(e.pointerId, point);
    if (!drag)
      drag = { origin: point, el: e.target.closest('.marker'), label: namedPlace(point.x, point.y), moved: false };
    else drag.moved = true;
    canvas.style.cursor = '';
    anchorGesture();
    surface.setPointerCapture(e.pointerId);
  });
  surface.addEventListener('pointermove', (e) => {
    if (!pointers.has(e.pointerId) || !drag) return;
    const pos = { x: e.clientX, y: e.clientY };
    if (!drag.moved && distance(drag.origin, pos) < 5) return;
    drag.moved = true;
    pointers.set(e.pointerId, pos);
    const [a, b] = pointers.values(),
      mid = b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } : a;
    const base = drag.view,
      anchor = drag.anchor;
    V.z = clamp(b && drag.span ? (base.z * distance(a, b)) / drag.span : base.z, V.min, V.max);
    V.x = base.x + (anchor.x - V.ox) / base.z - (mid.x - V.ox) / V.z;
    V.y = base.y + (anchor.y - V.oy) / base.z - (mid.y - V.oy) / V.z;
    scheduleMap();
    cameraChanged();
  });
  function end(e) {
    if (!pointers.delete(e.pointerId) || !drag) return;
    if (pointers.size) {
      anchorGesture();
      return;
    }
    const { el, label, moved } = drag;
    drag = null;
    if (moved || e.type !== 'pointerup') return;
    if (el) openMarker(el.group);
    else if (label) openPlace(label.rows[0].i);
    else if (selected) closeDetail(false);
    else if (mobile.matches && root.dataset.sheet === 'half') setSheet('peek');
  }
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) surface.addEventListener(event, end);
  surface.addEventListener(
    'wheel',
    (e) => {
      if (e.target !== canvas && !e.target.closest('.marker')) return;
      e.preventDefault();
      zoomBy(
        Math.exp(clamp(-e.deltaY * (e.deltaMode === 1 ? 0.045 : e.ctrlKey ? 0.008 : 0.0025), -0.65, 0.65)),
        e.clientX,
        e.clientY,
        false
      );
    },
    { passive: false }
  );
  canvas.addEventListener('dblclick', (e) => zoomBy(1.8, e.clientX, e.clientY));
  canvas.addEventListener('keydown', (e) => {
    const k = e.key;
    if (k === '+' || k === '=') zoomBy(1.5);
    else if (k === '-') zoomBy(1 / 1.5);
    else if (k.startsWith('Arrow')) {
      const amount = 95 / V.z;
      animateTo({
        x: V.x + amount * ((k === 'ArrowRight') - (k === 'ArrowLeft')),
        y: V.y + amount * ((k === 'ArrowDown') - (k === 'ArrowUp')),
        z: V.z,
      });
      cameraChanged(true);
    } else return;
    e.preventDefault();
  });
  const sizes = new ResizeObserver(() => {
    if (city) resizeMap();
  });
  sizes.observe(canvas);
  sizes.observe($('viewport'));
}
