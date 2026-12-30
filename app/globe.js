// City selection. The guide and the globe share a single set of city records.
const cityPicker = (() => {
  const world = $('world'),
    panel = $('worldPanel'),
    planet = $('planet'),
    canvas = $('earth');
  const input = $('cityQuery'),
    rows = $('cityRows'),
    pins = $('cityPins'),
    grip = $('worldGrip');
  const active = () => !world.hidden;
  const rad = Math.PI / 180;
  const wrap = (deg) => deg - 360 * Math.floor((deg + 180) / 360);
  const vector = (lon, lat) => [
    Math.cos(lat * rad) * Math.cos(lon * rad),
    Math.cos(lat * rad) * Math.sin(lon * rad),
    Math.sin(lat * rad),
  ];
  const dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
  const aliases = {
    bk: ['Krung Thep'],
    bj: ['Peking'],
    cp: ['Koebenhavn', 'Copenhague'],
    zh: ['Zuerich', 'Zurigo'],
    gz: ['Canton', '廣州'],
    ky: ['京都'],
    sg: ['新加坡'],
    tw: ['台北市'],
  };
  const entries = Object.entries(cities)
    .map(([id, c]) => {
      const [lat, lon] = c.center;
      const names = [c.city, c.native, ...(aliases[id] || [])].map(norm);
      return { id, c, names, lat, lon, point: vector(lon, lat) };
    })
    .sort((a, b) => a.c.city.localeCompare(b.c.city, 'en'));

  let geography,
    camera,
    box,
    frame,
    flight,
    settle,
    matches = entries;
  // Decode once, on first use. Project from cached unit vectors on every frame.
  function decode() {
    const bytes = atob(worldVectors);
    let offset = 0;
    function read() {
      let v = 0,
        shift = 0,
        b;
      do {
        b = bytes.charCodeAt(offset++);
        v |= (b & 127) << shift;
        shift += 7;
      } while (b & 128);
      return v;
    }
    function delta() {
      const n = read();
      return (n >>> 1) ^ -(n & 1);
    }
    return Array.from({ length: 5 }, () =>
      Array.from({ length: read() }, () => {
        const lon = delta(),
          lat = delta();
        const paths = Array.from({ length: read() }, () => {
          let x = lon * 100,
            y = lat * 100;
          const path = new Float32Array(read() * 4);
          for (let i = 0; i < path.length; i += 4) {
            x += delta();
            y += delta();
            path.set(vector(x / 100, y / 100), i);
            // Always retain the shared edges of adjacent 10° tiles.
            path[i + 3] = x % 1000 === 0 || y % 1000 === 0;
          }
          return path;
        });
        return { center: vector(lon, lat), paths };
      })
    );
  }

  // Find the smallest longitude interval containing the matches, even across
  // the date line. When the cities span the world, start on the current side.
  function fit(items) {
    const lons = items.map((p) => p.lon).sort((a, b) => a - b);
    const lats = items.map((p) => p.lat);
    let gap = 0,
      lon = 0;
    for (let i = 0; i < lons.length; i++) {
      const next = lons[i + 1] ?? lons[0] + 360;
      if (next - lons[i] > gap) {
        gap = next - lons[i];
        lon = wrap(lons[i] + gap / 2 + 180);
      }
    }
    const middle = (Math.min(...lats) + Math.max(...lats)) / 2;
    const mean = lats.reduce((sum, n) => sum + n, 0) / lats.length;
    const lat = (middle + mean) / 2;
    const center = vector(lon, lat);
    const farthest = Math.min(...items.map((p) => dot(center, p.point)));
    if (farthest < 0.1) {
      const target = items.find((p) => p.id === code) || items[0];
      return { lon: target.lon, lat: target.lat, zoom: 1 };
    }
    // The widest angular separation determines how close the camera can get.
    const zoom = clamp(0.5 * Math.sqrt((1 + farthest) / Math.max(0.00001, 1 - farthest)), 1, 2.4);
    return { lon, lat, zoom };
  }

  function measure() {
    if (!active()) return;
    const w = planet.clientWidth,
      h = planet.clientHeight;
    const phone = mobile.matches;
    const left = phone ? 0 : panel.offsetLeft + panel.offsetWidth + 10;
    const right = w - (phone ? 0 : Math.min(62, (w - left) * 0.052));
    const top = phone && h > w * 0.62 ? $('worldHeader').getBoundingClientRect().bottom : 0;
    const r = Math.max(1, Math.min((right - left) * 0.482, (h - top) * 0.475));
    world.classList.toggle('compact', r < 275);
    const ratio = Math.min(2.5, devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * ratio)) canvas.width = Math.round(w * ratio);
    if (canvas.height !== Math.round(h * ratio)) canvas.height = Math.round(h * ratio);
    const style = getComputedStyle(pins);
    box = {
      w,
      h,
      left,
      top,
      r,
      cx: (left + right) / 2,
      cy: (top + h) / 2,
      ratio,
      size: parseFloat(style.getPropertyValue('--dot')),
      font: parseFloat(style.fontSize),
      controls: [$('worldTools'), ...$$('#worldHeader > *')].map((el) => el.getBoundingClientRect()),
    };
    planet.style.setProperty('--cx', box.cx + 'px');
    planet.style.setProperty('--cy', box.cy + 'px');
    for (const p of entries) p.pin.hidden = false;
    for (const p of entries) p.width = p.pin.offsetWidth;
    draw();
  }

  // Vertical perspective. At the lowest zoom we see a whole hemisphere.
  // Moving closer fills the disc with a region, then zooms into the surface.
  function draw(moving = false) {
    if (!active() || !box) return;
    const { w, h, cx, cy, ratio } = box;
    const ctx = canvas.getContext('2d');
    const { lon, lat, zoom } = camera;
    const m = Math.min(2.4, zoom),
      radius = (box.r * zoom) / m;
    if (box.radius !== radius) {
      box.radius = radius;
      planet.style.setProperty('--diameter', radius * 2 + 'px');
    }
    const a = (m * m - 1) / 2,
      limb = a / (1 + a);
    const center = vector(lon, lat);
    const cosL = Math.cos(lon * rad),
      sinL = Math.sin(lon * rad);
    const cosB = Math.cos(lat * rad),
      sinB = Math.sin(lat * rad);
    const cull = Math.cos(Math.acos(limb) + 7.2 * rad);
    const tolerance = moving ? Math.min(5, 6 / zoom) : 0;
    const dark = isDark();
    const sea = dark ? '#234564' : '#92d3fa';
    const colors = dark
      ? ['#405364', '#425f5c', sea, '#758490', '#6297b5']
      : ['#f1f0ec', '#bee6bd', sea, '#ffffff', '#86ceff'];

    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, w, h);
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, 2 * Math.PI);
    ctx.fillStyle = sea;
    ctx.fill();
    ctx.clip();
    ctx.lineCap = ctx.lineJoin = 'round';
    for (let layer = 0; layer < geography.length; layer++) {
      const shape = new Path2D();
      for (const tile of geography[layer]) {
        if (dot(center, tile.center) < cull) continue;
        for (const path of tile.paths) {
          let lastX, lastY;
          for (let i = 0; i < path.length; i += 4) {
            const x = path[i],
              y = path[i + 1],
              z = path[i + 2];
            const base = x * cosL + y * sinL;
            const dx = y * cosL - x * sinL,
              dy = base * sinB - z * cosB;
            const depth = base * cosB + z * sinB;
            // Keep vertices beyond the horizon outside the clipping circle.
            const scale =
              depth >= limb
                ? (radius * m) / (1 + a * (1 - depth))
                : (radius * (1 + (limb - depth) * 0.5)) / Math.max(0.001, Math.hypot(dx, dy));
            const px = cx + dx * scale,
              py = cy + dy * scale;
            if (i === 0) shape.moveTo(px, py);
            else {
              if (
                moving &&
                !path[i + 3] &&
                i + 4 < path.length &&
                Math.abs(px - lastX) + Math.abs(py - lastY) < tolerance
              )
                continue;
              shape.lineTo(px, py);
            }
            lastX = px;
            lastY = py;
          }
          if (layer < 3) shape.closePath();
        }
      }
      if (layer < 3) {
        ctx.fillStyle = colors[layer];
        ctx.fill(shape);
      } else {
        ctx.strokeStyle = colors[layer];
        ctx.lineWidth = (layer === 3 ? 2 : 1.38) * clamp(radius / 370, 0.58, 1.3);
        ctx.stroke(shape);
      }
    }
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, 2 * Math.PI);
    ctx.strokeStyle = dark ? '#72beea66' : '#72c8ffd9';
    ctx.lineWidth = clamp(radius / 100, 2, 6);
    ctx.stroke();
    ctx.restore();

    const visible = [];
    for (const p of matches) {
      const depth = dot(center, p.point);
      if (depth < limb) continue;
      const [x, y, z] = p.point,
        scale = (radius * m) / (1 + a * (1 - depth));
      const px = cx + scale * (y * cosL - x * sinL);
      const py = cy + scale * ((x * cosL + y * sinL) * sinB - z * cosB);
      const current = p.id === code,
        r = box.size * (current ? 0.825 : 0.5);
      if (px < box.left + r || px > w - r || py < box.top + r || py > h - r) continue;
      visible.push({ p, x: px, y: py, current, r });
    }
    layout(visible);
    $('worldMinus').disabled = zoom <= 1;
    $('worldPlus').disabled = zoom >= 10;
  }

  const overlaps = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;

  // In a tight group, make room on both sides for names before separating
  // individual dots. An isolated dot keeps its original position.
  function spread(markers) {
    const { size, font, left, w, top, h } = box;
    const step = Math.max(size + 5, font * 1.45, 23);
    const pending = new Set(markers);
    for (const first of pending) {
      const cluster = [first];
      pending.delete(first);
      for (const a of cluster) {
        for (const b of pending) {
          if (Math.hypot(a.x - b.x, a.y - b.y) > 1.7 * step) continue;
          cluster.push(b);
          pending.delete(b);
        }
      }
      if (cluster.length < 3) continue;
      // A slight tilt breaks ties between northwestern and southeastern dots.
      cluster.sort((a, b) => a.x - b.x + (a.y - b.y) / 4);
      const mid = Math.floor(cluster.length / 2);
      const center = cluster.reduce((sum, p) => sum + p.x, 0) / cluster.length;
      for (const side of [-1, 1]) {
        const group = side < 0 ? cluster.slice(0, mid) : cluster.slice(mid);
        group.sort((a, b) => a.y - b.y);
        const mean = group.reduce((sum, p) => sum + p.y, 0) / group.length;
        const gaps = group.map((a, i) =>
          i ? Math.max(step, a.r + group[i - 1].r + 5 + (group[i - 1].current ? size * 0.3 : 0)) : 0
        );
        let y = mean - gaps.reduce((sum, n) => sum + n, 0) / 2;
        for (const [i, a] of group.entries()) {
          y += gaps[i];
          a.y = clamp(y, top + a.r, h - a.r);
          a.side = side;
        }
      }
      // Only neighbors on the same line have to move for a long edge label.
      for (const a of cluster) {
        const edge = (b) => b.p.width + b.r * 2 + 9 - Math.max(0, Math.abs(b.y - a.y) - step) * 0.75;
        const axis = clamp(
          center,
          left + Math.max(...cluster.slice(0, mid).map(edge)),
          w - Math.max(...cluster.slice(mid).map(edge))
        );
        const offset = a.r + 3, margin = a.r + 6 + a.p.width;
        a.x = a.side < 0 ? clamp(a.x, left + margin, axis - offset) : clamp(a.x, axis + offset, w - margin);
      }
    }
  }

  // Dots for cities a few kilometres apart need separate tap targets. Push only
  // the colliding pairs apart in screen space. The geography never moves.
  function layout(markers) {
    const { w, h, left, top, size, font, controls } = box;
    if (camera.zoom < 1.5) spread(markers);
    // Bring the tip toward the anchor as space permits. In clusters,
    // preserve relative directions (e.g. Kyoto stays northeast of Osaka).
    const current = markers.find((p) => p.current);
    if (current) {
      const distance = Math.min(
        ...markers.map((p) => (p === current ? Infinity : Math.hypot(p.x - current.x, p.y - current.y)))
      );
      current.y -= clamp((distance - 3 * size) / 3, 0, current.r * 1.18);
    }
    for (let pass = 0; pass < 9; pass++) {
      for (const a of markers) {
        a.dx = a.dy = 0;
        for (const b of markers) {
          if (a === b) continue;
          const dx = a.x - b.x,
            dy = a.y - b.y;
          const d = Math.hypot(dx, dy);
          const tail = (a.current && dy < 0) || (b.current && dy > 0);
          const gap = Math.max(a.r + b.r + 4, font * 1.37, 23) + (tail ? size * 0.24 : 0);
          if (d >= gap) continue;
          const push = (gap - d) * 0.5;
          a.dx += push * (d ? dx / d : a.p.id < b.p.id ? -1 : 1);
          a.dy += push * (d ? dy / d : 0);
        }
      }
      for (const a of markers) {
        a.x = clamp(a.x + a.dx, left + a.r, w - a.r);
        a.y = clamp(a.y + a.dy, top + a.r, h - a.r * (a.current ? 1.4 : 1));
      }
    }
    const blocks = markers.map(({ x, y, r, current }) => ({
      left: x - r - 1,
      right: x + r + 1,
      top: y - r - 1,
      bottom: y + r * (current ? 1.38 : 1) + 1,
    }));
    // Try the sides first, then above/below and diagonals. Assign crowded
    // labels first so a long name doesn't force its neighbor off the map.
    for (const a of markers) {
      const { x, y, r, p } = a;
      const d = r + 2,
        half = Math.ceil(font * 0.575),
        u = p.width / 2;
      const above = -d - half,
        below = d + half + (a.current ? r * 0.4 : 0);
      const offsets = [
        [(a.side || 1) * (u + d), 0],
        [-(a.side || 1) * (u + d), 0],
        [0, above],
        [0, below],
        [u + d, -half],
        [u + d, half],
        [-u - d, -half],
        [-u - d, half],
        [u * 0.75, above],
        [-u * 0.75, above],
        [u * 0.75, below],
        [-u * 0.75, below],
        [0, above - half],
        [0, below + half],
      ];
      for (const n of [1.35, 1.8]) {
        for (const dy of [-half * n, half * n]) offsets.push([u + d, dy], [-u - d, dy]);
      }
      a.choices = [];
      for (const [dx, dy] of offsets) {
        const l = Math.round(x + dx - u),
          t = Math.round(y + dy - half);
        const rect = { left: l, right: l + p.width, top: t, bottom: t + half * 2 };
        if (l < left + 3 || rect.right > w - 3 || t < top + 2 || rect.bottom > h - 2) continue;
        if (blocks.some((b) => overlaps(rect, b)) || controls.some((b) => overlaps(rect, b))) continue;
        a.choices.push(rect);
      }
    }
    markers.sort((a, b) => a.choices.length - b.choices.length || b.current - a.current);
    let tries = 0;
    function place(i) {
      if (i === markers.length) return true;
      const a = markers[i];
      for (const rect of a.choices) {
        if (markers.some((b) => b.label && overlaps(rect, b.label))) continue;
        a.label = rect;
        if (++tries > 100 || place(i + 1)) return true;
        a.label = null;
      }
      return !a.choices.length && place(i + 1);
    }
    place(0);
    const shown = new Set();
    for (const a of markers) {
      const { p, x, y } = a;
      const btn = p.pin;
      const label = a.label || a.choices.find((r) => !markers.some((b) => b.label && overlaps(r, b.label)));
      a.label = label;
      const l = label ? label.left : x,
        t = label ? (label.top + label.bottom) / 2 - 16 : y;
      btn.hidden = false;
      btn.classList.toggle('dot-only', !label);
      if (!label) btn.title = p.c.city;
      else btn.removeAttribute('title');
      btn.style.left = l + 'px';
      btn.style.top = t + 'px';
      btn.firstChild.style.left = x - l + 'px';
      btn.firstChild.style.top = y - t + 'px';
      shown.add(p);
    }
    for (const p of entries) if (!shown.has(p)) p.pin.hidden = true;
  }

  function redraw() {
    if (!active() || frame) return;
    frame = requestAnimationFrame(() => {
      frame = null;
      draw(!!settle);
    });
  }
  function move(target) {
    cancelAnimationFrame(flight);
    if (motion.matches) {
      camera = target;
      redraw();
      return;
    }
    const from = camera,
      start = performance.now();
    function step(now) {
      const t = 1 - (1 - clamp((now - start) / 330, 0, 1)) ** 3;
      camera = {
        lat: from.lat + t * (target.lat - from.lat),
        lon: wrap(from.lon + t * wrap(target.lon - from.lon)),
        zoom: from.zoom + t * (target.zoom - from.zoom),
      };
      draw(t < 1);
      if (t < 1) flight = requestAnimationFrame(step);
    }
    flight = requestAnimationFrame(step);
  }
  function pan(dx, dy, zoom = 1) {
    cancelAnimationFrame(flight);
    clearTimeout(settle);
    settle = setTimeout(() => {
      settle = null;
      redraw();
    }, 120);
    const k = rad * box.r * camera.zoom;
    camera = {
      lon: wrap(camera.lon - dx / (k * Math.max(0.25, Math.cos(camera.lat * rad)))),
      lat: clamp(camera.lat + dy / k, -90, 90),
      zoom: clamp(camera.zoom * zoom, 1, 10),
    };
    redraw();
  }
  function magnify(factor, x = box.cx, y = box.cy) {
    const change = 1 - camera.zoom / clamp(camera.zoom * factor, 1, 10);
    pan((box.cx - x) * change, (box.cy - y) * change, factor);
  }
  $('worldFit').onclick = () => move(fit(matches.length ? matches : entries));
  $('worldCenter').onclick = () => {
    const [lat, lon] = city.center;
    if (input.value) filter('');
    move({ lat, lon, zoom: Math.max(camera.zoom, 2.4) });
  };
  $('worldPlus').onclick = () => magnify(1.35);
  $('worldMinus').onclick = () => magnify(1 / 1.35);
  planet.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault();
      const amount = e.deltaY * (e.deltaMode ? 16 : 1);
      magnify(Math.exp(clamp(-amount * 0.002, -0.45, 0.45)), e.clientX, e.clientY);
    },
    { passive: false }
  );
  planet.ondblclick = (e) => {
    if (!e.target.closest('button')) magnify(1.6, e.clientX, e.clientY);
  };
  const contacts = new Map();
  let dragged = false;
  planet.onpointerdown = (e) => {
    if (e.button || contacts.size >= 2) return;
    cancelAnimationFrame(flight);
    dragged = contacts.size > 0;
    contacts.set(e.pointerId, e);
    (e.target.closest('button') || planet).setPointerCapture(e.pointerId);
  };
  planet.onpointermove = (e) => {
    const prev = contacts.get(e.pointerId);
    if (!prev) return;
    const dx = e.clientX - prev.clientX,
      dy = e.clientY - prev.clientY;
    if (!dragged && Math.hypot(dx, dy) < 4) return;
    dragged = true;
    contacts.set(e.pointerId, e);
    if (contacts.size === 1) return pan(dx, dy);
    const other = [...contacts.values()].find((p) => p !== e);
    const dist = (p) => Math.max(8, Math.hypot(p.clientX - other.clientX, p.clientY - other.clientY));
    magnify(dist(e) / dist(prev), (e.clientX + other.clientX) / 2, (e.clientY + other.clientY) / 2);
    pan(dx / 2, dy / 2);
  };
  planet.onpointerup =
    planet.onpointercancel =
    planet.onlostpointercapture =
      (e) => contacts.delete(e.pointerId);
  planet.addEventListener(
    'click',
    (e) => {
      if (dragged && e.detail) e.stopPropagation();
    },
    true
  );

  function badge(id) {
    // Crops of the same landmarks that appear in each guide's header.
    const [color, x] = {
      am: ['#eb783a', 54],
      bc: ['#ed5375', 53],
      bk: ['#0d7dff', 31],
      bj: ['#fc7448', 47],
      cp: ['#0a9dcf', 65],
      gz: ['#15ae76', 57],
      hk: ['#a467ed', 37],
      ky: ['#f65998', 49],
      lo: ['#7762ef', 47],
      os: ['#229afa', 44],
      pa: ['#486ef6', 55],
      rm: ['#ed6b43', 65],
      se: ['#995bf3', 10],
      sh: ['#357cff', 6],
      sz: ['#10b4a4', 46],
      sg: ['#e9a30b', 25],
      tw: ['#9862ea', 42],
      ty: ['#f55796', 68],
      zh: ['#17af90', 53],
    }[id] || ['var(--blue)', 0];
    const art = landmarks[id]
      ? '<svg aria-hidden="true" viewBox="' +
        x +
        ' -3 110 98"><g fill="currentColor">' +
        landmarks[id] +
        '</g></svg>'
      : ico('globe');
    return '<span class="city-badge" style="--tint:' + color + '">' + art + '</span>';
  }
  function populate() {
    $('worldBrand').innerHTML = $('brandLine').innerHTML;
    for (const p of entries) {
      const row = document.createElement('button'),
        pin = document.createElement('button');
      row.type = pin.type = 'button';
      row.className = 'city-row';
      pin.className = 'world-pin';
      row.dataset.city = pin.dataset.pinCity = p.id;
      row.title = p.c.native;
      pin.setAttribute('aria-label', p.c.city);
      row.innerHTML =
        badge(p.id) +
        '<strong>' +
        esc(p.c.city) +
        '</strong>' +
        ico('check', 19) +
        '<small>' +
        counts(p.c.rows.length) +
        '</small>';
      pin.innerHTML = '<i>' + ico('check') + '</i><span>' + esc(p.c.city) + '</span>';
      for (const el of [pin, row]) {
        const emphasize = (yes) => {
          row.classList.toggle('emphasis', yes);
          pin.classList.toggle('emphasis', yes);
        };
        el.onmouseenter = el.onfocus = () => emphasize(true);
        el.onmouseleave = el.onblur = () => emphasize(false);
      }
      rows.append(row);
      pins.append(pin);
      p.row = row;
      p.pin = pin;
    }
  }
  function filter(value) {
    input.value = value;
    $('worldClear').hidden = !value;
    const query = norm(value);
    // 京都 means Kyoto, but it also appears at the end of 東京都 (Tokyo).
    const exact = query ? entries.filter((p) => p.names.includes(query)) : [];
    matches = exact.length ? exact : entries.filter((p) => p.names.some((s) => s.includes(query)));
    for (const p of entries) p.row.hidden = !matches.includes(p);
    $('noCities').hidden = !!matches.length;
    rows.scrollTop = 0;
    if (matches.length) move(fit(matches));
    redraw();
  }
  input.oninput = () => filter(input.value);
  input.onfocus = () => {
    if (mobile.matches) expand(true);
  };
  $('worldClear').onclick = () => {
    filter('');
    input.focus({ preventScroll: true });
  };
  function expand(yes) {
    if (!yes) input.blur();
    world.classList.toggle('expanded', yes);
    grip.setAttribute('aria-expanded', yes);
    grip.setAttribute('aria-label', (yes ? 'Collapse' : 'Expand') + ' city list');
    planet.inert = yes && mobile.matches;
  }
  let grabY;
  grip.onpointerdown = (e) => {
    if (!e.isPrimary || e.button !== 0) return;
    grabY = e.clientY;
    grip.setPointerCapture(e.pointerId);
  };
  grip.onpointerup = (e) => {
    if (!grip.hasPointerCapture(e.pointerId)) return;
    const dy = grabY - e.clientY;
    expand(Math.abs(dy) > 8 ? dy > 0 : !world.classList.contains('expanded'));
  };
  // The sheet can move before a browser synthesizes a click from a tap.
  // Cancel that click so it cannot select a row at the grip's old position.
  grip.addEventListener('touchend', (e) => e.preventDefault(), { passive: false });
  // Keyboard and assistive-technology activation has no pointer sequence.
  grip.onclick = (e) => {
    if (e.detail === 0) expand(!world.classList.contains('expanded'));
  };

  function open() {
    if (active()) return;
    dismiss();
    if (!geography) {
      geography = decode();
      populate();
    }
    $('worldSkyline').innerHTML = skyline(code, 'world');
    for (const p of entries) {
      for (const el of [p.row, p.pin]) {
        el.hidden = false;
        el.classList.remove('emphasis');
        if (p.id === code) el.setAttribute('aria-current', 'true');
        else el.removeAttribute('aria-current');
      }
    }
    input.value = '';
    $('worldClear').hidden = $('noCities').hidden = true;
    matches = entries;
    camera = fit(entries);
    expand(false);
    $('map').inert = $('panel').inert = true;
    world.hidden = false;
    rows.scrollTop = 0;
    measure();
    if (!motion.matches) {
      world.animate({ opacity: [0, 1] }, { duration: 170 });
      planet.animate({ transform: ['scale(1.14)', 'scale(1)'] }, { duration: 320, easing: 'ease-out' });
    }
    $('worldClose').focus({ preventScroll: true });
  }
  function close() {
    if (!active()) return;
    cancelAnimationFrame(flight);
    clearTimeout(settle);
    settle = null;
    contacts.clear();
    expand(false);
    world.hidden = true;
    $('map').inert = $('panel').inert = false;
    (mobile.matches ? $('mobileHeader').querySelector('.m-city') : $('cityButton')).focus({
      preventScroll: true,
    });
  }
  function select(id) {
    const different = id !== code;
    close();
    if (different) chooseCity(id);
    if (!motion.matches) {
      $('map').animate(
        { opacity: [0.5, 1], transform: ['scale(.95)', 'scale(1)'] },
        { duration: 250, easing: 'ease-out' }
      );
    }
  }
  $('worldClose').onclick = close;

  function keydown(e) {
    const key = e.key;
    if (key === 'Escape') {
      e.preventDefault();
      if (input.value) filter('');
      else if (world.classList.contains('expanded')) expand(false);
      else close();
      return;
    }
    if (((e.metaKey || e.ctrlKey) && key.toLowerCase() === 'k') || (key === '/' && e.target !== input)) {
      e.preventDefault();
      input.focus();
      input.select();
      return;
    }
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (!mobile.matches && e.target !== input && /^[\p{L}\p{N}]$/u.test(key)) {
      input.focus();
      return;
    }
    const index = matches.findIndex((p) => p.row === e.target);
    if (e.target === input || index >= 0) {
      if (key === 'Enter' && e.target === input && matches.length) {
        e.preventDefault();
        if (matches.length === 1) select(matches[0].id);
        else matches[0].row.focus();
      } else if (key === 'ArrowDown' || key === 'ArrowUp') {
        e.preventDefault();
        const next = index + (key === 'ArrowDown' ? 1 : -1);
        (next < 0 ? input : matches[next]?.row)?.focus();
      }
      return;
    }
    const step = box.r * 0.23;
    const shortcuts = {
      ArrowLeft: () => pan(step, 0),
      ArrowRight: () => pan(-step, 0),
      ArrowUp: () => pan(0, step),
      ArrowDown: () => pan(0, -step),
      '+': () => magnify(1.35),
      '=': () => magnify(1.35),
      '-': () => magnify(1 / 1.35),
      Home: () => $('worldFit').click(),
    };
    if (Object.hasOwn(shortcuts, key)) {
      e.preventDefault();
      shortcuts[key]();
    }
  }
  new ResizeObserver(measure).observe(planet);
  mobile.addEventListener('change', () => {
    if (active()) expand(false);
  });
  return { active, open, close, select, redraw, keydown };
})();
