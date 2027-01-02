"""Exercise the portable edition in an offline browser. Requires Playwright for Python."""

from pathlib import Path
import argparse
import base64
import gzip
import csv
import io
import json
import math
import re
import shutil
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright
from build import APP, INDEX, read_tag, validate


def load(browser, html, phone, errors):
    size = (390, 844) if phone else (1350, 850)
    context = browser.new_context(
        viewport=dict(zip(("width", "height"), size)), is_mobile=phone, has_touch=phone,
        offline=True, reduced_motion="reduce", accept_downloads=True,
    )
    page = context.new_page()
    page.set_default_timeout(9000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    # Use a fresh origin for local storage even on machines that block file URLs.
    page.route("https://atlas.invalid/", lambda route: route.fulfill(
        content_type="text/html", body="<!doctype html><title>Offline test</title>"))
    page.goto("https://atlas.invalid/")
    page.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
    page.set_content(html, wait_until="load", timeout=60000)
    page.wait_for_selector("#results .open-place")
    return page


def check_catalog(page, data):
    # Check the actual ranked IDs against each trip flag, then verify that all
    # place IDs are represented once and only once after fitting the map.
    combinations = 0
    for key, city in data["cities"].items():
        page.locator("#cityButton").click()
        page.locator(f'button[data-city="{key}"]').click()
        assert page.locator("#cityName").inner_text() == city["city"]
        has_walks = page.evaluate("k=>!!$('walkData-'+k)", key)
        assert page.locator("#walkButton").is_visible() == has_walks
        assert page.evaluate("walkUI.enabled()") == has_walks
        assert page.evaluate("filters.stay==='all' && results.length===city.rows.length")
        assert page.locator("#tripLabel").is_hidden()
        assert page.locator("#reset").is_hidden()
        bands = list(dict.fromkeys(p["band"] for p in city["rows"]))
        assert page.locator("#results .band span").all_text_contents() == [
            str(sum(p["band"] == band for p in city["rows"])) for band in bands]
        priority = page.get_by_role("checkbox", name="Best", exact=True)
        assert priority.is_visible() and not priority.is_checked()
        sets = page.evaluate("""() => {
            const sets = {};
            for(const stay of ['two','four','all']){
              for(const priority of [false,true]){
                for(const category of ['',...Object.keys(cats)]){
                  const f = {...defaultFilters(),stay,priority,category};
                  sets[stay+Number(priority)+category] = matching(f).rows.map(p=>p.i);
                }
              }
            }
            return sets;
        }""")
        for stay in ("two", "four", "all"):
            rows = [p for p in city["rows"] if stay == "all" or p[stay]]
            ids = [p["i"] for p in rows]
            page.locator('[data-act="filters"]').click()
            page.get_by_role("combobox", name="Trip length").select_option(stay)
            assert page.locator("#applyFilters").inner_text() == f"Show {len(ids)} places"
            page.locator("#applyFilters").click()
            assert page.locator("#tripLabel").is_hidden() == (stay == "all")
            assert page.locator("#results [data-open]").evaluate_all(
                "els=>els.map(el=>el.dataset.open)") == ids, (key, stay)
            for checked in (False, True):
                for cat in ["", *data["cats"]]:
                    expected = [p["i"] for p in rows if (not cat or p["c"] == cat)
                                and (not checked or p["level"] == "Essential")]
                    assert sets[f"{stay}{int(checked)}{cat}"] == expected, (key, stay, checked, cat)
                    combinations += 1
        priority.check()
        essential = [p["i"] for p in city["rows"] if p["level"] == "Essential"]
        assert page.locator("#results [data-open]").evaluate_all(
            "els=>els.map(el=>el.dataset.open)") == essential
        page.locator('[data-act="fit"]').click()
        page.wait_for_function("!mapFrame")
        assert sorted(page.evaluate("markers.map(m=>m.place.i)")) == sorted(essential)
        priority.uncheck()
        page.locator('[data-act="fit"]').click()
        page.wait_for_function("!mapFrame")
        markers = page.evaluate("markers.map(m=>m.place.i)")
        assert sorted(markers) == sorted(ids), (key, "map")
        check_markers(page)
        assert page.evaluate("results.every(inArea)"), (key, "map bounds")
        # Validate the rendered card against each record, including the places
        # without a public rating, qualifying guides or a visitor URL.
        invalid = page.evaluate("""() => {
            const card = document.createElement('div');
            const q = selector => card.querySelector(selector);
            return city.rows.filter(p => {
                card.innerHTML = detailHTML(p);
                const guides = p.guides?.length || 0;
                const link = q('a.secondary')?.getAttribute('href');
                return /NaN|undefined/.test(card.textContent)
                    || !p.n.startsWith(q('h2').textContent)
                    || q('.why p').textContent !== p.w
                    || q('.visit p').textContent !== p.p
                    || !!q('.rating') !== !!p.r.length
                    || (p.r.length && q('.rating strong').textContent !== p.r[0][1].toFixed(1))
                    || (parseInt(q('.guide-count')?.textContent) || 0) !== guides
                    || (link || '') !== (/^https?:/.test(p.v) ? p.v : '')
                    || !!q('[data-act=stops]') !== !!p.within.length
                    || !!q('.notice.access') !== !!p.notice;
            }).map(p => p.i);
        }""")
        assert not invalid, invalid
    print(f"Checked {combinations} ranked lists and {len(data['cities'])} maps.")


def check_markers(page):
    page.wait_for_function("!mapFrame && markers.length")
    # Check the actual buttons, not just the place IDs in the data. Each
    # visible result must have its own symbol at its projected position.
    assert page.evaluate("""() => {
        const b = viewBox(), shown = new Set(markers.map(m => m.place));
        return shown.size === markers.length && $('pins').children.length === markers.length &&
            results.every(p => {
                const {x,y} = screenXY(p.xy);
                return x < b.l || x > b.r || y < b.t || y > b.b || shown.has(p);
            });
    }"""), "Missing or duplicated place marker"
    assert page.evaluate("""() => markers.every(m => {
        const el = m.el, r = el.querySelector('.drop').getBoundingClientRect();
        const center = {x:r.x + r.width/2, y:r.y + r.height/2};
        if (!r.width || getComputedStyle(el).visibility !== 'visible' ||
            distance(center,screenXY(m.place.xy)) > 0.1 || el.getAttribute('aria-label') !== m.place.n)
            return false;
        if (el.textContent.trim() || el.querySelector('.badge')) return false;
        if (!m.dot) return !!el.querySelector('.drop svg');
        return el.classList.contains('dot') && !el.querySelector('svg')
            && el.querySelector('.drop').offsetWidth <= 10 && el.offsetWidth >= 40;
    })""")
    # Names must stay clear of pins, other names, controls and the guide.
    assert page.evaluate("""() => {
        const b = viewBox(), obstacles = mapObstacles();
        const named = markers.filter(m => m.label);
        return named.every(m => {
            const {x,y,w,h} = m.label;
            const under = document.elementFromPoint(x,y);
            if (namedPlace(x,y) !== m || (under !== canvas && !under?.closest('.marker'))) return false;
            if (x-w/2 < b.l || x+w/2 > b.r || y-h/2 < b.t || y+h/2 > b.b) return false;
            if (obstacles.some(box => overlaps(box,x,y,w/2,h/2))) return false;
            if (named.some(q => q !== m && Math.abs(q.label.x-x) < (w+q.label.w)/2 &&
                Math.abs(q.label.y-y) < (h+q.label.h)/2)) return false;
            return markers.every(q => {
                const radius = q.selected ? 18 : q.dot ? 4.5 : mobile.matches ? 13 : 15;
                return Math.abs(x-q.x) >= w/2+radius || Math.abs(y-q.y) >= h/2+radius;
            });
        });
    }"""), "Obscured or overlapping map label"


def check_place_design(page, phone):
    def press(selector):
        target = page.locator(selector).first
        target.tap() if phone else target.click()

    page.evaluate("chooseCity('sh')")
    press('[data-category=A]')
    check_markers(page)
    guide = page.locator('#guide')
    frame = guide.bounding_box() if not phone else None
    assert page.evaluate("""() => results.every((p,i) =>
        Number($('results').querySelectorAll('.rank')[i].textContent) === p.cr)""")
    press('#results [data-open]')
    page.wait_for_selector('.marker.active .drop svg')
    check_markers(page)
    assert page.locator('#browse').is_hidden()
    assert page.locator('#detail [data-act=back]').get_attribute('aria-label') == 'Back to places'
    assert page.locator('#detail .detail-score .rating').is_visible()
    if phone:
        assert page.locator('.place-blurb').is_visible()
        assert page.locator('.full-content').is_hidden()
        press('.place-tab')
    else:
        assert guide.bounding_box() == frame
    assert page.locator('.why p').is_visible()
    press('.detail-score')
    assert page.evaluate("""() =>
      $$('#sheet .source').length===selected.s.length &&
      $$('#sheet .review').length===selected.r.length &&
      (selected.guides || []).every((i,n) => $$('#sheet .reading > .source')[n]
            .querySelector('strong').textContent === selected.s[i][1])
    """)
    press('#modal [data-act=dismiss]')
    press('#detail [data-act=nearby]')
    assert page.evaluate("""() => {
        const rows=$$('#sheet [data-open]').map(el=>byId.get(el.dataset.open));
        return rows.length>3 && rows.every((p,i) =>
            distance(selected.xy,p.xy)<2 && (!i || distance(selected.xy,p.xy)>=distance(selected.xy,rows[i-1].xy)));
    }""")
    press('#sheet [data-open]')
    press('#detail [data-act=back]')
    page.wait_for_function("activeModal==='nearby'")
    press('#modal [data-act=dismiss]')
    press('#detail [data-act=back]')
    page.wait_for_function("!selected")
    assert page.evaluate("filters.category==='A'")
    # Detail navigation must preserve a scrolled, filtered list, even after
    # the user scrolls inside the place card.
    row = page.locator('#results [data-open]').nth(10)
    row.evaluate("el => el.scrollIntoView({block:'center'})")
    top = page.locator('#results').evaluate("el => el.scrollTop")
    assert top > 0
    row.tap() if phone else row.click()
    assert page.locator('#browse').is_hidden()
    assert page.evaluate("selected === results[10] && !detailStack.length")
    if phone:
        press('.place-tab')
    page.locator('#placeBody').evaluate('el => el.scrollTop = el.scrollHeight')
    press('#detail [data-act=back]')
    page.wait_for_selector('#browse')
    assert page.locator('#detail').is_hidden()
    assert page.evaluate("filters.category==='A' && $('results').scrollTop") == top
    if not phone:
        assert guide.bounding_box() == frame
    page.evaluate("openPlace([...byId.values()].find(p=>p.within.length).i)")
    if phone:
        press('.place-tab')
    press('#detail [data-act=stops]')
    assert page.evaluate("$$('#sheet .stops li').length===selected.within.length")
    press('#modal [data-act=dismiss]')
    print("Checked category ranks, sources, named stops, nearby places and Back.")


def check_search(page, data):
    cases = [
        ("sh", "外滩", "The Bund"), ("ty", "Nintendo Tokyo", "Shibuya Parco"),
        ("sg", "Koon Seng Road", "Joo Chiat"), ("hk", "Po Kee", "Po Kee"),
        ("sz", "Ye Wai", "Ye Wai tea room"), ("tw", "Suho", "Papermaking"),
        ("bj", "Bell Tower", "Drum Tower"), ("os", "551 Horai", "Ebisubashi"),
    ]
    extra = [
        ("bk", "วัดสระเกศ", "Golden Mount"), ("bk", "แจ๊คส์บาร์", "Charoen Krung"),
        ("se", "답십리 고미술상가", "Dapsimni"), ("se", "성천막국수", "Dapsimni"),
        ("gz", "陈家祠", "Chen Clan"), ("gz", "黄振龙凉茶", "Shangxiajiu"),
        ("pa", "Champ de Mars", "Eiffel Tower"), ("rm", "Anfiteatro Flavio", "Colosseum"),
        ("lo", "Ceremony of the Keys", "Tower of London"), ("bc", "Parc Guell", "Park Güell"),
        ("am", "Achterhuis", "Anne Frank House"), ("cp", "Jaegersborggade", "Nørrebro"),
        ("zh", "Zurcher Altstadt", "Old Town"),
    ]
    cases.extend(t for t in extra if t[0] in data["cities"])
    for city, query, result in cases:
        page.evaluate("key=>chooseCity(key)", city)
        page.locator("#query").fill(query)
        assert result.casefold() in page.locator("#results .name").first.inner_text().casefold(), query
        if city == "hk":
            assert page.locator("#results .row").count() == 1
            page.locator('[data-act="words"]').click()
            assert page.locator("#results .row").count() > 1
        page.keyboard.press("Escape")
        assert page.locator("#query").input_value() == ""
        assert page.evaluate("filters.stay==='all' && results.length===city.rows.length")
    page.evaluate("chooseCity('ty')")
    page.locator("#query").fill("Koishikawa")
    page.locator('[data-act="lookup"]').click()
    assert page.locator("#archiveRows details").count() >= 1
    page.locator("#archiveRows summary").first.click()
    page.wait_for_selector("#archiveRows details[open] p")
    page.keyboard.press("Escape")
    assert not page.locator("dialog").is_visible()
    for uid, name, text in [
        ("bk-jayfai", "Raan Jay Fai", "crab omelet"),
        ("se-tongin", "Tongin Market", "lunchbox"),
        ("gz-dehuifu", "Dian Dou De", "Longjin"),
        ("am-amaze", "AMAZE Amsterdam", "permanent closure"),
    ]:
        if uid[:2] not in data["cities"]:
            continue
        page.evaluate("key=>chooseCity(key)", uid[:2])
        page.locator('#brandLine [data-act="menu"]').click()
        page.locator('[data-act="changes"]').click()
        page.locator("#decision").select_option("other")
        page.locator("#archiveQ").fill(name)
        entry = page.locator(f'#archiveRows details[data-id="{uid}"]')
        entry.locator("summary").click()
        entry.locator("p").first.wait_for()
        assert text in entry.inner_text()
        page.keyboard.press("Escape")
        assert not page.locator("dialog").is_visible()
    print("Checked local names, stops inside visits, expanded search and research.")


def check_visits(page, phone):
    def press(selector):
        item = page.locator(selector).first
        item.tap() if phone else item.click()

    def action(key):
        press(f'[data-act="{key}"]:visible')

    page.evaluate("chooseCity('sh')")
    action("filters")
    stay = page.get_by_role("combobox", name="Trip length")
    assert stay.input_value() == "all"
    assert stay.locator("option").all_text_contents() == ["All", "2 weeks", "4 weeks"]
    assert page.locator("#sheet [data-filter]").evaluate_all(
        "els=>els.map(el=>el.dataset.filter)") == ["stay", "district", "evidence", "saved", "area"]
    stay.select_option("four")
    action("dismiss")
    assert page.evaluate("filters.stay==='all' && results.length===183")
    action("filters")
    stay.select_option("two")
    action("apply")
    assert page.locator("#tripLabel").inner_text() == "2 weeks"
    assert page.evaluate("results.length===86")
    page.locator("#query").fill("The Bund")
    assert page.evaluate("filters.stay==='two' && results.length>0 && results.every(p=>p.two)")
    action("clearSearch")
    assert page.evaluate("filters.stay==='two' && results.length===86")
    action("filters")
    action("clearDraft")
    assert stay.input_value() == "all"
    action("dismiss")
    assert page.evaluate("filters.stay==='two' && results.length===86")
    press('[data-category="F"]')
    assert page.evaluate("results.length>0 && results.every(p=>p.c==='F' && p.two)")
    action("filters")
    stay.select_option("four")
    action("apply")
    before = page.evaluate("results.map(p=>p.i)")
    press("label.priority")
    assert page.locator("#priority").is_checked()
    assert page.evaluate("results.length===4 && results.every(p=>p.c==='F' && p.level==='Essential')")
    assert page.locator("#count").inner_text() == "4 Essentials"
    assert page.locator("#tripLabel").inner_text() == "4 weeks"
    press("#priority")
    assert page.evaluate("results.map(p=>p.i)") == before
    action("sort")
    press('[data-sort="name"]')
    press("#priority")
    action("filters")
    action("clearDraft")
    assert stay.input_value() == "all"
    assert page.locator("#applyFilters").inner_text() == "Show 4 places"
    action("apply")
    assert page.evaluate("""filters.stay==='all' && filters.sort==='name' && filters.priority &&
        filters.category==='F' && results.length===4 && results.every(p=>p.level==='Essential')""")
    action("reset")
    assert page.evaluate("filters.stay==='all' && results.length===183")
    press("#results .open-place")
    assert page.locator("#placeBody h2").inner_text() == "The Bund"
    press("#detail [data-save]")
    action("directions")
    assert page.locator('a[href*="maps.apple.com"]').count()
    assert page.locator('a[href*="uri.amap.com"]').count()
    action("dismiss")
    action("evidence")
    assert page.locator("#sheet .source").count()
    action("dismiss")
    if phone:
        press(".place-tab")
        assert page.locator("#atlas").get_attribute("data-sheet") == "full"
    assert page.locator("#browse").is_hidden()
    press(".nearby .open-place")
    assert page.locator("#placeBody h2").inner_text() != "The Bund"
    action("back")
    page.wait_for_selector('#placeBody h2:text-is("The Bund")')
    action("locate")
    page.wait_for_selector(".marker.active")
    if phone:
        press(".place-tab")
    else:
        action("expand")
    action("back")
    page.wait_for_selector("#results .open-place")
    action("saved")
    assert page.locator(".saved-group .row").count() == 1
    press('[data-saved-city="sh"]')
    assert page.locator("#results .row").count() == 1
    press("#results [data-save]")
    assert page.locator("#results .row").count() == 0
    press("#announce button")
    assert page.locator("#results .row").count() == 1
    action("reset")
    action("menu")
    action("layers")
    press('[data-theme-option="moon"]')
    press('[data-labels="quiet"]')
    action("dismiss")
    assert page.locator("html").get_attribute("data-theme") == "dark"
    if phone:
        press("#mapToggle")
        assert page.locator("#atlas").get_attribute("data-sheet") == "full"
        press("#mapToggle")
    action("menu")
    action("compare")
    page.locator('[data-filter="compareCat"]').select_option("E")
    press('[data-jump="os"][data-cut="four"]')
    assert page.evaluate("code==='os' && results.length && results.every(p=>p.c==='E' && p.four)")
    action("menu")
    action("compare")
    press('[data-jump="sz"][data-cut="ess"]')
    assert page.evaluate("code==='sz' && filters.priority && filters.stay==='all' && results.length===16")
    assert page.locator("#priority").is_checked()
    press('[data-category="R"]')
    assert page.locator("#results .row").count() == 0
    action("clearPriority")
    assert page.evaluate("!filters.priority && results.length && results.every(p=>p.c==='R')")
    print("Checked", "phone" if phone else "desktop", "navigation, filters, details and saved places.")


def check_globe(page, phone, data):
    def press(selector):
        target = page.locator(selector)
        if phone:
            target.tap()
        else:
            target.click()

    opener = "#mobileHeader .m-city" if phone else "#cityButton"
    page.evaluate("chooseCity('sh'); setPriority(true)")
    prior = page.evaluate("results.map(p=>p.i)")
    press(opener)
    assert page.locator(".city-row").count() == len(data["cities"])
    assert page.locator(".city-row[aria-current]").get_attribute("data-city") == "sh"
    assert page.locator(".world-pin[aria-current]").get_attribute("data-pin-city") == "sh"
    assert page.evaluate("$('map').inert && $('panel').inert")
    # Names are direct targets even where the dots physically overlap.
    page.wait_for_function("""() => Object.keys(cities).every(id => {
        const pin = document.querySelector('[data-pin-city="' + id + '"]');
        const r = pin.querySelector('span').getBoundingClientRect();
        return r.width && document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===pin;
    })""")
    if "pa" in data["cities"]:
        check_globe_coordinates(page, data)
        check_globe_motion(page, press)
    check_city_list(page, press, data, phone)
    if phone:
        press("#worldGrip")
        assert page.locator("#worldGrip").get_attribute("aria-expanded") == "true"
        press("#worldGrip")
        assert page.evaluate("cityPicker.active() && !document.getElementById('planet').inert")
    else:
        pin = page.locator('[data-pin-city="sh"] i')
        before = pin.bounding_box()["x"]
        for gesture in ("drag", "double click"):
            if gesture == "drag":
                page.mouse.move(1020, 580)
                page.mouse.down()
                page.mouse.move(910, 580, steps=5)
                page.mouse.up()
            else:
                page.mouse.dblclick(1030, 530)
            page.wait_for_function("""x => {
                const r = document.querySelector('[data-pin-city="sh"] i').getBoundingClientRect();
                return r.width > 0 && Math.abs(r.x - x) > 15;
            }""", arg=before)
            press("#worldFit")
            page.wait_for_function("""x => Math.abs(document.querySelector('[data-pin-city="sh"] i')
                .getBoundingClientRect().x - x) < 1""", arg=before)
    press('[data-pin-city="sh"] span')
    assert page.evaluate("!cityPicker.active() && filters.priority && !$('map').inert")
    assert page.evaluate("results.map(p=>p.i)") == prior
    press(opener)
    # A direct coordinate tap can land on either of two superimposed dots.
    point = page.locator('[data-pin-city="ky"] i').bounding_box()
    pointer = page.touchscreen.tap if phone else page.mouse.click
    pointer(point["x"] + point["width"] / 2, point["y"] + point["height"] / 2)
    assert page.locator('.city-choices [data-city="os"]').is_visible()
    press('.city-choices [data-city="ky"]')
    assert page.evaluate("code==='ky' && !cityPicker.active() && !filters.priority")
    press(opener)
    assert page.locator('.country[aria-label="Japan"] button').first.get_attribute("data-city") == "ky"
    page.locator("#cityQuery").fill("No such city")
    page.wait_for_selector("#noCities")
    press("#worldClear")
    page.locator("#cityQuery").fill("京都")
    assert page.locator(".city-row:visible").get_attribute("data-city") == "ky"
    page.locator("#cityQuery").fill("東京")
    assert page.locator(".city-row:visible").count() == 1
    page.keyboard.press("Enter")
    assert page.evaluate("code==='ty' && !cityPicker.active()")
    if "cp" in data["cities"]:
        press(opener)
        press('[data-pin-city="pa"] span')
        assert page.evaluate("code==='pa' && !cityPicker.active()")
        press(opener)
        press('[data-pin-city="am"] span')
        assert page.evaluate("code==='am' && !cityPicker.active()")
        press(opener)
        for term, key in [("København", "cp"), ("Kobenhavn", "cp"), ("Roma", "rm"),
                          ("Zürich", "zh"), ("Zuerich", "zh")]:
            page.locator("#cityQuery").fill(term)
            assert page.locator(".city-row:visible").get_attribute("data-city") == key
        page.keyboard.press("Enter")
        assert page.evaluate("code==='zh' && !cityPicker.active()")
    press(opener)
    press("#worldClose")
    assert page.evaluate("!cityPicker.active() && !$('panel').inert")
    print("Checked globe targets, countries, region filters, comparisons and switching cities.")


def check_globe_coordinates(page, data):
    # At zoom 1 the projection is orthographic. Compute it independently
    # from the map centers, including pairs separated by less than a pixel.
    points = {k: c["center"][:2] for k, c in data["cities"].items()}
    latitudes, longitudes = zip(*points.values())
    middle = (min(latitudes) + max(latitudes)) / 2
    lat = math.radians((middle + sum(latitudes) / len(latitudes)) / 2)
    lon = math.radians((min(longitudes) + max(longitudes)) / 2)
    cx, cy, diameter = page.evaluate("""['--cx','--cy','--diameter'].map(name =>
        parseFloat(getComputedStyle($('planet')).getPropertyValue(name)))""")
    centers = page.evaluate("""() => Object.fromEntries($$('.world-pin').map(pin => {
        const r = pin.querySelector('i').getBoundingClientRect();
        return [pin.dataset.pinCity, [r.x + r.width/2, r.y + r.height/2]];
    }))""")
    for key, (y, x) in points.items():
        delta, phi = math.radians(x) - lon, math.radians(y)
        dx = math.cos(phi) * math.sin(delta)
        dy = math.cos(phi) * math.cos(delta) * math.sin(lat) - math.sin(phi) * math.cos(lat)
        expected = (cx + dx * diameter / 2, cy + dy * diameter / 2)
        assert math.dist(centers[key], expected) < 0.1, (key, centers[key], expected)


def check_globe_motion(page, press):
    # A one-pixel drag used to flip names from one side of a dot to the other.
    # Measure their movement relative to the dots, including densely packed cities.
    def positions():
        return page.evaluate("""() => new Promise(resolve => requestAnimationFrame(() => {
            const pins = $$('.world-pin:not([hidden]):not(.dot-only)');
            resolve(Object.fromEntries(pins.map(pin => {
                const dot = pin.querySelector('i').getBoundingClientRect();
                const name = pin.querySelector('span').getBoundingClientRect();
                return [pin.dataset.pinCity, [dot.x, name.x - dot.x, name.y - dot.y]];
            })));
        }))""")

    x, y = page.evaluate("""['--cx','--cy'].map(name =>
        parseFloat(getComputedStyle($('planet')).getPropertyValue(name)))""")
    first = previous = positions()
    page.mouse.move(x, y)
    page.mouse.down()
    try:
        for dx in range(5, 21):
            page.mouse.move(x + dx, y)
            if dx == 20:
                # Hold the last pixel through the settle timer. A label
                # must not jump to the other side before we let go.
                page.wait_for_timeout(175)
            current = positions()
            assert len(current) >= len(first) - 3
            for key in previous.keys() & current.keys():
                shift = math.dist(previous[key][1:], current[key][1:])
                assert shift < 8, (key, dx, shift)
            previous = current
        assert abs(previous["sh"][0] - first["sh"][0]) > 4
    finally:
        page.mouse.up()
    press("#worldFit")


def check_city_list(page, press, data, phone):
    cities = data["cities"]
    rows = page.locator(".city-row:visible")
    query = page.locator("#cityQuery")
    counts = page.evaluate("""() => Object.fromEntries($$('.city-row').map(r => [
        r.dataset.city, r.querySelector('small').textContent
    ]))""")
    for key, city in cities.items():
        places = city["rows"]
        essentials = sum(p["level"] == "Essential" for p in places)
        assert counts[key] == f"{len(places)} places·{essentials} Essentials"
    assert page.locator(".country h3").all_text_contents() == ["China", "Japan"]
    assert page.locator(".country .city-row").count() == len(cities)
    assert page.locator('[data-city="sg"] .city-country').count() == 0

    def check_visible(keys):
        assert set(rows.evaluate_all("rs => rs.map(r => r.dataset.city)")) == keys
        assert page.locator("#citiesCount").inner_text() == ("1 city" if len(keys) == 1 else f"{len(keys)} cities")
        assert page.locator("#worldCount button").is_enabled() == (len(keys) > 1)
        assert page.evaluate("""$$('.country:not([hidden])').every(group =>
            group.querySelector('.city-row:not([hidden])'))""")
        page.wait_for_function("""ids => {
            const pins = $$('.world-pin:not([hidden])');
            return pins.length === ids.length && pins.every(p => ids.includes(p.dataset.pinCity));
        }""", arg=list(keys))

    check_visible(set(cities))
    if "pa" in cities:
        europe = {"cp", "pa", "rm", "am", "bc", "zh", "lo"}
        assert page.locator('[data-city="pa"] .city-country').inner_text() == "France"
        press('[data-region="Europe"]')
        check_visible(europe)
        query.fill("Japan")
        check_visible(set())
        assert page.locator("#noCities").is_visible()
        press("#worldClear")
        check_visible(europe)
        query.fill("UK")
        check_visible({"lo"})
        press('[data-region="Asia"]')
        assert query.input_value() == ""
        check_visible(set(cities) - europe)
    query.fill("中国")
    check_visible({"sh", "bj", "gz", "hk", "sz"} & set(cities))
    for name in ("日本", "Japan"):
        query.fill(name)
        check_visible({"ky", "os", "ty"})
    query.press("Enter")
    if phone:
        assert page.locator("#worldGrip").get_attribute("aria-expanded") == "false"
    else:
        assert page.evaluate("document.activeElement.dataset.city") == "ky"
    press("#worldCount button")
    compared = page.locator("#sheet tbody th")
    assert compared.all_text_contents() == ["Kyoto", "Osaka", "Tokyo"]
    page.locator('[data-filter="compareCat"]').select_option("S")
    press('[data-compare="changes"]')
    assert compared.all_text_contents() == ["Kyoto", "Osaka", "Tokyo"]
    press('#modal [data-act="dismiss"]')
    assert query.input_value() == "Japan"
    press('[data-region=""]')
    check_visible(set(cities))


def tap_empty_map(page, phone):
    """Find an exposed patch clear of labels, markers and walk hit targets."""
    point = page.evaluate("""() => {
        const box=viewBox();
        for(let y=box.t+36; y<box.b-28; y+=29) {
            for(let x=box.l+36; x<box.r-28; x+=29) {
                if (document.elementFromPoint(x,y)===canvas && !namedPlace(x,y) &&
                    !walkUI.cursor(x,y,22)) return [x,y];
            }
        }
    }""")
    assert point, "No empty map space exposed"
    tap = page.touchscreen.tap if phone else page.mouse.click
    tap(*point)


def check_map(page, phone):
    page.evaluate("chooseCity('sh')")
    check_markers(page)
    def camera():
        page.wait_for_function("!mapFrame")
        return page.evaluate("[viewState(), screenXY(city.rows[0].xy)]")

    # Opening or resizing the floating panel must not move the map under it.
    start = camera()
    if phone:
        page.locator('#grab').tap()
        assert page.evaluate("root.dataset.sheet === 'full'")
        assert camera() == start
        page.locator('#grab').tap()
    else:
        page.locator('#fullMap').click()
        assert camera() == start
        page.locator('#showPanel').click()
    assert camera() == start
    page.wait_for_function("!mapFrame && markers.some(m => m.label)")
    assert page.evaluate("""() => {
        const icons = markers.filter(m => !m.dot);
        return icons.length > 1 && icons.filter(m => m.label).length >= icons.length / 3;
    }"""), "Isolated icons should have names"
    tap = page.touchscreen.tap if phone else page.mouse.click
    # A green street crosses The Bund's name. Tap through the text to
    # the actual line and make sure the place never opens instead.
    page.wait_for_selector('#walkButton[aria-pressed=true][aria-busy=false]')
    crossing = page.evaluate("""() => {
        const {x,y,w,h} = markers.find(m => m.place.rank === 1).label;
        for (let dy = 0; dy < h/2; dy++)
            for (let dx = -w/2+2; dx < w/2-2; dx++)
                for (const sign of [-1,1]) {
                    const a = Math.round(x+dx), b = Math.round(y+sign*dy);
                    if (walkUI.cursor(a,b,1) === 'pointer') return [a,b];
                }
    }""")
    assert crossing, "No street under the top place label"
    tap(*crossing)
    page.wait_for_selector('#walkPanel')
    assert page.evaluate("walkUI.active() && !selected && !dialog.open")
    assert camera() == start
    tap_empty_map(page, phone)
    page.wait_for_function("!walkUI.active() && !mapFrame")
    assert camera() == start
    icon = page.evaluate("""() => {
        const m = markers.find(m => !m.dot && m.label);
        return {x:m.x, y:m.y, id:m.place.i};
    }""")
    tap(icon["x"], icon["y"])
    page.wait_for_function("id => selected?.i === id", arg=icon["id"])
    assert page.locator('#detail [data-act=close]').get_attribute('aria-label') == 'Close place'
    assert page.locator('#browse').is_hidden()
    assert camera() == start
    page.wait_for_selector(".marker.active")
    page.go_back()
    page.wait_for_function("!selected && code==='sh'")
    assert page.locator('#browse').is_visible()
    assert camera() == start
    # A name above blank map space should clear the selection, even
    # where an invisible edge of a neighboring pin's button overlaps it.
    tap(icon["x"], icon["y"])
    page.wait_for_function("id => selected?.i === id && !mapFrame", arg=icon["id"])
    blank = page.evaluate("""() => {
        for (const {label} of markers) {
            if (!label) continue;
            const {x,y,w,h} = label;
            for (let a = Math.ceil(x-w/2+2); a < x+w/2-2; a++)
                for (let b = Math.ceil(y-h/2+2); b < y+h/2-2; b++)
                    if (document.elementFromPoint(a,b)?.closest('.marker') && !walkUI.cursor(a,b,16))
                        return [a,b];
        }
    }""")
    assert blank, "No name over a pin's transparent padding"
    if not phone:
        page.mouse.move(*blank)
        assert page.evaluate("([x,y])=>getComputedStyle(document.elementFromPoint(x,y)).cursor", blank) == 'grab'
    tap(*blank)
    page.wait_for_function("!beforeDetail && !walkUI.active() && !mapFrame")
    assert camera() == start
    # Two dots with distinct, overlapping centers should offer both places,
    # starting with the one tapped, regardless of which button is on top.
    group = page.evaluate("""() => {
        const dots = markers.filter(m => m.dot);
        const m = dots.find(p => {
            const near = dots.filter(q => q !== p && distance(p,q) < 8);
            return near.length && near.every(q => distance(p,q) > 3) &&
                document.elementFromPoint(p.x,p.y)?.closest('.marker');
        });
        const diameter = m.el.querySelector('.drop').getBoundingClientRect().width;
        const choices = dots.filter(q => distance(m,q) < diameter).sort((a,b) => distance(m,a)-distance(m,b));
        return {x:m.x,y:m.y,ids:choices.map(q=>q.place.i)};
    }""")
    tap(group["x"], group["y"])
    page.wait_for_selector("#placeChoices")
    assert page.evaluate("!dialog.open && !selected && $('browse').hidden")
    assert camera() == start
    choices = page.locator("#placeChoices [data-open]")
    assert choices.evaluate_all("els => els.map(el => el.dataset.open)") == group["ids"]
    if not phone:
        choices.nth(1).hover()
        page.wait_for_function("""id => !mapFrame && markers.some(m =>
            m.place.i === id && m.el.classList.contains('over'))""", arg=group["ids"][1])
        assert camera() == start
    choices.first.tap() if phone else choices.first.click()
    page.wait_for_function("id => selected?.i === id", arg=group["ids"][0])
    assert page.locator('#detail [data-act=back]').get_attribute('aria-label') == 'Back to places here'
    assert camera() == start
    page.go_back()
    page.wait_for_selector("#placeChoices")
    assert choices.evaluate_all("els => els.map(el => el.dataset.open)") == group["ids"]
    close = page.locator('#detail [data-act="close"]')
    assert close.get_attribute('aria-label') == 'Close places here'
    close.tap() if phone else close.click()
    page.wait_for_selector("#browse")
    assert camera() == start
    # Blank space clears the selection instead of re-opening the shared list.
    tap(group["x"], group["y"])
    choices.first.tap() if phone else choices.first.click()
    page.wait_for_selector("#placeBody")
    tap_empty_map(page, phone)
    page.wait_for_selector("#browse")
    assert page.locator("#placeChoices").count() == 0 and camera() == start
    # Fit the entire city, including on phones where central neighborhoods
    # can have dozens of places within the width of a single icon.
    page.locator('[data-act="fit"]').click()
    check_markers(page)
    assert page.evaluate("markers.length === city.rows.length")
    page.evaluate("chooseCity('sh'); setCategory('S')")
    check_markers(page)
    start = camera()
    for dot in (True, False):
        pin = page.evaluate("""dot => {
            const m = markers.find(m => !!m.dot === dot &&
                markers.every(q => q === m || distance(m,q) > 13) &&
                document.elementFromPoint(m.x,m.y)?.closest('.marker') === m.el);
            return {x:m.x, y:m.y, id:m.place.i};
        }""", dot)
        tap(pin["x"], pin["y"])
        page.wait_for_function("id => selected?.i === id && !mapFrame", arg=pin["id"])
        page.wait_for_selector('.marker.active .drop svg')
        assert camera() == start
        assert page.evaluate("""({x,y}) => document.elementFromPoint(x,y)?.closest('.marker')
            ?.classList.contains('active')""", pin)
        assert close.is_visible()
        if dot:
            close.tap() if phone else close.click()
        else:
            tap_empty_map(page, phone)
        page.wait_for_function("!selected && filters.category === 'S'")
        assert camera() == start
    # Two restaurants at the same pin must both be reachable at full zoom.
    shared = page.evaluate("""() => {
        setCategory('F');
        const p = results.find(a => results.some(b => a !== b && a.x === b.x && a.y === b.y));
        animateTo(centeredView(p.xy,V.max), false);
        return {...screenXY(p.xy), ids:results.filter(q => q.x === p.x && q.y === p.y).map(q => q.i)};
    }""")
    check_markers(page)
    tap(shared["x"], shared["y"])
    page.wait_for_selector("#placeChoices")
    options = page.locator("#placeChoices [data-open]").evaluate_all("els => els.map(el => el.dataset.open)")
    assert set(shared["ids"]) <= set(options)
    page.keyboard.press("Escape")
    assert page.locator("#browse").is_visible()
    # A user can pan and zoom after opening a card. Closing it must leave
    # the new view intact, including when it came from the expanded map.
    page.evaluate("""() => {
        chooseCity('sh');
        if (mobile.matches) setSheet('peek'); else setCollapsed(true);
    }""")
    start = camera()
    edge = page.evaluate("""() => {
        const m = markers.filter(m => markers.every(q => q === m || distance(m,q) > 13) &&
            document.elementFromPoint(m.x,m.y)?.closest('.marker') === m.el)
            .sort((a,b) => mobile.matches ? b.y-a.y : b.x-a.x)[0];
        return {x:m.x, y:m.y, id:m.place.i};
    }""")
    tap(edge["x"], edge["y"])
    page.wait_for_function("id=>selected?.i===id", arg=edge["id"])
    assert camera() == start
    assert page.evaluate("""({x,y}) => document.elementFromPoint(x,y)?.closest('.marker')
        ?.classList.contains('active')""", edge)
    page.evaluate("zoomBy(1.5); animateTo({...viewState(),x:V.x+0.15},false)")
    moved = camera()
    assert moved != start
    page.go_back()
    page.wait_for_function("!selected")
    assert camera() == moved
    print("Checked stationary map, panel controls, labels, icons, single and overlapping dots and Back.")


def check_position(page):
    # Never ask the test machine for a real location.
    page.evaluate("""() => {
        chooseCity('sh');
        window.readings = 0;
        Object.defineProperty(navigator, 'geolocation', {configurable:true, value:{
            getCurrentPosition(allow, deny) {
                if(++window.readings===1) deny({code:1});
                else allow({coords:{latitude:31.2403, longitude:121.486, accuracy:50}});
            }
        }});
    }""")
    page.locator('#brandLine [data-act="menu"]').click()
    page.locator('#sheet [data-act="position"]').click()
    assert page.evaluate("window.readings===0 && !userPoint")
    page.locator('[data-act="myLocation"]').click()
    page.wait_for_function("activeModal==='positionError'")
    page.locator('[data-act="useCenter"]').click()
    assert page.evaluate("filters.sort==='near' && !userPoint")
    page.locator('#brandLine [data-act="menu"]').click()
    page.locator('#sheet [data-act="position"]').click()
    page.locator('[data-act="myLocation"]').click()
    assert page.evaluate("!!userPoint && filters.sort==='me' && results[0].n==='The Bund'")
    page.evaluate("chooseCity('tw')")
    assert page.evaluate("!userPoint")
    print("Checked simulated location, denial and clearing on city change.")


def check_files(page, data):
    def export(action):
        with page.expect_download() as outcome:
            page.locator(f'[data-act="{action}"]:visible').click()
        downloaded = outcome.value
        text = Path(downloaded.path()).read_text(encoding="utf-8-sig")
        downloaded.delete()
        return text

    page.locator('#brandLine [data-act="menu"]').click()
    page.locator('[data-act="export"]').click()
    reader = csv.DictReader(io.StringIO(export("exportAll")))
    assert [row["Visit ID"] for row in reader] == [
        p["i"] for c in data["cities"].values() for p in c["rows"]]
    page.locator('#brandLine [data-act="saved"]').click()
    page.locator('[data-act="backup"]').click()
    saved = json.loads(export("backupFile"))
    assert saved["visits"] == [data["cities"]["sh"]["rows"][0]["i"]]
    saved["visits"].extend([data["cities"]["ty"]["rows"][0]["i"], "nonexistent"])
    page.locator("#importSaved").set_input_files(dict(
        name="backup.json", mimeType="application/json", buffer=json.dumps(saved).encode()))
    page.wait_for_function("saved.size===2")
    assert page.evaluate("JSON.parse(localStorage.getItem(storageKey)).length") == 2
    print("Checked complete CSV and saved-place export and import.")


def check_other_walks(page, editions, press, track):
    """Switch editions without reloading. Exercise an actual line in each."""
    for key, (count, uid, title) in editions.items():
        if key == "sh":
            continue
        page.evaluate("key=>chooseCity(key)", key)
        assert page.locator("#walkButton").get_attribute("aria-pressed") == "true", key
        press("#walkKey [data-walk=browse]")
        page.wait_for_selector("#walkList .walk-card", timeout=25000)
        assert page.locator("#walkList .walk-card").count() == count, key
        page.fill("#walkQuery", title)
        press("show:" + uid)
        assert page.locator(".walk-intro h3").inner_text() == title
        assert page.url.endswith(f"#{key}/walks/{uid}")
        assert page.locator(".walk-sequence .walk-leg").count() >= 2
        assert page.locator('[data-walk="save"]').get_attribute("aria-pressed") == "false"
        press("save")
        assert page.evaluate("k=>JSON.parse(localStorage['atlas.walks.'+k+'.1']).walks", key) == [uid]
        original = track()
        press("custom")
        page.wait_for_selector(".plan-summary")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.locator("#walkScroll").evaluate("e=>e.scrollWidth<=e.clientWidth+1"), key
        labels = page.locator(".plan-compare small").all_inner_texts()
        assert len(set(labels)) == len(labels), (key, labels)
        assert track() == original, key
        press("reverse")
        assert track() == original[::-1], key
    # Three distinct options used to have the same Nathan Road label.
    page.evaluate("chooseCity('hk')")
    press("#walkKey [data-walk=browse]")
    press("start")
    for i, name in enumerate(("Star Ferry", "Kai Kai Dessert, Jordan")):
        press(f"pick:{i}")
        page.fill("#walkFind", name)
        press("choose:0")
    tags = page.locator(".plan-compare small")
    labels = tags.all_inner_texts()
    assert len(set(labels)) == len(labels) == 4 and labels[-1] == "Direct", labels
    for i, label in enumerate(labels):
        press(f"option:{i}")
        assert tags.all_inner_texts() == labels
        assert page.locator(f'[data-walk="option:{i}"]').get_attribute("aria-label").startswith(label + ",")
    # Simulate an incoming link. The wrong city may have a walk with the
    # same id, so both the title and the city-specific save must match.
    key = "bj"
    _, uid, title = editions[key]
    page.evaluate("h=>{location.hash=h}", f"{key}/walks/{uid}")
    page.wait_for_selector(".walk-intro", timeout=25000)
    assert page.locator(".walk-intro h3").inner_text() == title
    assert page.locator('[data-walk="save"]').get_attribute("aria-pressed") == "true"
    page.evaluate("()=>{location.hash='pa'}")
    page.wait_for_selector("#walkPanel", state="hidden")
    assert page.locator("#walkButton").is_hidden()
    print("Checked city switches, saves, deep links and exact exported lines for every walk book.")
    # An unavailable approach should never be offered on a card or
    # under Directions. The moat has its own start outside the palace.
    page.evaluate("openPlace('bj-c10558681')")  # Simatai has no mapped approach.
    assert not page.locator("#placeBody .walk-link").count()
    press("#placeBody [data-act=directions]")
    assert not page.locator("#sheet .walk-link").count()
    page.evaluate("openPlace('bj-c75595')")
    assert page.locator("#placeBody .walk-link").inner_text() == "Walk the palace moat"
    press("#placeBody [data-act=directions]")
    press('#sheet [data-walk="show:moat"]')
    page.wait_for_selector(".walk-intro", timeout=25000)
    assert page.url.endswith("#bj/walks/moat")
    assert page.locator(".walk-head [data-walk=back]").get_attribute("aria-label") == "Back to place"
    press("back")
    page.wait_for_selector("#walkPanel", state="hidden")
    assert page.url.endswith("#bj-c75595") and page.evaluate("selected.i") == "bj-c75595"
    page.evaluate("openPlace('bj-c10524276')")
    assert page.locator("#placeBody .walk-link").inner_text() == "Plan a walk here"
    press("#placeBody [data-act=directions]")
    press('#sheet [data-walk="destination:bj-c10524276"]')
    page.wait_for_selector('[data-walk="pick:1"]')
    assert "Panjiayuan" in page.locator(".plan-inputs").inner_text()
    # A nearby walk may start on the far side of a gate or use a
    # different entrance. Don't hide it behind the timed suggestions.
    for place_id, walk_id in (("bj-c75596", "badaling-north"), ("tw-w950", "wildlife"),
                              ("sh-c18087223", "daning"), ("sh-c91536", "guyi")):
        page.evaluate("key=>chooseCity(key)", place_id[:2])
        page.evaluate("id=>openPlace(id,{sheet:'full'})", place_id)
        press(f'#placeBody [data-walk="destination:{place_id}"]')
        button = f'#planAnswer [data-walk="show:{walk_id}"]'
        page.wait_for_selector(button, timeout=25000)
        assert "Nearby · starts at" in page.locator("#planAnswer").inner_text()
        assert not page.locator(f'.walk-ideas [data-walk="show:{walk_id}"]').count()
        if walk_id == "badaling-north":
            assert page.locator('.walk-ideas [data-walk^="idea:"]').count()
        press(button)
        page.wait_for_selector(".walk-intro")
        assert page.url.endswith(f"#{place_id[:2]}/walks/{walk_id}")
    print("Checked alternate entrances, walks beyond gates, unavailable stops and planning to a place.")


def check_published_walks(browser, errors, editions):
    """Exercise the Pages loader with local responses under a project path."""
    template = (APP.parent / "index.html").read_text()
    sections = {key: re.sub(r"{% include_relative (app/[^ ]+) %}",
                            lambda hit: (APP.parent / hit[1]).read_text(), content.strip())
                for key, content in re.findall(r"{%- capture (\w+) -%}(.*?){%- endcapture -%}", template, re.S)}
    html = sections["shell"].replace("<!--CSS-->", sections["styles"]).replace("<!--CLIENT-->", sections["client"])
    html = html.replace("<!--DATA-->", "").replace("<!--WALKS-->", "")
    root = "https://atlas.invalid/atlas-project/"
    context = browser.new_context(offline=True, reduced_motion="reduce")
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.set_default_timeout(25000)
    files, late = [], []

    def serve(route):
        url = route.request.url
        if url == root:
            route.fulfill(body=html, content_type="text/html")
            return
        if url == root + "data/inter.woff2":
            route.fulfill(path=APP.parent / "data/inter.woff2", content_type="font/woff2")
            return
        match = re.fullmatch(re.escape(root) + r"data/(atlas|walks-[a-z]{2})\.bin\?v=[a-f0-9]{16}", url)
        if not match:
            errors.append(url)
            route.abort()
            return
        name = match[1]
        files.append(name)
        if name == "walks-hk" and files.count(name) == 1:
            # Valid JSON and wrong digest must never render as the current city.
            raw = gzip.decompress((APP.parent / "data/walks-hk.bin").read_bytes())
            route.fulfill(body=gzip.compress(raw + b" ", compresslevel=1))
        elif name in ("walks-bk", "walks-gz"):
            late.append(route)
        else:
            route.fulfill(path=APP.parent / "data" / (name + ".bin"))

    page.route("**/*", serve)
    page.goto(root + "#pa")
    page.wait_for_selector("#results .open-place")
    assert files == ["atlas"]
    assert page.locator("#walkButton").is_hidden()
    with page.expect_request(lambda r: "walks-bk.bin" in r.url):
        page.evaluate("()=>{location.hash='bk/walks'}")
    page.wait_for_selector('#walkPanel [role=status]')
    page.evaluate("()=>{location.hash='hk/walks'}")
    page.wait_for_selector('#walkPanel [role=alert]')
    assert not page.locator("#walkList").count()
    page.locator('[data-walk="retry"]').click()
    page.wait_for_selector("#walkList .walk-card")
    assert len(late) == 1
    with page.expect_event("requestfinished", predicate=lambda r: "walks-bk.bin" in r.url):
        late.pop().fulfill(path=APP.parent / "data/walks-bk.bin")
    _, uid, title = editions["hk"]
    page.locator(f'[data-walk="show:{uid}"]').click()
    assert page.locator(".walk-intro h3").inner_text() == title
    assert page.url.endswith("#hk/walks/" + uid)
    page.evaluate("()=>{location.hash='pa'}")
    page.wait_for_selector("#walkPanel", state="hidden")
    page.evaluate("()=>{location.hash='hk/walks'}")
    page.wait_for_selector("#walkList .walk-card")
    assert files == ["atlas", "walks-bk", "walks-hk", "walks-hk"], files
    # Switching off while the street layer is downloading is final, even
    # though the response can be reused on the next deliberate toggle.
    with page.expect_request(lambda r: "walks-gz.bin" in r.url):
        page.evaluate("()=>{location.hash='gz'}")
    page.wait_for_selector('#atlas[data-city=gz] #walkButton[aria-pressed=true][aria-busy=true]')
    page.locator("#walkButton").click()
    with page.expect_event("requestfinished", predicate=lambda r: "walks-gz.bin" in r.url):
        late.pop().fulfill(path=APP.parent / "data/walks-gz.bin")
    assert page.locator("#walkStreets").is_hidden() and page.locator("#walkKey").is_hidden()
    page.locator("#walkButton").click()
    page.wait_for_selector("#walkStreets")
    assert files.count("walks-gz") == 1
    assert page.locator("#walkPanel").is_hidden() and page.locator("#results").is_visible()
    context.close()
    print("Checked automatic city downloads, a late response, the checksum, retry and cache reuse.")


def check_walk_overlay(page, phone, press, track):
    def frame():
        page.evaluate("new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(1))))")

    def snapshot():
        frame()
        return page.evaluate("""[viewState(),filters,$('results').scrollTop,root.dataset.sheet,
            markers.map(m=>[m.place.i,m.x,m.y,m.dot,m.label])]""")

    def street(lat, lon, grade, direct=None):
        # Pan to a known stretch without opening the walk UI or choosing a
        # route programmatically. Use the real touch and pointer handlers.
        page.evaluate("p=>animateTo(centeredView(project(...p),560),false)", [lat, lon])
        frame()
        x, y = page.evaluate("[viewBox().cx,viewBox().cy]")
        assert page.evaluate("([x,y])=>walkUI.cursor(x,y)", [x,y]) == "pointer"
        # Confirm that the visual stroke agrees with both the key and
        # the hit target, including the padded bitmap's translation.
        assert page.evaluate("""([x,y,grade])=>{
            const layer=$('walkStreets'), rect=layer.getBoundingClientRect();
            const pixel=layer.getContext('2d').getImageData(
              (x-rect.left)*layer.width/rect.width,(y-rect.top)*layer.height/rect.height,1,1).data;
            const hex=getComputedStyle(root).getPropertyValue('--'+grade).trim();
            return pixel[3]===255 && pixel.slice(0,3).every((v,i)=>
              Math.abs(v-parseInt(hex.slice(1+2*i,3+2*i),16))<3);
        }""", [x,y,grade])
        camera = page.evaluate("viewState()")
        if phone:
            page.touchscreen.tap(x, y)
        else:
            page.mouse.click(x, y)
        page.wait_for_selector(".walk-actions" if direct else ".street-intro")
        frame()
        assert camera == page.evaluate("viewState()")
        if direct:
            assert page.url.endswith("#sh/walks/" + direct)
        # The tap itself should be covered by the yellow path, with no
        # hollow green marker obscuring the selected line.
        assert page.evaluate("""([x,y])=>{
            const [r,g,b,a]=ctx.getImageData(x*V.ratio,y*V.ratio,1,1).data;
            return a===255 && r>240 && g>185 && g<r && b<90;
        }""", [x,y]), (lat,lon)
        assert page.locator("#walkStreets").evaluate("e=>Number(e.style.opacity)<0.5")

    def pin():
        x,y,uid = page.evaluate("""() => {
            const p=markers.find(m=>!m.selected && markers.every(q => q === m || distance(m,q) > 13) &&
              document.elementFromPoint(m.x,m.y)?.closest('.marker') === m.el);
            return [p.x,p.y,p.place.i];
        }""")
        if phone:
            page.touchscreen.tap(x,y)
        else:
            page.mouse.click(x,y)
        return uid

    page.wait_for_selector('#walkButton[aria-pressed=true][aria-busy=false]', timeout=25000)
    assert page.locator("#walkPanel").is_hidden() and page.locator("#walkKey").is_visible()
    page.evaluate("$('results').scrollTop=92")
    before = snapshot()
    press("#walkButton")
    assert before == snapshot() and not page.evaluate("walkUI.enabled()")
    press("#walkButton")
    assert before == snapshot(), "The walking layer moved or obscured the user's places"
    uid = pin()
    assert page.evaluate("selected.i") == uid and page.evaluate("walkUI.enabled()")
    assert page.locator("#walkButton").is_visible()
    assert page.evaluate("viewState()") == before[0]
    press("#detail [data-act=close]")
    page.wait_for_selector("#walkKey")
    press('[data-category=F]')
    assert page.evaluate("results.length && results.every(p=>p.c==='F')")
    assert page.evaluate("viewState()") == before[0]
    # The shared block is walked in both directions by three routes.
    street(31.20742, 121.434215, "exceptional")
    assert page.locator(".street-intro h3").inner_text() == "Wukang Road"
    assert page.locator(".walk-grade").inner_text() == "Exceptional"
    actions = page.locator("#walkList .street-walk").evaluate_all("rows=>rows.map(e=>e.dataset.walk)")
    assert set(actions) == {"show:garden","show:anfu","show:hunan"} and len(actions)==3
    current = page.locator('.street-walk[aria-current=true]')
    assert current.get_attribute("data-walk") == "show:garden"
    assert page.locator("#walkList .walk-mini").evaluate_all("""icons=>{
        const rgb=key=>{
            const hex=getComputedStyle(root).getPropertyValue('--'+key).trim();
            return 'rgb('+[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)).join(', ')+')';
        };
        return icons.length===3 && icons.every(el=>{
            const chosen=el.closest('[aria-current=true]');
            return getComputedStyle(el).backgroundColor===rgb(chosen?'route-tint':'walk-tint') &&
                getComputedStyle(el.querySelector('path')).stroke===rgb(chosen?'route-edge':'walk-ink');
        });
    }""")
    assert page.locator("#walkList .street-why").count() == 3
    position = page.evaluate("viewState()")
    press("show:anfu")
    assert page.url.endswith("#sh/walks/anfu") and page.locator(".walk-intro").is_visible()
    frame()
    assert page.evaluate("viewState()") == position
    assert page.evaluate("filters.category==='F'")
    press('[data-category=F]')
    frame()
    assert page.evaluate("!filters.category && walkUI.active() && markers.length>0")
    assert page.locator(".walk-intro").is_visible()
    press("fit")
    frame()
    assert page.evaluate("viewState()") != position, "Show route should still fit the walk"
    # Places share the walk's panel. Looking at a second pin should
    # replace the first place, leaving one Back step to this exact walk.
    page.evaluate("$('walkScroll').scrollTop=112")
    walk = page.evaluate("[viewState(),root.dataset.sheet,$('walkScroll').scrollTop]")
    assert walk[2] > 0
    first = pin()
    page.wait_for_selector('#detail [aria-label="Back to walk"]')
    assert page.locator('#walkPanel').is_hidden() and page.locator('#placeBody').is_visible()
    assert page.locator('#detail .why').count() and page.locator('#detail [data-act=share]').count()
    assert page.evaluate("!dialog.open && walkUI.active() && selected.i") == first
    assert page.evaluate("viewState()") == walk[0]
    frame()
    assert page.locator("#walkStreets").evaluate("e=>Number(e.style.opacity)<0.5")
    second = pin()
    assert second != first and page.evaluate("selected.i") == second
    assert page.evaluate("viewState()") == walk[0]
    press('#detail [data-act=back]')
    page.wait_for_selector('#walkPanel .walk-intro')
    assert page.url.endswith('#sh/walks/anfu') and page.evaluate("!selected && !beforeDetail")
    assert page.evaluate("[viewState(),root.dataset.sheet,$('walkScroll').scrollTop]") == walk
    # An area filter must follow the camera even when the place list is
    # tucked behind a walk. Pan from the garden streets to the Bund.
    page.evaluate("filters.area=true; updateResults(false)")
    assert not page.evaluate("results.includes(byId.get('sh-c75611'))")
    page.evaluate("animateTo(centeredView(byId.get('sh-c75611').xy,340),false)")
    page.wait_for_function("results.includes(byId.get('sh-c75611')) && results.every(inArea)")
    page.evaluate("filters.area=false; updateResults(false)")
    press("back")
    page.wait_for_selector(".street-intro")
    assert page.evaluate("viewState()") == position
    assert current.get_attribute("data-walk") == "show:anfu"
    press("#walkButton")
    page.wait_for_selector("#walkPanel", state="hidden")
    assert page.locator("#walkKey").is_hidden() and page.locator("#walkPanel").is_hidden()
    assert page.url.endswith("#sh") and page.evaluate("viewState()")==position
    press("#walkButton")
    # West Fuxing belongs to one walk. Open its actual detail in one tap.
    street(31.21253, 121.43831, "exceptional", "garden")
    assert "West Fuxing" in page.locator(".walk-here").inner_text()
    assert not page.locator(".street-walk").count()
    press("close")
    page.wait_for_selector("#walkPanel", state="hidden")
    # Empty space clears the yellow line in one tap, even from a walk
    # chosen from a shared street. The green layer and camera stay put.
    for stretch in [(31.21253, 121.43831, 'exceptional', 'garden'),
                    (31.20742, 121.434215, 'exceptional'),
                    (31.225185, 121.440135, 'worthwhile')]:
        street(*stretch)
        if page.locator('.street-walk').count():
            press('show:anfu')
            frame()
        position = page.evaluate('viewState()')
        tap_empty_map(page, phone)
        page.wait_for_selector('#walkPanel', state='hidden')
        frame()
        assert page.url.endswith('#sh') and page.evaluate('walkUI.enabled() && !walkUI.active()')
        assert page.evaluate("viewState()") == position
        assert page.locator('#walkStreets').evaluate("e=>e.style.opacity==='1'")
    # A new map tap supersedes the whole selection, including a detail
    # opened from shared choices. Neither Close nor browser Back replays it.
    for browser_back in (False, True):
        street(31.20742, 121.434215, "exceptional")
        press("show:anfu")
        assert page.locator(".walk-head [data-walk=back]").get_attribute("aria-label") == "Back to street"
        street(31.225185, 121.440135, "worthwhile")
        street(31.21253, 121.43831, "exceptional", "garden")
        position = page.evaluate("viewState()")
        assert page.locator(".walk-head [data-walk=close]").is_visible()
        assert page.evaluate("history.state.parent==='sh' && history.state.depth===1")
        if browser_back:
            page.go_back()
        else:
            press("close")
        page.wait_for_selector("#walkPanel", state="hidden")
        assert page.url.endswith("#sh") and page.evaluate("walkUI.enabled()")
        assert page.evaluate("viewState()") == position
        assert page.locator("#areaButton").is_visible()
    # Deliberate navigation from the collection still has a useful parent.
    press("#walkKey [data-walk=browse]")
    press("show:garden")
    street(31.225185, 121.440135, "worthwhile")
    assert page.locator(".walk-head [data-walk=back]").get_attribute("aria-label") == "Back to walks"
    press("back")
    page.wait_for_selector("#walkQuery")
    press("show:garden")
    page.evaluate("animateTo(centeredView(project(31.20742,121.434215),390),false)")
    frame()
    position = page.evaluate("viewState()")
    tap_empty_map(page, phone)
    page.wait_for_selector("#walkQuery")
    assert page.evaluate("viewState()") == position
    press("close")
    page.wait_for_selector("#walkPanel", state="hidden")
    assert page.url.endswith("#sh")
    # Huashan Road beside Jing'an Temple is a standalone passage. Don't
    # attach nearby walks that never set foot on this section.
    street(31.225185, 121.440135, "worthwhile")
    assert page.locator(".walk-grade").inner_text() == "Worthwhile"
    assert not page.locator("#walkList .street-walk").count()
    position = page.evaluate("viewState()")
    press("passage")
    assert page.evaluate("viewState()") == position
    assert len(track()) == 4
    press("#walkButton")
    page.wait_for_selector("#walkPanel", state="hidden")
    assert page.url.endswith("#sh") and not page.evaluate("walkUI.enabled()")
    print("Checked default layer, route colors, sequential taps, Close, browser Back, pins and camera.")


def check_walks(page, phone, editions):
    """Drive the same planner on phones and desktop with the network disabled."""
    def press(key):
        target = page.locator(key if key.startswith(("#", "[")) else f'[data-walk="{key}"]')
        target.tap() if phone else target.click()

    def track():
        press("share")
        with page.expect_download() as result:
            press("gpx")
        file = result.value
        doc = ET.parse(file.path())
        file.delete()
        points = [p.attrib for p in doc.findall(".//{*}trkpt")]
        stops = [p.attrib for p in doc.findall(".//{*}wpt")]
        assert points[0] == stops[0] and points[-1] == stops[-1]
        assert all(s in points for s in stops)
        return points

    page.evaluate("chooseCity('pa')")
    assert page.locator('#walkButton').is_hidden()
    page.evaluate("chooseCity('sh')")
    check_walk_overlay(page, phone, press, track)
    press("#walkButton")
    press("#walkKey [data-walk=browse]")
    page.wait_for_selector('#walkList .walk-card')
    assert page.locator('#walkList .walk-card').count() == editions["sh"][0]
    press("filter:loop")
    assert page.locator(".walk-card").count() >= 1
    press("filter:")
    scale = page.evaluate("V.z")
    press("show:garden")
    assert page.url.endswith("#sh/walks/garden")
    assert page.evaluate("V.z") == scale
    press("leg:0")
    assert page.locator('[data-walk="leg:0"]').get_attribute("aria-pressed") == "true"
    original = track()
    press("place:sh-d3276134")
    assert page.locator('#detail [aria-label="Back to walk"]').is_visible()
    assert 'walking' in page.locator('#detail .walk-note').text_content()
    page.go_back()
    page.wait_for_selector('#walkPanel .walk-intro')
    assert page.locator('[data-walk="leg:0"]').get_attribute("aria-pressed") == "true"
    press("place:sh-d3276134")
    press("include:sh-d3276134")
    added = track()
    assert len(added) > len(original)
    it = iter(added)
    assert all(pt in it for pt in original), "Adding a nearby stop lost the chosen walk"
    press("reverse")
    assert track() == added[::-1]
    press("wait:1")
    press("minutes:10")
    assert "10 min at stops" in page.locator("#planAnswer").inner_text()
    press('[data-walk^="original:"]')
    assert track() == added[::-1]
    press("clear")
    press("example")
    for minutes, walking in [(20, 17), (30, 24), (45, 30)]:
        press("time")
        press(f"minutes:{minutes}")
        summary = page.locator("#planAnswer .plan-summary")
        assert summary.locator(".walk-metrics").inner_text().startswith(f"{walking} min")
        if minutes == 30:
            # The short comparison label depends on which alternatives fit.
            # Verify the actual route through Wuyuan and Yongfu in order.
            details = page.locator("#planDetails").inner_text()
            assert details.index("Wukang Road") < details.index("Wuyuan Road") < details.index("Yongfu Road")
        elif minutes == 45:
            assert summary.locator("h3").inner_text() == "The long way via Anfu"
    press("stretch:0")
    assert page.locator('[data-walk="stretch:0"]').get_attribute("aria-pressed") == "true"
    press('[data-act=fit]')
    assert page.locator('[data-walk="stretch:0"]').get_attribute("aria-pressed") == "false"
    press("save")
    page.fill("#planTitle", "Test walk")
    press("#savePlan button")
    press("back")
    page.wait_for_selector(".walk-intro")
    press("back")
    page.wait_for_selector("#walkList")
    press("filter:saved")
    page.fill("#walkQuery", "Wukang Mansion")
    assert page.locator('[data-walk^="restore:"] .walk-mini').count() == 1
    press('[data-walk^="restore:"]')
    assert "The long way via Anfu" in page.locator("#planAnswer").inner_text()
    press("clear")
    # Start at one pin. The return walk uses both Rockbund and the
    # building side of the Bund. Opening it must preserve the line.
    press("pick:0")
    page.fill("#walkFind", "Da Hu Chun, Middle Sichuan Road")
    press("choose:0")
    cards = page.locator('[data-walk^="idea:"]')
    ideas = cards.all_inner_texts()
    assert len(ideas) >= 2
    loop = cards.filter(has_text="Loop back here")
    press(loop.get_attribute("data-walk"))
    assert "Yuanmingyuan" in page.locator("#planDetails").inner_text()
    assert "The clock and the dome" in page.locator("#planDetails").inner_text()
    circuit = track()
    assert circuit[0] == circuit[-1] and len(circuit)>20
    press("reverse")
    assert track() == circuit[::-1]
    press("back")
    assert cards.all_inner_texts() == ideas
    press("clear")
    press("pick:0")
    page.fill("#walkFind", "Shanghai K11 Art Mall")
    press("choose:0")
    press(loop.get_attribute("data-walk"))
    options = page.locator(".plan-compare button")
    assert 2 <= options.count() <= 4
    assert "Direct" in options.last.inner_text()
    assert "36 min" in page.locator('.plan-compare button[aria-pressed="true"]').inner_text()
    press("clear")
    press("pick:0")
    page.fill("#walkFind", "外滩")
    press("choose:0")
    assert page.locator('[data-walk^="idea:"]').count()
    press("pick:1")
    page.fill("#walkFind", "Top of Shanghai Observatory")
    press("choose:0")
    assert "separate walking networks" in page.locator("#planAnswer").inner_text()
    press("pick:1")
    page.fill("#walkFind", "Peace Hotel corner")
    press("choose:0")
    press("approach")
    assert "East Nanjing crossing" in page.locator(".plan-inputs").inner_text()
    assert "last steps" in page.locator("#planAnswer").inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    print("Checked walks, time budgets, exact GPX reversals, saved routes and river crossings.")
    check_other_walks(page, editions, press, track)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--browser", default=shutil.which("chromium"))
    args = parser.parse_args()
    html = args.html.read_text(encoding="utf-8")
    data = read_tag(html, INDEX)
    editions = {}
    for key, encoded in re.findall(r'<script id="walkData-(\w+)" type="application/octet-stream">([^<]+)</script>', html):
        book = json.loads(gzip.decompress(base64.b64decode(encoded)))
        assert book["city"] == key
        uid = book.get("example", ["garden"])[0]
        title = next(w["title"] for w in book["walks"] if w["id"] == uid)
        editions[key] = len(book["walks"]), uid, title
        del book
    assert set(editions) == {p.stem[-2:] for p in (APP.parent / "data").glob("walks-??.bin")}
    validate(data)
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser)
        for phone in (False, True):
            page = load(browser, html, phone, errors)
            if not phone:
                check_catalog(page, data)
                check_search(page, data)
            check_globe(page, phone, data)
            check_map(page, phone)
            check_place_design(page, phone)
            check_visits(page, phone)
            if not phone:
                check_files(page, data)
                check_position(page)
            check_walks(page, phone, editions)
            page.context.close()
        check_published_walks(browser, errors, editions)
        browser.close()
    assert not errors, errors
    print("No browser errors or external requests.")


if __name__ == "__main__":
    main()
