// Local routing, independent of the map, DOM and storage. Coordinates supplied
// by project() are kilometres. Distances returned to the planner are metres.
function walkingNetwork(data, project) {
  if (data.version !== 1 || !Array.isArray(data.walks) || !data.nodes.length ||
      data.nodes.length % 2 || data.edges.length % 4) throw Error('Unsupported walking network');
  const points = [], ends = [], edges = data.edges;
  const length = id => edges[Math.abs(id) * 4 - 2] / 10;
  const from = id => edges[Math.abs(id) * 4 - (id > 0 ? 4 : 3)];
  const to = id => from(-id);
  const flags = id => edges[Math.abs(id) * 4 - 1] & 31;
  // Varying spellings in adjoining ways should read as one street.
  const spelling = new Map([['Beisuzhou Road','North Suzhou Road'],['Nansuzhou Road','South Suzhou Road'],
    ['南京东路','East Nanjing Road'],['香港路','Hong Kong Road'],['南大街','South Street']]);
  const roads = data.city === 'sh' ? data.names.map(s => spelling.get(s) || s) : data.names;
  const road = id => roads[edges[Math.abs(id) * 4 - 1] >>> 5];
  const metres = path => path.reduce((total, id) => total + length(id), 0);
  const reverse = path => path.slice().reverse().map(id => -id);
  const minutes = m => Math.ceil(Math.round(m * 10) / 700);
  const buffer = m => m ? Math.max(3, Math.ceil(minutes(m) * .15)) : 0;
  // Plan time on the edges actually traversed. A hillside stairway can
  // belong to several walks. Charge the slower pace once per traversal,
  // including when approaching from the other side or walking only part.
  const speeds = new Uint8Array(edges.length / 4 + 1).fill(70);
  const paced = new Set();
  if (data.stairPace)
    for (let i=1; i<speeds.length; i++) if (flags(i)&2) speeds[i] = data.stairPace;
  for (const [pace, ids] of data.pace || []) {
    if (!Number.isInteger(pace) || pace<10 || pace>70) throw Error('Invalid walking pace');
    for (const i of ids) {
      paced.add(i);
      speeds[i] = Math.min(speeds[i], pace);
    }
  }
  // Equivalent distance at the base pace. Keep distance, detour limits,
  // similarity and scenic credit in real metres.
  const effort = id => length(id) * (70 / speeds[Math.abs(id)]);
  const work = path => path.reduce((sum,id) => sum+effort(id),0);
  const timing = cost => ({ minutes:minutes(cost), buffer:buffer(cost) });
  const gap = (a, b) => Math.hypot(a.x - b.x, a.y - b.y) * 1000;
  const gapLimit = straight => straight * 3.75 + 480;
  const line = path => path.length ? [points[from(path[0])], ...path.map(id => points[to(id)])] : [];
  const sections = [], featured = new Map(), segment = new Int32Array(edges.length / 4 + 1).fill(-1);
  const zones = new Map();
  const bin = (x, y) => x + '/' + y;
  const binAt = x => Math.floor(x * 4);
  for (let i = 0; i < data.nodes.length; i += 2) {
    const p = project(data.base[1] + data.nodes[i + 1] * .00001, data.base[0] + data.nodes[i] * .00001);
    points.push(p);
  }
  // One adjacency table keeps big cities off the allocation-heavy path
  // of a separate JS array per junction. Each directed arc stores the
  // signed edge ID, destination and length in decimetres, in map order.
  const offsets = new Uint32Array(points.length+1);
  function countArc(v) {
    // Only nodes can be endpoints. Index each once in its own cell.
    // Process them in map order for ties at coincident positions.
    if (!offsets[v+1]) {
      const p = points[v], key = bin(binAt(p.x),binAt(p.y));
      if (!zones.has(key)) zones.set(key,[]);
      zones.get(key).push(v);
    }
    offsets[v+1]+=3;
  }
  for (let i=0; i<edges.length; i+=4) {
    countArc(edges[i]);
    countArc(edges[i+1]);
  }
  for (let i=1; i<offsets.length; i++) offsets[i]+=offsets[i-1];
  const arcs = new Int32Array(offsets[points.length]);
  const cursor = offsets.slice();
  for (let id = 1; id <= edges.length / 4; id++) {
    const u = from(id), v = to(id);
    const j = cursor[u], dm = edges[id*4-2];
    cursor[u]+=3;
    const k = cursor[v];
    cursor[v]+=3;
    arcs[j]=id; arcs[j+1]=v; arcs[j+2]=dm;
    arcs[k]=-id; arcs[k+1]=u; arcs[k+2]=dm;
  }
  const component = new Int32Array(points.length);
  for (let i = 0; i < points.length; i++) {
    if (component[i]) continue;
    const queue = [i];
    component[i] = i + 1;
    while (queue.length) {
      const v = queue.pop();
      for (let a=offsets[v]; a<offsets[v+1]; a+=3) {
        const j = arcs[a+1];
        if (!component[j]) {
          component[j] = i + 1;
          queue.push(j);
        }
      }
    }
  }
  const outside = new Set(data.unavailable || []);
  const restrictions = new Map(Object.entries(data.componentNotes || {}).map(([i,note]) => [component[i],note]));
  const caution = node => restrictions.get(component[node]) || '';
  const hours = new Map();
  for (const [edges, notice] of data.timed || []) {
    for (const edge of edges) {
      if (!hours.has(edge)) hours.set(edge,[]);
      hours.get(edge).push(notice);
    }
  }
  function schedule(path) {
    if (!hours.size || !path) return '';
    const notes = new Set();
    for (const edge of path) {
      for (const notice of hours.get(Math.abs(edge)) || []) notes.add(notice);
    }
    return Array.from(notes).join(' ');
  }
  // Use actual mapped nodes as endpoints. Keep an explicit gap to the
  // selected place rather than drawing a connector through a building.
  function nearest(p, limit = 160, uid = '') {
    if (outside.has(uid) || !p || !Number.isFinite(p.x + p.y)) return null;
    const override = data.approaches[uid];
    const limitAtGate = limit === 160 ? (data.entranceLimits?.[uid] ?? limit) : limit;
    if (Number.isInteger(override) && points[override] && gap(p, points[override]) <= limitAtGate) {
      return { node:override, gap:Math.round(gap(p, points[override])) };
    }
    let best = limit, node = -1;
    const ring = Math.ceil(limit / 250), cx = binAt(p.x), cy = binAt(p.y);
    for (let dx = -ring; dx <= ring; dx++) {
      for (let dy = -ring; dy <= ring; dy++) {
        for (const v of zones.get(bin(cx + dx, cy + dy)) || []) {
          const d = gap(p, points[v]);
          if (d < best) { best = d; node = v; }
        }
      }
    }
    return node === -1 ? null : { node, gap:Math.round(best) };
  }
  const turns = new Set();
  const turnKey = (a,b) => a*(edges.length+1)+b;
  const follows = (a,b) => turns.has(turnKey(a,b));
  const passages = data.passages || [];
  const sources = new Map();
  for (const item of [...data.walks,...passages]) {
    const path = [];
    sources.set(item.id,item.refs);
    for (const leg of item.legs || [item]) {
      if (!leg.path.length) throw Error('Empty walking section');
      const a = from(leg.path[0]), b = to(leg.path.at(-1));
      const part = { ...leg, a, b, metres:metres(leg.path), walk:item.id };
      const i = sections.length;
      sections.push(part);
      for (const id of part.path) {
        if (path.length && to(path.at(-1)) !== from(id)) throw Error('Walking route gap');
        path.push(id);
        const prior = segment[Math.abs(id)];
        if (prior < 0 || sections[prior].quality < leg.quality) segment[Math.abs(id)] = i;
      }
    }
    for (let i=1; i<path.length; i++) {
      turns.add(turnKey(path[i-1],path[i]));
      turns.add(turnKey(-path[i],-path[i-1]));
    }
    if (!item.legs) continue;
    const a = from(path[0]), b = to(path.at(-1)), total = metres(path);
    const o = { ...item, a, b, path, points:line(path), metres:total, ...timing(work(path)),
      finish:item.legs.at(-1).end, loop:a === b };
    // Some walks curl right back towards their start (e.g. the public
    // Mandai boardwalk). Keep an actual stop around the turn when editing
    // one. Ordinary point-to-point requests still get the full gap check.
    if (o.loop || total > gapLimit(gap(points[a], points[b])))
      o.midpoint = Math.floor((item.legs.length + 1) / 2);
    featured.set(item.id, o);
    ends.push({ node:a, name:o.start, walk:o.id });
    for (const leg of item.legs) ends.push({ node:to(leg.path.at(-1)), name:leg.end, walk:o.id });
  }
  // Every physical meeting point is eligible, including two walks that
  // intersect midway down a section. Never infer an intersection from
  // distance on screen or from matching street names.
  const junctions = new Set();
  for (const s of sections) {
    if (s.quality<2) continue;
    junctions.add(s.a);
    junctions.add(s.b);
    for (const id of s.path) {
      const v = to(id);
      let count=0;
      for (let i=offsets[v]; i<offsets[v+1]; i+=3)
        if (sections[segment[Math.abs(arcs[i])]]?.quality>=2) count++;
      if (count>=3) junctions.add(v);
    }
  }
  const detourLimit = d => d + Math.min(1500, d*.83+140);
  const weights = [1, 1, .64, .4];
  const values = [0, 0, .64, 1];
  const sectionAt = id => sections[segment[Math.abs(id)]];
  const quality = id => sectionAt(id)?.quality || 0;
  // The direct route uses distance alone. A separate search makes continuous
  // editorial stretches cheaper, keeping all edge costs strictly positive.
  // Search results never leave the synchronous query. A comparison needs at
  // most four live fields at once. Reuse them to avoid allocating a city-sized
  // array for every stop, including very short side trips on a phone.
  const fields = [];
  function tree(origin, target = -1, scenic = false, limit = Infinity, scope = null) {
    const slot = scope?.slot || 0;
    const { cost, parent } = fields[slot] ||= {
      cost:new Float64Array(points.length), parent:new Int32Array(points.length)
    };
    cost.fill(Infinity);
    const heap = Array.isArray(origin) ? Array.from(new Set(origin)) : [origin];
    const keys = heap.map(() => 0);
    for (const v of heap) { cost[v] = 0; parent[v] = 0; }
    while (heap.length) {
      const v = heap[0], d = keys[0], last = heap.pop(), value = keys.pop();
      if (heap.length) {
        let j = 0;
        while (2*j + 1 < heap.length) {
          let k = 2*j + 1;
          if (k + 1 < heap.length && keys[k + 1] < keys[k]) k++;
          if (keys[k] >= value) break;
          heap[j] = heap[k]; keys[j] = keys[k]; j = k;
        }
        heap[j] = last; keys[j] = value;
      }
      if (d > cost[v]) continue;
      if (v === target) break;
      if (v === scope?.until) limit = Math.min(limit,detourLimit(d));
      if (d > limit) break;
      for (let i=offsets[v]; i<offsets[v+1]; i+=3) {
        const id = arcs[i], u = arcs[i+1], m = arcs[i+2]/10;
        if (scope?.inside && !Number.isFinite(scope.inside[u])) continue;
        const next = d + (scope?.quick ? effort(id) :
          scenic ? m * weights[quality(id)] + ((flags(id) & 2) ? 8 : 0) : m);
        if (next > limit || next >= cost[u] || (scope?.other && next+scope.other[u]>limit+.01)) continue;
        cost[u] = next;
        parent[u] = id;
        let j = heap.length;
        while (j > 0) {
          const i = (j - 1) >> 1;
          if (keys[i] <= next) break;
          heap[j] = heap[i]; keys[j] = keys[i]; j = i;
        }
        heap[j] = u; keys[j] = next;
      }
    }
    function path(v) {
      if (!Number.isFinite(cost[v])) return null;
      const result = [];
      while (parent[v]) {
        const id = parent[v];
        result.push(id);
        v = from(id);
      }
      return result.reverse();
    }
    // The first search may have queued nodes beyond the final bound.
    return { cost, path };
  }
  // Seed a single short search from the route. A place across a canal or
  // above a pedestrian deck may be close on screen but far away on foot.
  function nearby(path, approaches, limit = 230) {
    if (!path.length) return [];
    const nodes = [from(path[0]), ...path.map(to)];
    const along = new Map();
    let offset = 0;
    for (let i = 0; i < nodes.length; i++) {
      if (!along.has(nodes[i])) along.set(nodes[i], { index:i, offset });
      if (i < path.length) offset += length(path[i]);
    }
    const search = tree(nodes, -1, false, limit), result = [];
    for (const entry of approaches) {
      if (!entry || !Number.isFinite(search.cost[entry.node])) continue;
      const branch = search.path(entry.node);
      const at = branch.length ? from(branch[0]) : entry.node;
      result.push({ ...entry, ...along.get(at), branch, extra:Math.round(search.cost[entry.node]) });
    }
    return result.sort((a,b) => a.offset - b.offset || a.extra - b.extra);
  }
  // Score what someone would experience, independent of where a guide
  // changes a title. A shared stretch can have several sources. Its actual
  // metres contribute once, including on a walk followed in reverse.
  function describe(path) {
    let total = 0, cost = 0, repeated = 0, steps = false, highlighted = 0;
    let arterial = 0, bends = 0, sharp = 0, prev, backwards = 0;
    const seen = new Set(), highlights = [], parts = [];
    const start = path.length ? points[from(path[0])] : points[0];
    const end = path.length ? points[to(path.at(-1))] : start;
    const dx = end.x-start.x, dy = end.y-start.y, span = Math.hypot(dx,dy);
    for (let index = 0; index < path.length; index++) {
      const id = path[index], m = length(id), edge = Math.abs(id);
      const label = quality(id) > 1 && !seen.has(edge) ? segment[edge] : -1;
      if (seen.has(edge)) repeated += m;
      else seen.add(edge);
      cost += effort(id);
      if (flags(id) & 2) steps = true;
      // Resolve each step along the direction to the finish. This catches
      // a long hook around a block even when no edge is visited twice.
      if (span) {
        const a = points[from(id)], b = points[to(id)];
        backwards += Math.max(0,((a.x-b.x)*dx+(a.y-b.y)*dy)*1000/span);
      }
      if (flags(id) & 4 && label<0) arterial += m;
      if (m >= 5) {
        const a = points[from(id)], b = points[to(id)];
        const dx = b.x-a.x, dy = b.y-a.y, size = Math.hypot(dx,dy);
        // Ignore the natural bends of a path and the turns that belong
        // to an already traced sequence. Count awkward splices anywhere.
        if (prev && !(prev.label===label && label>=0) && !follows(prev.id,id)) {
          const dot = (prev.dx*dx+prev.dy*dy)/(size*prev.size);
          if (dot < .35) bends++;
          if (dot < -.60) sharp++;
        }
        prev = { id,dx,dy,size,label };
      }
      if (parts.at(-1)?.label !== label) parts.push({ label, length:0, start:total, index });
      parts.at(-1).length += m;
      parts.at(-1).end = index+1;
      total += m;
    }

    // Runs cross street and book boundaries. A short crossing is fine,
    // a long stretch without anything to see breaks the rhythm. No
    // incentive to zigzag across streets to collect different labels.
    const runs = [], scenes = [];
    let previousEnd = 0, interruption = 0, longestGap = 0;
    for (const part of parts) {
      if (part.label < 0) continue;
      const s = sections[part.label], m = part.length;
      if (m < Math.min(72,s.metres*.64)) continue;
      const gap = Math.max(0,part.start-previousEnd);
      longestGap = Math.max(longestGap,gap);
      if (!runs.length || gap>85) {
        if (runs.length) interruption += Math.min(660,gap-85);
        runs.push({ metres:0, start:part.start, end:0 });
      }
      previousEnd = part.start+m;
      const run = runs.at(-1);
      run.metres += m;
      run.end = previousEnd;
      const scene = s.scene || 'street';
      if (gap>85 || scenes.at(-1)?.scene!==scene)
        scenes.push({ scene, start:part.start, metres:0, value:0, end:0 });
      const group = scenes.at(-1);
      group.metres += m;
      group.value += m*values[s.quality];
      group.end = previousEnd;
      highlighted += m;
      // Only quote the detail if most of the described section is on
      // the line. A short overlap can miss the feature entirely.
      const substantial = m>=s.metres*.8;
      let name = s.title;
      if (!substantial) {
        const middle = path[Math.floor((part.index+part.end-1)/2)];
        name = s.street || road(middle) || s.title;
      }
      highlights.push({ name, street:s.street, walk:s.walk, scene, metres:m, offset:part.start,
        index:part.index, end:part.end, quality:s.quality, look:substantial ? s.look : '' });
    }
    longestGap = Math.max(longestGap,total-previousEnd);
    let value = 0, variety = 0, longest = 0;
    for (const run of runs) longest = Math.max(longest,run.metres);
    // Returning to a theme after a block on another street should not
    // reset its value. Accumulate exposure across the whole route.
    const exposure = new Map(), changes = [], strengths = [];
    for (let i=0; i<scenes.length; i++) {
      const group = scenes[i], prior = scenes[i-1];
      const sum = exposure.get(group.scene) || { metres:0, value:0 };
      sum.metres += group.metres;
      sum.value += group.value;
      exposure.set(group.scene,sum);
      if (prior && group.scene!==prior.scene && group.start-prior.end<=115 &&
          Math.min(group.metres,prior.metres)>=145) {
        // A brief interlude counts less than three minutes on each side.
        strengths.push(Math.min(1,group.metres/210,prior.metres/210));
        changes.push({ from:prior.scene,to:group.scene,offset:group.start });
      }
    }
    for (const group of exposure.values())
      value += group.value*(1-.38*Math.max(0,1-840/group.metres));
    // Score the strongest two transitions, regardless of direction.
    strengths.sort((a,b) => b-a);
    variety = 72*(strengths[0] || 0) + 36*(strengths[1] || 0);
    const flow = .14*Math.min(1600,longest) - .17*interruption - .05*Math.min(1350,longestGap);
    const score = value + flow + variety - total*.61 - arterial*.09 - repeated*1.65 - bends*11 - sharp*95;
    return { path, metres:total, cost, ...timing(cost), steps, highlights, highlighted,
      runs, longest, longestGap, changes, repeated, backwards, bends, sharp, arterial, value, score };
  }
  // Keep a chosen published line intact when it can be divided at all
  // requested stops, including the final return on a circular walk.
  function split(path, nodes) {
    if (!path?.length || from(path[0]) !== nodes[0] || to(path.at(-1)) !== nodes.at(-1)) return;
    if (path.some((id,i) => i && to(path[i-1]) !== from(id))) return;
    const legs = [];
    let j = 0;
    for (let i=1; i<nodes.length; i++) {
      const start = j;
      // The last approach can be passed twice, e.g. after a short visit
      // just off the end of a walk. Finish at the actual end of the line.
      if (i === nodes.length-1) j = path.length;
      else while (j < path.length && to(path[j++]) !== nodes[i]) {}
      if (j === start || to(path[j-1]) !== nodes[i]) return;
      legs.push(describe(path.slice(start,j)));
    }
    return { ...describe(path), legs };
  }
  function simple(path) {
    const seen = new Set([from(path[0])]);
    for (const id of path) {
      const v = to(id);
      if (seen.has(v)) return false;
      seen.add(v);
    }
    return true;
  }
  function similarity(a, b) {
    const first = new Set(a.path.map(Math.abs));
    let shared = 0;
    for (const id of b.path) if (first.has(Math.abs(id))) shared += length(id);
    return shared / Math.max(a.metres, b.metres);
  }
  // Keep useful alternatives from different time scales. Never spend a
  // traveller's unused time by adding loops or duplicating the same street.
  function worthwhile(option, shorter) {
    const extra = option.metres - shorter.metres;
    if (extra < 0) return true;
    // Do not trade a whole extra walk for a few more metres of pleasant
    // street. This test also runs between two non-direct alternatives.
    if (option.score-shorter.score < Math.min(95,25+extra*.045)) return false;
    if (extra > 180 && option.highlighted-shorter.highlighted < extra*.72 &&
        option.value-shorter.value < extra*.95) return false;
    return true;
  }
  // A great alternative may be worth showing without being the
  // recommendation. Replacing a plain approach is more useful than
  // extending an already beautiful walk just to earn more metres.
  function preference(p, direct) {
    const extra = Math.max(0,p.metres-direct.metres);
    const coverage = direct.highlighted / direct.metres;
    // Small changes can pay for a single excellent block. A substantial
    // diversion should carry the walk for most of its length, without a
    // string of ordinary transfers between the interesting bits.
    const large = Math.max(0,extra-direct.metres*.30);
    const interrupted = 1 - p.longest/p.metres;
    const ordinary = 1 - p.highlighted/p.metres;
    // Tolerate ordinary bends. Only charge for extra movement away
    // from the finish beyond what the shortest walk already requires.
    const hook = Math.max(0,p.backwards-direct.backwards-direct.metres*.10-25);
    const extraEffort = Math.max(0,p.cost-direct.cost-extra);
    return p.score - extraEffort*.72 - extra*(.06 + .56*coverage + .15*extra/direct.metres)
      - large*.7*(interrupted + ordinary) - hook
      - 1.25*Math.max(0,extra-direct.metres*.75);
  }
  function choices(a, b) {
    if (![a,b].every(i => Number.isInteger(i) && points[i])) return { error:'outside' };
    if (a === b) return { error:'same' };
    if (component[a] !== component[b]) return { error:'separate' };
    const straight = gap(points[a], points[b]);
    const left = tree(a, -1, false, Math.max(4500, straight * 3 + 3200), { until:b });
    const directPath = left.path(b);
    if (!directPath) return { error:'gap' };
    const direct = describe(directPath);
    if (direct.metres > gapLimit(straight)) return { error:'gap' };
    const max = detourLimit(direct.metres);
    const terrain = direct.path.some(id => paced.has(Math.abs(id)));
    // The two distance fields delimit every node that could lie on a
    // feasible route. Both scenic searches can reuse this smaller area.
    const right = tree(b, -1, false, max, { slot:1, other:left.cost });
    const candidates = [], keys = new Set([direct.path.join(',')]);
    function consider(path) {
      if (!path?.length || metres(path) > max) return;
      const key = path.join(',');
      if (keys.has(key) || !simple(path)) return;
      keys.add(key);
      const alternative = describe(path);
      if (terrain && alternative.cost<direct.cost-.01) return;
      if (!worthwhile(alternative,direct)) return;
      candidates.push(alternative);
    }
    const outward = tree(a, -1, true, max, { slot:2, inside:right.cost });
    const inward = tree(b, -1, true, max, { slot:3, inside:right.cost });
    consider(outward.path(b));
    // Join any useful sustained stretches. Taking the shortest route at
    // either end also gives short options under tighter time limits.
    for (const j of junctions) {
      if (!Number.isFinite(right.cost[j])) continue;
      const start = outward.path(j), closing = inward.path(j);
      if (!start || !closing) continue;
      const end = reverse(closing);
      consider([...start,...end]);
      consider([...left.path(j),...end]);
      consider([...start,...reverse(right.path(j))]);
    }
    // Consider each complete section from either end, including a road
    // with no atlas pin. The connectors use the true shortest approach.
    const tryVia = (u, v, section) => {
      if (left.cost[u] + right.cost[v] + metres(section) > max) return;
      consider([...left.path(u), ...section, ...reverse(right.path(v))]);
    };
    for (const s of sections) {
      if (s.quality < 2) continue;
      tryVia(s.a, s.b, s.path);
      tryVia(s.b, s.a, reverse(s.path));
    }
    for (const w of featured.values()) {
      if (w.loop) continue;
      tryVia(w.a, w.b, w.path);
      tryVia(w.b, w.a, reverse(w.path));
    }
    candidates.sort((x,y) => x.metres - y.metres || y.score - x.score);
    const useful = [direct];
    for (const alt of candidates) {
      if (alt.highlighted < 140 || alt.score < direct.score+55) continue;
      if (useful.some(v => !worthwhile(alt,v) && similarity(v,alt)>.65)) continue;
      const similar = useful.findIndex(v => v.minutes===alt.minutes && similarity(v,alt)>.86);
      if (similar < 0) useful.push(alt);
      else if (similar > 0 && preference(alt,direct)>preference(useful[similar],direct))
        useful[similar] = alt;
    }
    const sorted = useful.slice(1).sort((u,v) => preference(v,direct)-preference(u,direct));
    // We don't know the time budget yet. Keep the variety of the top
    // alternatives, plus every option that can win at a tighter deadline.
    // Each additional option must save at least one walking minute.
    const options = [direct];
    let fastest = Infinity;
    for (const alt of sorted) {
      if (options.length<=5 || alt.minutes<fastest) options.push(alt);
      fastest = Math.min(fastest,alt.minutes);
    }
    // Ordinary stairs may have a faster street around them. Do not
    // "save" time by substituting an unrated approach to the same
    // mountain for a deliberately paced climb. We lack elevation data.
    let quick = direct;
    if (direct.cost>direct.metres+.01 && !terrain) {
      const fast = tree(a,b,false,direct.cost,{ quick:true });
      const path = fast.path(b);
      if (path && metres(path)<=Math.min(max,gapLimit(straight)) &&
          work(path)<direct.cost-.01) quick = describe(path);
    }
    return { options, quick };
  }
  // Build the union of the traced streets. A shared edge is present once.
  // A junction inside a leg works just like the start of a published walk.
  const trails = new Map(), names = new Map(), routes = new Map(), termini = new Set();
  for (const s of ends) if (!names.has(s.node)) names.set(s.node,s.name);
  for (const w of featured.values()) {
    routes.set(w.path.join(','),w);
    termini.add(w.a);
    termini.add(w.b);
  }
  // Small temple grounds can have a complete walk below the usual
  // minimum for a leg. Accept only the full published path, either way.
  const shortWalks = new Set();
  for (const w of featured.values()) if (!w.loop && w.metres<300) {
    shortWalks.add(w.path.join(','));
    shortWalks.add(reverse(w.path).join(','));
  }
  // A circuit can start at any corner. Strip the shared approach to
  // that corner, then compare the full set of physical edges. A partial
  // circuit or a different way home must earn its own description.
  function circuitKey(path) {
    let a=0, b=path.length;
    while (a<b && path[a]===-path[b-1]) { a++; b--; }
    return path.slice(a,b).map(Math.abs).sort((i,j)=>i-j).join(',');
  }
  const circuits = new Map();
  for (const w of featured.values()) if (w.loop) circuits.set(circuitKey(w.path),w);
  const corridors = [...featured.values(),...passages.filter(s => s.quality>1)];
  for (let i=1; i<segment.length; i++) {
    if (segment[i]<0) continue;
    for (const id of [i,-i]) {
      const v = from(id);
      if (!trails.has(v)) trails.set(v,[]);
      trails.get(v).push(id);
    }
  }

  // Return a name for what the traveller actually walks. A two-block
  // overlap should not inherit the title of a trip across the city.
  function streetNames(r, others = []) {
    const shared = new Set(others.flatMap(o => o.path.map(Math.abs)));
    const names = new Map();
    for (const h of r.highlights) {
      for (let i=h.index; i<h.end; i++) {
        const id = r.path[i], street = h.street || road(id) || (h.look && h.name);
        if (!street) continue;
        if (!names.has(street)) names.set(street,{ name:street, index:i, weight:0 });
        names.get(street).weight += length(id)*values[h.quality]*(shared.has(Math.abs(id)) ? .28 : 1);
      }
    }
    const best = [...names.values()].sort((a,b) => b.weight-a.weight);
    return best.slice(0,2).filter((v,i) => !i || v.weight>=Math.min(145,best[0].weight*.45))
      .sort((a,b) => a.index-b.index).map(v => v.name);
  }
  function viaName(r,others) {
    const [a,b] = streetNames(r,others);
    if (!b) return a || r.highlights[0]?.name || '';
    if (/\band\b/i.test(a) || /\band\b/i.test(b)) return a+' · '+b;
    if (a.endsWith(' Road') && b.endsWith(' Road'))
      return a.slice(0,-5)+' and '+b.slice(0,-5)+' roads';
    return a+' and '+b.replace(/^The /,'the ');
  }
  // A real circuit needs a point on the far side to keep it editable
  // when adding visits. Aim for halfway by distance, not by vertex count.
  function turnaround(path,anchor,search) {
    const total = metres(path);
    let d = 0, best, delta = Infinity;
    for (const id of path) {
      d += length(id);
      const node = to(id), diff = Math.abs(total/2-d);
      if (!names.has(node) || diff>=delta || diff>total*.31 || anchor===node) continue;
      if (search.cost[node] > gap(points[anchor],points[node])*3.75+480) continue;
      delta = diff;
      best = { node,name:names.get(node),wait:0,gap:0 };
    }
    return best;
  }
  // Start on the nearest point of each reachable route. After that, follow
  // the street network in either direction, changing walks freely. The only
  // allowed repetition is the short approach to a genuine return circuit.
  function suggest(anchor, total, arriving = false) {
    if (!Number.isInteger(anchor) || !points[anchor] || !Number.isFinite(total) || total <= 3) return [];
    let maxMinutes = Math.min(90,Math.floor(total));
    while (maxMinutes+Math.max(3,Math.ceil(maxMinutes*.15))>total) maxMinutes--;
    const limit = maxMinutes*70+.01;
    if (limit < 230) return [];
    const search = tree(anchor,-1,false,limit);
    const seeds = new Set(), options = [], returns = new Map();
    for (const w of corridors) {
      let closest = from(w.path[0]);
      for (const id of w.path) if (search.cost[to(id)] < search.cost[closest]) closest = to(id);
      if (search.cost[closest] > Math.min(1450,limit*.51)) continue;
      // A short approach can itself follow a featured street. Keep the
      // actual entrance to a circuit as well, or we cannot return to it
      // without being rejected for revisiting an intermediate junction.
      if (w.loop && search.cost[closest]<=Math.min(125,w.metres*.13)) seeds.add(closest);
      // Explore the first point where the approach meets a traced
      // street, including continuations on other walks.
      for (const id of reverse(search.path(closest))) {
        if (segment[Math.abs(id)]<0) break;
        closest = to(id);
      }
      seeds.add(closest);
    }
    // Walks that follow very similar streets can number in the thousands.
    // Keep an optimistic bound, then do the full street-by-street reading
    // only while an option can still beat the current best choice.
    const reward = id => quality(id)>1 ? length(id)*(values[quality(id)]+.56) : 0;
    // A walk may come back by an ordinary side street. Use the shortest
    // mapped return only where it actually leaves the traced network.
    // Reuse the same connection for different ways of reaching a corner.
    function wayHome(node) {
      if (!returns.has(node)) {
        const path = reverse(search.path(node));
        const credit = path.reduce((sum,id) => sum+reward(id),0);
        returns.set(node,quality(path[0]) ? null : { path,credit });
      }
      return returns.get(node);
    }
    function offer(path,node,d,credit,retreat,ring) {
      const extra = ring ? 0 : Math.max(0,d-search.cost[node]);
      if (!ring && (node===anchor || search.cost[node]>gap(points[anchor],points[node])*3.75+480 ||
          extra>Math.min(1350,d*.48) || retreat>Math.max(310,d*.19))) return;
      const bonus = (ring ? 115 : termini.has(node) ? 80 : 0)
        - (ring ? 0 : extra*.58 + retreat*.42);
      const possible = bonus+credit+.14*Math.min(1600,d)+108+140-.61*d;
      const bound = possible / (1+d/3400);
      if (bound<100) return;
      const time = minutes(work(path));
      if (time<=maxMinutes) options.push({ path:path.slice(), metres:d, minutes:time, node, ring, bonus, bound });
    }
    function assess(o) {
      if (o.result!==undefined) return o.result;
      const { path,node,ring,bonus } = o;
      o.result = null;
      const r = describe(path);
      if (r.minutes+r.buffer>total || r.highlighted<245 || r.longest<225 ||
          r.highlighted<r.metres*.51 || r.longestGap>1450) return null;
      const via = ring && turnaround(path,anchor,search);
      if (ring && !via) return null;
      const complete = routes.has(path.join(',')) || routes.has(reverse(path).join(','));
      const payoff = r.score + .56*r.highlighted - .34*Math.max(0,r.longestGap-340)
        + (complete ? 140 : 0) + bonus;
      const merit = payoff / (1+r.metres/3400);
      if (merit<100) return null;
      o.result = { ...r, merit, complete, link:Math.round(r.runs[0].start), via:via || undefined,
        other:via ? { node:anchor } : { node,name:names.get(node),wait:0,gap:0 } };
      return o.result;
    }
    for (const entry of seeds) {
      const path = search.path(entry), link = search.cost[entry];
      const back = reverse(path), taken = new Set([anchor,...path.map(to)]);
      function extend(node,distance,credit,furthest,retreat) {
        for (const id of trails.get(node)) {
          const v = to(id), d = distance+length(id);
          if (d>limit || (taken.has(v) && v!==entry)) continue;
          const away = search.cost[v], loss = Math.max(retreat,furthest-away);
          // Excess distance and the largest retreat towards the start
          // cannot decrease. Also allow routes that could still loop back.
          const mightClose = link<=450 && d+away<=limit;
          if (!mightClose && (d-away>Math.min(1350,limit*.48) || loss>Math.max(310,limit*.19))) continue;
          const gain = credit+reward(id);
          path.push(id);
          if (v === entry) {
            // A deliberately traced market circuit can be shorter than
            // an ordinary city block. Keep the same exposure and access
            // tests. Do not relax them for arbitrary short cuts.
            const whole = d-link>=440 || (d-link>=245 && circuits.has(circuitKey(path.concat(back))));
            if (taken.size>back.length+2 && whole && link<=Math.min(125,(d-link)*.13) && d+link<=limit)
              offer(path.concat(back),anchor,d+link,gain,0,true);
          } else {
            // A short link home can complete a circuit. Reject crossings
            // of our own route and loops built mostly out of approaches.
            if (mightClose && d-link>=500 && link+away<=Math.min(450,(d+away)*.25)) {
              const home = wayHome(v);
              if (home && home.path.every(k => to(k)===anchor || !taken.has(to(k))))
                offer(path.concat(home.path),anchor,d+away,gain+home.credit,0,true);
            }
            if (names.has(v) && (d-link>=300 ||
                (shortWalks.size && d-link>=245 && shortWalks.has(path.join(',')))))
              offer(path,v,d,gain,loss,false);
            taken.add(v);
            extend(v,d,gain,Math.max(furthest,away),loss);
            taken.delete(v);
          }
          path.pop();
        }
      }
      extend(entry,link,path.reduce((sum,id) => sum+reward(id),0),link,0);
    }
    options.sort((a,b) => b.bound-a.bound);
    // Rank the best walk on its own merits. For the remaining slots
    // favour a way back, different streets and a shorter option. Sharing
    // a good approach is fine. Three cuts of the same trip are less useful.
    const selected = [], footprints = [];
    while (options.length && selected.length<3) {
      let best, top = -Infinity;
      const wantLoop = selected.length && !selected.some(o => o.via);
      const wantShort = selected.length && selected.every(o => o.minutes>maxMinutes*.62);
      for (const o of options) {
        if (o.bound*(wantLoop ? 1.55 : 1)*(wantShort ? 1.48 : 1)<=top) break;
        if (o.result===null || selected.some(s => s.other.node===o.node)) continue;
        const scale = (wantLoop && o.ring ? 1.55 : 1) *
          (wantShort && o.minutes<=maxMinutes*.62 ? 1.48 : 1);
        if ((o.result?.merit || o.bound)*scale<=top) continue;
        let overlap = 0;
        for (const s of footprints) {
          const shorter = Math.min(s.metres,o.metres), longer = Math.max(s.metres,o.metres);
          let shared = 0;
          for (const id of o.path) if (s.edges.has(Math.abs(id))) shared += length(id);
          overlap = Math.max(overlap,shared/(.6*shorter+.4*longer));
        }
        const factor = (1-Math.min(1,overlap)*.81)*scale;
        if ((overlap>.79 && !o.ring) || o.bound*factor<=top) continue;
        const r = assess(o);
        if (r && r.merit*factor>top) { best=r; top=r.merit*factor; }
      }
      if (!best || (selected.length && top<selected[0].merit*.22)) break;
      selected.push(best);
      footprints.push({ metres:best.metres, edges:new Set(best.path.map(Math.abs)) });
    }
    return selected.map(o => {
      const r = arriving ? { ...o,...describe(reverse(o.path)) } : o;
      const exact = routes.get(r.path.join(','));
      const circuit = !exact && r.via && circuits.get(circuitKey(r.path));
      r.title = exact?.title || circuit?.title || viaName(r,selected.filter(a => a!==o));
      r.walk = exact?.id || '';
      return r;
    });
  }
  // A route via a place always contains the chosen node. Stops are ordered
  // commitments. Repeated edges required for them are visible in the result.
  function prepare(nodes) {
    const legs = [], fast = [];
    for (let i = 1; i < nodes.length; i++) {
      const leg = choices(nodes[i-1],nodes[i]);
      if (leg.error) return { error:leg.error, leg:i };
      legs.push(leg.options);
      fast.push(leg.quick);
    }
    if (!legs.length) return { error:'missing' };
    const combined = selected => {
      const path = selected.flatMap(s => s.path), plan = describe(path);
      plan.legs = selected;
      plan.backwards = selected.reduce((m,leg) => m+leg.backwards,0);
      return plan;
    };
    const direct = combined(legs.map(v => v[0]));
    const indirect = direct.legs.some((p,i) => p.metres > gap(points[nodes[i]],points[nodes[i+1]])*2.5+100);
    let beam = [[]];
    for (const leg of legs) {
      const next = beam.flatMap(seq => leg.map(s => seq.concat(s)));
      // Preserve short and rewarding prefixes if many stops are added.
      if (next.length <= 36) { beam = next; continue; }
      const best = new Map();
      for (const seq of next) {
        const plan = combined(seq), prev = best.get(plan.minutes);
        if (!prev || plan.score > prev.score) best.set(plan.minutes, plan);
      }
      const ranked = [...best.values()].sort((a,b) => b.score - a.score);
      beam = [...ranked.slice(0,24),...ranked.slice(24).sort((a,b) => a.metres-b.metres).slice(0,12)]
        .map(plan => plan.legs);
    }
    const options = beam.map(combined)
      .filter(p => p.score > direct.score + 45 && p.repeated <= direct.repeated + 25 &&
        p.metres <= direct.metres + 1500 && worthwhile(p,direct))
      .sort((a,b) => preference(b,direct)-preference(a,direct) || a.metres-b.metres);
    const faster = fast.some((leg,i) => leg!==direct.legs[i]) && combined(fast);
    let quick = faster && faster.minutes<direct.minutes && faster.metres<=direct.metres+1500 &&
      faster.repeated<=direct.repeated+25 ? faster : direct;
    for (const p of options) if (p.minutes<quick.minutes) quick = p;
    for (const p of [direct,...options,quick]) p.merit = preference(p,direct);
    return { direct, quick, options, nodes, indirect };
  }
  // Some places have distinct approaches on different street levels.
  // Compare only the outside leg. Never silently move a requested stop,
  // or treat two approaches to one place as a path between those levels.
  function alternative(stops, plan) {
    const end = stops.length-1;
    if (stops[0]?.node != null && stops[0].node === stops[end]?.node) return;
    for (const index of [0,end]) {
      const selected = stops[index], other = data.alternate?.[selected?.id];
      if (!other || other.node === selected.node) continue;
      const leg = index===0 ? 0 : end-1;
      if (!plan) return { index, other };
      if (plan.error && !(['gap','separate'].includes(plan.error) && plan.leg===leg+1)) continue;
      const adjacent = stops[index===0 ? 1 : end-1].node;
      if (adjacent===other.node || component[adjacent]!==component[other.node]) continue;
      const limit = plan.direct ? plan.direct.legs[leg].metres-350 : 3000;
      const straight = gap(points[adjacent],points[other.node]);
      if (straight > limit) continue;
      const link = tree(adjacent,other.node,false,limit);
      const d = link.cost[other.node];
      if (!Number.isFinite(d) || d > gapLimit(straight)) continue;
      const saving = plan.direct && plan.direct.legs[leg].minutes-minutes(work(link.path(other.node)));
      if (plan.direct && saving<=0) continue;
      return { index, other, saving };
    }
  }
  function select(plan, total, stops = 0) {
    if (plan.error) return plan;
    const needed = p => p.minutes + p.buffer + stops;
    const direct = needed(plan.direct)>total ? plan.quick : plan.direct;
    // A street around stairs can be quicker AND more appealing than
    // the shortest path. Keep that gain when the user adds more time.
    // Use the same bar for scenic detours at every budget.
    const faster = plan.quick.merit > plan.direct.merit ? plan.quick : direct;
    const bar = Math.max(plan.direct.merit,plan.quick.merit)+45;
    const choices = [];
    for (const p of plan.options) {
      if (needed(p) > total || (direct!==plan.direct && similarity(p,direct)>.82) ||
          choices.some(o => similarity(o,p) > .82)) continue;
      choices.push(p);
      if (choices.length === 3) break;
    }
    const best = choices[0]?.merit > bar ? choices[0] : faster;
    if (best!==direct && best===faster) {
      for (let i=choices.length-1;i>=0;i--)
        if (similarity(choices[i],best)>.82) choices.splice(i,1);
      choices.splice(2);
      choices.unshift(best);
    }
    choices.push(direct);
    return { best, direct, choices, needed:needed(best), stops,
      shortfall:Math.max(0,needed(direct)-total), free:total-needed(best) };
  }
  return { data, points, ends, featured, sources, sectionAt, nearest, nearby, line, distance:metres, gap, from, to, road, flags,
    length, minutes, buffer, work, describe, viaName, prepare, suggest, select, split, reverse, alternative, component, caution, schedule };
}
