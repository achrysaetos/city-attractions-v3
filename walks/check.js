// Run with Node 18+ from any directory. Use --audit for all nearby atlas pairs.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');
const crypto = require('node:crypto');
const vm = require('node:vm');
const read = file => fs.readFileSync(path.resolve(__dirname, '..', file));
const code = process.argv.slice(2).find(arg => /^[a-z]{2}$/.test(arg)) || 'sh';
const report = { code };
const details = process.argv.includes('--details');
const raw = zlib.gunzipSync(read('data/walks-'+code+'.bin'));
const digest = crypto.createHash('sha256').update(raw).digest('hex');
const editions = vm.runInNewContext(read('app/walk-cities.js')+'\nwalkEditions');
assert.equal(editions[code].digest,digest,'Update the digest with python3 walks/catalog.py');
const data = JSON.parse(raw);
const city = JSON.parse(zlib.gunzipSync(read('data/atlas.bin'))).cities[code];
assert.equal(data.city,code);
const [lat,lon] = city.center;
const project = (y,x) => ({ x:(x-lon)*Math.cos(lat*Math.PI/180)*111.195, y:(lat-y)*111.195 });
const create = vm.runInThisContext(read('app/routing.js').toString() + '\nwalkingNetwork', { filename:'routing.js' });
const net = create(data,project);
const places = new Map(city.rows.map(p => [p.i,net.nearest(project(p.y,p.x),160,p.i)]));
const inside = [...places].filter(([id,s]) => s != null);
const outside = editions[code].outside;
assert.deepEqual(Object.keys(outside).sort(),[...places].filter(([,s])=>!s).map(([id])=>id).sort(),
  'Refresh the place links with python3 walks/catalog.py');
for (const link of Object.values(outside)) {
  if (link) assert(net.featured.has(link[0]) && link[1].trim());
}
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
  const cost = net.work(line.path);
  assert(cost>=line.metres-.01);
  assert.equal(line.minutes,net.minutes(cost));
  assert.equal(line.buffer,net.buffer(cost));
  if (nodes.length > 2) {
    assert.deepEqual(line.legs.map(l => net.to(l.path.at(-1))),nodes.slice(1));
    assert.deepEqual(line.path,line.legs.flatMap(l => l.path));
  }
}
function validateBook() {
  assert.equal(net.featured.size,data.walks.length,'Duplicate walk ID');
  if (code==='sh') {
    const areas=['bund','pudong','zhujiajiao','qibao','nanxiang','zhouqiao','hongquan','xinchang',
      'fengjing','panlong','thames','dishui','guangfulin','daning','guyi'];
    assert.equal(new Set(net.component).size,areas.length,'Unexpected walking components');
    assert.equal(new Set(areas.map(id=>net.component[get(id).a])).size,areas.length,
      'Riverbanks, isolated parks and towns must remain separate');
  }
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
    assert((code!=='sh'||w.places.length||w.startsNear) && w.places.every(id => places.has(id)),
      'Unlinked place on '+w.id);
    if (w.startsNear) {
      const pin=city.rows.find(p=>p.i===w.startsNear), stop=places.get(w.startsNear);
      assert(pin && net.gap(net.points[w.a],project(pin.y,pin.x))<800,'Distant walk start on '+w.id);
      if (stop) assert.equal(net.prepare([stop.node,w.a]).error,'separate');
      else assert.equal(outside[w.startsNear]?.[0],w.id);
    }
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
    const stops = [w.a,...(w.midpoint ? [ns[w.midpoint]] : []),w.b];
    const base = net.split(w.path,stops);
    const result=net.prepare(stops);
    assert(base && !result.error,'Cannot customize '+w.id+' '+result.error);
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
      assert(net.describe(s.path).highlights.length,'Unusable passage '+s.id);
    }
  }
  for (const [id,approach] of Object.entries(data.approaches))
    assert.equal(places.get(id)?.node,approach,'Unreachable approach for '+id);
  // The new books name every reviewed place approach. If pruning an
  // interior drops one, do not let a park road behind it silently take over.
  if (code!=='sh') assert.equal(inside.length,Object.keys(data.approaches).length);
  assert(inside.every(([id,s]) => s.gap<=(data.entranceLimits?.[id] ?? 160)));
  for (const [id,other] of Object.entries(data.alternate)) {
    const p=city.rows.find(s => s.i===id);
    assert(p && other.name && other.note && other.node!==places.get(id).node);
    assert(net.gap(net.points[other.node],project(p.y,p.x))<=160);
  }
  assert.equal(net.nearest(project(0,0)),null);
  for (const key of data.unavailable || []) assert.equal(places.get(key),null);
  for (const key of data.first || []) assert(net.featured.has(key));
  const distinct = new Set([...data.walks.flatMap(w => w.legs),...data.passages]
    .filter(l => l.quality>1).flatMap(l => l.path.map(Math.abs)));
  const index = vm.runInThisContext(read('app/walk-map.js')+'\nwalkStreetIndex',{filename:'walk-map.js'});
  const streets = index(net,[...net.featured.values()]);
  assert.deepEqual(new Set(streets.keys()),distinct,'The overlay must show just the graded streets');
  assert.equal(new Set([...streets.values()].map(s=>s.url)).size,distinct.size);
  const grades = new Map(), members = new Map();
  for (const item of [...data.walks,...data.passages]) {
    for (const leg of item.legs || [item]) for (const arc of leg.path) {
      const id = Math.abs(arc);
      grades.set(id,Math.max(leg.quality,grades.get(id)||0));
      if (!item.legs) continue;
      if (!members.has(id)) members.set(id,new Set());
      members.get(id).add(item.id);
    }
  }
  for (const [id,s] of streets) {
    assert.equal(s.section.quality,grades.get(id));
    assert.equal(s.a,net.points[net.from(id)]);
    assert.equal(s.b,net.points[net.to(id)]);
    assert(s.name && s.section.look);
    assert.deepEqual(s.walks.map(w=>w.id),[...(members.get(id)||[])]);
  }
  for (const s of data.passages) {
    if (!s.path.some(arc => streets.get(Math.abs(arc))?.walks.length===0)) continue;
    const ends = [net.from(s.path[0]),net.to(s.path.at(-1))];
    assert(!net.prepare(ends).error && net.split(s.path,ends),'Cannot walk standalone stretch '+s.id);
  }
  const shared = [...streets.values()].filter(s => s.walks.length>1);
  console.log(code,streets.size+' highlighted edges, '+shared.length+' shared between walks');
  const distance = net.distance([...distinct]);
  const filtered = city.rows.filter(p => !places.get(p.i));
  Object.assign(report, { walks:net.featured.size, loops:[...net.featured.values()].filter(w=>w.loop).length,
    sections:data.walks.reduce((n,w)=>n+w.legs.length,0), passages:data.passages.length,
    scenic:data.passages.filter(p=>p.quality>1).length, km:Math.round(distance/100)/10,
    refs:Object.keys(data.references).length,pins:places.size,approaches:inside.length });
  if (details) console.log('No approach',filtered.map(p => p.rank+' '+p.n.slice(0,16)).join(' · '));
  console.log(code,report.loops+' circuits, '+report.km+' km of distinct featured stretches');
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
  // The eastern park paths now continue to the planning hall. The
  // full Race Club frontage plus that crossing takes two extra minutes.
  const park=net.select(commerce,49).best, cinema=net.select(commerce,51).best;
  assert.equal(park.minutes,42);
  assert.deepEqual(net.select(commerce,50).best.path,park.path);
  assert.equal(cinema.minutes,44);
  for (const option of [park,cinema]) {
    assert(option.highlights.some(h => h.walk==='playground'));
    assert(option.highlights.some(h => h.walk==='scale'));
  }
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

// Pin the decisions where a single wrong edge, entrance or pace can
// change an itinerary. Use stable IDs so reordering places is harmless.
function cityExamples() {
  function scheduled(id, text) {
    const {path}=get(id);
    for (const way of [path,net.reverse(path)]) assert.match(net.schedule(way),text,id);
  }
  function connect(a,b,max) {
    for (const pair of [[a,b],[b,a]]) {
      const plan=net.prepare(pair);
      assert(!plan.error && plan.direct.metres<=max, code+' lost a public connection');
      valid(plan.direct,pair);
    }
  }
  function inside(id, label, outside) {
    const a=get(id).a;
    assert.match(net.caution(a),label);
    assert.equal(net.prepare([a,outside]).error,'separate');
  }
  function smallGrounds(id,pin) {
    const w=get(id);
    assert(w.metres>=245 && w.metres<300 && places.get(pin).node===w.a);
    for (const arriving of [false,true]) {
      const route=net.suggest(w.a,45,arriving).find(q=>q.other.node===w.b);
      assert(route,id+' should be suggested as a complete walk');
      assert.deepEqual(route.path,arriving?net.reverse(w.path):w.path);
    }
  }
  function duration(id,lo,hi) {
    const w=get(id);
    assert(w.minutes>=lo && w.minutes<=hi, id+' walking time');
    assert.equal(net.describe(net.reverse(w.path)).minutes,w.minutes);
  }
  function crossing(id,limit,minGain) {
    const {a,b}=get(id);
    const plan=net.prepare([a,b]), v=net.select(plan,limit);
    assert(!v.shortfall && v.best!==v.direct);
    assert(v.best.highlighted>=v.direct.highlighted+minGain);
    assert(v.best.minutes+v.best.buffer<=limit);
    assert(v.best.highlights.some(h=>h.walk===id));
  }
  switch(code) {
    case 'sh': {
      // Long promenades meet on the same physical path, including the
      // opposite orientations at Dandong Road and the Expo park exit.
      assert.equal(get('waterworks').a,get('north').b);
      assert.equal(get('waterworks').b,get('smokestacks').b);
      assert.equal(get('pavilion').b,get('expo').b);
      assert.equal(get('shipyard').a,pathFrom('pearl',2));
      assert.equal(get('turbine').b,get('wall').a);
      assert.equal(get('dajing').b,get('bazaar').a);
      scheduled('waterworks',/Qinhuangdao/);
      scheduled('smokestacks',/Yangpu/);
      scheduled('pavilion',/Expo Plaza/);
      scheduled('shipyard',/Binjiang Avenue/);
      inside('daning',/Daning Park/,node('c18087223'));
      inside('guyi',/Guyi Garden/,node('c91536'));
      assert.equal(outside['sh-w8616012'][0],'smokestacks');
      assert.equal(outside['sh-yuyintown'][0],'dingxi');
      connect(node('c10524120'),node('c76153'),940);
      assert(net.suggest(node('c11147086'),45).length);
      break;
    }
    case 'bj':
      scheduled('panjiayuan',/trading hours/);
      assert(get('panjiayuan').loop && get('panjiayuan').metres<550);
      for (const arriving of [false,true]) {
        const [lap]=net.suggest(places.get('bj-c10524276').node,45,arriving);
        assert(lap.via && lap.repeated>0 && lap.title===get('panjiayuan').title);
      }
      connect(pathFrom('silver',1),get('silver').b,300);
      crossing('brushes',45,950);
      inside('temple',/Temple|park|ticket/i,get('silver').a);
      inside('ditan',/Ditan Park/,get('silver').a);
      inside('altar',/Xiannongtan/,get('temple').a);
      smallGrounds('altar','bj-c13822452');
      // Both sides of the pass have their own signed access. Keep
      // the ticketed walks away from the hill paths outside the wall.
      inside('mutianyu',/Great Wall/,get('temple').a);
      assert.equal(get('hero').a,get('mutianyu').a);
      assert.equal(get('pass').a,get('mutianyu').b);
      duration('hero',70,85);
      assert.equal(get('badaling-north').a,data.alternate['bj-c75596'].node);
      inside('badaling-north',/North wall/,get('badaling-south').a);
      duration('badaling-north',80,90);
      inside('gubei',/Gubei Water Town/,get('mutianyu').a);
      connect(places.get('bj-c13378901').node,places.get('bj-c24358817').node,770);
      inside('badachu',/Badachu/,get('murals').b);
      inside('dragon-bone',/archaeological park/,get('scriptures').a);
      inside('jietai',/Jietai/,get('murals').a);
      scheduled('red-chamber',/South moat/);
      scheduled('ritan',/Ritan Park/);
      scheduled('dome',/Performing arts centre/);
      assert(get('dome').loop && get('dome').a===places.get('bj-c10559038').node);
      assert.equal(get('brick').b,get('exams').a);
      assert.equal(get('muxidi').b,places.get('bj-c76617').node);
      connect(get('red').b,get('shijia').a,1250);
      assert.equal(net.suggest(places.get('bj-c76631').node,45,false)[0].title,get('ditan').title);
      break;
    case 'ky':
      for (const id of ['ky-w19796','ky-w857236'])
        inside('kitchen',/Nishiki/,data.alternate[id].node);
      inside('mirror',/Tenryu/,get('bamboo').a);
      inside('toji',/paid garden/,get('kobo').a);
      inside('kobo',/21st/,data.alternate['ky-A62'].node);
      inside('daigo',/paid lower precinct/,data.alternate['ky-w43239'].node);
      assert.equal(places.get('ky-w19794').node,get('toji').a);
      assert.equal(places.get('ky-A62').node,get('kobo').b);
      // Two public approaches through Kyoto Gyoen, separate from palace admission.
      connect(places.get('ky-w470842').node,places.get('ky-w125675').node,900);
      connect(places.get('ky-w43164').node,places.get('ky-w1072905').node,200);
      crossing('wagashi',45,850);
      duration('inari',30,45);
      break;
    case 'os':
      crossing('theatres',30,600);
      assert(get('lantern').loop && get('lantern').metres<420);
      assert(get('slopes').minutes>net.minutes(get('slopes').metres)+8);
      break;
    case 'ty': {
      const main=places.get('ty-w19912');
      assert(main.gap>160 && main.gap<=170);
      const [entry]=net.nearby(get('museum').path,[main],20);
      assert(entry && entry.extra===13 && net.from(entry.branch[0])===pathFrom('museum',2));
      const outside=data.alternate['ty-w117093'].node;
      inside('boulders',/garden/,outside);
      assert.equal(net.caution(outside),'');
      assert.equal(net.caution(get('railbridge').a),'');
      scheduled('railbridge',/7 am to 10 pm/);
      crossing('railbridge',45,1000);
      crossing('shogi',45,740);
      // The Sendagaya walk meets the ginkgo avenue walk at the ballpark.
      const theater=places.get('ty-w80002').node;
      assert.equal(get('shogi').a,theater);
      assert.equal(get('shogi').b,get('trees').b);
      assert.equal(get('forest').b,get('north-torii').a);
      assert.equal(get('north-torii').b,theater);
      connect(places.get('ty-w965').node,theater,1120);
      scheduled('north-torii',/Meiji Jingu/);
      scheduled('shirokane',/Sengakuji/);
      const teien=places.get('ty-w80010');
      assert(teien.gap>160 && teien.gap<=175);
      assert.equal(get('teien').b,teien.node);
      assert.equal(get('shirokane').a,teien.node);
      assert.equal(get('stream').b,get('rails').a);
      assert.equal(get('rails').b,get('evening-ebisu').a);
      assert.equal(get('kappa').a,get('cedar').b);
      assert.equal(get('satake').b,get('tools').a);
      for (const [id,pin,message] of [
        ['koganei','ty-w79531',/Open Air Architectural/],
        ['zoo-hill','ty-w5247',/Zoological Park/],
        ['tama-center','ty-w186545',/Tama Center/]
      ]) {
        inside(id,message,theater);
        const site=places.get(pin).node;
        assert.match(net.caution(site),message);
        assert(net.suggest(site,45).length,id+' should work without a train connection');
      }
      for (const arriving of [false,true]) {
        const ideas=net.suggest(theater,45,arriving);
        assert(ideas.some(r => ['shogi','trees'].every(id=>r.highlights.some(h=>h.walk===id))));
      }
      break;
    }
    case 'gz': {
      smallGrounds('yuri','gz-nanhai');
      // At a tight budget keep the tree-lined island spine and West
      // Bridge when they fit in the same time as the fourth-street exit.
      const shamian=places.get('gz-shamian').node, church=places.get('gz-cathedral').node;
      for (const ends of [[shamian,church],[church,shamian]]) {
        const plan=net.prepare(ends), route=net.select(plan,45);
        assert(!route.shortfall && route.best.minutes<=route.direct.minutes);
        assert(route.best.highlights.some(h=>h.name==='West Bridge'));
      }
      assert(get('boatlights').loop && get('boatlights').metres>3000);
      inside('royal-palms',/Botanical/,get('trellis').a);
      inside('mazu',/Tianhou/,get('yuri').a);
      assert.equal(get('villas').a,get('hongen').b);
      const tram=places.get('gz-tram').node, port=places.get('gz-huangpu').node;
      assert.equal(get('pagoda').a,tram);
      assert.equal(get('halls').a,port);
      connect(tram,port,2400);
      assert.equal(net.prepare([port,get('deck').a]).error,'separate');
      connect(places.get('gz-bing').node,get('wharves').b,2700);
      assert.equal(get('xiaofeng').a,places.get('gz-ze').node);
      scheduled('magnolia',/south|visitor gate/);
      assert(get('haizhu').loop && get('haizhu').metres>2700);
      inside('haizhu',/Datang/,get('deck').a);
      scheduled('deck',/10:45 pm/);
      crossing('deck',45,800);
      duration('mountain',65,90);
      break;
    }
    case 'sz': {
      // Stay outside the miniature park unless the traveller chooses its inside walk.
      inside('models',/Splendid China/,get('galleries').b);
      assert.equal(net.nearby(get('models').path,[places.get('sz-c75867')],20)[0].extra,0);
      scheduled('roses',/Honghu/);
      assert(get('snacks').loop);
      // A mapped underpass connects Huanggang to Ping An across Binhe Boulevard.
      const stops=['sz-A111','sz-c46835160'].map(id=>places.get(id).node);
      connect(...stops,3200);
      const plan=net.prepare(stops);
      assert.match(net.schedule(plan.direct.path),/Haibin/);
      assert(net.select(plan,45).shortfall && !net.select(plan,60).shortfall);
      crossing('tanks',25,800);
      scheduled('buji',/Buji River/);
      assert(net.suggest(places.get('sz-c18097342').node,30).length);
      break;
    }
    case 'hk':
      connect(get('fireboat').a,pathFrom('fireboat',1),1500);
      crossing('starside',45,900);
      duration('morning',75,100);
      for (const arriving of [false,true]) {
        const [garden]=net.suggest(places.get('hk-w417277').node,45,arriving);
        assert(garden.via && garden.repeated<32 && garden.title===get('pine').title);
      }
      assert.equal(net.prepare([get('starside').a,get('east').a]).error,'separate');
      break;
    case 'tw': {
      // A street alternative avoids stairs on the way to Dazhi.
      const pair=['tw-w126855','tw-d18132863'].map(id=>places.get(id).node);
      for (const endpoints of [pair,pair.slice().reverse()]) {
        const plan=net.prepare(endpoints);
        assert(plan.quick.minutes<plan.direct.minutes && plan.quick.merit>plan.direct.merit);
        const tight=net.select(plan,60), spare=net.select(plan,62);
        assert(!tight.shortfall && tight.direct===plan.quick && spare.direct===plan.direct);
        assert(spare.best===tight.best && spare.best===plan.quick);
        assert(spare.choices.includes(plan.quick));
        valid(spare.best,endpoints);
        // With another minute the memorial lane fits too. Neither
        // recommendation should send the visitor back to the stairs.
        for (const budget of [63,90]) {
          const longer=net.select(plan,budget);
          assert(!longer.shortfall && longer.direct===plan.direct && !longer.best.steps);
          assert(longer.best.minutes<=plan.quick.minutes+2 && longer.best.merit>plan.quick.merit);
          assert(longer.best.highlights.some(h=>h.walk==='liberty-lane'));
          valid(longer.best,endpoints);
        }
      }
      connect(pathFrom('dihua',3),get('dihua').b,180);
      scheduled('dihua',/flood gate/);
      assert(!net.schedule(get('dihua').legs[0].path));
      assert(net.suggest(get('runway').a,15).some(r=>r.via && r.title===get('runway').title));
      duration('buffalo',45,55);
      duration('jiantan',85,100);
      duration('north-eye',38,45);
      const trail=places.get('tw-w126782').node, shrine=places.get('tw-w126704').node;
      assert.equal(get('north-eye').a,trail);
      assert.equal(get('shrine-road').a,trail);
      assert.equal(get('shrine-road').b,shrine);
      assert(get('shrine-road').minutes<get('north-eye').minutes);
      connect(trail,shrine,1500);
      const zoo=places.get('tw-w950').node, cable=places.get('tw-w1145153').node;
      inside('wildlife',/Inside Taipei Zoo/,zoo);
      assert.equal(get('wildlife').startsNear,'tw-w950');
      assert.equal(get('daonan').a,cable);
      assert.equal(get('daonan').b,zoo);
      // The scenic riverside walk is a separate outing. Keep the short
      // transfer outside both ticket barriers when time is limited.
      for (const pair of [[cable,zoo],[zoo,cable]]) {
        const choice=net.select(net.prepare(pair),15);
        assert(!choice.shortfall && choice.best.minutes<=10);
        valid(choice.best,pair);
      }
      assert.equal(get('songjiang').a,get('tanks').a);
      assert.equal(get('songjiang').b,get('paper-craft').a);
      assert.equal(get('paper-craft').b,places.get('tw-w79400').node);
      assert.equal(get('workshops').b,places.get('tw-w454355').node);
      assert.equal(get('film').a,get('curtains').b);
      break;
    }
    case 'sg': {
      const w=get('mandai');
      assert(!w.loop && w.midpoint);
      assert.equal(net.prepare([w.a,w.b]).error,'gap');
      assert(!net.prepare([w.a,pathFrom('mandai',w.midpoint-1),w.b]).error);
      duration('mandai',70,75);
      const west=places.get('sg-w12498027').node, bird=places.get('sg-w5143873').node;
      connect(west,bird,300);
      assert.match(net.caution(west),/public plaza/);
      assert.equal(net.prepare([west,w.a]).error,'separate');
      scheduled('mandai',/last entry 6 pm/);
      scheduled('forest',/7 am to 7 pm/);
      scheduled('ridge',/west gate/);
      break;
    }
    case 'se': {
      inside('gahoe',/10 am to 5 pm/,get('tea').a);
      scheduled('nogari',/Cheonggyecheon/);
      scheduled('granite',/Monday/);
      duration('granite',80,95);
      duration('contour',100,125);
      const peak=get('granite'), ascent=net.prepare([peak.a,peak.b]);
      assert(net.select(ascent,75).shortfall>0,'Do not evade a climb by using an ungraded side trail');
      break;
    }
    case 'bk': {
      const pin=id=>places.get('bk-'+id).node;
      connect(pin('express'),pin('icon'),1400);
      connect(pin('terminal'),pin('benjakitti'),1250);
      connect(pin('lumphini'),pin('benjakitti'),3350);
      scheduled('taksin',/shared access lane/);
      scheduled('skypark',/5 am to 8 pm/);
      scheduled('mile',/4:30 am/);
      assert.match(net.caution(get('gulf').a),/7.4 km/);
      break;
    }
  }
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
      if (!ideas.length && details && !arriving) {
        const p=city.rows.find(q=>q.i===id);
        console.log('No idea',p.rank,p.n);
      }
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
  Object.assign(report,{tested:samples.length,ideas:count,returnOrigins:loopOrigins});
  console.log(count+' of '+samples.length+' tested origins with a 45-minute idea, '+
    routes+' suggestions across both directions, '+loops+' return walks at '+loopOrigins+' origins');
}

function auditPairs() {
  const totals={pairs:0,same:0,separate:0,gap:0,connected:0,otherApproach:0}, times=[20,30,45,60,90];
  const summary=times.map(m => ({ budget:m,tooShort:0,direct:0,detour:0,added:[],gain:[] }));
  const sample={ pairs:0,plain:0,tenPlus:0,coverage:0,longest:0,extra:0,baseline:0,joined:0 };
  const log=details ? fs.createWriteStream(code+'-pairs.tsv') : null;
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
        if (log) log.write([inside[i][0],inside[j][0],p.error].join('\t')+'\n');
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
        assert.equal(v.choices.at(-1),v.direct);
        if (v.direct!==p.direct) {
          assert(v.direct===p.quick && p.direct.minutes+p.direct.buffer>row.budget);
          assert(v.direct.minutes<p.direct.minutes);
          valid(v.direct,[a,b]);
        }
        if (v.shortfall) {
          assert(v.best===v.direct && v.needed>row.budget);
          row.tooShort++;
        } else {
          assert(v.choices.every(c => c.minutes+c.buffer<=row.budget));
          if (row.budget===45) {
            sample.pairs++;
            if (!v.best.highlights.length) sample.plain++;
            if (v.best.minutes-p.direct.minutes>=10) sample.tenPlus++;
            sample.coverage+=v.best.highlighted/v.best.metres;
            sample.baseline+=p.direct.highlighted/p.direct.metres;
            const series=[...new Set(v.best.highlights.map(h=>h.walk))];
            if (series.length>1) sample.joined++;
            if (log) log.write([inside[i][0], inside[j][0], p.direct.minutes,v.best.minutes,
              Math.round(p.direct.highlighted),Math.round(v.best.highlighted),Math.round(v.best.longest),
              series.join(','),Math.round(v.best.backwards)].join('\t')+'\n');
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
        if (!v.shortfall)
          assert(v.best.merit>=score,`More time downgraded a route ${code} ${i} to ${j} at ${row.budget}`);
        assert(v.best===v.direct || v.best.merit>v.direct.merit+45 ||
          (v.best===p.quick && v.best.minutes<v.direct.minutes && v.best.merit>v.direct.merit));
        assert(v.choices.includes(v.best) && new Set(v.choices).size===v.choices.length);
        if (!v.shortfall) score=v.best.merit;
      }
    }
  }
  const median = a => a.sort((u,v) => u-v)[Math.floor(a.length/2)];
  log?.end();
  report.pairs=totals;
  report.results=summary.map(({added,gain,...row})=>({...row,medianMinutes:median(added),medianMetres:median(gain)}));
  report.at45={ feasible:sample.pairs, plain:sample.plain, joined:sample.joined, tenPlus:sample.tenPlus,
    share:+(100*sample.coverage/sample.pairs).toFixed(1), baseline:+(100*sample.baseline/sample.pairs).toFixed(1),
    extra:+(sample.extra/sample.pairs).toFixed(2), stretch:Math.round(sample.longest/sample.pairs) };
  console.log(totals);
  console.log('At 45 min, '+sample.pairs+' feasible pairs, '+sample.plain+' without a featured stretch, '+
    sample.tenPlus+' adding 10 min or more, mean featured share '+
    (100*sample.coverage/sample.pairs).toFixed(1)+'%, average longest stretch '+
    Math.round(sample.longest/sample.pairs)+' m, mean extra walking '+
    (sample.extra/sample.pairs).toFixed(2)+' min');
  console.table(summary.map(({added,gain,...row}) => ({ ...row,medianExtraMinutes:median(added),
    medianAdditionalFeaturedMetres:median(gain) })));
}
// Is the extra work on short links actually changing where people walk?
// Keep the pavement, restrictions, pace, main walks and endpoints fixed.
// Choose the same sample across runs without favoring high-ranked places.
function comparePassages(limit=100) {
  const lean = create({ ...data, passages:[] },project);
  const pairs = [];
  for (let i=0; i<inside.length; i++) {
    const [a,{node:u}] = inside[i];
    for (let j=i+1; j<inside.length; j++) {
      const [b,{node:v}] = inside[j];
      if (net.gap(net.points[u],net.points[v])>5000) continue;
      const key = crypto.createHash('sha256').update(a+'|'+b).digest('hex');
      pairs.push({ key, a, b, nodes:[u,v] });
    }
  }
  const sample = [];
  for (const {a,b,nodes} of pairs.sort((x,y)=>x.key<y.key ? -1 : x.key>y.key ? 1 : 0)) {
    const current=net.prepare(nodes);
    if (current.error) continue;
    const result=net.select(current,45);
    if (result.shortfall) continue;
    const plain=lean.prepare(nodes);
    assert.deepEqual(plain.direct.path,current.direct.path);
    const initial=lean.select(plain,45);
    assert(!initial.shortfall);
    // Count the same streets on each path, even if the earlier planner
    // found them by chance. Report the original recognition separately.
    const x=net.describe(initial.best.path), y=result.best;
    const change=y.highlighted-x.highlighted;
    const changed=x.path.join()!==y.path.join();
    if (details && changed)
      console.log('Changed',a,b,x.minutes+'→'+y.minutes+' min',Math.round(change)+' m');
    sample.push({ changed, change, time:y.minutes-x.minutes, run:y.longest-x.longest,
      initial:initial.best.highlighted/x.metres, before:x.highlighted/x.metres, after:y.highlighted/y.metres });
    if (sample.length===limit) break;
  }
  const mean=key=>sample.reduce((n,p)=>n+p[key],0)/sample.length;
  assert(sample.length,'No eligible comparisons');
  report.comparison={ tested:sample.length, changed:sample.filter(p=>p.changed).length,
    initial:100*mean('initial'), before:100*mean('before'), after:100*mean('after'),
    seconds:60*mean('time'), continuousMetres:mean('run'),
    gained100:sample.filter(p=>p.change>=100).length, lost100:sample.filter(p=>p.change<=-100).length };
  console.table(report.comparison);
}
const audit = process.argv.includes('--audit');
validateBook();
cityExamples();
if (code==='sh') {
  examples();
  cohesion();
}
suggestions(audit || details);
if (audit) auditPairs();
if (process.argv.includes('--compare-passages')) comparePassages();
console.log(JSON.stringify(report));
