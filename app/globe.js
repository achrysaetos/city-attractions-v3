// Each label is a real city button. The numbers only steer its leader line away
// from close neighbours at the opening view. Positions come from the city data.
const callouts = {
  bj: [-0.3, -0.26],
  sh: [-0.4, -0.13],
  sz: [-0.42, -0.025],
  hk: [-0.38, 0.23],
  sg: [-0.13, 0.22],
  ky: [0.09, -0.42],
  ty: [0.31, -0.14],
  os: [0.43, 0.1],
  tw: [0.46, 0.25],
};
function globeMarkup() {
  const buttons = Object.entries(cities).map(([id, c]) => {
    const desc = (c.city === c.native ? '' : c.native + ' · ') + counts(c.rows.length);
    return (
      '<button type="button" data-city="' +
      id +
      '" aria-pressed="' +
      (id === code) +
      '" aria-description="' +
      esc(desc) +
      '" title="' +
      esc(desc) +
      '">' +
      (id === code ? ico('check', 16) : '') +
      esc(c.city) +
      '</button>'
    );
  });
  return (
    '<div id="world">' +
    '<canvas id="stars" aria-hidden="true"></canvas>' +
    '<div id="earth"><canvas id="surface" aria-hidden="true"></canvas></div>' +
    '<canvas id="leaders" tabindex="0" role="img" aria-label="Globe. Use arrow keys to rotate, plus or minus to zoom, and Home to show all cities."></canvas>' +
    '<div id="cityNames" role="group" aria-label="Cities on the globe">' +
    buttons.join('') +
    '</div>' +
    '<div class="globe-tools"><span id="orbitHint">Drag to rotate</span>' +
    '<button type="button" id="showCities" hidden>' +
    ico('fit', 17) +
    'Show all cities</button>' +
    '<div class="globe-zoom"><button type="button" id="earthMinus" aria-label="Zoom out">' +
    ico('minus', 18) +
    '</button><button type="button" id="earthPlus" aria-label="Zoom in">' +
    ico('plus', 18) +
    '</button></div>' +
    '</div></div>'
  );
}

// Natural Earth 1, shaded relief and water, 1:50m. Decode only when opened.
let earthData, homeDisk;
function loadEarth() {
  if (!earthData) {
    const image = new Image();
    image.src = 'assets/earth.webp';
    earthData = image.decode().then(() => {
      const source = document.createElement('canvas');
      source.width = image.naturalWidth;
      source.height = image.naturalHeight;
      const context = source.getContext('2d', { willReadFrequently: true });
      context.drawImage(image, 0, 0);
      const texture = context.getImageData(0, 0, source.width, source.height);
      // Deepen the ocean while keeping the seafloor, snow and relief visible.
      const pixels = texture.data;
      for (let i = 0; i < pixels.length; i += 4) {
        const r = pixels[i],
          g = pixels[i + 1],
          b = pixels[i + 2];
        const water = clamp((b - r - 9) / 50, 0, 1);
        pixels[i] = (r * 1.77 - 212) * (1 - water) + (r * 0.62 - 62) * water;
        pixels[i + 1] = (g * 1.53 - 153) * (1 - water) + (g * 1.5 - 178) * water;
        pixels[i + 2] = (b * 1.17 - 85) * (1 - water) + (b * 1.65 - 197) * water;
      }
      return texture;
    });
  }
  return earthData;
}

// Inverse orthographic projection. Rendering just the visible disk keeps the
// cost bounded when zoomed and works on devices without a WebGL context.
function paintEarth(canvas, texture, view, moving) {
  const { width, height, radius, sin, cos, lon } = view;
  const w = Math.min(width, radius * 2),
    h = Math.min(height, radius * 2);
  // Supersample on low-density screens to smooth mountain ridges and coasts.
  const scale = Math.min(Math.max(1.5, devicePixelRatio), (moving ? view.dragSize : 1280) / Math.max(w, h));
  const sw = Math.round(w * scale),
    sh = Math.round(h * scale);
  if (canvas.width !== sw || canvas.height !== sh) {
    canvas.width = sw;
    canvas.height = sh;
  }
  canvas.style.width = w + 'px';
  canvas.style.height = h + 'px';
  const context = canvas.getContext('2d');
  if (view.atHome && homeDisk?.width === sw && homeDisk.height === sh) {
    context.putImageData(homeDisk, 0, 0);
    return;
  }
  const start = performance.now();
  const frame = context.createImageData(sw, sh),
    dest = frame.data;
  const src = texture.data,
    tw = texture.width,
    th = texture.height;
  const unit = tw / (2 * Math.PI),
    origin = (lon / 360 + 0.5) * tw;
  const dx = w / sw / radius,
    dy = h / sh / radius;
  for (let j = 0; j < sh; j++) {
    const y = (sh / 2 - j - 0.5) * dy;
    const edge = Math.sqrt(Math.max(0, 1 - y * y)) / dx;
    const first = Math.max(0, Math.ceil(sw / 2 - edge - 0.5));
    const last = Math.min(sw, Math.ceil(sw / 2 + edge - 0.5));
    for (let i = first; i < last; i++) {
      const x = (i + 0.5 - sw / 2) * dx,
        z = Math.sqrt(Math.max(0, 1 - x * x - y * y));
      let u = Math.floor(origin + unit * Math.atan2(x, z * cos - y * sin));
      if (u < 0) u += tw;
      else if (u >= tw) u -= tw;
      const v = Math.min(th - 1, Math.floor(th / 2 - unit * Math.asin(y * cos + z * sin)));
      const s = 4 * (v * tw + u),
        d = 4 * (j * sw + i);
      const sun = Math.min(1, Math.max(0, 0.77 * z + 0.57 * y - 0.37 * x + 0.17));
      const light = 0.19 + 0.81 * sun,
        rim = 1 - z,
        haze = rim * rim * rim * (0.3 + sun * 0.7);
      dest[d] = src[s] * light + haze * 85;
      dest[d + 1] = src[s + 1] * light + haze * 155 + 6;
      dest[d + 2] = src[s + 2] * light + haze * 210 + 18;
      dest[d + 3] = 255;
    }
  }
  context.putImageData(frame, 0, 0);
  if (!moving && view.atHome) homeDisk = frame;
  if (moving) {
    // Keep the names at full resolution. Adapt only the moving globe, then
    // paint the detail once the gesture has settled.
    const elapsed = performance.now() - start;
    if (elapsed > 18) view.dragSize = Math.max(256, view.dragSize - 64);
    else if (elapsed < 7) view.dragSize = Math.min(640, view.dragSize + 64);
  }
}

function starField(canvas, width, height, ratio) {
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const sky = canvas.getContext('2d');
  sky.scale(ratio, ratio);
  // Stable positions across resizes, with no continuous animation.
  let seed = 127;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  sky.fillStyle = '#dceeff';
  for (let i = 0; i < (width * height) / 950; i++) {
    sky.globalAlpha = 0.22 + 0.55 * random();
    sky.beginPath();
    sky.arc(random() * width, random() * height, 0.35 + random() ** 6 * 0.74, 0, Math.PI * 2);
    sky.fill();
  }
}

// Push labels apart within each column without ever moving their geographic anchors.
function placeLabels(labels, view, brush, hover) {
  const { width, height, radius, base, lon, sin, cos } = view;
  const radians = Math.PI / 180;
  const visible = [];
  brush.clearRect(0, 0, width, height);
  for (const p of labels) {
    const delta = (p.lng - lon) * radians;
    const front = Math.cos(delta) * p.cos;
    const depth = p.sin * sin + front * cos;
    p.x = width / 2 + radius * p.cos * Math.sin(delta);
    p.y = height / 2 - radius * (p.sin * cos - front * sin);
    p.button.hidden = depth <= 0.025 || p.x < 0 || p.x > width || p.y < 0 || p.y > height;
    if (p.button.hidden) continue;
    p.ideal = p.y + p.dy * Math.max(base, Math.min(238, height * 0.32));
    visible.push(p);
  }
  if (!visible.length) return;
  const edge = width < 480 ? 10 : 22;
  const top = height <= 480 ? 53 : 76,
    bottom = height - top;
  const middle = visible.reduce((sum, p) => sum + p.x, 0) / visible.length;
  const split = clamp(middle, 127, width - 127);
  // On narrow screens, give the southernmost city its own row below the
  // two columns so the leader never disappears under Hong Kong.
  const south = width < 415 && height > 480 && visible.find((p) => p.id === 'sg');
  let lastRow = top;
  for (const side of [-1, 1]) {
    const group = visible
      .filter((p) => p !== south && Math.sign(p.dx) === side)
      .sort((a, b) => a.ideal - b.ideal);
    const limit = bottom - (south ? 54 : 0);
    const gap = Math.min(58, (limit - top) / group.length);
    let prev = top - gap / 2;
    for (const [index, p] of group.entries()) {
      const left = side < 0 ? edge : split + 6;
      const right = side < 0 ? split - 6 : width - edge;
      p.cx = clamp(p.x + base * p.dx + (side * p.w) / 2, left + p.w / 2, right - p.w / 2);
      p.cy = clamp(p.ideal, prev + gap, limit - gap * (group.length - index - 0.5));
      prev = p.cy;
      lastRow = Math.max(lastRow, p.cy);
    }
  }
  if (south) {
    south.cx = clamp(south.x + base * 0.36, width * 0.5, width - edge - south.w / 2);
    south.cy = clamp(south.ideal, lastRow + 55, bottom - 24);
  }
  // Neighbouring cities can share a single pixel at this scale. Keep both
  // names available and branch their leaders from the same point.
  const dots = [];
  for (const p of visible) {
    p.button.style.transform =
      'translate(' + Math.round(p.cx - p.w / 2) + 'px,' + Math.round(p.cy - p.h / 2) + 'px)';
    let dot = dots.find((q) => distance(q, p) < 6);
    if (!dot) {
      dot = { x: p.x, y: p.y, active: false };
      dots.push(dot);
    }
    const active = p.id === code || p.id === hover;
    dot.active ||= active;
    brush.beginPath();
    brush.moveTo(dot.x, dot.y);
    brush.lineTo(p.cx, p.cy);
    brush.strokeStyle = '#01163466';
    brush.lineWidth = 2.5;
    brush.stroke();
    brush.strokeStyle = active ? '#fff' : '#f3faffc9';
    brush.lineWidth = active ? 1.8 : 1.2;
    brush.stroke();
  }
  for (const dot of dots) {
    const size = Math.min(1, Math.max(0.68, radius / 270)) * (dot.active ? 5 : 3.5);
    brush.beginPath();
    brush.arc(dot.x, dot.y, size, 0, Math.PI * 2);
    brush.fillStyle = dot.active ? '#0c80ff' : '#fff';
    brush.strokeStyle = dot.active ? '#fff' : '#12375fa6';
    brush.lineWidth = dot.active ? 2 : 1;
    brush.fill();
    brush.stroke();
    if (dot.active) {
      brush.beginPath();
      brush.arc(dot.x, dot.y, size * 2.3, 0, Math.PI * 2);
      brush.strokeStyle = '#ffffff80';
      brush.lineWidth = 1;
      brush.stroke();
    }
  }
}

function mountGlobe() {
  const world = $('world'),
    earth = $('earth'),
    surface = $('surface'),
    lines = $('leaders');
  const brush = lines.getContext('2d'),
    pointers = new Map();
  const home = { lat: 22, lon: 122, zoom: 1 };
  const view = { ...home, dragSize: 384 };
  const rad = Math.PI / 180;
  const labels = $$('button[data-city]', world).map((button) => {
    const id = button.dataset.city,
      [lat, lng] = cities[id].center;
    const [dx, dy] = callouts[id] || [lng < home.lon ? -0.4 : 0.4, 0];
    return { button, id, dx, dy, lng, sin: Math.sin(lat * rad), cos: Math.cos(lat * rad) };
  });
  let texture,
    hover,
    frame,
    refine,
    disposed = false;
  function draw(moving) {
    const { lat, zoom } = view;
    view.sin = Math.sin(lat * rad);
    view.cos = Math.cos(lat * rad);
    view.radius = view.base * zoom;
    earth.style.width = earth.style.height = view.radius * 2 + 'px';
    view.atHome = view.lon === home.lon && lat === home.lat && zoom === home.zoom;
    $('showCities').hidden = view.atHome;
    $('orbitHint').hidden = !view.atHome;
    $('earthMinus').disabled = zoom <= 0.7;
    $('earthPlus').disabled = zoom >= 4;
    if (texture) paintEarth(surface, texture, view, moving && !view.atHome);
    placeLabels(labels, view, brush, hover);
  }
  function schedule() {
    if (frame) return;
    frame = requestAnimationFrame(() => {
      frame = 0;
      draw(true);
      clearTimeout(refine);
      if (!view.atHome) refine = setTimeout(() => draw(false), 125);
    });
  }
  function resize() {
    const width = world.clientWidth,
      height = world.clientHeight;
    if (!width || !height) return;
    const ratio = Math.min(2, devicePixelRatio);
    view.width = width;
    view.height = height;
    view.base = Math.min(width * 0.458, height * 0.424);
    lines.width = Math.round(width * ratio);
    lines.height = Math.round(height * ratio);
    brush.scale(ratio, ratio);
    starField($('stars'), width, height, ratio);
    for (const p of labels) {
      p.button.hidden = false;
      p.w = p.button.offsetWidth;
      p.h = p.button.offsetHeight;
    }
    draw(false);
  }
  const observer = new ResizeObserver(resize);
  observer.observe(world);
  loadEarth()
    .then((data) => {
      if (disposed) return;
      texture = data;
      if (view.width) draw(false);
    })
    .catch(() => {
      // The site may have been opened on an intermittent connection.
      earthData = null;
      if (!disposed) {
        cityGrid();
        announce('The globe couldn’t load. Select a city from the grid.');
      }
    });

  function highlight(e) {
    if (!view.width) return;
    hover = e.target.closest('[data-city]')?.dataset.city;
    placeLabels(labels, view, brush, hover);
  }
  world.onpointerover = world.onfocusin = highlight;
  function rotate(dx, dy) {
    const step = 1 / (view.radius * rad);
    view.lon = ((((view.lon - dx * step) % 360) + 540) % 360) - 180;
    view.lat = clamp(view.lat + dy * step, -88, 88);
    schedule();
  }
  function zoom(factor) {
    view.zoom = clamp(view.zoom * factor, 0.7, 4);
    schedule();
  }
  function resetGlobe() {
    Object.assign(view, home);
    lines.focus({ preventScroll: true });
    schedule();
  }
  $('showCities').onclick = resetGlobe;
  $('earthPlus').onclick = () => zoom(1.4);
  $('earthMinus').onclick = () => zoom(1 / 1.4);
  function gesture() {
    const [a, b] = pointers.values();
    return b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, span: distance(a, b) } : a;
  }
  lines.onpointerdown = (e) => {
    if (e.button !== 0 || pointers.size >= 2) return;
    lines.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  };
  lines.onpointermove = (e) => {
    if (!pointers.has(e.pointerId)) return;
    const last = gesture();
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const next = gesture();
    if (last.span && next.span) zoom(next.span / last.span);
    rotate(next.x - last.x, next.y - last.y);
  };
  lines.onpointerup =
    lines.onpointercancel =
    lines.onlostpointercapture =
      (e) => pointers.delete(e.pointerId);
  world.addEventListener(
    'wheel',
    (e) => {
      e.preventDefault();
      zoom(Math.exp(-clamp(e.deltaY * (e.deltaMode ? 0.04 : 0.002), -0.5, 0.5)));
    },
    { passive: false }
  );
  world.onkeydown = (e) => {
    const step = view.base * 0.16;
    switch (e.key) {
      case 'ArrowLeft':
        rotate(-step, 0);
        break;
      case 'ArrowRight':
        rotate(step, 0);
        break;
      case 'ArrowUp':
        rotate(0, -step);
        break;
      case 'ArrowDown':
        rotate(0, step);
        break;
      case '+':
      case '=':
        zoom(1.4);
        break;
      case '-':
        zoom(1 / 1.4);
        break;
      case 'Home':
      case '0':
        resetGlobe();
        break;
      default:
        return;
    }
    e.preventDefault();
  };
  return () => {
    disposed = true;
    observer.disconnect();
    cancelAnimationFrame(frame);
    clearTimeout(refine);
  };
}
