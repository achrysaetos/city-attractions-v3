// Run with Node 18+ from any directory. Use --audit for all nearby atlas pairs.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const crypto = require('node:crypto');
const vm = require('node:vm');
const read = file => fs.readFileSync(path.resolve(__dirname, '..', file));
const raw = zlib.gunzipSync(read('data/walks-sh.bin'));
const digest = crypto.createHash('sha256').update(raw).digest('hex');
assert(read('app/walks.js').toString().includes(digest), 'Update the digest for Pages');
const data = JSON.parse(raw);
const sh = JSON.parse(zlib.gunzipSync(read('data/atlas.bin'))).cities.sh;
const [lat,lon] = sh.center;
const project = (y,x) => ({ x:(x-lon)*Math.cos(lat*Math.PI/180)*111.195, y:(lat-y)*111.195 });
const create = vm.runInThisContext(read('app/routing.js').toString() + '\nwalkingNetwork', { filename:'routing.js' });
const net = create(data,project);
const places = new Map(sh.rows.map(p => [p.i,net.nearest(project(p.y,p.x),160,p.i)]));
const inside = [...places].filter(([id,s]) => s != null);
const get = id => net.featured.get(id);
const pathFrom = (id,i=0) => net.to(get(id).legs[i].path.at(-1));
const node = id => places.get('sh-'+id).node;
const metres = p => Math.round(p.metres);

function valid(line,nodes) {
  assert(line.path.length > 0);
  assert.equal(net.from(line.path[0]),nodes[0]);
  assert.equal(net.to(line.path.at(-1)),nodes.at(-1));
  let last = nodes[0];
  for (const arc of line.path) {
    assert.equal(net.from(arc),last,'A line must stay connected');
    last = net.to(arc);
  }
  assert.equal(net.distance(line.path),line.metres);
  for (const h of line.highlights || []) {
    assert(h.index < h.end && h.end<=line.path.length);
    assert(Math.abs(net.distance(line.path.slice(h.index,h.end))-h.metres)<.01);
  }
  assert.equal(line.minutes,net.minutes(line.metres));
  assert.equal(line.buffer,net.buffer(line.metres));
  if (nodes.length > 2) {
    assert.deepEqual(line.legs.map(l => net.to(l.path.at(-1))),nodes.slice(1));
    assert.deepEqual(line.path,line.legs.flatMap(l => l.path));
  }
}
function validateBook() {
  assert.equal(net.featured.size,data.walks.length,'Duplicate walk ID');
  assert.equal(new Set(net.component).size,5,'Riverbanks and towns must remain separate');
  for (let id=1; id<=data.edges.length/4; id++) {
    assert(net.points[net.from(id)] && net.points[net.to(id)] && net.length(id)>0);
    assert.equal(net.to(-id),net.from(id));
    assert.equal(typeof net.road(id),'string');
  }
  for (const w of net.featured.values()) {
    valid(w,[w.a,w.b]);
    const nodes = new Set([w.a,...w.path.map(net.to)]);
    assert.equal(nodes.size,w.path.length+Number(!w.loop),'Unexpected revisit on '+w.id);
    assert(w.refs.length>=2 && w.refs.every(k => data.references[k][2].startsWith('https://')));
    assert(w.places.length && w.places.every(id => places.has(id)),'Unlinked place on '+w.id);
    assert(w.legs.every(s => s.quality===1 || s.look),'Missing bidirectional description');
    assert(w.legs.every(s => s.title && s.detail && s.end && s.path.length));
    const ns = [w.a,...w.legs.map(l => net.to(l.path.at(-1)))];
    valid(net.split(w.path,ns), ns);
    if (w.path.length>3) assert(!net.split(w.path.filter((id,i)=>i!==1),ns));
    const reversed = ns.slice().reverse();
    valid(net.split(net.reverse(w.path),reversed),reversed);
    assert(net.describe(w.path).highlights.length,'No featured streets on '+w.id);
    // A side trip should preserve the authored line in order, even when
    // it starts at the midpoint of a loop or just before the finish.
    const stops = [w.a,...(w.loop ? [ns[Math.floor(ns.length/2)]] : []),w.b];
    const base = net.split(w.path,stops);
    assert(base && !net.prepare(stops).error,'Cannot customize '+w.id);
    const links = net.nearby(w.path,w.places.map(id => places.get(id)),1100);
    assert.equal(links.length,w.places.length,'Unreachable place on '+w.id);
    for (const s of links) {
      if (stops.includes(s.node)) continue;
      const order = stops.slice();
      let count = 0;
      const index = base.legs.findIndex(l => (count+=l.path.length) >= s.index);
      order.splice(index+1,0,s.node);
      const path = [...w.path.slice(0,s.index),...s.branch,...net.reverse(s.branch),...w.path.slice(s.index)];
      valid(net.split(path,order),order);
      assert(!net.prepare(order).error,'Cannot add visit to '+w.id);
    }
  }
  for (const s of data.passages) {
    assert(!net.featured.has(s.id),'Connecting streets must stay out of the library');
    valid(net.describe(s.path),[net.from(s.path[0]),net.to(s.path.at(-1))]);
    assert.equal(s.scene==='link',s.quality===1);
    if (s.quality>1) {
      assert(s.look && s.refs.length && s.refs.every(k => data.references[k]));
      assert(net.describe(s.path).highlights.length);
    }
  }
  for (const [id,approach] of Object.entries(data.approaches))
    assert.equal(places.get(id)?.node,approach,'Unreachable approach for '+id);
  assert(inside.every(([id,s]) => s.gap<=160));
  for (const [id,other] of Object.entries(data.alternate)) {
    const p=sh.rows.find(s => s.i===id);
    assert(p && other.name && other.note && other.node!==places.get(id).node);
    assert(net.gap(net.points[other.node],project(p.y,p.x))<=160);
  }
  assert.equal(net.nearest(project(30,120)),null);
  console.log(net.featured.size+' walks, '+Object.keys(data.references).length+' references, '+
    inside.length+' of '+places.size+' places with an approach');
}

function examples() {
  const g=get('garden'), a=get('anfu');
  const plan=net.prepare([g.a,g.b]);
  const at = (m,wait=0) => net.select(plan,m,wait);
  assert.equal(metres(plan.direct),1170);
  assert.equal(plan.direct.minutes,17);
  assert.equal(at(20).best,plan.direct);
  assert.equal(at(19).shortfall,1);
  assert.equal(at(30,10).best,plan.direct);
  assert.deepEqual(at(25).best.path,g.path);
  assert(at(30).best.highlights.some(h => h.name==='Wuyuan Road'));
  assert.deepEqual(at(45).best.path,a.path);
  assert(at(45).choices.some(p => p.path.join()===g.path.join()));
  assert.equal(at(45).choices.at(-1),plan.direct);
  const pinned=[g.a,get('wuyuan').a,g.b];
  const via=net.prepare(pinned);
  assert(net.select(via,20).shortfall>0);
  for (const p of net.select(via,45,5).choices) valid(p,pinned);
  assert.equal(net.prepare([g.a,g.a]).error,'same');
  assert.equal(net.prepare([g.a,-1]).error,'outside');
  assert.equal(net.prepare([g.a]).error,'missing');
  assert.equal(net.prepare([g.a,get('qibao').b]).error,'separate');
  assert.equal(net.prepare([get('bund').a,get('pudong').b]).error,'separate');
  assert.equal(net.prepare([node('c75611'),node('t2178839')]).error,'gap');
  const bund = { id:'sh-c75611',node:node('c75611') };
  for (const start of [node('t2178839'), node('c10524119')]) {
    const selected = [start,bund.node], a = net.prepare(selected);
    const opt = net.alternative([{node:start},bund],a);
    assert.equal(opt.index,1);
    assert.equal(net.alternative([bund,{node:start}],net.prepare(selected.reverse())).index,0);
    const alternate = net.prepare([start,opt.other.node]);
    assert(alternate.direct.minutes <= (start===node('t2178839') ? 2 : 23));
    assert(alternate.direct.path.some(id => net.flags(id)&16),'Missing street crossing');
  }
  const land = { node:node('bundferry') };
  assert(!net.alternative([land,bund],net.prepare([land.node,bund.node])));
  assert(net.prepare([node('c131917111'),node('c140068129')]).direct.minutes<15);
  const trip = net.prepare([node('w31678'),node('w4588820')]);
  assert(net.select(trip,90).best===trip.direct);
  const commerce=net.prepare([node('c31659493'),node('c150005760')]);
  // Keep the useful park-side alternative under the tighter budget.
  // The next minute buys the full Race Club and Grand Cinema frontage.
  const park=net.select(commerce,49).best, cinema=net.select(commerce,50).best;
  assert.equal(park.minutes,42);
  assert.equal(cinema.minutes,43);
  assert(cinema.merit>park.merit && cinema.highlights.some(h => h.walk==='ningbo'));
  const nearby = net.nearby(get('bund').path,[places.get('sh-c10559160')],400);
  assert(nearby.length===1 && nearby[0].extra>250);
  assert.equal(net.nearby(get('bund').path,[places.get('sh-c10559160')],230).length,0);
  const loop = get('fuxing'), lap = [loop.a,pathFrom('fuxing'),loop.a];
  valid(net.split(loop.path,lap),lap);
  const ordered = [g.a,pathFrom('garden'),get('wuyuan').a,pathFrom('anfu',2),g.b];
  const fixed = net.prepare(ordered);
  for (const option of net.select(fixed,60,15).choices) valid(option,ordered);
  assert(net.describe(get('north').path).steps);
  console.log('Checked direct, detours, visit time, continuity, stops, loops, water and gaps');
}

function cohesion() {
  const g=get('garden'), same=net.describe(g.path), change=net.describe(get('anfu').path);
  assert.equal(same.runs.length,1);
  assert.equal(same.changes.length,0,'A street name change alone earned a bonus');
  assert.equal(change.runs.length,1);
  const around=net.select(net.prepare([g.a,g.b]),30).best;
  const backstreet=net.describe(net.reverse(around.path));
  assert(around.highlights.some(h=>h.walk==='yongfu'));
  assert(Math.abs(backstreet.value-around.value)<.01);
  const themes = new Map();
  for (const h of around.highlights) themes.set(h.scene,(themes.get(h.scene)||0)+h.metres);
  assert(themes.get('villas')>1400 && themes.get('food')<210);
  assert(around.value<same.value+themes.get('food'),
    'A short switch of scene reset credit for the same villa streets');
  assert.deepEqual(change.changes.map(c => c.to),['shops','food']);
  const twice=net.describe(g.path.concat(net.reverse(g.path)));
  assert(Math.abs(twice.metres-2*same.metres)<.01);
  assert.equal(twice.highlighted,same.highlighted);
  assert.equal(Math.round(twice.repeated),metres(same));
  assert(twice.score<same.score && twice.value===same.value);
  const shared=net.describe(get('hunan').path);
  assert(Math.abs(shared.highlighted-shared.metres)<1,'Overlapping accounts double-counted a street');
  const a=net.prepare([node('c10559490'),node('c10520131')]);
  assert.equal(a.direct.minutes,16);
  assert(net.select(a,45).best===a.direct,'Unnecessary detour on Wukang');
  const east=net.prepare([node('c10524119'),node('c10559160')]);
  const long=net.select(east,45), walk=long.best;
  assert.equal(walk.minutes,30);
  assert(walk.longest>1900 && walk.minutes===east.direct.minutes+1);
  assert(new Set(walk.highlights.map(h => h.walk)).size>=3);
  assert(long.choices.some(o => o.highlights.some(h => h.name==='Yuanmingyuan Road')));
  const park=net.prepare([node('c78448'),node('c10524091')]), chosen=net.select(park,35).best;
  assert(chosen.minutes===park.direct.minutes+2 && chosen.highlights.some(h => h.name==='Sinan Mansions'));
  // A higher-rated path that needs an extra minute must not crowd out
  // the best walk for a shorter deadline, including time spent at stops.
  const creek=net.prepare([node('t33220059'),node('c150005760')]);
  const tight=net.select(creek,44).best;
  assert.equal(tight.minutes,38);
  assert(tight.longest>1600 && tight.highlights.some(h=>h.name==='The warehouse frontage'));
  assert.equal(net.select(creek,59,15).best,tight);
  assert(net.select(creek,45).best.highlighted>1800);
  const avenue=net.prepare([node('t2367319'),node('c30410125')]);
  const equal=net.select(avenue,45).best;
  assert(equal.minutes===avenue.direct.minutes && equal.longest>1200 && !avenue.direct.highlighted);
  const start=node('c11145209');
  const out=net.suggest(start,45), back=net.suggest(start,45,true);
  const loop=out.find(o => o.via);
  assert(loop && loop.repeated===0 && !loop.walk);
  assert(loop.highlights.some(h => h.walk==='rockbund') && loop.highlights.some(h => h.walk==='facades'));
  assert.deepEqual(back.map(o => o.path),out.map(o => net.reverse(o.path)));
  assert(net.suggest(g.a,45).some(o => o.via && o.walk==='hunan'));
  // Unrated cross streets may connect two good sections. The K11 loop
  // leaves by Madang and comes home by South Huangpi, without a U-turn.
  const k11=node('c13460589');
  const home=net.suggest(k11,45).find(r => r.via);
  assert(home && !home.repeated && home.minutes+home.buffer<=45);
  assert.equal(new Set(home.path.map(net.from)).size,home.path.length);
  const roads=new Set(home.path.map(net.road));
  assert(roads.has('Madang Road') && roads.has('South Huangpi Road'));
  valid(net.split(home.path,[k11,home.via.node,k11]),[k11,home.via.node,k11]);
  const historic=net.suggest(node('c92088'),20).find(r => r.via);
  assert(historic && !historic.repeated && historic.path.some(id => net.road(id)==='Haimen Road'));
  assert(!historic.highlights.some(h => h.walk==='haimen'),'A connector received scenic credit');
  const river=net.suggest(get('pearl').a,60).find(o => o.via);
  assert(river && river.steps && river.minutes+river.buffer===57 && !river.repeated);
  // The long way around the block is still there for a leisurely walk,
  // but the default doesn't overshoot either destination.
  const hook=net.prepare([node('t4102494'),node('c150005760')]);
  assert(net.select(hook,45).best.minutes===17 && hook.options.some(o => o.minutes===28));
  const longWay=net.select(net.prepare([node('w66191'),node('c75618')]),45);
  assert(longWay.best===longWay.direct && longWay.choices.some(o => o.minutes>30));
  assert.deepEqual(net.suggest(g.a,3),[]);
  assert.deepEqual(net.suggest(-1,60),[]);
  console.log('Checked shared streets, changes of scene, detour choices and spontaneous loops');
}

function suggestions(audit) {
  let count=0, routes=0, loops=0, loopOrigins=0;
  const samples = audit ? inside : inside.slice(0,12);
  for (const [id,s] of samples) {
    for (const arriving of [false,true]) {
      const ideas=net.suggest(s.node,45,arriving);
      if (ideas.length && !arriving) count++;
      if (!arriving && ideas.some(o => o.via)) loopOrigins++;
      assert(ideas.length<=3 && new Set(ideas.map(o => o.other.node)).size===ideas.length);
      for (const r of ideas) {
        const nodes=[s.node,...(r.via?[r.via.node]:[]),r.other.node];
        if (arriving) nodes.reverse();
        valid(net.split(r.path,nodes),nodes);
        assert(r.minutes+r.buffer<=45 && r.highlighted>0 && r.title);
        assert(r.via ? r.repeated<=125.01 : r.repeated===0);
        assert(r.highlights.every(h => net.sources.get(h.walk)?.length));
        if (r.via) loops++;
        if (audit) {
          const result = net.prepare(nodes);
          assert(!result.error,'Unusable recommendation for '+id+' on '+r.walk+' ('+result.error+')');
        }
        routes++;
      }
    }
  }
  console.log(count+' of '+samples.length+' tested origins with a 45-minute idea, '+
    routes+' suggestions across both directions, '+loops+' return walks at '+loopOrigins+' origins');
}

function auditPairs() {
  const totals={pairs:0,same:0,separate:0,gap:0,connected:0,otherApproach:0}, times=[20,30,45,60,90];
  const summary=times.map(m => ({ budget:m,tooShort:0,direct:0,detour:0,added:[],gain:[] }));
  const sample={ pairs:0,plain:0,tenPlus:0,coverage:0,longest:0,extra:0 };
  for (let i=0; i<inside.length; i++) {
    const a=inside[i][1].node;
    for (let j=i+1; j<inside.length; j++) {
      const b=inside[j][1].node;
      if (net.gap(net.points[a],net.points[b])>5000) continue;
      totals.pairs++;
      const p = net.prepare([a,b]);
      const endpoints = [{ id:inside[i][0],node:a },{ id:inside[j][0],node:b }];
      const alt = net.alternative(endpoints,p);
      if (alt) {
        const pts=[a,b];
        pts[alt.index]=alt.other.node;
        const open=net.prepare(pts);
        assert(!open.error && (!p.direct || open.direct.metres<=p.direct.metres-349.99));
        valid(open.direct,pts);
        totals.otherApproach++;
      }
      if (p.error) {
        assert(['same','separate','gap'].includes(p.error));
        totals[p.error]++;
        continue;
      }
      totals.connected++;
      valid(p.direct,[a,b]);
      for (const o of p.options) {
        valid(o,[a,b]);
        assert(o.metres>=p.direct.metres-.01 && o.metres<=p.direct.metres+1500.01);
        assert(o.score>p.direct.score && o.repeated===0);
      }
      let score = -Infinity;
      for (const row of summary) {
        const v=net.select(p,row.budget);
        assert.equal(v.choices.at(-1),p.direct);
        if (v.shortfall) {
          assert(v.best===p.direct && v.needed>row.budget);
          row.tooShort++;
        } else {
          assert(v.choices.every(c => c.minutes+c.buffer<=row.budget));
          if (row.budget===45) {
            sample.pairs++;
            if (!v.best.highlights.length) sample.plain++;
            if (v.best.minutes-p.direct.minutes>=10) sample.tenPlus++;
            sample.coverage+=v.best.highlighted/v.best.metres;
            sample.longest+=v.best.longest;
            sample.extra+=v.best.minutes-p.direct.minutes;
          }
          if (v.best===p.direct) row.direct++;
          else {
            row.detour++;
            row.added.push(v.best.minutes-p.direct.minutes);
            row.gain.push(Math.round(v.best.highlighted-p.direct.highlighted));
          }
        }
        assert(v.best.merit>=score,'More time downgraded a route');
        assert(v.best===p.direct || v.best.merit>p.direct.merit+45);
        score=v.best.merit;
      }
    }
  }
  const median = a => a.sort((u,v) => u-v)[Math.floor(a.length/2)];
  console.log(totals);
  console.log('At 45 min, '+sample.pairs+' feasible pairs, '+sample.plain+' without a featured stretch, '+
    sample.tenPlus+' adding 10 min or more, mean featured share '+
    (100*sample.coverage/sample.pairs).toFixed(1)+'%, average longest stretch '+
    Math.round(sample.longest/sample.pairs)+' m, mean extra walking '+
    (sample.extra/sample.pairs).toFixed(2)+' min');
  console.table(summary.map(({added,gain,...row}) => ({ ...row,medianExtraMinutes:median(added),
    medianAdditionalFeaturedMetres:median(gain) })));
}
const audit = process.argv.includes('--audit');
validateBook();
examples();
cohesion();
suggestions(audit);
if (audit) auditPairs();
