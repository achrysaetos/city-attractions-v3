// Geographic coordinates stay in city-local kilometres. The encoded map and all
// place coordinates come straight from the original offline OSM export.
const V = {
  w: 0,
  h: 0,
  ratio: 1,
  x: 0,
  y: 0,
  z: 68,
  min: 0.2,
  max: 865,
  ox: 0,
  oy: 0,
  lat: 0,
  lon: 0,
  factor: 1,
};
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
  markers = [],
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
  markers = [];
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
// The camera belongs to the full canvas. Panels only change the space
// available for labels, fitting results and the "Map center" sort.
const viewBox = () => V.box;
function visibleCenter() {
  const { cx, cy } = viewBox();
  return { x: V.x + (cx - V.ox) / V.z, y: V.y + (cy - V.oy) / V.z };
}
function centeredView(point, z = V.z) {
  const { cx, cy } = viewBox();
  return { x: point.x - (cx - V.ox) / z, y: point.y - (cy - V.oy) / z, z };
}
function fitScale(width, height) {
  const b = viewBox(),
    side = mobile.matches ? 65 : 94;
  return Math.min(Math.max(60, b.w - 2 * side) / (width + 0.001), Math.max(60, b.h - 125) / (height + 0.001));
}
function resizeMap() {
  const w = canvas.clientWidth,
    h = canvas.clientHeight;
  if (!w || !h) return;
  const ratio = Math.min(clamp(devicePixelRatio || 1, 1.2, 2.5), Math.sqrt(8000000 / (w * h)));
  if (w !== V.w || h !== V.h || V.ratio !== ratio) {
    V.w = w;
    V.h = h;
    V.ox = w / 2;
    V.oy = h / 2;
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
  const changed = V.box?.l !== l || V.box?.t !== t || V.box?.w !== r - l || V.box?.h !== b - t;
  V.box = { l, t, r, b, w: r - l, h: b - t, cx: (l + r) / 2, cy: (t + b) / 2 };
  const points = city.rows.map((p) => p.xy);
  const dx = Math.max(...points.map((p) => p.x)) - Math.min(...points.map((p) => p.x));
  const dy = Math.max(...points.map((p) => p.y)) - Math.min(...points.map((p) => p.y));
  // Allow every outlying pin to fit with the same padding as the Fit button.
  V.min = Math.min(2.8, V.z, fitScale(dx, dy));
  scheduleMap();
  if (changed) refreshBounds();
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
  refreshBounds(animate);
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
    km = span * (mobile.matches ? 0.55 : 0.85);
  const z = Math.min(b.w * 1.015, b.h * 1.13, mobile.matches ? 560 : 1250) / km;
  const center = project(lat, lon),
    first = city.rows[0].xy;
  // Keep the leading visit clear of the toolbar and the edge of the sheet.
  if (mobile.matches && code === 'sh') center.x -= 0.39;
  const margin = mobile.matches ? 82 : 84;
  center.x = clamp(center.x, first.x - (b.w / 2 - margin) / z, first.x + (b.w / 2 - margin) / z);
  center.y = clamp(center.y, first.y - (b.h / 2 - 49) / z, first.y + (b.h / 2 - 71) / z);
  animateTo(centeredView(center, z), smooth);
}
function focusPlace(p, { force = false, animate = true } = {}) {
  resizeMap();
  const b = viewBox(),
    { x, y } = screenXY(p.xy);
  // List selections may need a pan. A visible pin stays exactly where it was.
  if (!force && x >= b.l + 22 && x <= b.r - 22 && y >= b.t + 22 && y <= b.b - 22) return;
  animateTo(centeredView(p.xy), animate);
}
function fitPlaces(rows = results, animate = true, maxZoom = 355) {
  if (!rows.length) return cityCenter(animate);
  resizeMap();
  const xs = rows.map((p) => p.xy.x),
    ys = rows.map((p) => p.xy.y);
  const l = Math.min(...xs),
    r = Math.max(...xs),
    t = Math.min(...ys),
    bottom = Math.max(...ys);
  const scale = clamp(Math.min(maxZoom, fitScale(r - l, bottom - t)), V.min, V.max);
  animateTo(centeredView({ x: (l + r) / 2, y: (t + bottom) / 2 - 9 / scale }, scale), animate);
}
function zoomBy(f, x = viewBox().cx, y = viewBox().cy, smooth = true) {
  const z = clamp(V.z * f, V.min, V.max);
  animateTo({ x: V.x + (x - V.ox) * (1 / V.z - 1 / z), y: V.y + (y - V.oy) * (1 / V.z - 1 / z), z }, smooth);
  cameraChanged(smooth);
}
function followsMap() {
  // Area-filtered pins remain visible while exploring a route. Sorting
  // the list by its center only matters when the list is on screen.
  return walkUI.active() ? filters.area : !beforeDetail && (filters.area || filters.sort === 'near');
}
function refreshBounds(smooth = false) {
  if (!followsMap()) return;
  clearTimeout(boundsTimer);
  boundsTimer = setTimeout(
    () => {
      if (followsMap()) updateResults(false);
    },
    smooth && !motion.matches ? 380 : 115
  );
}
function cameraChanged(smooth = false) {
  if (!walkUI.active() && !beforeDetail) $('areaButton').hidden = false;
  refreshBounds(smooth);
}
const palettes = {
  day: {
    paper: '#efefec',
    sea: '#a8d6f5',
    green: '#cbe8c8',
    street: '#fff',
    road: '#fff',
    major: '#fffdf4',
    edge: '#e8e6df',
    majorEdge: '#e7e4db',
    rail: '#d4d3cf',
    type: '#7c8390',
    place: '#788497',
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
    if (z > 106) layer('street', ink.street, 0.97 * sc);
    if (z > 23) layer('small', ink.street, 1.46 * sc);
    if (z > 10) layer('mid', ink.road, 2.35 * sc);
    if (z > 36) layer('main', ink.edge, 4.1 * sc);
    layer('main', ink.road, 3 * sc);
    layer('major', ink.majorEdge, 5 * sc);
    layer('major', ink.major, 3.7 * sc);
    if (z > 33 && full) {
      layer('rail', ink.rail, 1 * sc);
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
// Use the actual controls, including the variable-width attribution and
// "Search this area" button, to reserve room for symbols and text.
function mapObstacles() {
  const boxes = [];
  for (const id of ['fullMap', 'showPanel', 'controls', 'attribution', 'areaButton']) {
    const { left, top, right, bottom, width } = $(id).getBoundingClientRect();
    if (width) boxes.push([left, top, right, bottom]);
  }
  const b = viewBox();
  if (!mobile.matches) boxes.push([b.l, b.b - 27, b.l + 114, b.b]);
  return boxes;
}
function overlaps([l, t, r, b], x, y, rx, ry = rx) {
  return x > l - rx && x < r + rx && y > t - ry && y < b + ry;
}
function blocked(point, boxes, radius) {
  return boxes.some((box) => overlaps(box, point.x, point.y, radius));
}
// Taper the dots at citywide scales without shrinking their touch targets.
const dotDiameter = () => clamp(6.5 + V.z / 20, 7, 9);
function makeMarkers(obstacles) {
  const b = viewBox(),
    pins = [],
    active = selected && walkUI.active() && !results.includes(selected) ? null : selected,
    phone = mobile.matches;
  // Keep one marker per place, even when several project to the same pixel.
  // Spacing only decides how much detail fits around each point.
  for (const place of results) {
    if (place === active) continue;
    const { x, y } = screenXY(place.xy);
    if (x < b.l || x > b.r || y < b.t || y > b.b) continue;
    pins.push({ x, y, place });
  }
  const chosen = active && screenXY(active.xy);
  const icons = chosen ? [chosen] : [];
  for (const m of pins) {
    const edge = Math.min(m.x - b.l, b.r - m.x, m.y - b.t, b.b - m.y);
    // A symbol needs far less room than a name. Let isolated pins use
    // their icons even when there is no more room for text.
    m.dot =
      edge < (phone ? 15 : 17) ||
      blocked(m, obstacles, 19) ||
      icons.some((q) => distance(m, q) < (phone ? 45 : 54)) ||
      pins.some((q) => q !== m && distance(m, q) < (phone ? 24 : 27));
    if (!m.dot) icons.push(m);
  }
  if (
    chosen &&
    chosen.x >= b.l - 15 &&
    chosen.x <= b.r + 15 &&
    chosen.y >= b.t - 15 &&
    chosen.y <= b.b + 15
  ) {
    pins.push({ ...chosen, place: active, selected: true });
  }
  return pins;
}
function markerPart(m) {
  const p = m.place;
  const key = [p.i, !!m.selected, !!m.dot, saved.has(p.i)].join('.');
  let el = drawn.get(key);
  if (!el) {
    el = document.createElement('button');
    el.type = 'button';
    el.tabIndex = -1;
    el.className =
      'marker' +
      (m.selected ? ' active' : '') +
      (m.dot ? ' dot' : '') +
      (saved.has(p.i) && !m.dot ? ' is-saved' : '');
    el.setAttribute('aria-label', p.n);
    el.style.cssText = categoryStyle(p.c);
    el.innerHTML = '<span class="drop">' + (m.dot ? '' : ico(p.c, m.selected ? 20 : 17)) + '</span>';
    el.onclick = (event) => {
      if (!event.detail) openMarker(el.marker);
    };
    $('pins').append(el);
  }
  el.marker = m;
  el.style.transform = 'translate3d(' + m.x.toFixed(2) + 'px,' + m.y.toFixed(2) + 'px,0)';
  el.style.zIndex = m.selected ? 10 : m.dot ? 1 : Math.min(8, Math.max(2, 9 - p.rank));
  el.classList.toggle('over', hoverKey === p.i);
  el.classList.toggle('chosen-dot', m.dot && !hoverKey && beforeDetail?.group?.[0] === p);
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
  'Shanghai Propaganda Poster Art Centre': 'Propaganda Poster Art Centre',
  'Former Headquarters of the Provisional Government of the Republic of Korea': 'Korean Provisional Government HQ',
  'Sihang Warehouse and Battle Memorial': 'Sihang Warehouse',
  'City God Temple district and Yuyuan Bazaar': 'City God Temple & Bazaar',
  'Pudong Riverside Promenade': 'Pudong Riverside',
  'Yodobashi Camera Multimedia Akiba': 'Yodobashi Akiba',
  'Marina Bay Waterfront Promenade': 'Marina Bay',
  'Sannenzaka to Ninenzaka': 'Sannenzaka',
  'Gion and Hanamikoji': 'Gion',
  'Forbidden City and Palace Museum': 'Forbidden City',
  'Sham Shui Po, Apliu Street and the fabric lanes': 'Sham Shui Po',
  'Free Sky at Ping An Finance Center': 'Free Sky',
  'Umeda Sky Building observatory': 'Umeda Sky Building',
  'Regent’s Park & Queen Mary’s Gardens': 'Regent’s Park',
  'Roman Forum & Palatine Hill': 'Roman Forum & Palatine',
  'Castel Sant’Angelo & the Angel Bridge': 'Castel Sant’Angelo',
  'Santa Maria Maggiore & early mosaics': 'Santa Maria Maggiore',
  'A set at Le Duc des Lombards': 'Le Duc des Lombards',
  'Maison Guerlain on the Champs-Élysées': 'Maison Guerlain',
  'Cabaret at the Royal Vauxhall Tavern': 'Royal Vauxhall Tavern',
  'Play the antique games at the fairground museum': 'Fairground Museum',
};
function mapName(p) {
  if (shortNames[p.n]) return shortNames[p.n];
  const name = shortTitle(p);
  const first = name.split(/ · |, | – /)[0];
  // Omit a subtitle or branch only when the shorter name is unambiguous.
  if (name.length < 20 || first.length < 3 || first === name) return name;
  return city.rows.some((q) => q !== p && q.n.startsWith(first)) ? name : first;
}
// Offer a balanced two-line name as well as a single line. At the edge of
// the map a label can slide along its pin, but never detach from it.
function labelOptions(name, pin, bounds) {
  const width = (s) => ctx.measureText(s).width + 4;
  const full = width(name);
  const layouts = [{ lines: [name], w: full }];
  if (full > 46 && name.includes(' ')) {
    const mid = Math.floor(name.length / 2);
    const left = name.lastIndexOf(' ', mid), right = name.indexOf(' ', mid);
    const at = left < 0 || (right >= 0 && right - mid < mid - left) ? right : left;
    const lines = [name.slice(0, at), name.slice(at + 1)];
    const split = { lines, w: Math.max(...lines.map(width)) };
    if (full > (pin.selected && !mobile.matches ? 165 : 140)) layouts.unshift(split);
    else layouts.push(split);
  }
  const gap = pin.selected ? 28 : pin.dot ? 11 : mobile.matches ? 18 : 20;
  const options = [];
  for (const { lines, w } of layouts) {
    const h = lines.length * 15;
    const side = gap + w / 2;
    const vertical = (pin.selected && !mobile.matches ? -1 : 1) * (gap + h / 2);
    const add = (dx, dy) => options.push({ x: pin.x + dx, y: pin.y + dy, w, h, lines });
    const slide = Math.min(42, w / 2 - 6);
    const left = Math.max(-slide, bounds.l + w / 2 + 6 - pin.x);
    const right = Math.min(slide, bounds.r - w / 2 - 6 - pin.x);
    const center = clamp(0, left, right);
    const stack = (x, gap = 0) => {
      if (left > right) return;
      const dy = vertical + Math.sign(vertical) * gap;
      add(x, dy);
      add(x, -dy);
    };
    stack(center);
    add(side, 0);
    add(-side, 0);
    for (const end of [left, right]) {
      if (Math.abs(end - center) < 1) continue;
      if (Math.abs(end - center) > 12) stack((center + end) / 2);
      stack(end);
    }
    for (const shift of [-1, 1]) {
      add(side, shift * (h / 2 + 3));
      add(-side, shift * (h / 2 + 3));
    }
    for (const x of [center, left, right]) stack(x, 6);
    if (pin.selected || pin.place.rank === 1) {
      // In a tight row the name can still fit diagonally beside its dot.
      if (pin.dot) {
        for (const dx of [-1, 1])
          for (const dy of [-1, 1]) add(dx * (w / 2 + 5), dy * (h / 2 + 9));
      }
      for (const x of [0, -w / 3, w / 3]) {
        stack(x);
        stack(x, 8);
      }
      for (const y of [-19, 19]) {
        add(side, y);
        add(-side, y);
      }
    }
  }
  return options;
}
// If the only open slot is taken, try moving its label to another clear
// position. One local swap is enough to resolve most neighboring pairs.
function chooseLabel(pin, options, placed, clear) {
  const touches = (a, b) =>
    Math.abs(a.x - b.x) < (a.w + b.w) / 2 + 10 && Math.abs(a.y - b.y) < (a.h + b.h) / 2 + 9;
  const free = (spot, except) => !placed.some((q) => q !== except && touches(spot, q.pin.label));
  const blocked = [];
  for (const spot of options) {
    if (!clear(spot, pin)) continue;
    if (free(spot)) return spot;
    blocked.push(spot);
  }
  for (const spot of blocked) {
    const neighbor = placed.find((q) => touches(spot, q.pin.label));
    if (neighbor.pin.selected || !free(spot, neighbor)) continue;
    const other = neighbor.options.find(
      (alt) => !touches(spot, alt) && free(alt, neighbor) && clear(alt, neighbor.pin)
    );
    if (other) {
      neighbor.pin.label = other;
      return spot;
    }
  }
}
function mapLabels(boxes) {
  const b = viewBox(),
    ink = palettes[isDark() ? 'dark' : 'day'];
  const font = '-apple-system,BlinkMacSystemFont,Inter,"Segoe UI",system-ui,sans-serif';
  const occupy = (x, y, w, h, pin) => boxes.push([x - w / 2, y - h / 2, x + w / 2, y + h / 2, pin]);
  const fits = (x, y, w, h, pad = 4, owner, compact = false) => {
    if (x - w / 2 < b.l + 5 || x + w / 2 > b.r - 5 || y - h / 2 < b.t + 5 || y + h / 2 > b.b - 5)
      return false;
    return !boxes.some((box) => {
      const pin = box[4];
      // A name should sit closer to its own icon than to another one.
      if (owner && pin && pin !== owner) {
        if (pin.dot || (compact && !pin.selected)) {
          const margin = compact ? 6.5 : 7.5;
          return Math.abs(x - pin.x) < w / 2 + margin && Math.abs(y - pin.y) < h / 2 + margin;
        }
        const gap = owner.selected || owner.place.rank === 1 ? 4 : 7;
        return overlaps(box, x, y, w / 2 + gap, h / 2 + gap);
      }
      return overlaps(box, x, y, w / 2 + pad, h / 2 + pad);
    });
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
  for (const m of markers) {
    const size = m.dot ? 10 : m.selected ? 44 : mobile.matches ? 26 : 30;
    occupy(m.x, m.y, size, size, m);
  }
  function routeAndLocation() {
    // Resolve the usual place labels first. Streets go underneath, and
    // route annotations must fit around the names and icons already there.
    walkUI.draw(boxes);
    if (!userPoint) return;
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
  }
  if (userPoint) {
    const { x, y } = screenXY(userPoint);
    occupy(x, y, 20, 20);
  }
  if (settings.labels === 'none') return routeAndLocation();
  const used = new Set(),
    anchors = geography[code] || [];
  // Try every visible icon, even on a busy map. Reserve space for the
  // selected place first, then the leading landmark even if it's a dot.
  const priority = (m) => (m.selected ? 0 : m.place.rank);
  const pins = markers
    .filter((m) => m.selected || (settings.labels === 'all' && (!m.dot || priority(m) === 1)))
    .sort((a, b) => priority(a) - priority(b));
  const placed = [];
  const clear = ({ x, y, w, h }, pin) => fits(x, y, w, h, 4, pin);
  const type = mobile.matches ? '600 12px ' : '600 12.5px ';
  const activeType = mobile.matches ? '680 14px ' : '680 15px ';
  for (const pin of pins) {
    const p = pin.place;
    if (pin.dot && p.rank !== 1) continue;
    const name = mapName(p);
    ctx.font = (pin.selected ? activeType : type) + font;
    const options = labelOptions(name, pin, b);
    pin.label = chooseLabel(pin, options, placed, clear);
    // For the selection or main landmark, keep a dot for any neighboring
    // icon that would cover the name after all full-size layouts fail.
    if (!pin.label && (pin.selected || (!selected && p.rank === 1))) {
      const spot = options.find(({ x, y, w, h }) => fits(x, y, w, h, 4, pin, true));
      if (spot) {
        const { x, y, w, h } = spot;
        for (const box of boxes) {
          const other = box[4];
          if (other && other !== pin && !other.dot && overlaps(box, x, y, w / 2 + 4, h / 2 + 4)) {
            other.dot = true;
            box.splice(0, 4, other.x - 5, other.y - 5, other.x + 5, other.y + 5);
          }
        }
        pin.label = spot;
      }
    }
    if (pin.label) placed.push({ pin, options, name });
  }
  for (const { pin } of placed) {
    const { x, y, w, h } = pin.label;
    occupy(x, y, w + 14, h + 12);
  }
  routeAndLocation();
  for (const { pin, name } of placed) {
    const p = pin.place;
    const { x, y, lines } = pin.label;
    const tint = isDark() ? categoryLight[p.c] : categoryInk[p.c];
    ctx.font = (pin.selected ? activeType : type) + font;
    if (p.i !== hoverKey)
      lines.forEach((s, i) =>
        label(s, x, y - (lines.length - 1) * 7.5 + i * 15, pin.selected ? tint : ink.pin)
      );
    used.add(name);
  }
  function baseLabel(pos, name, style = 'area', angle = 0) {
    const { x, y } = screenXY(pos);
    if (y < b.t || x < b.l || y > b.b || x > b.r || used.has(name) || !name) return;
    const large = style === 'area',
      water = style === 'river',
      local = style === 'local';
    if ((large && V.z > 260) || (water && V.z > 190) || (local && V.z < 65)) return;
    const string = large ? name.toUpperCase() : name;
    ctx.font =
      (large ? '625 11px ' : water ? 'italic 600 12px ' : local ? '575 11.5px ' : '530 11px ') + font;
    if (large) ctx.letterSpacing = '1.35px';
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
  if (V.z > 95 && settings.labels !== 'quiet') {
    let n = Math.floor((b.w * b.h) / (mobile.matches ? 58000 : 62500));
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
        if (count > 43 || used.has(s.name) || (s.len * V.z) / 1000 < 94) continue;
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
  const obstacles = mapObstacles();
  ctx.setTransform(V.ratio, 0, 0, V.ratio, 0, 0);
  paintTerrain();
  ctx.clearRect(0, 0, V.w, V.h);
  markers = makeMarkers(obstacles);
  mapLabels(obstacles);
  $('pins').style.setProperty('--dot-size', dotDiameter() + 'px');
  const next = new Map(markers.map(markerPart));
  for (const [k, el] of drawn) if (!next.has(k)) el.remove();
  drawn = next;
  const km =
    [0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500].filter((n) => n * V.z < 87).pop() || 0.02;
  const b = viewBox();
  $('scale').hidden = mobile.matches && markers.some((m) => m.x < km * V.z + 32 && m.y > b.b - 50);
  $('scale').style.width = km * V.z + 'px';
  $('scale').innerHTML = '<span>' + niceDistance(km) + '</span>';
}
function clearMapHover() {
  if (hoverKey) {
    const row = $('guide').querySelector('.row.highlight');
    if (row) row.classList.remove('highlight');
    hoverKey = '';
    scheduleMap();
  }
  $('tip').hidden = true;
}
function hoverMarker(m, fromList = false) {
  if (!m || mobile.matches || pointers.size || (selected && fromList) || !matchMedia('(hover:hover)').matches)
    return;
  const p = m.place,
    tip = $('tip');
  clearMapHover();
  hoverKey = p.i;
  const row = ($('placeChoices') || $('results')).querySelector('[data-open="' + p.i + '"]');
  if (!fromList && row) row.closest('.row')?.classList.add('highlight');
  scheduleMap();
  tip.innerHTML = esc(p.n) + '<small>' + esc(cats[p.c] + ' · ' + p.z) + '</small>';
  tip.hidden = false;
  const x = clamp(m.x - tip.offsetWidth / 2, viewBox().l + 3, viewBox().r - tip.offsetWidth - 7);
  const below = m.y - tip.offsetHeight < viewBox().t + 60;
  tip.classList.toggle('below', below);
  tip.style.setProperty('--tip-x', m.x - x + 'px');
  tip.style.left = x + 'px';
  tip.style.top = (below ? m.y + 28 : m.y - tip.offsetHeight - 28) + 'px';
}
// Only a pointer tap on a crowded dot needs a chooser. Start with the
// nearest place and include direct neighbors, never a chain of overlaps.
function placesAtDot(m) {
  const diameter = dotDiameter();
  const nearby = markers
    .filter((q) => q.dot && q.place !== m.place && distance(m, q) < diameter)
    .sort((a, b) => distance(m, a) - distance(m, b));
  return [m.place, ...nearby.map((q) => q.place)];
}
function openMarker(m, fromPointer = false) {
  if (!m) return;
  clearMapHover();
  const rows = m.dot && fromPointer ? placesAtDot(m) : [m.place];
  if (walkUI.openPin(rows)) return;
  if (rows.length > 1) showGroup(rows);
  else openPlace(m.place.i, { sibling: true, fromMap: true });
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
  return markers.find(
    (m) =>
      m.label && Math.abs(m.label.x - x) < m.label.w / 2 + 1 && Math.abs(m.label.y - y) < m.label.h / 2 + 1
  );
}
// Touch targets can overlap even when the dots are distinct. Pick the
// closest visible center so that paint order never decides a close tap.
function nearestMarker(e) {
  let hit = e.target.closest('.marker')?.marker;
  // Names never cover the visible part of a pin, but can overlap its
  // invisible padding. Let those taps reach the street or map beneath.
  if (!hit || namedPlace(e.clientX, e.clientY)) return;
  const point = { x: e.clientX, y: e.clientY };
  let best = distance(hit, point);
  if (hit.selected && best <= 18) return hit;
  for (const m of markers) {
    if (Math.abs(m.x - point.x) >= best || Math.abs(m.y - point.y) >= best) continue;
    const d = distance(m, point);
    if (d < best) {
      best = d;
      hit = m;
    }
  }
  // Keep the full hit area except where its invisible padding would
  // intercept a street. A tap on the visible pin always wins.
  const radius = hit.dot ? 7 : hit.selected ? 19 : mobile.matches ? 15 : 16;
  if (best > radius && walkUI.cursor(point.x,point.y,5) === 'pointer') return;
  return hit;
}
function setupMapEvents() {
  const surface = $('map');
  surface.addEventListener('pointermove', (e) => {
    if (drag || e.pointerType === 'touch') return;
    const hit = nearestMarker(e);
    const cursor = walkUI.cursor(e.clientX, e.clientY);
    canvas.style.cursor = cursor;
    $('pins').style.cursor = hit ? 'pointer' : cursor || 'grab';
    if (hit && hit.place.i !== hoverKey) hoverMarker(hit);
    else if (!hit && hoverKey) clearMapHover();
  });
  surface.addEventListener('pointerleave', clearMapHover);
  surface.addEventListener('pointerdown', (e) => {
    if ((e.target !== canvas && !e.target.closest('.marker')) || e.button !== 0) return;
    clearMapHover();
    cancelAnimationFrame(glide);
    zoomTarget = null;
    const point = { x: e.clientX, y: e.clientY };
    pointers.set(e.pointerId, point);
    if (!drag)
      drag = {
        origin: point,
        marker: nearestMarker(e),
        moved: false,
      };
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
    const { marker, moved } = drag;
    drag = null;
    if (moved || e.type !== 'pointerup') return;
    if (marker) openMarker(marker, true);
    else if (walkUI.tap(e.clientX, e.clientY)) return;
    else if (beforeDetail) dismissPlace();
    else if (mobile.matches && root.dataset.sheet === 'half') setSheet('peek');
  }
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture'])
    surface.addEventListener(event, end);
  // Pointerup already handles taps. Suppress the synthetic click that
  // can hit (and dismiss) a sheet that just opened under the finger.
  surface.addEventListener(
    'touchend',
    (e) => {
      if (e.cancelable && (e.target === canvas || e.target.closest('.marker'))) e.preventDefault();
    },
    { passive: false }
  );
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
  canvas.addEventListener('dblclick', (e) => {
    if (!walkUI.cursor(e.clientX, e.clientY)) zoomBy(1.8, e.clientX, e.clientY);
  });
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
