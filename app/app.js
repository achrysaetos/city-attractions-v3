// Session state, navigation, gesture handling, and view transitions.
const themes = matchMedia('(prefers-color-scheme: dark)');
const settings = { theme: 'auto', labels: 'all', ...loadLocal('atlas.preferences', {}) };
const isDark = () => settings.theme === 'moon' || (settings.theme === 'auto' && themes.matches);
function setAppearance() {
  document.documentElement.dataset.theme = isDark() ? 'dark' : 'light';
  document.querySelector('meta[name=theme-color]').content = isDark() ? '#1d2026' : '#ffffff';
  try {
    localStorage.setItem('atlas.preferences', JSON.stringify(settings));
  } catch {}
  if (city) scheduleMap();
  cityPicker.redraw();
}
let messageTimer;
function announce(msg, undo = '') {
  clearTimeout(messageTimer);
  const el = $('announce');
  (dialog.open ? dialog : root).append(el);
  el.innerHTML =
    '<span>' + esc(msg) + '</span>' + (undo ? '<button data-save="' + esc(undo) + '">Undo</button>' : '');
  el.classList.add('shown');
  messageTimer = setTimeout(
    () => {
      el.classList.remove('shown');
      el.replaceChildren();
    },
    undo ? 4500 : 2700
  );
}
function setCollapsed(hide) {
  const yes = !mobile.matches && hide;
  root.classList.toggle('collapsed', yes);
  $('fullMap').hidden = yes;
  $('showPanel').hidden = !yes;
  $('showPanel').lastChild.textContent = !$('walkPanel').hidden ? ' Show walk' : selected ? ' Show details' : ' Show list';
  if (city && city.rows[0].xy) resizeMap();
}
const shortScreen = matchMedia('(max-width:760px) and (max-height:500px)');
let sheetMotion;
// The compact card fits its content, including long local names, safe areas and
// larger system fonts. Keep the map centered in the space actually left over.
function measureSheet() {
  if (!mobile.matches || sheetMotion || root.classList.contains('dragging')) return;
  const h = root.clientHeight - $('panel').offsetTop + 'px';
  root.style.setProperty('--sheet-h', h);
  // Keep the map bounds stable during search or while reading a full card.
  // An expanded sheet should never filter results down to a sliver of map.
  if (root.dataset.sheet !== 'full') root.style.setProperty('--map-bottom', h);
}
function setSheet(value, fromHeight = 0) {
  sheetMotion?.cancel();
  sheetMotion = null;
  const walking = !$('walkPanel').hidden;
  if (shortScreen.matches && value === 'half') value = selected && !walking ? 'full' : 'peek';
  root.dataset.sheet = value;
  const full = value === 'full';
  $('grab').setAttribute('aria-expanded', full);
  $('grab').setAttribute(
    'aria-label',
    (full ? 'Collapse ' : 'Expand ') + (walking ? 'walks' : selected ? 'place details' : 'list')
  );
  $('grab').setAttribute('aria-controls', walking ? 'walkPanel' : beforeDetail ? 'detail' : 'browse');
  const sizeChoices = $('detail').querySelector('.choice-heading [data-act="size"]');
  if (sizeChoices) sizeChoices.setAttribute('aria-label', full ? 'Collapse places' : 'Expand places');
  if (!walking && mobile.matches && !full && selected) $('placeBody').scrollTop = 0;
  measureSheet();
  if (city?.rows[0].xy) resizeMap();
  if (!fromHeight || motion.matches || !mobile.matches) return;
  const panel = $('panel'),
    toHeight = panel.offsetHeight;
  if (Math.abs(fromHeight - toHeight) < 3) return;
  // The map gets the final bounds once, rather than being reprojected on
  // every frame as the sheet settles into its new position.
  sheetMotion = panel.animate([{ height: fromHeight + 'px' }, { height: toHeight + 'px' }], {
    duration: 245,
    easing: 'cubic-bezier(.2,.76,.27,1)',
  });
  sheetMotion.onfinish = () => {
    sheetMotion = null;
    measureSheet();
  };
}
function revealMap() {
  if (document.activeElement?.tagName === 'INPUT') document.activeElement.blur();
  if (mobile.matches) setSheet('peek');
  if (selected) {
    if (!mobile.matches) setCollapsed(true);
    focusPlace(selected, { force: true });
  }
}
function updateFragment(id, addVisit = false, replaceVisit = false) {
  // Place visits and walk screens create history. Panning and editing a search
  // should never require a dozen Back presses to leave a place.
  try {
    if (location.protocol === 'about:' || location.hash === '#' + id) return;
    if (replaceVisit)
      history.replaceState({ visit: id, parent: history.state?.parent || code }, '', '#' + id);
    else if (addVisit) history.pushState({ visit: id, parent: location.hash.slice(1) }, '', '#' + id);
    else history.replaceState(null, '', '#' + id);
  } catch {
    /* Some downloaded documents have an opaque origin. */
  }
}
function followFragment() {
  cityPicker.close();
  const key = location.hash.slice(1),
    which = key.slice(0, 2);
  if (walkUI.follow(key)) return;
  if (!Object.hasOwn(cities, which)) {
    chooseCity('sh');
    return;
  }
  const p = byId.get(key);
  if (selected && key === code) {
    dismiss();
    if (detailStack.length) closeDetail(true);
    else restorePrevious();
    return;
  }
  if (selected && detailStack.at(-1)?.p.i === key) {
    dismiss();
    restorePrevious();
    return;
  }
  if (p && which === code) {
    openPlace(key, { record: false });
    return;
  }
  chooseCity(which);
  if (p) openPlace(key, { record: false });
  else if (archiveById.has(key)) {
    const old = archiveById.get(key);
    logDialog(old.n, old.s === 'Removed' ? 'removed' : 'other', null);
    updateFragment(key);
  }
}
function openSavedCity(k) {
  chooseCity(k, { saved: true });
  fitPlaces();
}
function openSelected(id, el) {
  if (walkUI.inspecting() && ($('detail').contains(el) || activeModal === 'nearby')) {
    return walkUI.showPlace(id);
  }
  const fromList = $('panel').contains(el) || $('sheet').contains(el);
  const fromGroup = !!$('placeChoices')?.contains(el);
  const prior = selected,
    reopen = fromGroup ? rememberGroup() : rememberDialog();
  openPlace(id, { fromList, fromMap: fromGroup });
  if (reopen && prior !== selected) {
    const parent = detailStack.at(-1) || beforeDetail;
    if (parent) parent.reopen = reopen;
  }
}
function applyFilter() {
  const next = filterDraft;
  // Clearing the query should keep any filters explicitly applied during search.
  if (next.q) searchBefore = null;
  dismiss();
  walkUI.leave();
  closeDetail(false);
  setFilters(next, true);
}
const action = {
  menu,
  walks: walkUI.toggle,
  city: cityPicker.open,
  sort: sortDialog,
  filters: () => filterDialog(),
  clearDraft: () => filterDialog({ ...filters, ...menuDefaults() }),
  apply: applyFilter,
  saved: () => savedDialog(),
  dismiss,
  backModal: () => returnModal?.(),
  layers: () => layerDialog(activeModal === 'menu' ? menu : null),
  position: () => walkUI.active() ? walkUI.position() : positionDialog(activeModal === 'menu' ? menu : null),
  myLocation: locateOnce,
  forget: () => {
    dismiss();
    clearPosition();
    updateResults(false);
    announce('Location cleared');
  },
  useCenter: () => {
    dismiss();
    setFilters({ sort: 'near' });
    if (mobile.matches) setSheet('half');
  },
  collapse: () => setCollapsed(true),
  expand: () => setCollapsed(false),
  center: () => {
    dismiss();
    closeDetail(false);
    filters.area = false;
    cityCenter();
    $('areaButton').hidden = true;
    updateResults(false);
  },
  fit: () => {
    if (walkUI.active()) return walkUI.showAll();
    closeDetail(false);
    fitPlaces();
    if (!filters.area) $('areaButton').hidden = true;
  },
  plus: () => zoomBy(1.65),
  minus: () => zoomBy(1 / 1.65),
  area: () => {
    setFilters({ area: !filters.area });
    if (mobile.matches && root.dataset.sheet === 'peek') setSheet('half');
  },
  clearSearch: () => {
    search('');
    $('query').focus({ preventScroll: true });
  },
  clearPriority: () => setPriority(false),
  widen: () => {
    const { q, category, wide } = filters;
    setFilters({ ...defaultFilters(), q, wide, category }, true);
  },
  searchAll: () => setFilters({ ...defaultFilters(), q: filters.q }, true),
  reset: () => {
    reset();
    if (mobile.matches) setSheet('half');
  },
  words: () => setFilters({ wide: !filters.wide }, true),
  size: () => {
    $('query').blur();
    const mode = root.dataset.sheet;
    const next = shortScreen.matches
      ? mode === 'full'
        ? 'peek'
        : 'full'
      : mode === 'half'
        ? 'full'
        : 'half';
    setSheet(next, $('panel').offsetHeight);
  },
  locate: revealMap,
  close: dismissPlace,
  back: stepBack,
  share: sharePlace,
  directions,
  evidence: () => evidenceDialog(selected),
  stops: stopDialog,
  nearby: nearbyDialog,
  address: () => copyText(selected.d || selected.l || selected.n),
  coords: () => copyText(selected.y + ', ' + selected.x),
  compare: () => comparison(),
  compareVisible: () => comparison('', 'trip', true),
  about,
  balance: breakdown,
  changes: () => logDialog(),
  lookup: () => {
    const most = archiveMatches(filters.q);
    logDialog(filters.q, most.some((p) => p.s === 'Removed') ? 'removed' : 'other', null);
  },
  geo: () =>
    download(
      JSON.stringify({
        credit: '© OpenStreetMap contributors · ODbL 1.0',
        districtSource: districtSources[code],
        city: city.city,
        layers,
        geometry: city.geo,
        encoding:
          'base64, unsigned varints per layer: feature count, then per feature line count, per line vertex count followed by zigzag delta lon,lat / 50000 with reset per line',
        stations: city.stations,
        labels: city.labels,
        roads: city.roads,
      }),
      city.city + '-map.json',
      'application/json'
    ),
  export: exportDialog,
  exportList: () => exportCSV(results, city.city + '-visits'),
  exportCity: () => exportCSV(city.rows, city.city + '-visits'),
  exportSaved: () => exportCSV([...saved].map((id) => byId.get(id)).filter(Boolean), 'City-Atlas-Saved'),
  exportAll: () => exportCSV([...byId.values()], 'City-Atlas'),
  backup: () => backupDialog(activeModal === 'saved' ? () => savedDialog() : menu),
  backupFile: () => {
    download(
      JSON.stringify({ format: 'City Atlas', version: 1, visits: [...saved] }),
      'City-Atlas-Saved.json',
      'application/json'
    );
    dismiss();
  },
  importFile: () => $('importSaved').click(),
};
document.addEventListener('click', (e) => {
  const btn = e.target.closest('button');
  if (!btn || btn.disabled) return;
  const d = btn.dataset;
  if (d.act) {
    action[d.act]?.();
    return;
  }
  if (d.save) {
    toggleSave(d.save);
    return;
  }
  if (d.open) {
    openSelected(d.open, btn);
    return;
  }
  if (d.city || d.pinCity) {
    cityPicker.select(d.city || d.pinCity);
    return;
  }
  if (d.category) {
    setCategory(d.category);
    if (mobile.matches)
      btn.scrollIntoView({
        block: 'nearest',
        inline: 'nearest',
        behavior: motion.matches ? 'instant' : 'smooth',
      });
    return;
  }
  if (d.savedCity) {
    openSavedCity(d.savedCity);
    return;
  }
  if (d.sort === 'me' && !userPoint) {
    positionDialog(sortDialog);
    return;
  }
  if (d.sort) {
    dismiss();
    setFilters({ sort: d.sort });
    return;
  }
  if (d.jump) {
    const priority = d.cut === 'ess';
    chooseCity(d.jump, { stay: priority ? 'all' : d.cut, priority, category: d.filterCat });
    if (!results.some(inArea)) fitPlaces();
    return;
  }
  if (d.compare) {
    comparison(dialog.querySelector('[data-filter="compareCat"]').value, d.compare);
    return;
  }
  if (d.themeOption || d.labels) {
    if (d.themeOption) settings.theme = d.themeOption;
    if (d.labels) settings.labels = d.labels;
    setAppearance();
    layerDialog(returnModal);
    return;
  }
});
dialog.addEventListener('change', (e) => {
  const el = e.target,
    k = el.dataset.filter;
  if (!k) return;
  if (k === 'compareCat') {
    comparison(el.value, dialog.querySelector('[data-compare][aria-pressed=true]').dataset.compare);
    return;
  }
  filterDraft[k] = el.type === 'checkbox' ? el.checked : el.value;
  syncDraft();
});
dialog.addEventListener('cancel', (e) => {
  e.preventDefault();
  dismiss();
});
dialog.addEventListener('click', (e) => {
  if (e.target !== dialog) return;
  const r = dialog.getBoundingClientRect();
  if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dismiss();
});
$('priority').onchange = (e) => setPriority(e.target.checked);
$('query').oninput = (e) => search(e.target.value);
new ResizeObserver(([entry]) => {
  $('query').placeholder = entry.contentRect.width < 105 ? 'Search' : 'Search places';
}).observe($('query'));
$('query').onfocus = () => {
  walkUI.leave();
  closeDetail(true);
  if (mobile.matches) setSheet('full');
  else if (root.classList.contains('collapsed')) setCollapsed(false);
};
$('query').onkeydown = (e) => {
  if (e.key === 'Enter' && !e.isComposing) {
    if (results.length === 1) openPlace(results[0].i, { fromList: true });
    else {
      $('query').blur();
      $('results').querySelector('.open-place')?.focus({ preventScroll: true });
    }
  } else if (e.key === 'ArrowDown') {
    e.preventDefault();
    $('results').querySelector('.open-place')?.focus();
  }
};
$('importSaved').onchange = (e) => importSaved(e.target.files[0]);
function syncHover(e) {
  const row = e.target.closest('#results .row, #placeChoices .row');
  if (!row || row.contains(e.relatedTarget) || mobile.matches) return;
  if (e.type === 'mouseout') {
    clearMapHover();
    return;
  }
  const id = row.querySelector('[data-open]').dataset.open;
  hoverMarker(markers.find((m) => m.place.i === id), true);
}
$('guide').addEventListener('mouseover', syncHover);
$('guide').addEventListener('mouseout', syncHover);
$('guide').addEventListener('scroll', clearMapHover, { capture: true, passive: true });
document.addEventListener('keydown', (e) => {
  if (dialog.open || e.isComposing) return;
  if (cityPicker.active()) return cityPicker.keydown(e);
  if (walkUI.active()) return walkUI.keydown(e);
  const input = ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.target.tagName);
  if (e.key === 'Escape') {
    if (beforeDetail) stepBack();
    else if (filters.q) {
      search('');
      $('query').blur();
    } else if (input) document.activeElement.blur();
    else if (root.classList.contains('collapsed')) setCollapsed(false);
    else if (mobile.matches && root.dataset.sheet === 'full') setSheet('half');
    else if (walkUI.enabled()) walkUI.toggle();
    else if (filtered(filters)) reset();
    e.preventDefault();
  } else if (!input && (e.key === '/' || ((e.metaKey || e.ctrlKey) && e.key === 'k'))) {
    e.preventDefault();
    closeDetail(true);
    setCollapsed(false);
    $('query').focus();
    $('query').select();
  } else if (!input && e.target.matches('#results .open-place') && ['ArrowDown', 'ArrowUp'].includes(e.key)) {
    const rows = $$('.open-place', $('results'));
    const i = rows.indexOf(e.target) + (e.key === 'ArrowUp' ? -1 : 1);
    e.preventDefault();
    if (i < 0) $('query').focus();
    else rows[i]?.focus();
  }
});
function setupSheetGestures() {
  const panel = $('panel');
  new ResizeObserver(measureSheet).observe(panel);
  let start = null,
    ignore = false;
  panel.addEventListener('pointerdown', (e) => {
    if (!mobile.matches || !e.isPrimary) return;
    const handle = e.target.closest('#grab, .walk-head, .detail-bar, .choice-heading, #mobileHeader, [data-sheet="half"] .detail-heading');
    if (!handle || (handle.id !== 'grab' && e.target.closest('button'))) return;
    start = { y: e.clientY, h: panel.offsetHeight, stamp: e.timeStamp };
    sheetMotion?.cancel();
    sheetMotion = null;
    ignore = false;
    handle.setPointerCapture(e.pointerId);
  });
  panel.addEventListener('pointermove', (e) => {
    if (!start) return;
    const delta = e.clientY - start.y;
    if (Math.abs(delta) > 5) ignore = true;
    if (ignore) {
      root.classList.add('dragging');
      panel.style.height = clamp(start.h - delta, 78, root.clientHeight - 60) + 'px';
    }
  });
  const end = (e) => {
    if (!start) return;
    const dy = e.clientY - start.y,
      fast = Math.abs(dy) / Math.max(30, e.timeStamp - start.stamp) > 0.25;
    let next = root.dataset.sheet;
    if (ignore) {
      if (shortScreen.matches) next = dy < 0 ? 'full' : 'peek';
      else if (fast && Math.abs(dy) > 24)
        next = dy < 0 ? 'full' : dy > root.clientHeight * 0.35 || next === 'half' ? 'peek' : 'half';
      else
        next =
          panel.offsetHeight > root.clientHeight * 0.72
            ? 'full'
            : panel.offsetHeight < root.clientHeight * 0.29
              ? 'peek'
              : 'half';
    }
    const releaseHeight = panel.offsetHeight;
    start = null;
    panel.style.removeProperty('height');
    root.classList.remove('dragging');
    if (ignore) {
      $('query').blur();
      setSheet(next, releaseHeight);
    }
  };
  panel.addEventListener('pointerup', end);
  panel.addEventListener('pointercancel', end);
  $('grab').addEventListener('click', (e) => {
    if (ignore && e.detail) {
      e.stopPropagation();
      ignore = false;
    }
  });
}
$$('[data-icon]').forEach((el) => (el.innerHTML = ico(el.dataset.icon)));
$('categories').innerHTML = Object.keys(cats)
  .map(
    (k) =>
      '<button type="button" class="chip" style="' +
      categoryStyle(k) +
      '" data-category="' +
      k +
      '">' +
      ico(k, 18) +
      '<span>' +
      esc(cats[k]) +
      '</span>' +
      '</button>'
  )
  .join('');
function placeCategories() {
  // Use one group of controls. On phones it floats above the map and stays
  // available when the results sheet is dragged down.
  if (mobile.matches) $('map').append($('categories'));
  else $('brandLine').before($('categories'));
}
placeCategories();
// Safari can overlay the software keyboard without resizing the layout viewport.
if (window.visualViewport) {
  const viewport = window.visualViewport;
  function reserveKeyboardSpace() {
    const editing = document.activeElement?.matches('input[type="search"],textarea');
    const covered = innerHeight - viewport.height - viewport.offsetTop;
    const inset =
      mobile.matches && editing && viewport.scale <= 1.01 && covered > 70 ? Math.round(covered) : 0;
    document.documentElement.style.setProperty('--keyboard', inset + 'px');
  }
  viewport.addEventListener('resize', reserveKeyboardSpace);
  document.addEventListener('focusin', reserveKeyboardSpace);
  document.addEventListener('focusout', reserveKeyboardSpace);
}
themes.addEventListener('change', setAppearance);
shortScreen.addEventListener('change', () => {
  if (mobile.matches) setSheet('half');
});
mobile.addEventListener('change', () => {
  placeCategories();
  setCollapsed(false);
  setSheet('half');
  resizeMap();
  if (walkUI.active()) walkUI.fit(false);
  else if (selected) focusPlace(selected, { animate: false });
  else cityCenter(false);
});
window.addEventListener('hashchange', followFragment);
window.addEventListener('storage', (e) => {
  if (e.key !== storageKey) return;
  const values = loadLocal(storageKey, []);
  if (!Array.isArray(values)) return;
  saved.clear();
  for (const id of values) saved.add(id);
  updateResults(false);
  updateSaveUI();
  if (activeModal === 'saved') savedDialog(true);
  $$('#detail [data-save]').forEach((btn) => updateSaveUI(btn.dataset.save));
});
// Re-measure canvas text after the local typeface is ready on a cold load.
document.fonts.ready.then(scheduleMap);
setAppearance();
followFragment();
setupMapEvents();
setupSheetGestures();
requestAnimationFrame(() => $('opening')?.remove());
