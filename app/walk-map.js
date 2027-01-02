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

// Geometry lives in city-local kilometres. Reuse strokes across pans
// and zooms. A hit is measured against the line, never just its endpoints.
function walkStreets(net, walks) {
  const edges = walkStreetIndex(net,walks), pages = new Map();
  for (const edge of edges.values()) pages.set(edge.url,edge);
  const strokes = () => [new Path2D(),new Path2D(),new Path2D()];
  function add(lines,grade,a,b) {
    const line = lines[grade-1];
    line.moveTo(a.x,a.y);
    line.lineTo(b.x,b.y);
  }
  function paths(list) {
    const routes = list && new Set(list);
    const lines = strokes(), shown = [];
    for (const edge of edges.values()) {
      if (routes && !edge.walks.some(w => routes.has(w))) continue;
      add(lines,edge.section.quality,edge.a,edge.b);
      shown.push(edge);
    }
    return { lines,shown };
  }
  const all = paths(), surface = $('walkStreets'), paint = surface.getContext('2d');
  let current = all, bitmap, rendered, colors;
  let scene, background, highlight;
  // Compose every unselected street in a single layer before fading it.
  // Repeated edges and shared approaches then have the same opacity as
  // the rest. Only a route can supply the ordinary links between grades.
  function prepare(view) {
    scene = view;
    background = current.lines;
    highlight = null;
    for (const route of view.paths) {
      const selected = route.kind === 'path' || route.kind === 'leg';
      for (const id of route.path) {
        const edge = edges.get(Math.abs(id));
        if (!selected && edge && current === all) continue;
        if (selected) highlight ||= strokes();
        else if (background === current.lines) background = current.lines.map(p => new Path2D(p));
        add(selected ? highlight : background,edge?.section.quality || 1,
          net.points[net.from(id)],net.points[net.to(id)]);
      }
    }
  }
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
  // Use exactly the same colours and weights for selected and unselected
  // streets. The two layers differ only in opacity.
  function trace(c,lines,{x,y,z,ox,oy}) {
    const width = clamp(2.1+z*.014,2.35,5.4);
    c.save();
    c.translate(ox-x*z,oy-y*z);
    c.scale(z,z);
    c.lineCap = 'round';
    c.lineJoin = 'round';
    // Paint casings together so they never cut gaps through a junction.
    for (const outline of [true,false]) {
      lines.forEach((path,i) => {
        c.strokeStyle = outline ? (texture.theme ? '#182830' : '#ffffff') : colors[i];
        c.lineWidth = (width*(i===2 ? 1.15 : .89)+(outline ? 2 : 0))/z;
        c.stroke(path);
      });
    }
    c.restore();
  }
  // Use the same padded extent and transform as the street map.
  function render() {
    const { w,h } = texture;
    const style = getComputedStyle(root);
    colors = ['--walk-connector','--worthwhile','--exceptional'].map(name => style.getPropertyValue(name).trim());
    surface.width = terrain.width;
    surface.height = terrain.height;
    surface.style.width = w+'px';
    surface.style.height = h+'px';
    paint.setTransform(surface.width/w,0,0,surface.height/h,0,0);
    trace(paint,background,texture);
    bitmap = texture;
    rendered = background;
  }
  function draw(view) {
    if (scene !== view) prepare(view);
    if (bitmap !== texture || rendered !== background || !surface.width) render();
    surface.style.transform = terrain.style.transform;
    surface.style.opacity = highlight ? '.2' : '1';
    if (highlight) trace(ctx,highlight,V);
  }
  function filter(list) {
    current = list ? paths(list) : all;
    scene = null;
  }
  return { draw,hit, find:url => pages.get(url),filter };
}

// Labels and taps use the same projected geometry as the street layer.
// Keep the entire line interactive, including a faded section.
function walkMap() {
  let targets = [], lines = [];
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
  function layout(scene) {
    const b = viewBox();
    const paths = scene.paths.map(p => ({ ...p, pts:p.points.map(screenXY) }));
    const anchors = [], track = [];
    const marks = scene.marks.map(m => ({ ...m,...screenXY(m.point) }));
    const loop = marks.some(m => m.type === 'loop');
    lines = [];
    targets = [];
    for (const p of paths) {
      const { kind, pts, action } = p;
      if (pts.length < 2) continue;
      const overview = kind === 'overview', alt = kind === 'alt';
      let visible = false;
      for (let i = 1; i < pts.length; i++) {
        const u = pts[i-1], v = pts[i];
        if (Math.max(u.x,v.x) < b.l-10 || Math.min(u.x,v.x) > b.r+10 ||
            Math.max(u.y,v.y) < b.t-10 || Math.min(u.y,v.y) > b.b+10) continue;
        // A shared stretch belongs to the selected line. Only the part
        // where two alternatives diverge should switch the selection.
        if (action || kind === 'path') lines.push({ a:u, b:v, action:action || '' });
        visible = true;
        if (!alt) {
          const count = Math.max(1,Math.ceil(distance(u,v) / 17));
          for (let j = 0; j < count; j++) track.push({ x:u.x + j*(v.x-u.x)/count, y:u.y + j*(v.y-u.y)/count });
        }
      }
      if (!visible) continue;
      if (p.label) {
        anchors.unshift({ action, label:p.label, line:p.labelLine?.map(screenXY) || pts, radius:4,
          type:overview ? 'overview' : alt ? 'alt' : 'walk' });
      }
      // A loop has just one endpoint. Show its direction along the line.
      if (kind !== 'path' || !loop) continue;
      let next = 96;
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i-1], z = pts[i], length = distance(a,z);
        while (length > 0 && next < length) {
          const f = next / length;
          if (length >= 15 && next > 6 && length - next > 6) {
            ctx.save();
            ctx.translate(a.x+f*(z.x-a.x),a.y+f*(z.y-a.y));
            ctx.rotate(Math.atan2(z.y-a.y,z.x-a.x));
            ctx.beginPath();
            ctx.moveTo(-2,-2.5);
            ctx.lineTo(1.5,0);
            ctx.lineTo(-2,2.5);
            ctx.strokeStyle = isDark() ? '#1d242f' : '#fff';
            ctx.lineWidth = 1.6;
            ctx.stroke();
            ctx.restore();
          }
          next += 157;
        }
        next -= length;
      }
    }
    // Protect the full route even as the user selects individual legs.
    // Hover previews have no stops and should never shift a place label.
    function clear({x,y,w,h}) {
      return !marks.some(m => Math.abs(m.x-x)<w/2+17 && Math.abs(m.y-y)<h/2+16) &&
        !track.some(p => Math.abs(p.x-x)<w/2+6 && Math.abs(p.y-y)<h/2+6);
    }
    return { clear:marks.length ? clear : null, annotate:boxes => annotate(boxes,marks,track,anchors) };
  }
  function annotate(boxes,marks,track,anchors) {
    const dark = isDark(), b = viewBox();
    const green = dark ? '#56e0a4' : '#09935a', ink = dark ? '#b9eed7' : '#07603e';
    const paper = dark ? '#1d242f' : '#fff', shadow = dark ? '#101825e6' : '#fff';
    const inside = (x,y,dx,dy) => x-dx>b.l+4 && x+dx<b.r-4 && y-dy>b.t+4 && y+dy<b.b-4;
    const canFit = (x,y,w,h) => inside(x,y,w,h) && !boxes.some(box => overlaps(box,x,y,w+4,h+3));
    function occupy(x,y,rx,ry,action) {
      const rect = [x-rx, y-ry, x+rx, y+ry];
      boxes.push(rect);
      if (action) targets.push({ rect, action });
    }
    ctx.save();
    ctx.lineJoin = 'round';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const labels = [];
    for (const item of marks) {
      const { label, action, type:kind, x,y } = item;
      const terminal = kind === 'start' || kind === 'finish' || kind === 'loop';
      const radius = terminal ? 7 : 4;
      if (!inside(x,y,1,1)) continue;
      // User-added stops and suggested destinations still have names.
      // Do not add circles at intermediate points or beneath time labels.
      if (!terminal) {
        if (label) labels.push({ ...item,x,y,radius });
        continue;
      }
      if (blocked(item,boxes,radius+2)) {
        // A place pin often sits right on an endpoint. Preserve its name
        // and hit target, then label the start or finish alongside it.
        labels.push({ ...item, x,y, radius:16, label:item.short });
        continue;
      }
      ctx.beginPath();
      if (kind === 'finish') ctx.roundRect(x-6,y-6,12,12,3);
      else ctx.arc(x,y,radius,0,Math.PI*2);
      ctx.fillStyle = kind === 'finish' ? (dark ? '#ff837c' : '#e95446') : green;
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = paper;
      ctx.stroke();
      if (kind !== 'finish') {
        ctx.beginPath();
        ctx.arc(x,y,3,0,Math.PI*2);
        ctx.fillStyle = paper;
        ctx.fill();
      }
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
          ctx.fillStyle = kind === 'walk' ? '#067345' : paper;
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
        ctx.fillStyle = kind === 'walk' ? '#fff' : kind === 'alt' ? (dark ? '#e8eff7' : '#3c506d') :
          kind === 'finish' && text === short ? (dark ? '#ff9892' : '#b2332b') : ink;
        ctx.fillText(text,tx,ty+.5);
        ctx.restore();
        occupy(tx,ty,rx+1,ry+2,action);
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
        if (fallback && !shown && plate) {
          ({ x,y } = fallback);
          put(label,true);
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
  return { layout, hit };
}
