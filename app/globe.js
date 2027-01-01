// City selection. The guide and the globe share a single set of city records.
const cityPicker = (() => {
  const world = $('world'),
    panel = $('worldPanel'),
    planet = $('planet'),
    canvas = $('earth');
  const input = $('cityQuery'),
    rows = $('cityRows'),
    pins = $('cityPins'),
    regions = $('regionBar'),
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
  // Region, country, city keys and local names for the editions of the atlas.
  // Build the groups from the cities actually present in the loaded edition.
  const destinations = [
    ['Asia', 'China', ['bj', 'gz', 'hk', 'sh', 'sz'], ['中国', '中國']],
    ['Asia', 'Japan', ['ky', 'os', 'ty'], ['日本', 'Nippon']],
    ['Asia', 'Singapore', ['sg'], ['新加坡']],
    ['Asia', 'South Korea', ['se'], ['Korea', '대한민국', '한국']],
    ['Asia', 'Taiwan', ['tw'], ['台灣', '臺灣']],
    ['Asia', 'Thailand', ['bk'], ['ไทย', 'ประเทศไทย']],
    ['Europe', 'Denmark', ['cp'], ['Danmark']],
    ['Europe', 'France', ['pa']],
    ['Europe', 'Italy', ['rm'], ['Italia']],
    ['Europe', 'Netherlands', ['am'], ['The Netherlands', 'Nederland', 'Holland']],
    ['Europe', 'Spain', ['bc'], ['España']],
    ['Europe', 'Switzerland', ['zh'], ['Schweiz', 'Suisse', 'Svizzera']],
    ['Europe', 'United Kingdom', ['lo'], ['UK', 'England', 'Great Britain', 'Britain']],
  ];
  const aliases = {
    bk: ['Krung Thep'],
    bj: ['Peking'],
    cp: ['Koebenhavn', 'Copenhague'],
    zh: ['Zuerich', 'Zurigo'],
    gz: ['Canton', '廣州'],
    ky: ['京都'],
    tw: ['台北市'],
  };
  const groups = new Map();
  const entries = Object.entries(cities).map(([id, c]) => {
    const [region, country, , otherNames = []] = destinations.find(([, , ids]) => ids.includes(id)) || [];
    const [lat, lon] = c.center;
    const names = [c.city, c.native, ...(aliases[id] || []), country, ...otherNames]
      .filter(Boolean)
      .map(norm);
    return { id, c, region, country, names, lat, lon, point: vector(lon, lat) };
  });
  function byCountry(a, b) {
    return (
      (a.region || '').localeCompare(b.region || '', 'en') ||
      (a.country || a.c.city).localeCompare(b.country || b.c.city, 'en') ||
      Number(b.id === code) - Number(a.id === code) ||
      a.c.city.localeCompare(b.c.city, 'en')
    );
  }

  let geography,
    camera,
    box,
    frame,
    flight,
    settle,
    region = '',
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
    let zoom = clamp(0.5 * Math.sqrt((1 + farthest) / Math.max(0.00001, 1 - farthest)), 1, 2.4);
    if (items.length > 1 && items[0].country && items.every((p) => p.country === items[0].country)) {
      // A country search can move beyond the hemisphere to separate close cities.
      zoom = clamp(0.48 / Math.acos(clamp(farthest, -1, 1)), zoom, 9.5);
    }
    return { lon, lat, zoom };
  }

  function measure() {
    if (!active()) return;
    const w = pins.clientWidth,
      h = pins.clientHeight;
    const phone = mobile.matches;
    const left = phone ? 0 : $('worldList').getBoundingClientRect().right + 10;
    const right = w - (phone ? 0 : Math.min(51, (w - left) * 0.05));
    const top = (phone ? regions : $('worldHeader')).getBoundingClientRect().bottom;
    const r = Math.max(1, Math.min((right - left) * 0.475, (h - top) * 0.472));
    world.classList.toggle('compact', r < 290);
    const ratio = Math.min(2.5, devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * ratio)) canvas.width = Math.round(w * ratio);
    const height = Math.round(planet.clientHeight * ratio);
    if (canvas.height !== height) canvas.height = height;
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
      controls: [$('worldTools').getBoundingClientRect()],
    };
    planet.style.setProperty('--cx', box.cx + 'px');
    planet.style.setProperty('--cy', box.cy + 'px');
    for (const p of entries) p.pin.hidden = false;
    for (const p of entries) {
      p.width = p.pin.offsetWidth;
      p.offset = null;
    }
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
    const land = palettes[dark ? 'dark' : 'day'];
    const sea = land.sea;
    const colors = [land.paper, land.green, sea, land.street, dark ? '#36516a' : '#a7d8f7'];

    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, w, canvas.height / ratio);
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
        ctx.lineWidth = (layer === 3 ? 1.6 : 1.1) * clamp(radius / 370, 0.58, 1.3);
        ctx.stroke(shape);
      }
    }
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, 2 * Math.PI);
    ctx.strokeStyle = dark ? '#7c9ab638' : '#629ac736';
    ctx.lineWidth = 2;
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
    layout(visible, moving);
    $('worldMinus').disabled = zoom <= 1;
    $('worldPlus').disabled = zoom >= 10;
  }

  const overlaps = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;

  // Keep a name attached to the same side of its dot. If a neighboring
  // dot closes the gap, try sliding just enough to clear its edge.
  function followDot(a, blocks, half) {
    const { x, y, r, p } = a;
    const { left, top, w, h } = box;
    const l = x + p.offset.dx,
      t = y + p.offset.dy - half;
    let label,
      best = 6;
    function tryAt(x1, y1) {
      x1 = clamp(x1, left + 1, w - p.width - 1);
      y1 = clamp(y1, top + 2, h - 2 * half - 2);
      const shift = Math.hypot(x1 - l, y1 - t);
      if (shift > best) return;
      const right = x1 + p.width,
        bottom = y1 + 2 * half;
      // Let existing names use the spare room inside the button padding.
      const ink = { left: x1 + 2.5, right: right - 2.5, top: y1 + 0.4, bottom: bottom - 0.4 };
      if (blocks.some((b) => overlaps(ink, b))) return;
      if (shift && Math.hypot(x - clamp(x, x1, right), y - clamp(y, y1, bottom)) > r + 16) return;
      label = { left: x1, right, top: y1, bottom };
      best = shift;
    }
    tryAt(l, t);
    if (!label) {
      for (const b of blocks) {
        tryAt(b.left - p.width, t);
        tryAt(b.right, t);
        tryAt(l, b.top - 2 * half);
        tryAt(l, b.bottom);
      }
    }
    return label;
  }

  // Coordinates belong to the geography. Only the label is free to move.
  // Try both sides of a dot and the space above and below a tight group.
  function layout(markers, moving) {
    const { w, h, left, top, font, controls } = box;
    const half = Math.ceil(font * 0.58);
    const blocks = markers.map(({ x, y, r }) => ({
      left: x - r - 1,
      right: x + r + 1,
      top: y - r - 1,
      bottom: y + r + 1,
    }));
    blocks.push(...controls);
    const now = performance.now();
    for (const a of markers) {
      a.choices = [];
      const { p } = a;
      if (!p.offset || p.offset.retryAt) continue;
      const label = followDot(a, blocks, half);
      if (label) {
        a.label = label;
        blocks.push(label);
      } else if (moving) {
        // Finish fading out the old name before revealing it elsewhere.
        p.offset.retryAt = now + 110;
      }
    }
    for (const a of markers) {
      const { x, y, r, p } = a;
      if (a.label || (moving && p.offset?.retryAt > now)) continue;
      const d = r + 2,
        u = p.width / 2;
      function candidate(dx, dy) {
        const l = Math.round(clamp(x + dx - u, left + 1, w - p.width - 1)),
          t = Math.round(y + dy - half);
        const rect = { left: l, right: l + p.width, top: t, bottom: t + half * 2 };
        if (l < left || t < top + 2 || rect.bottom > h - 2) return;
        if (blocks.some((b) => overlaps(rect, b))) return;
        // Favor labels close to their own dot, especially in dense groups.
        const dist = (b) => Math.hypot(clamp(b.x, l, rect.right) - b.x, clamp(b.y, t, rect.bottom) - b.y);
        const distance = dist(a);
        let closest = distance;
        for (const b of markers) closest = Math.min(closest, dist(b));
        rect.cost = distance + 0.35 * Math.abs(dy) + 2 * (distance - closest);
        a.choices.push(rect);
      }
      for (const side of [1, -1]) {
        for (const offset of [0, -1, 1, -2.3, 2.3, -3.4, 3.4]) {
          for (const gap of [0, 5, 12]) candidate(side * (u + d + gap), offset * half);
        }
        for (const offset of [0, -0.7, 0.7, -1, 1]) {
          for (const gap of [0, half, 2 * half + 2]) candidate(offset * u, side * (d + half + gap));
        }
      }
      a.choices.sort((a, b) => a.cost - b.cost);
    }
    // Try nearby placements first. For each name, reserve its rectangle and
    // continue with the city that has the fewest remaining alternatives.
    let tries;
    function place(todo) {
      if (!todo.length) return true;
      todo.sort((a, b) => a.choices.length - b.choices.length);
      const [next, ...rest] = todo;
      for (const label of next.choices) {
        if (++tries > 100) return false;
        const open = rest.map(({ city, choices }) => ({
          city,
          choices: choices.filter((r) => !overlaps(r, label)),
        }));
        if (open.every((b) => b.choices.length) && place(open)) {
          next.city.label = label;
          return true;
        }
      }
      return false;
    }
    const named = markers.filter((a) => a.choices.length);
    for (const limit of [17, 25, 36, Infinity]) {
      tries = 0;
      if (
        place(
          named.map((city) => ({
            city,
            choices: city.choices.filter((r) => r.cost <= limit),
          }))
        )
      )
        break;
    }
    markers.sort((a, b) => b.current - a.current || a.choices.length - b.choices.length);
    const shown = new Set();
    for (const a of markers) {
      const { p, x, y } = a;
      const btn = p.pin;
      const label = a.label || a.choices.find((r) => !markers.some((b) => b.label && overlaps(r, b.label)));
      a.label = label;
      if (label) {
        p.offset = { dx: label.left - x, dy: label.top + half - y };
      }
      const l = x + (p.offset?.dx || 0),
        t = y + (p.offset?.dy || 0) - 16;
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
    for (const p of entries) {
      if (!shown.has(p)) {
        p.pin.hidden = true;
        p.offset = null;
      }
    }
  }

  function redraw() {
    if (!active() || frame) return;
    frame = requestAnimationFrame(() => {
      frame = null;
      draw(!!settle || (dragged && contacts.size>0));
    });
  }
  function move(target) {
    cancelAnimationFrame(flight);
    // A requested view (Fit, region or search) has a repeatable layout
    // independent of where the globe was rotated before it.
    function arrive() {
      for (const p of entries) p.offset = null;
    }
    if (motion.matches) {
      arrive();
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
      if (t === 1) arrive();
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
      // A slow frame or a pause with a finger still down is part of
      // the same drag. Wait for release before settling the labels.
      if (!dragged || !contacts.size) redraw();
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
    if (!matches.some((p) => p.id === code)) filter('', '', false);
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
      (e) => {
        if (contacts.delete(e.pointerId) && dragged && !contacts.size && !settle) redraw();
      };
  planet.addEventListener(
    'click',
    (e) => {
      if (dragged && e.detail) {
        e.stopPropagation();
        return;
      }
      // Neighboring cities can be less than a pixel apart on the globe.
      // Names always open directly. Ambiguous taps on dots get a short list.
      // Pointer capture can retarget mouse clicks to the enclosing button.
      const dot = e.detail && document.elementFromPoint(e.clientX, e.clientY)?.closest('.world-pin i');
      if (!dot) return;
      const nearby = matches.filter((p) => {
        if (p.pin.hidden) return false;
        const point = p.pin.firstChild;
        if (point === dot) return true;
        const r = point.getBoundingClientRect();
        const distance = Math.hypot(e.clientX - r.x - r.width / 2, e.clientY - r.y - r.height / 2);
        return distance < r.width / 2 + 5;
      });
      if (nearby.length < 2) return;
      e.stopPropagation();
      showModal('sharedCities', 'Choose a city', '<div class="city-choices"></div>', { compact: true });
      const list = dialog.querySelector('.city-choices');
      for (const p of nearby) {
        const row = p.row.cloneNode(true);
        row.classList.remove('emphasis');
        list.append(row);
      }
    },
    true
  );

  function badge(id) {
    // Center each landmark in a circular crop.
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
    for (const region of new Set(entries.map((p) => p.region).filter(Boolean))) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.region = button.textContent = region;
      regions.append(button);
    }
    for (const button of $$('[data-region]', regions)) {
      button.onclick = () => {
        expand(false);
        filter('', button.dataset.region);
      };
    }
    for (const p of entries) {
      const key = p.country || p.c.city;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(p);
    }
    for (const [name, members] of groups) {
      const group = document.createElement('section');
      group.className = 'country';
      group.setAttribute('aria-label', name);
      if (members.length > 1) {
        group.classList.add('multi');
        const heading = document.createElement('h3');
        heading.textContent = name;
        group.append(heading);
      }
      rows.append(group);
      for (const p of members) p.group = group;
    }
    for (const p of entries) {
      const row = document.createElement('button'),
        pin = document.createElement('button');
      row.type = pin.type = 'button';
      row.className = 'city-row';
      pin.className = 'world-pin';
      row.dataset.city = pin.dataset.pinCity = p.id;
      row.title = p.c.native;
      pin.setAttribute('aria-label', p.c.city);
      const inline = p.country && p.country !== p.c.city && groups.get(p.country).length === 1;
      const essentials = p.c.rows.filter((place) => place.level === 'Essential').length;
      row.innerHTML =
        badge(p.id) +
        '<span class="city-copy"><span><strong class="name">' +
        esc(p.c.city) +
        '</strong>' +
        (inline ? '<span class="city-country">' + esc(p.country) + '</span>' : '') +
        '</span><small>' +
        counts(p.c.rows.length) +
        '<span class="sep">·</span>' +
        counts(essentials, 'Essential') +
        '</small></span>' +
        ico('check', 17);
      pin.innerHTML = '<i>' + ico('check') + '</i><span>' + esc(p.c.city) + '</span>';
      for (const el of [pin, row]) {
        const emphasize = (yes) => {
          row.classList.toggle('emphasis', yes);
          pin.classList.toggle('emphasis', yes);
        };
        el.onmouseenter = el.onfocus = () => emphasize(true);
        el.onmouseleave = el.onblur = () => emphasize(false);
      }
      pins.append(pin);
      p.row = row;
      p.pin = pin;
    }
  }
  function filter(value, nextRegion = region, animate = true) {
    region = nextRegion;
    for (const button of $$('[data-region]', regions)) {
      button.setAttribute('aria-pressed', button.dataset.region === region);
    }
    input.value = value;
    $('worldClear').hidden = !value;
    const query = norm(value);
    const scope = region ? entries.filter((p) => p.region === region) : entries;
    // 京都 means Kyoto, but it also appears at the end of 東京都 (Tokyo).
    const exact = query ? scope.filter((p) => p.names.includes(query)) : [];
    matches = exact.length ? exact : scope.filter((p) => p.names.some((s) => s.includes(query)));
    for (const p of entries) p.row.hidden = !matches.includes(p);
    for (const members of groups.values()) members[0].group.hidden = members.every((p) => p.row.hidden);
    $('citiesCount').textContent = matches.length + (matches.length === 1 ? ' city' : ' cities');
    $('worldCount').querySelector('button').disabled = matches.length < 2;
    $('noCities').hidden = !!matches.length;
    rows.hidden = !matches.length;
    rows.scrollTop = 0;
    cancelAnimationFrame(flight);
    if (animate && matches.length) move(fit(matches));
    else redraw();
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
  function positionRegions() {
    if (mobile.matches) world.insertBefore(regions, panel);
    else $('worldHeader').insertBefore(regions, $('worldHeader').querySelector('.world-actions'));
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
    entries.sort(byCountry);
    if (!geography) {
      geography = decode();
      populate();
    }
    positionRegions();
    for (const p of entries) {
      // Keep keyboard order and visual order together when the current city changes.
      p.group.append(p.row);
      for (const el of [p.row, p.pin]) {
        el.hidden = false;
        el.classList.remove('emphasis');
        if (p.id === code) el.setAttribute('aria-current', 'true');
        else el.removeAttribute('aria-current');
      }
    }
    filter('', '', false);
    camera = fit(entries);
    expand(false);
    $('map').inert = $('panel').inert = true;
    world.hidden = false;
    measure();
    const current = entries.find((p) => p.id === code);
    if (current.row.getBoundingClientRect().bottom > rows.getBoundingClientRect().bottom) {
      rows.scrollTop = current.group.offsetTop;
    }
    if (!motion.matches) {
      world.animate({ opacity: [0, 1] }, { duration: 170 });
      planet.animate({ transform: ['scale(1.14)', 'scale(1)'] }, { duration: 320, easing: 'ease-out' });
    }
    $('worldClose').focus({ preventScroll: true });
  }
  function close() {
    if (!active()) return;
    if (activeModal === 'sharedCities') dismiss();
    cancelAnimationFrame(flight);
    cancelAnimationFrame(frame);
    frame = null;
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
        else if (mobile.matches) expand(false);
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
  new ResizeObserver(measure).observe(pins);
  mobile.addEventListener('change', () => {
    if (!active()) return;
    expand(false);
    positionRegions();
    measure();
  });
  const visibleCities = () => matches.map((p) => [p.id, p.c]);
  return { active, open, close, select, redraw, keydown, visibleCities };
})();
