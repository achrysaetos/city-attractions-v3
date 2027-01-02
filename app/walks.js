// The street layer can be on while the guide, a place, or a walk is open.
// A walk borrows the same floating panel and remembers what was underneath.
const walkUI = (() => {
  const panel = $('walkPanel'), layer = walkMap();
  const active = () => !!origin;
  const inspecting = () => !!inspection;
  const enabled = () => root.classList.contains('walk-layer');
  const supports = key => Object.hasOwn(walkEditions,key);
  let edition = '', base, store, checksum, hearts, bookmarks, example;
  let generation = 0;
  let origin, inspection, network, loading, walks, stops, entries, places, approaches, retry;
  let streets, street, choicesPage;
  let page = '', feature = null, pick = null, pending = 0, view = { paths:[], marks:[] };
  const panelViews = new Map();
  let query = '', filter = '', visible = [], hover = '', section = -1;
  let draft = blankDraft(), prepared, estimate, chosen, alternate, sides = [], stretches = [], ideas = [], budget = 45;
  const point = node => network.points[node];
  const clock = m => m < 60 ? m + ' min' : Math.floor(m/60) + ' hr' + (m%60 ? ' ' + m%60 + ' min' : '');
  const km = m => m < 1000 ? Math.max(1,Math.round(m)) + ' m' : (m/1000).toFixed(2) + ' km';
  const short = s => s.split(' · ')[0];
  const metresAway = entry => entry.gap ? km(entry.gap) + ' from pin' : '';
  const press = (cmd, content, cls = '', label = '', other = '') =>
    `<button type="button" class="${cls}" data-walk="${esc(cmd)}" ${label ? 'aria-label="'+esc(label)+'" title="'+esc(label)+'"' : ''} ${other}>${content}</button>`;
  const circle = (cmd, icon, name) => press(cmd, ico(icon,19), 'circle', name);
  const minor = (cmd, icon, title) => press(cmd,ico(icon,17) + esc(title),'txt');
  const tag = (title, body) => `<section class="walk-block"><h3>${esc(title)}</h3>${body}</section>`;
  const hint = (text, warn = false) =>
    `<p class="walk-note${warn ? ' warning' : ''}">${ico('info',16)}<span>${esc(text)}</span></p>`;
  const summary = r => `<div class="walk-metrics">${ico('walk',18)}${meta(clock(r.minutes), km(r.metres), r.loop && 'Loop')}</div>`;
  function placeLink(p) {
    if (inspection) return '';
    // Keep an inaccessible place out of the planner. A separate public
    // walk, if the book has one, opens by name with its own endpoints.
    const alternative = walkEditions[cityOf(p)].outside[p.i];
    if (alternative===null) return '';
    const action = alternative ? 'show:'+alternative[0] : 'destination:'+p.i;
    const label = alternative ? alternative[1] : 'Plan a walk here';
    return press(action,ico('walk',19)+esc(label)+ico('chev',13),'walk-link');
  }
  function blankDraft() { return { stops:[null,null], id:'', selected:null }; }

  function setLayer(on) {
    root.classList.toggle('walk-layer',on);
    $('walkButton').setAttribute('aria-pressed',on);
    $('walkButton').setAttribute('aria-busy',on && !network);
    $('walkButton').title = on ? 'Hide walks' : 'Show walks';
    $('walkKey').hidden = !on;
    $('walkStreets').hidden = !on || !network;
    if (!on) $('walkStreets').width = 0;
    canvas.style.cursor = '';
    if (beforeDetail && mobile.matches) measureSheet();
    scheduleMap();
  }
  function toggle() {
    if (!supports(code)) return;
    if (!enabled()) return showLayer();
    ++pending;
    setLayer(false);
    if (!active()) return;
    origin.layer = false;
    // Leave the whole walk panel, including a nested planner.
    const state = walkState();
    if (state?.depth) history.go(-state.depth - (state.walkPlaces ? 1 : 0));
    else leave(true);
  }
  async function showLayer() {
    const token = ++pending;
    setLayer(true);
    try {
      await load();
      if (token === pending) setLayer(true);
    } catch {
      if (token !== pending) return;
      setLayer(false);
      announce('Walks couldn’t load. Check your connection and try again.');
    }
  }

  // Keep one routing graph in memory. A late response must never change the
  // network, search index or saved walks of the next city.
  function selectCity(key) {
    if (edition === key) return;
    setLayer(false);
    ++pending;
    ++generation;
    edition = key;
    base = key+'/walks';
    store = 'atlas.walks.'+key+'.1';
    checksum = walkEditions[key]?.digest;
    const local = supports(key) ? loadLocal(store,{}) : {};
    hearts = new Set(Array.isArray(local?.walks) ? local.walks : []);
    bookmarks = Array.isArray(local?.plans) ? local.plans.filter(p => p && typeof p.id==='string') : [];
    network = loading = walks = stops = entries = places = approaches = retry = example = null;
    streets = street = choicesPage = null;
    feature = prepared = estimate = chosen = alternate = matches = chooser = null;
    page = hover = query = filter = '';
    visible = []; sides = []; stretches = []; ideas = [];
    draft = blankDraft();
    budget = 45;
    if (supports(key)) showLayer();
  }

  async function readNetwork(key) {
    const source = $('walkData-'+key);
    if (!source) return publishedData('walks-'+key,walkEditions[key].digest);
    // The portable file contains each compressed book exactly once.
    const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(source.textContent) :
      Uint8Array.from(atob(source.textContent),c=>c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).text();
  }

  function load() {
    if (network) return Promise.resolve();
    if (loading) return loading;
    const key = edition, request = generation;
    loading = (async () => {
      const raw = await readNetwork(key);
      if (request !== generation) return;
      const data = JSON.parse(raw);
      if (data.city !== key) throw Error('Wrong city in walking file');
      const [lat,lon] = cities[key].center, factor = Math.cos(lat*Math.PI/180)*111.195;
      const xy = (y,x) => ({ x:(x-lon)*factor, y:(lat-y)*111.195 });
      const net = walkingNetwork(data,xy);
      const first = data.first || ['garden','bund','creek','sinan','ring','nanjing','wuyuan','west','bazaar','duolun','anfu'];
      const order = id => first.includes(id) ? first.indexOf(id) : first.length;
      walks = [...net.featured.values()].sort((a,b) => order(a.id)-order(b.id));
      const [id,title,subtitle] = data.example ||
        ['garden','Try the Wukang walk','Compare the avenue with the garden streets.'];
      example = { walk:net.featured.get(id), title, subtitle };
      if (!example.walk) throw Error('Missing example walk');
      places = new Map(cities[key].rows.map(p => {
        const match = net.nearest(xy(p.y,p.x),160,p.i);
        return [p.i,{ ...match, id:p.i, name:shortTitle(p), wait:0,
          search:norm([p.n,p.l,p.z,p.d,...p.aliases].join(' ')) }];
      }));
      const points = new Map();
      for (const o of net.ends) {
        const book = net.featured.get(o.walk);
        if (!points.has(o.node)) points.set(o.node, {
          ...o, gap:0, wait:0, search:norm(o.name), area:book.area,
        });
        const entry = points.get(o.node);
        entry.search += norm([book.title,book.area,o.name].join(' '));
      }
      entries = [...points.values()];
      approaches = new Map(Object.entries(data.alternate || {}).filter(([id]) => places.has(id)).map(([id,s]) => {
        const p = byId.get(id), main = places.get(id);
        const gap = Math.round(net.gap(net.points[s.node],xy(p.y,p.x)));
        return [id,{ ...main,...s,gap, search:norm(s.name) }];
      }));
      stops = [...places.values(),...approaches.values(),...entries];
      for (const w of walks) {
        w.search = norm([w.title,w.area,w.start,w.why,...w.legs.flatMap(s => [s.title,s.end,s.street,s.detail]),
          ...new Set(w.path.map(net.road)),
          ...w.places.concat(w.startsNear || []).flatMap(i => [byId.get(i)?.n,byId.get(i)?.l])].join(' '));
        w.mini = thumbnail(w.points);
        w.info = net.describe(w.path);
      }
      streets = walkStreets(net,walks);
      network = net;
    })().finally(() => { if (request === generation) loading = null; });
    return loading;
  }

  function enter() {
    if (active()) return;
    origin = {
      camera:viewState(), sheet:root.dataset.sheet, focus:document.activeElement, layer:enabled(),
      title:document.title, parent:selected?.i || edition, side:root.classList.contains('pin-right'),
      hidden:root.classList.contains('collapsed'), top:$('results').scrollTop,
      scroll:$('placeBody')?.scrollTop || 0, area:$('areaButton').hidden,
    };
    clearMapHover();
    cancelAnimationFrame(glide);
    clearTimeout(boundsTimer);
    zoomTarget = null;
    root.classList.add('walking');
    setLayer(true);
    panel.hidden = false;
    for (const el of [$('panel'),panel]) el.setAttribute('aria-label',city.city+' walks');
    const fitButton=document.querySelector('[data-act=fit]');
    fitButton.title = 'Show entire walk';
    fitButton.setAttribute('aria-label','Show entire walk');
    $('areaButton').hidden = true;
    setCollapsed(false);
    setSheet('half');
    panelViews.clear();
  }
  function close(restore = true) {
    if (!active()) return;
    if (inspection) restoreWalk();
    const prev = origin;
    // Closing a map selection clears its highlight wherever the user
    // has panned. A list, planner or place still has its own saved view.
    const keepMap = prev.parent === edition && (feature || street);
    ++pending;
    dismiss();
    pick = origin = street = choicesPage = feature = null;
    streets?.filter();
    if (prev.layer && !network && loading) showLayer();
    else setLayer(prev.layer && !!network);
    page = hover = '';
    panel.replaceChildren();
    panel.hidden = true;
    root.classList.remove('walking','walk-picking');
    root.classList.toggle('pin-right',prev.side);
    $('panel').setAttribute('aria-label','City guide');
    const fitButton=document.querySelector('[data-act=fit]');
    fitButton.title = 'Fit results';
    fitButton.setAttribute('aria-label','Show all results on map');
    $('areaButton').hidden = prev.area;
    canvas.style.cursor = '';
    document.title = prev.title;
    setCollapsed(prev.hidden);
    setSheet(prev.sheet);
    if (restore) {
      if (!keepMap) animateTo(prev.camera,false);
      else if (prev.camera.x !== V.x || prev.camera.y !== V.y || prev.camera.z !== V.z) cameraChanged();
      if (filters.area && beforeDetail) updateResults(false);
      $('results').scrollTop = prev.top;
      if ($('placeBody')) $('placeBody').scrollTop = prev.scroll;
      if (prev.focus?.isConnected && prev.focus.tagName === 'BUTTON') prev.focus.focus({ preventScroll:true });
    }
    view = { paths:[], marks:[] };
    scheduleMap();
  }
  function leave(restore = false) {
    if (!active()) return;
    const parent = origin.parent;
    close(restore);
    updateFragment(parent);
  }
  function follow(hash) {
    const key = hash.split('/',1)[0], rootPath = key+'/walks';
    if (supports(key) && (hash === rootPath || hash.startsWith(rootPath + '/'))) {
      if (code !== key) chooseCity(key,{},false);
      open(hash.slice(base.length+1),false);
      return true;
    }
    if (!active()) return false;
    const here = origin.parent === hash;
    close(here);
    return here;
  }
  function walkState() {
    return history.state?.walk === location.hash.slice(1) ? history.state : null;
  }
  function changeURL(to, record, replace) {
    if (location.protocol === 'about:') return;
    try {
      const hash = base + (to ? '/' + to : '');
      if (location.hash === '#' + hash) return;
      if (replace) {
        // Street and route selections share one entry. Preserve the parent
        // so browser Back skips every other line the traveler just tried.
        const state = walkState();
        history.replaceState(state && { ...state, walk:hash },'','#'+hash);
      } else if (record) {
        const parent = location.hash.slice(1), last = history.state;
        // A link opened directly has no previous atlas view to return to.
        const depth = parent === origin.parent ? 1 : last?.walk === parent && last.depth ? last.depth+1 : 0;
        history.pushState({ walk:hash, parent, depth },'','#'+hash);
      } else history.replaceState(null,'','#'+hash);
    } catch { /* Local documents can disable history. */ }
  }
  function exitSelection() {
    if (walkState()) history.back();
    else leave(true);
  }
  function back() {
    if (inspection) return leavePlace();
    if (pick) return cancelPick();
    if (root.classList.contains('collapsed')) return setCollapsed(false);
    if (page==='plan' && draft.browse) {
      const { stops,index } = draft.browse;
      draft = { ...blankDraft(), stops };
      if (mobile.matches) setSheet('half');
      return redrawPlan({ rebuild:true,refit:true,focus:'idea:'+index });
    }
    if (choicesPage) return open(choicesPage,false);
    exitSelection();
  }
  function head(title, actions = '') {
    const parent = walkState()?.parent;
    let backText;
    if (pick) backText = 'Back to planner';
    else if (page === 'plan' && draft.browse) backText = 'Back to walk ideas';
    else if (choicesPage || parent?.startsWith(base + '/at/')) backText = 'Back to street';
    else if (parent === base) backText = 'Back to walks';
    else if (parent === base + '/plan') backText = 'Back to planner';
    else if (parent?.startsWith(base + '/')) backText = 'Back to walk';
    else if (parent && parent !== edition) backText = 'Back to place';
    const closeText = page === 'plan' ? 'Close planner' : feature ? 'Close walk' : 'Close walks';
    const nav = backText ? circle('back','back',backText) : circle('close','x',closeText);
    return `<header class="walk-head">${nav}<h2>${esc(title)}</h2>
      <div class="inline">${actions}</div></header>`;
  }
  function layout(markup,top = 0,focus = false) {
    // A first touch on a street fires before the browser assigns focus.
    // Leave it alone instead of giving Close a keyboard focus ring.
    const focusNav = focus && (!street || document.activeElement !== document.body);
    panel.innerHTML = markup;
    if ($('walkScroll')) $('walkScroll').scrollTop = top;
    if (focusNav) panel.querySelector('.walk-head button')?.focus({ preventScroll:true });
    measureSheet();
    scheduleMap();
  }
  async function open(to = '', record = true, setup = null) {
    if (!supports(code)) return;
    if (inspection) {
      if (record) return leavePlace(() => open(to,record,setup));
      restoreWalk();
    }
    const token = ++pending;
    retry = null;
    dismiss();
    const replace = !!(feature || street) && to !== 'plan';
    // Keep the shared list when opening one of its walks. Discard
    // previews superseded by another street tap.
    const choice = record && !setup && !feature && street?.walks.find(w => w.id === to);
    const fromStreet = choice ? page : null;
    if (active() && page !== 'plan' && (!replace || !record || choice) && $('walkScroll')) {
      panelViews.set(page,{ camera:viewState(), top:$('walkScroll').scrollTop, choicesPage,
        right:root.classList.contains('pin-right'), street:choice ? { ...street, choice } : street });
    }
    enter();
    pick = null;
    root.classList.remove('walk-picking');
    page = to;
    section = -1;
    hover = '';
    if (!network) {
      layout(head('Walks') + '<div class="blank" role="status">Opening walks…</div>');
      try { await load(); }
      catch (e) {
        if (token !== pending) return;
        page = '';
        $('walkButton').setAttribute('aria-busy','false');
        retry = () => open(to,record,setup);
        layout(head('Walks') + '<div class="blank" role="alert"><h3>Walks couldn’t load</h3>' +
          '<p>Check your connection or use the offline edition.</p>' + press('retry','Try again','primary') + '</div>');
        return;
      }
    }
    if (token !== pending || !active()) return;
    setLayer(true);
    streets.filter();
    street = streets.find(to);
    feature = network.featured.get(to) || null;
    if (!feature && !street && to !== 'plan') page = '';
    const previous = !record && panelViews.get(page);
    if (previous) street = previous.street;
    choicesPage = previous?.choicesPage || fromStreet;
    if (setup && setup() === false) return;
    changeURL(page, record, replace);
    document.title = (feature?.title || street?.name || (page ? 'Plan a walk' : 'Walks')) + ' · '+city.city+' · City Atlas';
    setCollapsed(false);
    const reading = !page || (page === 'plan' && !draft.stops.some(Boolean));
    setSheet(shortScreen.matches && reading ? 'full' : 'half');
    if (previous) root.classList.toggle('pin-right',previous.right);
    else if (street && record && !mobile.matches) {
      // Tapping the exposed part of a full-screen map can otherwise put
      // the guide directly over the street, especially on small laptops.
      const { x } = streetPoint(street), box = panel.getBoundingClientRect();
      if (x < box.right+16 && x > box.left-16) root.classList.toggle('pin-right',x < V.w/2);
    }
    if (feature) detail();
    else if (street) streetPanel();
    else if (page === 'plan') planner(true);
    else library();
    resizeMap();
    if (previous) {
      $('walkScroll').scrollTop = previous.top;
      animateTo(previous.camera);
    } else if (!record && (feature || street)) {
      // A shared link needs an initial view. A tap already has one.
      fit();
    } else if (street) {
      if (mobile.matches && streetPoint(street).y > viewBox().b) setSheet('peek');
    } else if (feature) revealRoute(feature.points);
    else if (page === 'plan' && draft.stops.some(Boolean)) {
      if (chosen && draft.reference) revealRoute(network.line(chosen.path));
      else fit();
    }
  }
  function keydown(e) {
    if (e.key === 'Escape') {
      if (inspection) back();
      else if (document.activeElement === $('walkQuery') && query) resetLibrary();
      else if (mobile.matches && root.dataset.sheet === 'full' && !pick) setSheet('half');
      else back();
      e.preventDefault();
    } else if (e.key === '/' && $('walkQuery') && e.target.tagName !== 'INPUT') {
      e.preventDefault();
      $('walkQuery').focus();
    } else if (pick && e.target === canvas && e.key === 'Enter') {
      e.preventDefault();
      tap(viewBox().cx,viewBox().cy);
    }
  }
  // These small route outlines share their geometry and orientation with the map.
  function thumbnail(points) {
    const xs = points.map(p => p.x), ys = points.map(p => p.y);
    const l = Math.min(...xs), r = Math.max(...xs), t = Math.min(...ys), b = Math.max(...ys);
    const z = 35/Math.max(r-l,b-t,.01);
    const px = points.map(p => [(25+(p.x-(l+r)/2)*z).toFixed(1),(25+(p.y-(t+b)/2)*z).toFixed(1)]);
    const dot = ([x,y],fill) => `<circle cx="${x}" cy="${y}" r="3.1" fill="${fill}"/>`;
    return `<svg class="walk-mini" viewBox="0 0 50 50" aria-hidden="true" fill="none" stroke="currentColor"
      stroke-width="2.25" stroke-linejoin="round" stroke-linecap="round">
      <path d="M${px.map(a => a.join(' ')).join('L')}"/>${dot(px.at(-1),'currentColor')}${dot(px[0],'var(--panel)')}</svg>`;
  }
  function library() {
    const filters = [['','All'],['short','≤ 20 min'],['loop','Loops'],['saved','Saved']];
    layout(head('Walks',press('start',ico('plus',16) + 'Plan a walk','walk-start')) +
      `<div class="walk-tools">
        <label class="search">${ico('search',18)}<input id="walkQuery" type="search" value="${esc(query)}"
          aria-label="Search walks" placeholder="Walks, streets or places" autocomplete="off" enterkeyhint="search" /></label>
        <div class="walk-options" role="group" aria-label="Filter walks">
          ${filters.map(([key,name]) => press('filter:'+key,esc(name),'','','aria-pressed="'+(filter === key)+'"')).join('')}
        </div>
      </div><div id="walkScroll" class="scroll" role="region" aria-label="Walks" tabindex="-1">
        <div id="walkList"></div>
        <div class="walk-tail">${minor('about','info','About '+city.city+' walks')}</div>
      </div>`,0,true);
    $('walkQuery').oninput = e => { query = e.target.value; filterList(true); };
    $('walkQuery').onkeydown = e => {
      if (e.isComposing) return;
      if (e.key === 'Enter' && $('walkList').querySelectorAll('.walk-card').length === 1) {
        e.preventDefault();
        $('walkList').querySelector('.walk-card').click();
      } else if (e.key === 'Enter' || e.key === 'ArrowDown') {
        e.preventDefault();
        $('walkList').querySelector('button')?.focus();
      }
    };
    $('walkQuery').onfocus = () => { if (mobile.matches) setSheet('full'); };
    filterList(false);
  }
  function card(w) {
    const heart = hearts.has(w.id) ? ico('heart',14,'walk-loved') : '';
    return press('show:'+w.id, w.mini +
      `<span class="walk-name"><strong>${esc(w.title)} ${heart}</strong>
       <small>${meta(esc(w.area),km(w.metres),w.loop && 'Loop')}</small></span>
       <span class="walk-time">${clock(w.minutes)}</span>${ico('chev',13)}`,'walk-card');
  }
  function streetGrade(name = '') {
    const grade = street.section.quality === 3 ? 'Exceptional' : 'Worthwhile';
    return '<span class="walk-grade grade-'+street.section.quality+'">'+grade+
      (name ? ' · '+esc(name) : '')+'</span>';
  }
  // Show only walks using this exact part of the street. A short passage
  // can be worth exploring even when no complete walk passes through it.
  function streetPanel() {
    const { name,section:s } = street;
    sides = [];
    visible = street.walks;
    const options = visible.map(w => press('show:'+w.id,
      w.mini + '<span class="walk-name"><strong>'+esc(w.title)+'</strong><small>'+
      meta(clock(w.minutes),km(w.metres),w.loop && 'Loop')+'</small>'+
      '<span class="street-why">'+esc(w.why)+'</span></span>'+ico('chev',14),'walk-card street-walk')
    ).join('');
    const stretch = !visible.length ? summary(network.describe(s.path)) +
      press('passage',ico('path',17)+'Walk this stretch','primary') : '';
    layout(head(visible.length ? 'Walks here' : 'On foot',press('start',ico('plus',16)+'Plan a walk','walk-start'))+
      '<div id="walkScroll" class="scroll walk-body" tabindex="-1">'+
        '<div class="walk-intro street-intro">'+streetGrade()+
          '<h3>'+esc(name)+'</h3><p>'+esc(s.look)+'</p>'+stretch+'</div>'+
        '<div id="walkList">'+options+'</div>'+
        '<div class="walk-tail">'+minor('browse','list','All walks in '+city.city)+'</div></div>',0,true);
    overview();
  }
  function planPassage() {
    const s = street.section;
    open('plan',true,() => {
      draft = { ...blankDraft(), reference:s.path, stops:[
        { node:s.a, name:'Start · '+s.title, gap:0, wait:0 },
        { node:s.b, name:'Finish · '+s.title, gap:0, wait:0 },
      ] };
      const r = network.describe(s.path);
      budget = Math.max(15,Math.ceil((r.minutes+r.buffer)/15)*15);
    });
  }
  function filterList(refit) {
    const q = norm(query);
    visible = walks.filter(w => (!q || w.search.includes(q)) &&
      (!filter || (filter === 'short' && w.minutes<=20) ||
        (filter === 'saved' && hearts.has(w.id)) || (filter === 'loop' && w.loop)));
    const mine = filter === 'saved' ? bookmarks.filter(s =>
      norm(s.title).includes(q) || s.stops?.some?.(p => norm(p?.name).includes(q))) : [];
    const savedLines = [];
    const personal = mine.map(s => {
      const action = 'restore:'+s.id;
      let icon = `<span class="walk-custom">${ico('path')}</span>`;
      if (intact(s)) {
        const points = network.line(s.path);
        savedLines.push({ id:action,action,points,title:s.title });
        icon = thumbnail(points);
      }
      return press(action,icon+`<span class="walk-name"><strong>${esc(s.title)}</strong>
        <small>${meta('My walk',clock(s.time)+' available')}</small></span>${ico('chev',14)}`,'walk-card');
    }).join('');
    const empty = `<div class="blank"><h3>${filter === 'saved' && !q ? 'No saved walks' : 'No matching walks'}</h3>
      <p>${filter === 'saved' && !q ? 'Tap the heart on a walk to keep it here on this device.' :
        'Try a street, neighborhood or another duration.'}</p>${minor('reset','loop','Show all walks')}</div>`;
    $('walkList').innerHTML = (personal + visible.map(card).join('')) || empty;
    visible = savedLines.concat(visible);
    streets.filter(q || filter ? visible : null);
    $$('.walk-options button',panel).forEach(el =>
      el.setAttribute('aria-pressed',el.dataset.walk === 'filter:'+filter));
    hover = '';
    overview();
    if (refit) {
      $('walkScroll').scrollTop = 0;
      fit(false);
    }
  }
  function resetLibrary() {
    query = filter = '';
    $('walkQuery').value = '';
    filterList(true);
  }
  function overview() {
    if (street) {
      // Keep the full line selected after a pointer or keyboard preview ends.
      const walk = visible.find(w => w.id === hover) || street.choice || visible[0];
      const action = walk ? 'show:'+walk.id : 'passage';
      for (const row of $$('.street-walk',panel)) {
        row.setAttribute('aria-current',row.dataset.walk === action);
      }
      const points = walk ? walk.points : network.line(street.section.path);
      view = { paths:[{ kind:'path', points, action }], marks:[] };
      scheduleMap();
      return;
    }
    const paths = visible.filter(w => w.action && hover !== w.id)
      .map(w => ({ kind:'overview', points:w.points, action:w.action, label:w.title }));
    const w = hover && visible.find(s => s.id===hover);
    if (w) paths.push({ kind:'path', points:w.points, action:w.action || 'show:'+w.id, label:w.title });
    view = { paths, marks:[] };
    scheduleMap();
  }
  function star(on) {
    return press('save',ico('heart',19),'circle walk-save',on?'Remove from saved walks':'Save walk',
      'aria-pressed="'+on+'"');
  }
  function related(ids) {
    return ids.map(id => byId.get(id)).filter(Boolean);
  }
  function placeRows(near) {
    return near.map(entry => {
      const p = byId.get(entry.id);
      const sub = Number.isFinite(entry.extra) ? (entry.extra < 10 ? 'On the route' :
        km(entry.extra)+' off the route') : p.z;
      return `<div class="walk-place">${press('place:'+p.i, symbol(p)+
        `<span><strong>${esc(shortTitle(p))}</strong><small>${meta(esc(singular[p.c]),esc(sub))}</small></span>`)}
        ${heart(p)}</div>`;
    }).join('');
  }
  function endMark(node,name,type,action = '') {
    const label = type === 'loop' ? 'Start & finish' : short(name);
    return { point:point(node), label, short:type === 'finish' ? 'Finish' : type === 'stop' ? 'Stop' : type==='loop' ? 'Loop' : 'Start', type, action };
  }
  function endpoints(w) {
    return [ { node:w.a,name:w.start,gap:0,wait:0 },
      ...w.legs.map(l => ({ node:network.to(l.path.at(-1)),name:l.end,gap:0,wait:0 })) ];
  }
  function featuredMap() {
    const w = feature;
    const marks = [endMark(w.a,w.start,w.loop?'loop':'start','leg:0')];
    if (!w.loop) marks.push(endMark(w.b,w.finish,'finish','leg:'+(w.legs.length-1)));
    for (const [i,s] of w.legs.entries()) {
      if (i < w.legs.length-1) marks.push({ type:'via', point:point(network.to(s.path.at(-1))),
        label:short(s.end), action:'leg:'+i });
    }
    const paths = w.legs.map((s,i) => ({ kind:section<0 ? 'path' : i===section ? 'leg' : 'dim',
      points:network.line(s.path), action:'leg:'+i }));
    if (section>=0) paths.push(paths.splice(section,1)[0]);
    view = { paths, marks };
    scheduleMap();
  }
  function detail() {
    const w = feature;
    const links = related(w.places);
    const linked = links.map(p => places.get(p.i));
    const near = network.nearby(w.path,linked.filter(s => s.node != null),1100);
    sides = linked.map(s => near.find(t => t.id === s.id) || s);
    const sequence = w.legs.map((s,i) =>
      press('leg:'+i,`<span class="leg-line"><strong>${esc(s.title)}</strong>
        <small>${km(network.distance(s.path))}</small></span><span class="leg-text">${esc(s.detail)}</span>`,
        'walk-leg','', 'aria-pressed="false"')).join('');
    layout(head(city.city+' walks', star(hearts.has(w.id)) + circle('share','share','Share or export')) +
      `<div class="scroll walk-body" tabindex="-1" id="walkScroll">
        <div class="walk-intro"><h3>${esc(w.title)}</h3>${summary(w)}
          <p>${esc(w.why)}</p></div>
        <div class="walk-actions">${press('custom',ico('path',18)+'Customize','primary')}
          ${press('fit',ico('fit',18)+'Show route','secondary')}</div>
        ${street ? '<div class="walk-here">'+streetGrade(street.name)+'<p>'+esc(street.section.look)+
          '</p>'+minor('start','plus','Plan a walk from here')+'</div>' : ''}
        <div class="walk-advice">${esc([w.note,network.schedule(w.path)].filter(Boolean).join(' '))}</div>
        <section class="walk-block"><h3>Along the way</h3>
          <div class="walk-sequence">${press('at:0',esc(w.start),'walk-terminal')}
            ${sequence}${press('at:'+w.legs.length,esc(w.loop ? 'Return to '+w.finish : w.finish),'walk-terminal finish')}
          </div>
        </section>
        ${sides.length ? tag('Places to explore',placeRows(sides)) : ''}
        ${hint('Walking time only. Allow extra for crossings and visits. Check local access before setting out.')}
        <div class="walk-tail">${minor('about','book','Sources and route notes')}</div>
      </div>`,0,true);
    featuredMap();
  }
  function chooseSection(i,fromMap) {
    section = section === i ? -1 : i;
    const buttons = $$('.walk-leg',panel);
    buttons.forEach((el,j) => el.setAttribute('aria-pressed',j === section));
    if (mobile.matches && root.dataset.sheet === 'full') setSheet('half');
    if (fromMap && section >= 0) {
      setCollapsed(false);
      if (mobile.matches && root.dataset.sheet === 'peek') setSheet('half');
      buttons[i].scrollIntoView({ block:'center',behavior:motion.matches?'instant':'smooth' });
    }
    featuredMap();
    if (!fromMap) fit();
  }
  // Keep the route, current leg and planner mounted. Only the contents of
  // the floating panel change while a traveler looks through nearby pins.
  function inspect(rows, fromMap, record = true) {
    dismiss();
    const sheet = root.dataset.sheet;
    const height = mobile.matches ? $('panel').offsetHeight : 0;
    if (!inspection) {
      inspection = {
        sheet, title:document.title, top:$('walkScroll').scrollTop, focus:document.activeElement,
        side:root.classList.contains('pin-right'), hidden:root.classList.contains('collapsed'),
        restoreGuide:borrowGuide()
      };
      panel.hidden = true;
      root.classList.remove('walking');
      $('panel').setAttribute('aria-label','City guide');
    }
    const back = page === 'plan' ? 'Back to planner' : feature ? 'Back to walk' : 'Back to street';
    if (rows.length > 1) {
      showGroup(rows,0,'half',back,height);
      document.title = 'Places here · '+city.city+' · City Atlas';
    } else {
      presentPlace(rows[0],{ back,fromMap,fromList:!fromMap },sheet,height);
    }
    // One browser Back step for all the places, with the same shareable
    // walk URL. The place's own Share button still links to that place.
    if (record && location.hash === '#'+base+'/'+page) {
      const state = { ...history.state, walkPlaces:rows.map(p => p.i) };
      try {
        if (history.state?.walkPlaces) history.replaceState(state,'');
        else history.pushState(state,'');
      } catch { /* The panel also works without history in local files. */ }
    }
  }
  function showPlace(id) {
    const p = byId.get(id);
    if (p) inspect([p],false);
  }
  function restoreWalk() {
    const prev = inspection;
    inspection = null;
    dismiss();
    clearMapHover();
    prev.restoreGuide();
    panel.hidden = false;
    root.classList.add('walking');
    root.classList.toggle('pin-right',prev.side);
    $('panel').setAttribute('aria-label',city.city+' walks');
    document.title = prev.title;
    setCollapsed(prev.hidden);
    setSheet(prev.sheet);
    $('walkScroll').scrollTop = prev.top;
    if (prev.focus?.isConnected && panel.contains(prev.focus)) prev.focus.focus({ preventScroll:true });
  }
  function leavePlace(next) {
    if (history.state?.walkPlaces) {
      if ('after' in inspection) return;
      inspection.after = next;
      history.back();
    } else {
      restoreWalk();
      next?.();
    }
  }
  window.addEventListener('popstate',() => {
    // Different pages are handled by follow() on hashchange.
    if (!active() || location.hash !== '#'+base+'/'+page) return;
    const ids = history.state?.walkPlaces;
    if (ids && ids.every(id => byId.has(id))) inspect(ids.map(id => byId.get(id)),true,false);
    else if (inspection) {
      const next = inspection.after;
      restoreWalk();
      next?.();
    }
  });
  function currentWalk() {
    return feature || (street && (street.choice || visible[0]));
  }
  function stopInfo(id) {
    if (!inspection) return null;
    const book = currentWalk();
    if (!book && page !== 'plan') return null;
    const used = book ? [book.a,book.b] : draft.stops.map(s => s?.node);
    const on = used.includes(places.get(id)?.node);
    const stop = sides.find(s => s.id === id);
    const possible = Number.isInteger(places.get(id)?.node);
    const where = stop && Number.isFinite(stop.extra) ? hint(
      (on ? 'Your walk already reaches this street approach.' :
        stop.extra < 10 ? 'The street approach is on this route.' :
        'A return to the route adds about '+km(stop.extra*2)+' of walking.') +
        (stop.gap ? ' The pin is '+km(stop.gap)+' from the approach.' : '')) : '';
    const add = !on && possible ? press('include:'+id,ico('plus',17)+'Add to walk','secondary') : '';
    return { add,where };
  }
  // A draft has an ordered set of required street approaches. A dwell time
  // belongs to the stop, so it follows the stop when the route is reversed.
  function customize(w) {
    const all = endpoints(w);
    draft = { ...blankDraft(), reference:w.path,
      stops:[all[0],...(w.midpoint ? [all[w.midpoint]] : []),all.at(-1)] };
    budget = Math.max(30,Math.ceil((w.minutes+w.buffer)/15)*15);
  }
  const totalWait = () => draft.stops.reduce((sum,s) => sum + (s?.wait || 0),0);
  const usedTime = p => p.minutes + p.buffer + totalWait();
  const routeKey = p => p.path.join(',');
  function calculate(rebuild) {
    ideas = [];
    if (draft.stops.length === 2 && draft.stops.filter(Boolean).length===1) {
      const [first,last] = draft.stops;
      ideas = network.suggest((first || last).node,budget-totalWait(),!!last);
    }
    if (rebuild) {
      chosen = estimate = null;
      const ns = draft.stops.map(s => s?.node);
      prepared = ns.includes(undefined) ? null : network.prepare(ns);
      alternate = network.alternative(draft.stops,prepared);
      if (!prepared || prepared.error) return;
      prepared.reference = network.split(draft.reference,ns);
    }
    if (!prepared || prepared.error) return;
    estimate = network.select(prepared,budget,totalWait());
    const ref = prepared.reference;
    const choices = estimate.choices;
    if (ref && usedTime(ref) <= budget && !choices.some(p => routeKey(p) === routeKey(ref))) {
      // A saved or suggested line uses one of the comparison slots.
      // Keep the best fit, the direct path and any explicit selection.
      if (choices.length===4) choices.splice(routeKey(choices[2])===draft.selected ? 1 : 2,1);
      choices.splice(1,0,ref);
    }
    estimate.labels = compareLabels();
    // A manually selected route is allowed to be different from the default.
    // An explicit change of time asks for a fresh recommendation.
    const key = draft.selected ?? (ref && routeKey(ref));
    chosen = estimate.choices.find(p => routeKey(p) === key) || estimate.best;
  }
  function redrawPlan({ rebuild = false, refit = false, reset = false, focus = '' } = {}) {
    section = -1;
    if (rebuild || reset) calculate(rebuild);
    const top = $('walkScroll')?.scrollTop || 0;
    const html = head('Plan a walk',
      (chosen ? star(!!draft.id) + circle('share','share','Share or export') :
        circle('about','info','About walking routes'))) +
      `<div id="walkScroll" class="scroll walk-body" tabindex="-1">
      <div class="plan-inputs">${inputRows()}</div>
      <div class="plan-bar">${!draft.stops[0] ? minor('locate-start','nav','My location') :
          draft.stops.length < 8 ? minor('add','plus','Add stop') : ''}
        ${press('time',ico('clock',16)+clock(budget)+' available'+ico('chevDown',13),'txt','Change time available')}</div>
      <div id="planAnswer" aria-live="polite">${answer()}${accessNote()}</div>
      <div id="planDetails">${details()}</div>
      <div class="walk-tail">${minor('about','info','How routes work')}
      ${draft.stops.some(Boolean) ? minor('clear','loop','Start over') : ''}</div>
      </div>`;
    layout(html,reset || rebuild ? 0 : top);
    if (focus) panel.querySelector('[data-walk="'+focus+'"]')?.focus({ preventScroll:true });
    planMap();
    if (refit) fit();
  }
  function planner(focus = false) {
    redrawPlan({ rebuild:true });
    if (focus) panel.querySelector('.walk-head button')?.focus({ preventScroll:true });
  }
  function inputRows() {
    const rows = draft.stops;
    return rows.map((s,i) => {
      const last = i === rows.length-1;
      const role = !i ? 'Start' : last ? 'Finish' : 'Stop';
      const name = s?.name || (!i ? 'Choose start' : 'Choose finish (optional)');
      const value = s?.gap > 0 ? `<small>${esc(metresAway(s))}</small>` : '';
      const picker = press('pick:'+i,`<i class="route-dot"></i>
        <span class="plan-value"><strong>${esc(name)}</strong>${value}</span>`,
        'plan-pick' + (!s ? ' empty' : ''),role + ', ' + name);
      const actions = !i ? circle('reverse','sort','Reverse route') : last ? '' :
        press('wait:'+i,s?.wait ? clock(s.wait) : ico('clock',16),'plan-wait','Visit time at '+name) +
        circle('remove:'+i,'x','Remove '+name);
      return `<div class="plan-row">${picker}${actions}</div>`;
    }).join('');
  }
  // Identify the street that makes this option different. The longest
  // street on a walk is often an approach shared by every alternative.
  // Two different pavements can both be Nathan Road. Label the choices
  // together so the distinctive part of each one gets the emphasis.
  function compareLabels() {
    const themes = {
      river:'Waterfront', coast:'Coast', park:'Park paths', gardens:'Gardens', skyline:'Skyline',
      shops:'Shopping', market:'Markets', food:'Food stops', lanes:'Side streets', arts:'Arts',
      temples:'Temples', books:'Bookshops', nature:'Nature', history:'History', villas:'Villas',
    };
    const profiles = estimate.choices.map(p => {
      const terms = new Map();
      function add(key,label,title,metres) {
        if (!terms.has(key)) {
          label = label.replace(/^./,c=>c.toUpperCase());
          terms.set(key,{ key, label, title, metres:0 });
        }
        terms.get(key).metres+=metres;
      }
      let j = 0;
      p.path.forEach((id,i) => {
        while (p.highlights[j]?.end<=i) j++;
        const h = p.highlights[j]?.index<=i && p.highlights[j];
        const street = h?.street || network.road(id);
        if (!street) return;
        const short = street.replace(/ (Road|Street|Avenue|Bridge|Lane|Boulevard|dori|dōri)$/i,'')
          .replace(/^(East|West|South|North|Middle) (?!Bridge$|Park$|Gate$)/,'');
        add(street,short,'Via '+street.replace(/^The /,'the '),network.length(id)*(h ? 1 : .45));
      });
      for (const h of p.highlights) {
        // Unnamed riverside and park paths can be the point of a detour.
        if (themes[h.scene])
          add('@'+h.scene,themes[h.scene],'',h.metres*.38);
        if (h.look && h.name && h.name.length<=22)
          add('#'+h.name,h.name.replace(/^(Into |The |Past )/,''),h.name,h.metres*.46);
      }
      return { p, terms };
    });
    const labels = new Map(), titles = new Set(), taken = new Set(['direct','quicker','original']);
    for (const {p,terms} of profiles) {
      const others = profiles.filter(q=>q.p!==p);
      for (const t of terms.values()) {
        const shared = others.map(q=>q.terms.get(t.key)?.metres || 0);
        // Favor stretches unique to this walk. Give less weight to
        // those shared with one alternative, and least to common ones.
        const unique = Math.max(0,t.metres-Math.max(0,...shared));
        const different = Math.max(0,t.metres-Math.min(...shared));
        t.score = .75*unique + .2*different + .05*t.metres;
      }
      const ranked = [...terms.values()].filter(t=>t.score>=36 && !titles.has(t.title))
        .sort((a,b)=>b.score-a.score);
      const top = ranked.find(t=>t.label && t.label.replace(/[\u3000-\u9fff\uac00-\ud7af]/g,'xx').length<=12 &&
        !taken.has(t.label.toLowerCase()));
      // Preserve a useful full name when the button has room only for a
      // theme or distance. The direct option already has a fixed label.
      const title = (p!==estimate.direct && top?.title) || ranked.find(t=>t.title)?.title ||
        [...terms.values()].filter(t=>t.title && !titles.has(t.title) && t.metres>=60)
          .sort((a,b)=>b.metres-a.metres)[0]?.title;
      let label;
      if (p===estimate.direct) label='Direct';
      else if (p===prepared.quick) label='Quicker';
      else if (prepared.reference && routeKey(p)===routeKey(prepared.reference)) label='Original';
      else {
        label = top?.label || km(p.metres);
        if (taken.has(label.toLowerCase())) label='Option '+(labels.size+1);
      }
      taken.add(label.toLowerCase());
      if (title) titles.add(title);
      labels.set(p,{ label, title });
    }
    return labels;
  }
  function character(p) {
    const names = {
      river:'waterfront views', architecture:'architecture', villas:'garden houses',
      shops:'shopfronts', food:'food stops', park:'park paths', books:'bookshops',
      lanes:'side streets', arts:'arts venues', market:'markets', history:'historic sites',
      industry:'industrial buildings', skyline:'skyline views', nature:'woodland paths',
      temples:'temple precincts', coast:'coastal views', gardens:'gardens',
    };
    const change = p.changes[0];
    if (!change || !names[change.from] || !names[change.to]) return '';
    return 'From '+names[change.from]+' to '+names[change.to];
  }
  const optionLabel = p => estimate.labels.get(p).label;
  function routeName(p) {
    if (draft.idea && prepared.reference && routeKey(p)===routeKey(prepared.reference)) return draft.idea;
    const exact = walks.find(w => w.path.length === p.path.length &&
      w.path.every((id,i) => id===p.path[i]));
    if (exact) return exact.title;
    return estimate.labels.get(p)?.title || (p === estimate.direct ? 'Direct walk' : km(p.metres)+' walk');
  }
  function accessNote() {
    const timing = network.schedule(chosen?.path);
    return (timing ? hint(timing,true) : '') + approachNote();
  }
  function approachNote() {
    const active = draft.stops.find(s => s && approaches.get(s.id)?.node===s.node);
    if (active) return hint(approaches.get(active.id).note);
    if (!alternate) {
      if (prepared?.error) return '';
      const warning = network.caution(draft.stops.find(Boolean)?.node);
      return warning ? hint(warning,true) : '';
    }
    const { index,other,saving } = alternate;
    const name = other.name.split(' · ').at(-1);
    const label = (index ? 'Finish at ' : 'Start at ') + name;
    const note = (network.caution(draft.stops[index]?.node) || '') + ' ' + (saving ? 'About '+clock(saving)+' less walking. ' : '') + other.note;
    return `<div class="plan-short">${hint(note)}${press('approach',esc(label),'txt')}</div>`;
  }
  function answer() {
    if (!prepared) {
      const first = draft.stops[0], last = draft.stops.at(-1);
      const preview = press('example',example.walk.mini +
        '<span><strong>'+esc(example.title)+'</strong><small>'+esc(example.subtitle)+'</small></span>' +
        ico('chev',14),'walk-card walk-example');
      const savedLinks = citySaves(edition).filter(p => places.get(p.i)?.node != null &&
        !draft.stops.some(s => s?.id === p.i)).slice(0,5);
      const stop = first || last, place = stop?.id;
      // A named walk beyond a gate can be useful even when there are
      // timed suggestions on this side. Keep its separate start clear.
      const nearby = place ? walks.filter(w => w.startsNear === place && w.a !== stop.node)
        .map(w => tag('Nearby · starts at '+w.start,card(w))).join('') : '';
      if (ideas.length) {
        const list = ideas.map((idea,i) => {
          const end = idea.via ? 'Loop back here' : (first ? 'To ' : 'From ')+short(idea.other.name);
          return press('idea:'+i, thumbnail(network.line(idea.path))+
            `<span class="walk-name"><strong>${esc(end)}</strong>
              <small>${meta(esc(idea.title),km(idea.metres).replace(' ','&nbsp;'))}</small></span>
              <span class="walk-time">${clock(idea.minutes)}</span>${ico('chev',13)}`,'walk-card');
        }).join('');
        return `<div class="walk-block walk-ideas"><h3>${first ? 'Walks from here' : 'Walks ending here'}</h3>
          <p class="walk-fine">All fit your time with room for crossings.</p>
          ${list}</div>${nearby}`;
      }
      const suggestions = place ? walks.filter(w => w.places.includes(place)).slice(0,4) : [];
      return `<p class="plan-help">${first || last ? 'No suggested walk fits here yet. Try more time or choose the other end.' :
        'Pick a starting point or tap the map for walk ideas. Add a finish to compare routes.'}</p>
        ${!first && !last ? preview : ''}
        ${suggestions.length ? tag('Walks around here',suggestions.map(card).join('')) : ''}
        ${nearby}
        ${savedLinks.length ? tag('Saved places',savedLinks.map(p => press('use:'+p.i,
          symbol(p)+'<strong>'+esc(shortTitle(p))+'</strong>'+ico('plus',17),'plan-saved')).join('')) : ''}`;
    }
    if (prepared.error) {
      if (alternate) return '';
      const before = draft.stops[prepared.leg-1], after = draft.stops[prepared.leg];
      const message = {
        same:'Both places use the same street approach. Choose another point or add a stop between them.',
        separate:'These points are on separate walking networks. Check for a gate, water crossing or change of level. Try another approach or split the trip.',
        gap:'The mapped walk would require a large diversion. Try a closer street, or split the walk.',
      }[prepared.error] || 'There’s no mapped walk here. Try another street.';
      return `<div class="plan-message"><strong>${esc(before?.name)} → ${esc(after?.name)}</strong>${hint(message,true)}</div>`;
    }
    const d = estimate.direct, p = chosen;
    const remaining = budget - usedTime(p), extra = p.minutes - d.minutes;
    const why = extra>0 ? '+'+extra+' min vs direct' :
      extra<0 ? -extra+' min faster than direct' : p !== d ? 'Same walking time' :
      (estimate.choices.length>1 ? 'Direct' : 'Most direct');
    const current = prepared.reference && routeKey(p) === routeKey(prepared.reference);
    const caption = p === d ? 'Direct' : p === estimate.best ? 'Recommended' : current ? 'Your walk' : 'Alternative';
    const spare = remaining >= 0 ? (remaining ? clock(remaining)+' spare' : 'Fits your time') :
      clock(-remaining)+' over';
    let time = '';
    if (estimate.shortfall) {
      const allow = Math.ceil(usedTime(d)/5)*5;
      time = `<div class="plan-short">${hint('Allow at least '+clock(usedTime(d))+
        ' including the allowance. Your stops are unchanged.',true)}
        <div>${press('extend:'+allow,'Allow '+clock(allow),'secondary')}
          ${draft.stops.length>2 ? press('earlier','Finish at a stop','txt') : ''}</div></div>`;
    }
    if (!estimate.shortfall && prepared.reference && usedTime(prepared.reference)>budget) {
      const needed = usedTime(prepared.reference);
      time = `<div class="plan-short">${hint('We shortened your walk to fit the time. Your stops are unchanged.')}
        ${press('original:'+needed,'Keep original with '+clock(needed),'txt')}</div>`;
    }
    const compare = estimate.choices.length > 1 ? `<div class="plan-compare" role="group" aria-label="Compare walks">
      ${estimate.choices.map((alt,i) => press('option:'+i,
        `<strong>${clock(alt.minutes)}</strong><small>${esc(optionLabel(alt))}</small>`,
        '',optionLabel(alt)+', '+clock(alt.minutes)+', '+routeName(alt),'aria-pressed="'+(alt===p)+'"')).join('')}</div>` : '';
    const tip = estimate.choices.length===1 && !time ?
      prepared.options.map(usedTime).filter(m => m>budget).sort((a,b) => a-b)[0] : 0;
    return `<div class="plan-summary">
      <div class="leg-line"><span class="plan-status">${esc(estimate.shortfall ? 'More time needed' : caption)}</span>
      <span class="plan-free${remaining<0 ? ' over' : ''}">${esc(spare)}</span></div>
      <h3>${esc(routeName(p))}</h3>
      ${character(p) ? '<p class="walk-character">'+esc(character(p))+'</p>' : ''}${summary(p)}
      <p>${meta(p!==d && why,clock(p.buffer)+' for crossings',estimate.stops && clock(estimate.stops)+' at stops')}</p>
      ${time}${compare}
      ${tip ? press('extend:'+tip,ico('path',16)+'See another route with '+clock(tip),'txt plan-more') : ''}
      </div>`;
  }
  function directionsList(p) {
    const rows = [];
    for (const [i,leg] of p.legs.entries()) {
      if (!i) rows.push('<li class="street-point">'+esc(draft.stops[0].name)+'</li>');
      const streets = [];
      for (const id of leg.path) {
        const attr = network.flags(id);
        const name = network.road(id) || (attr & 2 ? 'Steps' : attr & 16 ? 'Crossing' : attr & 8 ? 'Bridge' : 'Footpath');
        if (streets.at(-1)?.name !== name) streets.push({ name,metres:0 });
        streets.at(-1).metres += network.length(id);
      }
      for (const s of streets)
        rows.push(`<li>${esc(s.name)}<small>${km(s.metres)}</small></li>`);
      rows.push(`<li class="street-point">${esc(draft.stops[i+1].name)}</li>`);
    }
    return `<details class="street-list"><summary>${ico('list',18)}Street by street${ico('chevDown',14)}</summary>
      <ol>${rows.join('')}</ol></details>`;
  }
  function details() {
    sides = [];
    stretches = [];
    if (!chosen) return '';
    const p = chosen;
    // Adjacent observations of one road should focus as one line. Keep
    // the underlying sections intact for citations and comparisons.
    for (const h of p.highlights) {
      const last = stretches.at(-1);
      if (last && last.end===h.index && last.name===h.name) {
        last.end = h.end;
        last.metres += h.metres;
        last.look ||= h.look;
      } else stretches.push({ ...h });
    }
    // Prefer genuinely close, distinctive places or a saved place. Each
    // proposed detour has to connect back to the selected route on foot.
    const candidates = [...places.values()].filter(s => s.gap <= 110 &&
      !draft.stops.some(t => t?.id === s.id || t?.node === s.node));
    const merit = s => (saved.has(s.id) ? 400 : 0) + (byId.get(s.id).level === 'Essential' ? 90 : 0) -
      byId.get(s.id).rank * .6 - s.extra - s.gap * .6;
    sides = network.nearby(p.path,candidates,230)
      .sort((a,b) => merit(b)-merit(a)).slice(0,6).sort((a,b) => a.offset-b.offset);
    const notices = [];
    if (prepared.indirect) notices.push('The mapped route makes a long diversion. Check the local crossings and entrances.');
    if (p.steps) notices.push('This route includes mapped steps.');
    if (p.repeated>=35) notices.push('This order retraces '+km(p.repeated)+' of the walk.');
    if (draft.stops.some(s => s.gap))
      notices.push('Distances end at street approaches. Allow extra time to reach the pins.');
    const along = stretches.map((h,i) => '<li>' + press('stretch:'+i,
      `<span><strong>${esc(h.name)}</strong>${h.look ? '<span class="leg-text">'+esc(h.look)+'</span>' : ''}</span>
        <small>${km(h.metres)}${ico('chev',12)}</small>`,
      '', 'Show '+h.name+' on map', 'aria-pressed="false"') + '</li>').join('');
    const note = !along && !estimate.shortfall && !prepared.options.length ?
      '<p class="plan-help">No detour here adds enough of a featured street to recommend it.</p>' : '';
    return `${note}${notices.length ? hint(notices.join(' ')) : ''}
      ${along ? tag('Along this route','<ul class="plan-highlights">'+along+'</ul>') : ''}
      ${directionsList(p)}
      ${sides.length ? tag('Places along the way',placeRows(sides)) : ''}
      <p class="walk-fine">Estimated street distances for planning. Check crossings, access and opening hours locally.</p>`;
  }
  // Label the longest part unique to each route. A time badge on a shared
  // street can otherwise look like it belongs to the wrong alternative.
  function uniqueLine(p,other) {
    const common = new Set(other.path.map(Math.abs));
    let section = [], longest = [], m=0, max=0;
    for (const id of p.path) {
      if (common.has(Math.abs(id))) { section=[];m=0;continue; }
      m += network.length(id);
      section.push(id);
      if (m>max) { longest=section;max=m; }
    }
    return longest.length ? network.line(longest) : null;
  }
  function planMap() {
    if (!network || page !== 'plan') return;
    const paths = [], marks = [], rows = draft.stops;
    const loop = rows[0] && rows[0].node === rows.at(-1)?.node;
    const part = !pick && stretches[section];
    if (part) {
      const path = chosen.path.slice(part.index,part.end);
      paths.push({ kind:'dim', points:network.line(chosen.path) });
      paths.push({ kind:'leg', points:network.line(path), action:'stretch:'+section });
      marks.push({ type:'via', point:point(network.from(path[0])), label:part.name, action:'stretch:'+section });
    } else if (chosen) {
      const other = chosen === estimate.direct ? estimate.choices.find(p => p!==chosen) || chosen : estimate.direct;
      if (other !== chosen) paths.push({ kind:'alt',action:'option:'+estimate.choices.indexOf(other),
        points:network.line(other.path), labelLine:uniqueLine(other,chosen), duration:clock(other.minutes) });
      paths.push({ kind:'path', points:network.line(chosen.path),
        labelLine:other!==chosen && uniqueLine(chosen,other), duration:other!==chosen && clock(chosen.minutes) });
    }
    rows.forEach((s,i) => {
      if (!s || (i===rows.length-1 && loop)) return;
      const kind = !i ? (loop ? 'loop' : 'start') : i===rows.length-1 ? 'finish' : 'stop';
      marks.push(endMark(s.node,s.name,kind,'pick:'+i));
    });
    if (ideas.length && !pick) {
      for (let i=ideas.length-1; i>=0; i--) {
        const item = ideas[i];
        paths.push({ kind:i ? 'overview' : 'path', action:'idea:'+i, points:network.line(item.path),
          duration:clock(item.minutes) });
      }
      ideas.forEach((idea,i) => {
        const end = idea.via || idea.other;
        marks.push({ type:'via', point:point(end.node), label:short(end.name),action:'idea:'+i });
      });
    }
    view = { paths, marks };
    scheduleMap();
  }
  function stretch(i) {
    section = section===i ? -1 : i;
    $$('.plan-highlights button',panel).forEach((el,j) => el.setAttribute('aria-pressed',j===section));
    if (mobile.matches && root.dataset.sheet==='full') setSheet('half');
    planMap();
    fit();
  }
  function modified(reference = null) {
    draft.id = '';
    draft.selected = null;
    draft.reference = reference;
    draft.idea = '';
    if (!reference) draft.browse = null;
    setCollapsed(false);
    if (mobile.matches) setSheet('half');
    redrawPlan({ rebuild:true,refit:true });
  }
  function chooseRoute(i) {
    const alternative = estimate?.choices[i];
    if (!alternative || chosen === alternative) return;
    chosen = alternative;
    draft.selected = routeKey(chosen);
    draft.id = '';
    redrawPlan({ focus:'option:'+i });
  }
  function setBudget(m, original = false) {
    dismiss();
    budget = m;
    draft.id = '';
    const loop = !!prepared?.reference && draft.stops[0].node === draft.stops.at(-1).node;
    draft.selected = original || loop ? routeKey(prepared.reference) : '';
    redrawPlan({ reset:true, refit:true });
  }
  function timePicker(i = -1) {
    const visit = i >= 0, m = visit ? draft.stops[i].wait : budget;
    const choices = visit ? [0,5,10,15,30,45,60,90] : [15,20,30,45,60,90,120,180];
    const description = visit ? 'Time to spend at '+draft.stops[i].name+'.' :
      'Include walking, time at stops and an allowance for crossings.';
    showModal('walkTime',visit?'Time at stop':'Time available',
      `<p class="fine">${esc(description)}</p>
        <div class="walk-times">${choices.map(t => press('minutes:'+t, t ? clock(t) : 'Pass by',
          '','','aria-pressed="'+(m===t)+'"')).join('')}</div>
        <form id="walkClock"><label>Minutes<input type="number" id="walkMinutes" required
          inputmode="numeric" max="1440" min="${visit ? 0 : 1}" value="${m}" step="1"></label>
          <button class="primary" type="submit">Apply</button></form>`,{compact:true});
    const apply = t => {
      if (!visit) return setBudget(t);
      dismiss();
      draft.stops[i].wait = t;
      draft.id = '';
      redrawPlan({ reset:true,refit:true });
    };
    $('walkClock').onsubmit = e => { e.preventDefault(); apply($('walkMinutes').valueAsNumber); };
    for (const btn of $$('.walk-times button',dialog)) btn.onclick = () => apply(+btn.dataset.walk.split(':')[1]);
  }
  function earlier() {
    const rows = draft.stops;
    const choices = rows.slice(1,-1).map((s,i) => {
      const part = network.describe(estimate.direct.legs.slice(0,i+1).flatMap(l => l.path));
      const needed = part.minutes + part.buffer + rows.slice(0,i+2).reduce((m,o) => m+o.wait,0);
      return press('finish:'+ (i+1),`<span><strong>${esc(s.name)}</strong><small>${clock(needed)}
        ${needed>budget ? ' · '+clock(needed-budget)+' over' : ' · Fits your time'}</small></span>${ico('chev',14)}`,'walk-card');
    });
    showModal('walkEarlier','Finish at a stop',
      '<p class="fine">Choosing an earlier finish removes all later stops and the current destination. Times include your visits and the crossing allowance.</p>' +
      choices.join(''),{compact:true});
  }
  // The point picker accepts place names, local names, saved items and the
  // named junctions used in the route book. Uncovered results stay visible.
  let chooser, matches;
  function destination(id) {
    const s = places.get(id);
    draft = blankDraft();
    budget = 45;
    if (!Number.isInteger(s.node)) {
      close();
      outside(s.name);
      return false;
    }
    draft.stops[1] = { ...s };
  }
  function outside(name) {
    showModal('walkOutside','Outside walking coverage',
      '<div class="reading"><h3>'+esc(name)+'</h3><p>No nearby walking approach is mapped here. Try a different point, or use Directions on the place card.</p></div>',
      { compact:true });
  }
  function nextEmpty() {
    const index = draft.stops.indexOf(null);
    return index>=0 ? { index,insert:false } : { index:draft.stops.length-1,insert:true };
  }
  function pickTitle(choice) {
    return choice.insert ? 'Add a stop' : !choice.index ? 'Choose start' :
      choice.index===draft.stops.length-1 ? 'Choose finish' : 'Change stop';
  }
  function picker(choice) {
    if (choice.insert && draft.stops.length >= 8) return announce('This walk has six stops already.');
    chooser = choice;
    const current = !choice.insert && draft.stops[choice.index];
    const middle = current && choice.index>0 && choice.index<draft.stops.length-1;
    const reorder = middle && draft.stops.length>3 ?
      `<div class="walk-move">
        ${choice.index>1 ? minor('earlier-stop','sort','Move earlier') : ''}
        ${choice.index<draft.stops.length-2 ? minor('later-stop','sort','Move later') : ''}
      </div>` : '';
    showModal('walkPick',pickTitle(choice),
      `<div class="walk-find"><label class="search">${ico('search',17)}
        <input type="search" id="walkFind" aria-label="Search places or streets" placeholder="Search places or streets"
          enterkeyhint="search" autocomplete="off"></label>
        <div id="walkLoc">${minor('map','pin','Use map')}${minor('here','nav','My location')}
        ${current ? minor('remove:'+choice.index,'x','Clear') : ''}</div>${reorder}</div>
        <div id="walkMatches"></div>`,
      { focus:mobile.matches ? null : 'walkFind' });
    $('walkFind').oninput = find;
    $('walkFind').onkeydown = e => {
      if (e.isComposing) return;
      if (e.key === 'Enter' || e.key === 'ArrowDown') {
        e.preventDefault();
        const first = $('walkMatches').querySelector('button');
        if (e.key==='Enter') first?.click();
        else first?.focus();
      }
    };
    find();
  }
  function find() {
    const q = norm($('walkFind').value);
    const score = s => {
      const name = norm(s.name), local = norm(byId.get(s.id)?.l);
      if (name === q || (local && local === q)) return 0;
      if (name.startsWith(q) || local.startsWith(q)) return 1;
      if (name.includes(q) || local.includes(q)) return 2;
      if (s.search.includes(q)) return 3;
      return 4;
    };
    const section = (title,list) => {
      if (!list.length) return '';
      return `<div class="pick-set"><h3>${esc(title)}</h3>${list.map(s => {
        const i = matches.push(s)-1, p = byId.get(s.id);
        const text = s.note ? 'Alternate walking approach' : p ? meta(esc(p.l),esc(p.z)) : esc(s.area);
        return press('choose:'+i,(p ? symbol(p) : '<span class="walk-pin">'+ico('path',17)+'</span>')+
          `<span><strong>${esc(s.name)}</strong><small>${Number.isInteger(s.node) ? text : 'Outside walking coverage'}</small></span>
          ${s.id && saved.has(s.id) ? ico('heart',15,'walk-loved') : ''}`,'pick-option');
      }).join('')}</div>`;
    };
    matches = [];
    let body = '';
    if (q) {
      const ranked = stops.filter(s => score(s)<4).sort((a,b) => score(a)-score(b) ||
        Number(saved.has(b.id))-Number(saved.has(a.id)));
      body = section('Matches',ranked);
    } else {
      const favorites = citySaves(edition).map(p => places.get(p.i));
      const nearby = sides.map(s => places.get(s.id)).filter(s => !saved.has(s.id));
      const other = [...places.values()].filter(s => !saved.has(s.id) && !nearby.includes(s));
      body = section('Saved places',favorites) + section('Along the way',nearby) +
        section(city.city,other.slice(0,10)) + section('Streets and junctions',entries) +
        section('More places',other.slice(10));
    }
    $('walkMatches').innerHTML = body || '<div class="blank"><h3>No matching place</h3><p>Try a shorter name or choose a point on the map.</p></div>';
    $('sheet').scrollTop = 0;
  }
  function applyStop(s, choice = pick || nextEmpty()) {
    if (!Number.isInteger(s?.node)) return outside(s?.name || 'This point');
    if (choice.insert && draft.stops.length >= 8) return announce('This walk has six stops already.');
    const stop = { name:s.name,node:s.node,gap:s.gap||0,id:s.id,wait:s.wait||0 };
    dismiss();
    pick = null;
    root.classList.remove('walk-picking');
    if (choice.insert) draft.stops.splice(choice.index,0,stop);
    else draft.stops[choice.index] = stop;
    modified();
  }
  function include(id) {
    if (inspection) return leavePlace(() => include(id));
    const s = places.get(id), book = currentWalk(), old = book || chosen;
    const add = () => {
      if (book) customize(book);
      if (draft.stops.length>=8) return;
      const near = sides.find(entry => entry.id===id);
      // Insert at the closest part of the existing line. Keep a visit off
      // the line as a short out-and-back, even when the original is a loop.
      const stops = draft.stops;
      const line = book ? network.split(old.path,stops.map(t => t.node)) : chosen;
      const j = stops.findIndex(t => t.node === s.node);
      let index = stops.length-1, count = 0;
      if (near?.branch && line) {
        const i = line.legs.findIndex(leg => (count+=leg.path.length) >= near.index);
        if (i !== -1) index = i+1;
      }
      if (j < 0) stops.splice(index,0,{ ...s });
      else if (!stops[j].id) stops[j] = { ...s,wait:stops[j].wait };
      draft.reference = near?.branch ? [
        ...old.path.slice(0,near.index), ...near.branch,
        ...network.reverse(near.branch), ...old.path.slice(near.index),
      ] : null;
      draft.selected = null;
      draft.id = '';
    };
    if (book) return open('plan',true,add);
    if (draft.stops.length>=8) return announce('This walk has six stops already.');
    dismiss();
    add();
    redrawPlan({ rebuild:true,refit:true });
  }

  function mapPicker() {
    dismiss();
    pick = chooser;
    root.classList.add('walk-picking');
    setCollapsed(false);
    layout(head(pickTitle(pick),minor('cancel','x','Cancel'))+
      '<p class="walk-prompt">Tap a pin or street on the map.</p>');
    setSheet('half');
    planMap();
    if (!mobile.matches) canvas.focus({preventScroll:true});
  }
  function cancelPick() {
    pick = null;
    root.classList.remove('walk-picking');
    setSheet('half');
    redrawPlan({ refit:true });
  }
  function openPin(rows) {
    if (!active()) return false;
    if (!network || (!feature && !street && page !== 'plan')) {
      // Opening a place from the library uses its regular atlas card.
      leave();
      return false;
    }
    const picking = pick || (page === 'plan' && !chosen && !prepared);
    if (!picking) inspect(rows,true);
    else if (rows.length > 1) {
      const list = rows.map(p => press('use:'+p.i, symbol(p)+
        '<span><strong>'+esc(shortTitle(p))+'</strong><small>'+esc(p.z)+'</small></span>'+
        ico('chev',14),'pick-option')).join('');
      showModal('walkPins','Choose a stop',list);
    } else applyStop(places.get(rows[0].i));
    return true;
  }
  function tap(x,y) {
    if (!enabled() || !network) return false;
    const action = active() && layer.hit(x,y);
    if (pick || (page==='plan' && !chosen && !prepared && !action)) {
      const xy = { x:V.x+(x-V.ox)/V.z, y:V.y+(y-V.oy)/V.z };
      const stop = network.nearest(xy,100);
      if (!stop) announce('No mapped approach within 100 m. Try a nearby street.');
      else applyStop({ ...stop, name:'Map point' });
    } else if (action) {
      if (inspection) leavePlace(() => run(action,true));
      else run(action,true);
    } else {
      const hit = page !== 'plan' && streets.hit(x,y,mobile.matches ? 14 : 8);
      if (hit) {
        const target = hit.walks.length === 1 ? hit.walks[0].id : hit.url;
        open(target,true,() => { street = hit; });
      } else if (inspection) leavePlace();
      else if (feature || street) {
        // Blank map space clears the entire selection, including a walk
        // opened from shared choices. Keep the map where it was tapped.
        const parent = walkState()?.parent;
        const list = parent === base && panelViews.get('');
        if (list) list.camera = viewState();
        else if (parent === origin.parent && parent !== edition) origin.camera = viewState();
        exitSelection();
      } else if (!active()) return false;
      else if (mobile.matches && root.dataset.sheet === 'half') setSheet('peek');
    }
    return true;
  }
  function cursor(x,y,pad = 8) {
    if (!enabled() || !network) return '';
    if (active() && layer.hit(x,y)) return 'pointer';
    if (page !== 'plan' && streets.hit(x,y,pad)) return 'pointer';
    return pick || (page === 'plan' && !prepared) ? 'crosshair' : '';
  }
  function draw(boxes) {
    if (!enabled() || !network) return;
    streets.draw(!!view.paths.length);
    if (active()) layer.draw(view,boxes);
  }

  function position(use = false) {
    if (pick && !use) { chooser = pick; use = true; }
    const token = pending;
    const problem = message => {
      if (!active() || token !== pending || activeModal !== 'walkHere') return;
      showModal('walkHere','Location unavailable',
        '<p class="fine">'+esc(message)+' Choose a street or pin instead.</p>',{compact:true});
    };
    if (!use) {
      chooser = null;
      const clear = userPoint ? minor('forget','x','Clear my location') : '';
      return showModal('walkPosition','Map position',
        `<div class="reading"><p>Show your current position on this map. The browser takes one reading.</p></div>
        ${press('position',ico('nav',17)+'Show my location','detail-link')}${clear}`,{compact:true});
    }
    showModal('walkHere','Finding your location',
      '<p class="fine">Waiting for a single reading from your browser.</p>',{compact:true});
    if (!navigator.geolocation) return problem('This browser does not provide a location.');
    navigator.geolocation.getCurrentPosition(({coords}) => {
      if (!active() || token !== pending || activeModal !== 'walkHere') return;
      const xy = project(coords.latitude,coords.longitude), stop = network.nearest(xy);
      if (!stop) return problem('Your position is outside the walking network.');
      if (!Number.isFinite(coords.accuracy) || coords.accuracy > 150)
        return problem('The reading is too imprecise for this walk.');
      userPoint = { ...xy, accuracy:coords.accuracy/1000,
        time:new Date().toLocaleTimeString([],{hour:'numeric',minute:'2-digit'}) };
      document.querySelector('[data-act=position]').classList.add('positioned');
      dismiss();
      if (chooser) applyStop({ ...stop, name:'My location' },chooser);
      else animateTo(centeredView(userPoint,Math.max(V.z,250)));
    },() => problem('Couldn’t get a reading.'),{ maximumAge:30000,timeout:10000 });
  }
  function storeWalks(added) {
    try {
      localStorage.setItem(store,JSON.stringify({ walks:[...hearts],plans:bookmarks }));
      announce(added?'Saved to Walks on this device':'Removed from saved walks');
    } catch { announce('Walks are saved for this session only'); }
    const button = panel.querySelector('[data-walk=save]');
    if (button) button.outerHTML = star(added);
  }
  // Include the actual street geometry. A copy edit in the walk book
  // changes the file digest, but need not invalidate a saved route.
  function coordinate(node) {
    const { base,nodes } = network.data;
    return [Math.round(base[0]*1e5)+nodes[node*2],Math.round(base[1]*1e5)+nodes[node*2+1]];
  }
  const trace = path => [network.from(path[0]),...path.map(network.to)].map(coordinate);
  function saveWalk() {
    if (feature) {
      const add = !hearts.has(feature.id);
      if (add) hearts.add(feature.id);
      else hearts.delete(feature.id);
      storeWalks(add);
    } else if (draft.id) {
      const i = bookmarks.findIndex(b => b.id === draft.id);
      if (i>=0) bookmarks.splice(i,1);
      draft.id = '';
      storeWalks(false);
    } else if (chosen) {
      const first = draft.stops[0], last = draft.stops.at(-1);
      const name = first.node === last.node ? 'Loop from '+short(first.name) :
        short(first.name)+' to '+short(last.name);
      const locate = draft.stops.some(s => s.name==='My location');
      showModal('walkSave','Save walk',
        `<form id="savePlan"><label>Walk name<input type="text" id="planTitle" value="${esc(name)}"
          required maxlength="180" autocomplete="off"></label>
          <p class="fine">Saved in this browser on this device.${locate ?
            ' This includes the street point closest to your location.' : ''}</p>
          <button class="primary" type="submit">Save walk</button></form>`,{ compact:true });
      $('savePlan').onsubmit = e => {
        e.preventDefault();
        draft.id = Date.now().toString(36);
        bookmarks.unshift({ id:draft.id,title:$('planTitle').value.trim() || name,time:budget,checksum,
          stops:draft.stops.map(({node,name,gap,id,wait}) => ({ node,name,gap,id,wait,at:coordinate(node) })),
          path:chosen.path, trace:trace(chosen.path) });
        dismiss();
        storeWalks(true);
      };
    }
  }
  function intact(b) {
    if (!b || !Array.isArray(b.stops) || b.stops.length<2 || b.stops.length>8 ||
        !Number.isInteger(b.time) || b.time<1 || b.time>1440 ||
        !Array.isArray(b.path) || !b.path.length ||
        !b.stops.every(s => s && point(s.node) && typeof s.name==='string' && Number.isInteger(s.wait)) ||
        !b.path.every(id => Number.isInteger(id) && id && Math.abs(id)<=network.data.edges.length/4))
      return false;
    return (b.checksum===checksum || JSON.stringify(b.trace)===JSON.stringify(trace(b.path))) &&
      !!network.split(b.path,b.stops.map(s => s.node));
  }
  function restore(id) {
    const b = bookmarks.find(e => e.id===id);
    if (!intact(b)) return b ? changedWalk(b) : announce('Walk unavailable');
    open('plan',true,() => {
      draft = { ...blankDraft(),id:b.id,stops:b.stops.map(s => ({ ...s })),reference:b.path };
      budget = b.time;
    });
  }
  function changedWalk(b) {
    const recovered = Array.isArray(b.stops) && b.stops.length>=2 && b.stops.length<=8 &&
      b.stops.map(s => {
        if (!Array.isArray(s?.at) || typeof s.name!=='string' || !Number.isInteger(s.wait)) return null;
        const p = project(s.at[1]/1e5,s.at[0]/1e5);
        const now = network.nearest(p,25);
        if (!now) return null;
        const pin = byId.get(s.id)?.xy;
        const gap = pin ? Math.round(network.gap(pin,point(now.node))) : (s.gap||0)+now.gap;
        const gate = network.data.approaches[s.id] === now.node;
        if (gap > (gate ? network.data.entranceLimits?.[s.id] ?? 160 : 160)) return null;
        return { ...s,node:now.node,gap };
      });
    const canOpen = recovered && recovered.every(Boolean) && Number.isInteger(b.time) && b.time>=1 && b.time<=1440;
    showModal('walkChanged','Walking map updated',
      '<div class="reading"><h3>'+esc(b.title)+'</h3><p>The saved line is from an older map. ' +
      (canOpen ? 'You can plan again from the same stops. The route may change.' :
        'Some stops no longer have a matching street approach.') + '</p></div>' +
      (canOpen ? press('replan','Plan from saved stops','detail-link') : '') +
      press('discard','Remove saved walk','detail-link'),{ compact:true });
    if (canOpen) dialog.querySelector('[data-walk=replan]').onclick = () => open('plan',true,() => {
      draft = { ...blankDraft(),stops:recovered };
      budget = b.time;
    });
    dialog.querySelector('[data-walk=discard]').onclick = () => {
      bookmarks.splice(bookmarks.indexOf(b),1);
      dismiss();
      storeWalks(false);
      filterList(false);
    };
  }
  function share() {
    const p = feature || chosen;
    if (!p) return;
    const title = feature ? feature.title : routeName(p);
    const route = feature ? endpoints(feature) : draft.stops;
    const details = [feature?.note || network.caution(route[0]?.node), network.schedule(p.path)].filter(Boolean).join(' ');
    const text = [city.city+' · '+title,km(p.metres)+' · '+clock(p.minutes)+' walking',
      route.map(s => s.name+(s.wait ? ' ('+clock(s.wait)+')' : '')).join(' → '),
      feature?.why,details,
      feature && location.protocol.startsWith('http') ? location.href.split('#')[0]+'#'+base+'/'+feature.id : ''
    ].filter(Boolean).join('\n');
    showModal('walkShare','Share walk',
      `<div class="reading"><h3>${esc(title)}</h3><p>${esc(route[0].name)} → ${esc(route.at(-1).name)}</p>
      <p class="fine">The GPX file includes the full planned line and street approaches. Check access locally.</p>
      </div>${press('copy',ico('copy',18)+(feature && location.protocol.startsWith('http') ?
        'Copy walk and link' : 'Copy walk summary'),'detail-link')}
      ${press('gpx',ico('download',18)+'Download GPX','detail-link')}`,{ compact:true });
    dialog.querySelector('[data-walk=copy]').onclick = () => copyText(text);
    dialog.querySelector('[data-walk=gpx]').onclick = () => {
      const data = network.data;
      const position = u => 'lat="'+(data.base[1]+data.nodes[2*u+1]/1e5).toFixed(5)+
        '" lon="'+(data.base[0]+data.nodes[2*u]/1e5).toFixed(5)+'"';
      const names = route.map(s => '<wpt '+position(s.node)+'><name>'+esc(s.name)+'</name></wpt>');
      const track = [network.from(p.path[0]),...p.path.map(network.to)];
      download('<?xml version="1.0" encoding="UTF-8"?>\n' +
        '<gpx version="1.1" creator="City Atlas" xmlns="http://www.topografix.com/GPX/1/1">' +
        '<metadata><name>'+esc(title)+'</name><desc>'+esc(data.attribution+' · '+data.license)+'</desc></metadata>' +
        names.join('')+'<trk><name>'+esc(title)+'</name>' +
        (details ? '<desc>'+esc(details)+'</desc>' : '') + '<trkseg>' +
        track.map(u => '<trkpt '+position(u)+'/>').join('')+'</trkseg></trk></gpx>',
        city.city+'-'+(feature?.id || 'walk')+'.gpx','application/gpx+xml');
      dismiss();
    };
  }
  function about() {
    const refs = feature?.refs || [...new Set((chosen?.highlights || []).flatMap(h =>
      network.sources.get(h.walk)))];
    const links = refs.map(ref => {
      const [publisher,title,url] = network.data.references[ref];
      return ext(publisher+' · '+title,url,'menu-link');
    }).join('');
    showModal('walkAbout',feature ? 'Sources and route notes' : 'About '+city.city+' walks',
      `<div class="reading">
       <h3>${esc(feature?.title || 'Walking in '+city.city)}</h3>
       <p>These walks follow streets selected for what you can see along the way. Guides inform the selection. The atlas connects the sections on an OpenStreetMap street network.</p>
       <p>Choose a start or a finish for ideas. A walk can follow several routes and the smaller streets between them. With both ends set, the planner compares the shortest path with alternatives, looking for long stretches worth walking and natural changes of scene. Your stops stay in order.</p>
       <p>Times assume 70 metres per minute.${network.data.stairPace ?
         ' We allow longer for mapped stairs and selected hills and trails, in both directions. Check the notes for return trips.' : ''} The planner allows another 15% for crossings, with a minimum of three minutes. Add visit time separately. Ideas with one end open include up to 90 minutes of walking. Set both ends to plan a longer walk.</p>
       <p>${esc(network.data.coverage || 'Coverage includes central Shanghai on each bank, plus Qibao, Zhujiajiao and Nanxiang. We keep the banks and outlying towns separate.')} A pin may be up to ${Math.max(160,...Object.values(network.data.entranceLimits || {}))} metres from a mapped approach. Check the actual entrance.</p>
       <p>Use for planning. Street lines can represent a road rather than a particular sidewalk. Routes have not been checked on foot. Check access, hours, stairs, crossings and closures locally. Follow public paths and respect private entrances.</p>
       ${links ? '<h3>Further reading</h3>'+links : ''}
       <p class="fine">${ext('© OpenStreetMap contributors','https://www.openstreetmap.org/copyright')}
        · ${ext('ODbL 1.0','https://opendatacommons.org/licenses/odbl/1-0/')}</p></div>`);
  }
  // As with a place pin, choosing a walk never changes scale. Only pan
  // when a list choice is outside the part of the map the user can see.
  function revealRoute(points) {
    const { l,r,t,b } = viewBox();
    if (points.some(p => {
      const { x,y } = screenXY(p);
      return x >= l && x <= r && y >= t && y <= b;
    })) return;
    animateTo(centeredView(points[Math.floor(points.length/2)]));
  }
  function fit(animate = true) {
    if (!network) return;
    resizeMap();
    let points = [];
    if (!page) {
      // Frame the busy core first. Keep detached trips available in the list.
      if (!visible.length) return cityCenter(animate);
      if (visible.length>10 && !query && !filter) {
        const {w,h} = viewBox();
        const [lat,lon,width,height] = network.data.camera || [31.226,121.470,9.1,6.6];
        const zoom = Math.min(w/(mobile.matches ? width*.86 : width),h/height,155);
        return animateTo(centeredView(project(lat,lon),zoom),animate);
      }
      points = visible.flatMap(w => w.points);
    } else if (feature) {
      points = section>=0 ? network.line(feature.legs[section].path) : feature.points;
    } else if (street) {
      points = view.paths[0].points;
    } else {
      const part = stretches[section];
      points = part ? network.line(chosen.path.slice(part.index,part.end)) :
        estimate?.choices.length ? estimate.choices.flatMap(r => network.line(r.path)) :
        view.paths.flatMap(r => r.points);
      if (!points.length) points = draft.stops.filter(Boolean).map(s => point(s.node));
    }
    if (!points.length) cityCenter(animate);
    else fitPlaces(points.map(xy => ({ xy })),animate,points.length===1 ? 166 : V.max);
  }
  function showAll() {
    if (inspection) return leavePlace(showAll);
    if (mobile.matches && root.dataset.sheet==='full') setSheet('half');
    if (section >= 0) {
      if (feature) return chooseSection(section,false);
      if (chosen) return stretch(section);
    }
    fit();
  }
  function run(command,fromMap = false) {
    const [name,key] = command.split(':'), i = Number(key);
    switch (name) {
      case 'close':
      case 'back': return back();
      case 'browse':
        if (street) query = filter = '';
        if (walkState()?.parent === base) return history.back();
        return open();
      case 'passage': return planPassage();
      case 'retry': return retry?.();
      case 'show': return open(key);
      case 'filter':
        filter = key;
        return filterList(true);
      case 'reset': return resetLibrary();
      case 'start': {
        const here = street;
        return open('plan',true,() => {
          draft = blankDraft();
          budget = 45;
          if (here) {
            const node = here.fraction > .5 ? network.to(here.id) : network.from(here.id);
            draft.stops[0] = { name:here.name,node,wait:0,gap:0 };
          }
        });
      }
      case 'destination': return open('plan',true,() => destination(key));
      case 'restore': return restore(key);
      case 'clear':
        draft=blankDraft();
        return modified();
      case 'idea': {
        const item=ideas[i], [first,last]=draft.stops;
        if (!item) return;
        draft.browse = { stops:draft.stops.map(s => s && { ...s }),index:i };
        draft.stops = item.via ? [first || { ...last,wait:0 },item.via,last || { ...first,wait:0 }] :
          [first || item.other,last || item.other];
        draft.reference=item.path;
        draft.idea=item.title;
        draft.selected = null;
        draft.id='';
        setCollapsed(false);
        if (mobile.matches) setSheet('half');
        redrawPlan({ rebuild:true });
        return revealRoute(network.line(item.path));
      }
      case 'example':
        customize(example.walk);
        return modified();
      case 'custom': {
        const book = feature;
        return open('plan',true,() => customize(book));
      }
      case 'save': return saveWalk();
      case 'share': return share();
      case 'about': return about();
      case 'place': return showPlace(key);
      case 'include': return include(key);
      case 'leg': return chooseSection(i,fromMap);
      case 'at':
        if (mobile.matches) setSheet('half');
        return animateTo(centeredView(point(endpoints(feature)[i].node), Math.max(430,V.z)));
      case 'fit':
        if (mobile.matches) setSheet('half');
        section=-1;
        for (const btn of $$('.walk-leg',panel)) btn.setAttribute('aria-pressed','false');
        featuredMap();
        return fit();
      case 'approach':
        return applyStop(approaches.get(draft.stops[alternate.index].id),{ index:alternate.index,insert:false });
      case 'option': return chooseRoute(i);
      case 'stretch': return stretch(i);
      case 'time': return timePicker();
      case 'wait': return timePicker(i);
      case 'extend': return setBudget(i);
      case 'original': return setBudget(i,true);
      case 'earlier': return earlier();
      case 'finish':
        dismiss();
        draft.stops.splice(i+1);
        return modified();
      case 'reverse':
        draft.stops.reverse();
        return modified(chosen && network.reverse(chosen.path));
      case 'add': return picker({ index:draft.stops.length-1,insert:true });
      case 'pick': return picker({ index:i,insert:false });
      case 'choose': return applyStop(matches[i],chooser);
      case 'use': return applyStop(places.get(key));
      case 'remove':
        dismiss();
        if (i>0 && i<draft.stops.length-1) draft.stops.splice(i,1);
        else draft.stops[i] = null;
        return modified();
      case 'earlier-stop':
      case 'later-stop': {
        const j = chooser.index, k = j + (name==='earlier-stop' ? -1 : 1);
        dismiss();
        [draft.stops[j],draft.stops[k]] = [draft.stops[k],draft.stops[j]];
        return modified();
      }
      case 'map': return mapPicker();
      case 'cancel': return cancelPick();
      case 'locate-start':
        chooser = { index:0,insert:false };
        return position(true);
      case 'here':
      case 'position': return position(true);
      case 'forget':
        dismiss();
        clearPosition();
        scheduleMap();
        announce('Location cleared');
        return;
    }
  }
  document.addEventListener('click',e => {
    const btn = e.target.closest('button[data-walk]');
    if (btn && !btn.disabled) run(btn.dataset.walk);
  });
  function previewWalk(e) {
    if (!active() || feature || (page && !street) || !network || mobile.matches) return;
    const card = e.target.closest('.walk-card');
    const id = card && !['focusout','pointerleave'].includes(e.type)
      ? card.dataset.walk.replace(/^show:/,'') : '';
    if (id === hover) return;
    hover = id;
    overview();
  }
  for (const event of ['pointerover','pointerleave','focusin','focusout']) panel.addEventListener(event,previewWalk);
  return { active,enabled,toggle,supports,selectCity,open,follow,close,leave,keydown,placeLink,fit,showAll,
    inspecting,showPlace,back,stopInfo,
    openPin,tap,cursor,position,draw };
})();
