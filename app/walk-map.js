// Index the same physical edges the planner grades. A walk can run the
// other way, double back or use a great stretch as a connector. In all
// three cases it belongs in the list once, under the best recorded grade.
function walkStreetIndex(net, walks) {
  const edges = new Map();
  function include(item, featured) {
    for (const [i, signed] of item.path.entries()) {
      const id = Math.abs(signed), section = net.sectionAt(id);
      if (section.quality < 2) continue;
      if (!edges.has(id)) {
        edges.set(id, {
          id, section, a:net.points[net.from(id)], b:net.points[net.to(id)],
          name:section.street || net.road(id) || section.title,
          url:'at/'+item.id+'/'+i, walks:[],
        });
      }
      const list = edges.get(id).walks;
      if (featured && list.at(-1) !== item) list.push(item);
    }
  }
  for (const w of walks) include(w,true);
  for (const p of net.data.passages || []) include(p,false);
  return edges;
}

function alongLine(x,y,a,b) {
  const dx = b.x-a.x, dy = b.y-a.y;
  return clamp(((x-a.x)*dx+(y-a.y)*dy)/(dx*dx+dy*dy || 1),0,1);
}
function lineDistance(x,y,a,b) {
  const f = alongLine(x,y,a,b);
  return Math.hypot(x-a.x-f*(b.x-a.x), y-a.y-f*(b.y-a.y));
}
function streetPoint({ a,b,fraction=.5 }) {
  return screenXY({ x:a.x+(b.x-a.x)*fraction, y:a.y+(b.y-a.y)*fraction });
}

// Geometry lives in city-local kilometres. Reuse both strokes across pans
// and zooms. A hit is measured against the line, never just its endpoints.
function walkStreets(net, walks) {
  const edges = walkStreetIndex(net,walks), pages = new Map();
  for (const edge of edges.values()) pages.set(edge.url,edge);
  function paths(list) {
    const routes = list && new Set(list);
    const lines = [new Path2D(),new Path2D()], shown = [];
    for (const edge of edges.values()) {
      // A shared street in a filtered list should only select a matching walk.
      const matches = routes ? edge.walks.filter(w => routes.has(w)) : edge.walks;
      if (routes && !matches.length) continue;
      const { a,b,section } = edge, path = lines[section.quality-2];
      path.moveTo(a.x,a.y);
      path.lineTo(b.x,b.y);
      shown.push(routes ? { ...edge, walks:matches } : edge);
    }
    return { lines,shown };
  }
  const all = paths(), surface = $('walkStreets'), paint = surface.getContext('2d');
  let current = all, bitmap, rendered;
  function hit(x,y,pad) {
    x = V.x + (x-V.ox)/V.z;
    y = V.y + (y-V.oy)/V.z;
    let best = pad/V.z, match;
    for (const edge of current.shown) {
      const { a,b } = edge;
      if (x < Math.min(a.x,b.x)-best || x > Math.max(a.x,b.x)+best ||
          y < Math.min(a.y,b.y)-best || y > Math.max(a.y,b.y)+best) continue;
      const d = lineDistance(x,y,a,b);
      if (d < best) { best = d; match = edge; }
    }
    return match && { ...match, fraction:alongLine(x,y,match.a,match.b) };
  }
  // Use the same padded extent and transform as the street map. Only
  // redraw thousands of segments when the basemap or walk filter changes.
  function render() {
    const { w,h,x,y,z,ox,oy,theme:dark } = texture;
    const width = clamp(2.1+z*.014,2.35,5.4);
    const style = getComputedStyle(root);
    const shades = ['--worthwhile','--exceptional'].map(name => style.getPropertyValue(name).trim());
    surface.width = terrain.width;
    surface.height = terrain.height;
    surface.style.width = w+'px';
    surface.style.height = h+'px';
    paint.setTransform(surface.width/w,0,0,surface.height/h,0,0);
    paint.translate(ox-x*z,oy-y*z);
    paint.scale(z,z);
    paint.lineCap = 'round';
    paint.lineJoin = 'round';
    // Paint casings together so they never cut gaps through a junction.
    for (const outline of [true,false]) {
      current.lines.forEach((path,i) => {
        paint.strokeStyle = outline ? (dark ? '#182830' : '#ffffff') : shades[i];
        paint.lineWidth = (width*(i ? 1.15 : .89)+(outline ? 2 : 0))/z;
        paint.stroke(path);
      });
    }
    bitmap = texture;
    rendered = current;
  }
  function draw(faded) {
    if (bitmap !== texture || rendered !== current || !surface.width) render();
    surface.style.transform = terrain.style.transform;
    surface.style.opacity = faded ? '.29' : '1';
  }
  return { draw,hit, find:url => pages.get(url), filter:list => { current = list ? paths(list) : all; } };
}

// The map and list use the same projected route lines. Labels can move to
// make room, but junctions and endpoints stay at their actual coordinates.
function walkMap() {
  let targets = [], lines = [], palette;
  const type = '-apple-system,BlinkMacSystemFont,Inter,"Segoe UI",sans-serif';
  function offset(points, fraction) {
    let m = 0;
    for (let j = 1; j < points.length; j++) m += distance(points[j-1],points[j]);
    let d = fraction * m;
    for (let j = 1; j < points.length; j++) {
      const a = points[j-1], b = points[j], length = distance(a,b);
      if (length && length >= d) return { x:a.x+(b.x-a.x)*d/length, y:a.y+(b.y-a.y)*d/length };
      d -= length;
    }
    return points.at(-1);
  }
  function draw(scene, boxes) {
    const dark = isDark(), b = viewBox();
    if (palette?.dark !== dark) {
      const style = getComputedStyle(root);
      const color = key => style.getPropertyValue('--route-'+key).trim();
      palette = { dark, yellow:color('line'), edge:color('edge'), ink:color('ink'), onYellow:color('on-yellow') };
    }
    const { yellow, edge, ink, onYellow } = palette;
    const paper = dark ? '#1d242f' : '#fff', shadow = dark ? '#101825e6' : '#fff';
    const faded = dark ? '#538ecc' : '#699ee6';
    const muted = dark ? '#a38d44' : '#efd57c';
    const paths = scene.paths.map(p => ({ ...p, pts:p.points.map(screenXY) }));
    const anchors = [], busy = [], track = [];
    lines = [];
    targets = [];
    ctx.save();
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    function stroke(points, color, width) {
      ctx.beginPath();
      for (const point of points) ctx.lineTo(point.x, point.y);
      ctx.lineWidth = width;
      ctx.strokeStyle = color;
      ctx.stroke();
    }
    function dot(p, radius, color, edge, size = 2) {
      ctx.beginPath();
      ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
      if (edge) {
        ctx.strokeStyle = edge;
        ctx.lineWidth = size;
        ctx.stroke();
      }
    }
    const inside = (x,y,dx,dy) => x-dx>b.l+4 && x+dx<b.r-4 && y-dy>b.t+4 && y+dy<b.b-4;
    const canFit = (x,y,w,h) => inside(x,y,w,h) && !boxes.some(box => overlaps(box,x,y,w+4,h+3));
    function occupy(x,y,rx,ry,action) {
      const rect = [x-rx, y-ry, x+rx, y+ry];
      boxes.push(rect);
      if (action) targets.push({ rect, action });
    }
    for (const p of paths) {
      const { kind, pts, action } = p;
      if (pts.length < 2) continue;
      const overview = kind === 'overview', alt = kind === 'alt', dim = kind === 'dim';
      const width = overview ? clamp(V.z * .035, 3.4, 5) : alt || dim ? 4.6 : 6;
      const color = alt ? (dark ? '#899bb0' : '#8c9bae') : overview ? faded : dim ? muted : yellow;
      const visible = [];
      for (let i = 1; i < pts.length; i++) {
        const u = pts[i-1], v = pts[i];
        if (Math.max(u.x,v.x) < b.l-10 || Math.min(u.x,v.x) > b.r+10 ||
            Math.max(u.y,v.y) < b.t-10 || Math.min(u.y,v.y) > b.b+10) continue;
        // A shared stretch belongs to the selected line. Only the part
        // where two alternatives diverge should switch the selection.
        if (action || kind === 'path') lines.push({ a:u, b:v, action:action || '' });
        visible.push(pts[i]);
        if (!alt) {
          const count = Math.max(1,Math.ceil(distance(u,v) / 17));
          for (let j = 0; j < count; j++) track.push({ x:u.x + j*(v.x-u.x)/count, y:u.y + j*(v.y-u.y)/count });
        }
      }
      if (!visible.length) continue;
      stroke(pts, shadow, width + (overview ? 2.5 : 4));
      // Yellow needs a fine edge against white streets and light park paths.
      if (!dark && !alt && !overview) stroke(pts, dim ? '#c4a44c' : edge, width + 1.8);
      stroke(pts, color, width);
      if (p.label || p.duration) {
        anchors.unshift({ action, label:p.label || p.duration, duration:p.duration,
          line:p.labelLine?.map(screenXY) || pts, radius:4,
          type:overview ? 'overview' : alt ? 'alt' : 'walk' });
      }
      // Simple chevrons convey direction without numbering every bend.
      if (kind !== 'path' && kind !== 'leg') continue;
      let next = 96;
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i-1], z = pts[i], length = distance(a,z);
        while (length > 0 && next < length) {
          const f = next / length;
          if (length >= 15 && next > 6 && length - next > 6) {
            ctx.save();
            ctx.translate(a.x+f*(z.x-a.x),a.y+f*(z.y-a.y));
            ctx.rotate(Math.atan2(z.y-a.y,z.x-a.x));
            stroke([{ x:-2.2,y:-3.5 },{ x:1.8,y:0 },{ x:-2.2,y:3.5 }],onYellow,1.8);
            ctx.restore();
          }
          next += 157;
        }
        next -= length;
      }
    }
    const labels = [];
    for (const item of scene.marks) {
      const { label, action, type:kind } = item;
      const p = screenXY(item.point);
      const { x,y } = p, terminal = kind === 'start' || kind === 'finish' || kind === 'loop';
      const radius = terminal ? 10 : kind === 'stop' ? 8 : 4.3;
      if (!inside(x,y,1,1)) continue;
      if (blocked(p,boxes,radius+2)) {
        // A place pin often sits right on an endpoint. Preserve its name
        // and hit target, then label the start or finish alongside it.
        if (terminal || kind === 'stop') labels.push({ ...item, x,y, radius:16, label:item.short });
        continue;
      }
      if (busy.some(q => distance(q,p) < q.radius + radius + (terminal ? 0 : 4))) continue;
      if (terminal) {
        ctx.save();
        ctx.shadowColor = '#152b563f'; ctx.shadowBlur = 6; ctx.shadowOffsetY = 1;
        dot(p,radius,paper);
        ctx.restore();
        dot(p,radius-1,kind === 'finish' ? (dark ? '#ff837c' : '#ec4f42') : yellow,paper,2.6);
        if (kind !== 'finish') dot(p,3.5,onYellow);
        else { ctx.fillStyle = paper; ctx.fillRect(x-3,y-3,6,6); }
      } else if (kind === 'stop') {
        dot(p,radius,paper,edge,3.6);
      } else {
        dot(p,radius,paper,edge,2.4);
      }
      busy.push({ ...p,radius });
      occupy(x,y,radius+2,radius+2,action);
      if (label) labels.push({ ...item, x,y,radius });
    }
    for (const item of labels.concat(anchors)) {
      const { label, short, action, type:kind, radius } = item;
      let { x,y } = item;
      const primary = ['start','finish','loop','stop','walk'].includes(kind);
      const plate = primary || kind === 'alt';
      const small = mobile.matches && plate;
      ctx.font = (primary && !small ? '665 13px ' : '605 12px ') + type;
      const put = (text, compact = false) => {
        const rx = ctx.measureText(text).width / 2 + (small ? 6 : plate ? 9 : 2), ry = small ? 11 : plate ? 13 : 8;
        const sx = rx + radius + 5, sy = ry + radius + 5;
        const align = clamp(x,b.l+rx+7,b.r-rx-7) - x;
        const offsets = [[sx,0],[-sx,0],[align,-sy],[align,sy],[sx,-sy],[sx,sy],[-sx,-sy],[-sx,sy]];
        if (primary) offsets.push([0,-sy*1.5],[0,sy*1.5]);
        const fits = offsets.filter(([dx,dy]) => canFit(x+dx,y+dy,rx,ry));
        const chosen = fits.find(([dx,dy]) =>
          !track.some(p => Math.abs(p.x-x-dx) < rx+3 && Math.abs(p.y-y-dy) < ry+4)
        ) || (primary && fits.find(([dx,dy]) =>
          !track.some(p => Math.abs(p.x-x-dx) < rx-1 && Math.abs(p.y-y-dy) < ry-2)
        ));
        // On small screens the top walks can be surrounded by streets.
        // As a last resort use the position covering the least linework.
        const best = chosen || (compact && fits.sort((a,b) => cost(a)-cost(b))[0]);
        function cost([dx,dy]) {
          return track.filter(p => Math.abs(p.x-x-dx) < rx+3 && Math.abs(p.y-y-dy) < ry+4).length;
        }
        if (!best) return false;
        const tx = x+best[0], ty = y+best[1];
        ctx.save();
        if (plate) {
          ctx.fillStyle = kind === 'walk' ? yellow : paper;
          ctx.shadowColor = dark ? '#0008' : '#152f5336';
          ctx.shadowBlur = 6; ctx.shadowOffsetY = 1.6;
          ctx.beginPath();
          ctx.roundRect(tx-rx,ty-ry,rx*2,ry*2,10);
          ctx.fill();
          ctx.shadowColor = 'transparent';
        } else {
          ctx.strokeStyle = shadow; ctx.lineWidth = 3.7;
          ctx.strokeText(text,tx,ty+.5);
        }
        ctx.fillStyle = kind === 'walk' ? onYellow : kind === 'alt' ? (dark ? '#e8eff7' : '#3c506d') :
          kind === 'finish' && text === short ? (dark ? '#ff9892' : '#b2332b') : ink;
        ctx.fillText(text,tx,ty+.5);
        ctx.restore();
        // Only explicit controls get a hit target. Tap through a street,
        // place or walk name to the actual geometry below it.
        const control = item.duration || text === short || kind === 'loop';
        occupy(tx,ty,rx+1,ry+2,control ? action : '');
        return true;
      };
      if (item.line) {
        // A pin can cover the midpoint. Try several sites on the same
        // stretch, staying on the correct side of a route comparison.
        let fallback, shown = false;
        const sites = plate ? [.5,.35,.65,.2,.8,.08,.92] : [.49,.27,.71,.11,.89];
        for (const fraction of sites) {
          const p = offset(item.line,fraction);
          if (!canFit(p.x,p.y,radius+1,radius+1)) continue;
          fallback ||= p;
          ({ x,y } = p);
          if (put(label)) { fallback = p; shown = true; break; }
        }
        if (fallback) {
          if (!shown && plate) {
            ({ x,y } = fallback);
            put(label,true);
          }
          if (kind !== 'alt') dot(fallback,radius,paper,kind === 'overview' ? faded : edge,2.4);
          occupy(fallback.x,fallback.y,radius+2,radius+2,action);
        }
      } else if (!put(label) && short) put(short,true);
    }
    // Base-map text must leave room for routes as well as the markers.
    for (const {x,y} of track) boxes.push([x-5,y-5,x+5,y+5]);
    ctx.restore();
  }
  function hit(x,y) {
    for (const {rect,action} of targets) if (overlaps(rect,x,y,7,8)) return action;
    let nearest = mobile.matches ? 17 : 10, match = '';
    for (const { a,b,action } of lines) {
      const d = lineDistance(x,y,a,b);
      if (d <= nearest) { nearest = d; match = action; }
    }
    return match;
  }
  return { draw, hit };
}
