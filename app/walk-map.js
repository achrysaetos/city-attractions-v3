// The map and list use the same projected route lines. Labels can move to
// make room, but junctions and endpoints stay at their actual coordinates.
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
  function draw(scene, boxes) {
    const dark = isDark(), b = viewBox();
    const blue = dark ? '#57afff' : '#076aea', ink = dark ? '#c6e3ff' : '#074da9';
    const paper = dark ? '#1d242f' : '#fff', shadow = dark ? '#101825e6' : '#fff';
    const faded = dark ? '#538ecc' : '#699ee6';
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
      const color = alt ? (dark ? '#899bb0' : '#8c9bae') : overview ? faded : dim ? faded : blue;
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
      stroke(pts, color, width);
      if (p.label) {
        const xy = p.tag ? screenXY(p.tag) : offset(pts, .49);
        anchors.unshift({ xy, action, label:p.label, line:overview ? pts : null, priority:p.priority, type:overview ? 'overview' : alt ? 'alt' : 'walk' });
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
            stroke([{ x:-2.2,y:-3.5 },{ x:1.8,y:0 },{ x:-2.2,y:3.5 }],paper,1.8);
            ctx.restore();
          }
          next += 157;
        }
        next -= length;
      }
    }
    const labels = [];
    for (const item of [...scene.marks.filter(s => s.type!=='place'), ...anchors, ...scene.marks.filter(s => s.type==='place')]) {
      const { label, action, type:kind } = item;
      if (kind === 'overview' && item.line && !scene.marks.length) {
        labels.push({ ...item, radius:4 });
        continue;
      }
      const p = item.xy || screenXY(item.point);
      const { x,y } = p, terminal = kind === 'start' || kind === 'finish' || kind === 'loop';
      const radius = terminal ? 10 : kind === 'stop' ? 8 : kind === 'place' ? 5.4 : kind === 'via' ? 4.3 : 4;
      if (!inside(x,y,1,1) || blocked(p,boxes,terminal ? 2 : radius+3)) continue;
      if (busy.some(q => distance(q,p) < q.radius + radius + (terminal ? 0 : 4))) continue;
      if (terminal) {
        ctx.save();
        ctx.shadowColor = '#152b563f'; ctx.shadowBlur = 6; ctx.shadowOffsetY = 1;
        dot(p,radius,paper);
        ctx.restore();
        dot(p,radius-1,kind === 'finish' ? (dark ? '#ff837c' : '#ec4f42') : blue,paper,2.6);
        if (kind !== 'finish') dot(p,3.5,paper);
        else { ctx.fillStyle = paper; ctx.fillRect(x-3,y-3,6,6); }
      } else if (kind === 'place') {
        dot(p,radius, item.color || blue,paper,2.25);
      } else if (kind === 'stop') {
        dot(p,radius,paper,blue,3.6);
      } else if (kind !== 'alt') {
        dot(p,radius,paper,kind === 'overview' ? faded : blue,2.4);
      }
      busy.push({ ...p,radius });
      occupy(x,y,radius+2,radius+2,action);
      if (label) labels.push({ ...item, x,y,radius });
    }
    for (const item of labels) {
      const { label, short, action, type:kind, radius } = item;
      let { x,y } = item;
      const primary = item.priority || ['start','finish','loop','stop','walk'].includes(kind);
      const accent = kind !== 'place' && kind !== 'alt', plate = primary || kind === 'alt';
      ctx.font = (primary ? '665 13px ' : '605 12px ') + type;
      const put = (text, compact = false) => {
        const rx = ctx.measureText(text).width / 2 + (plate ? 9 : 2), ry = plate ? 13 : 8;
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
          ctx.fillStyle = kind === 'walk' ? (dark ? '#0e5fb7' : '#086ce3') : paper;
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
        ctx.fillStyle = kind === 'walk' ? '#fff' : accent ? ink : dark ? '#e8eff7' : '#3c506d';
        ctx.fillText(text,tx,ty+.5);
        ctx.restore();
        occupy(tx,ty,rx+1,ry+2,action);
        return true;
      };
      if (!Number.isFinite(x)) {
        // A walk can be labelled anywhere along its line. Assign its
        // name and dot together, in the same priority order as the list.
        let fallback, shown = false;
        for (const fraction of [.49,.27,.71,.11,.89]) {
          const p = fraction === .49 ? item.xy : offset(item.line,fraction);
          if (!canFit(p.x,p.y,radius+1,radius+1)) continue;
          fallback ||= p;
          ({ x,y } = p);
          if (put(label)) { fallback = p; shown = true; break; }
        }
        if (fallback) {
          if (!shown && item.priority) {
            ({ x,y } = fallback);
            put(label,true);
          }
          dot(fallback,radius,paper,faded,2.4);
          occupy(fallback.x,fallback.y,radius+2,radius+2,action);
        }
      } else if (!put(label) && short && short !== label) put(short);
    }
    // Base-map text must leave room for routes as well as the markers.
    for (const {x,y} of track) boxes.push([x-5,y-5,x+5,y+5]);
    ctx.restore();
  }
  function hit(x,y) {
    for (const {rect,action} of targets) if (overlaps(rect,x,y,7,8)) return action;
    let nearest = mobile.matches ? 17 : 10, match = '';
    for (const { a,b,action } of lines) {
      const dx = b.x-a.x, dy = b.y-a.y;
      const factor = clamp(((x-a.x)*dx+(y-a.y)*dy)/(dx*dx+dy*dy || 1),0,1);
      const d = Math.hypot(x-a.x-factor*dx, y-a.y-factor*dy);
      if (d <= nearest) { nearest = d; match = action; }
    }
    return match;
  }
  return { draw, hit };
}
