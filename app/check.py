"""Exercise the portable edition in an offline browser. Requires Playwright for Python."""

from pathlib import Path
import argparse
import csv
import io
import json
import shutil

from playwright.sync_api import sync_playwright
from build import INDEX, read_tag, validate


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
        assert page.evaluate("filters.stay==='all' && results.length===city.rows.length")
        assert page.locator("#tripLabel").is_hidden()
        assert page.locator("#reset").is_hidden()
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
        assert sorted(page.evaluate("groups.flatMap(m=>m.rows.map(p=>p.i))")) == sorted(essential)
        priority.uncheck()
        page.locator('[data-act="fit"]').click()
        page.wait_for_function("!mapFrame")
        markers = page.evaluate("groups.flatMap(m=>m.rows.map(p=>p.i))")
        assert sorted(markers) == sorted(ids), (key, "map")
        assert page.evaluate("results.every(inArea)"), (key, "map bounds")
        assert not page.evaluate("""city.rows.some(p=>/NaN|undefined/.test(detailHTML(p)))""")
    print(f"Checked {combinations} ranked lists and {len(data['cities'])} maps.")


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
    # The current edition fits in a hemisphere. Check each dot and its
    # label, including the tight groups in Europe, Japan and southern China.
    page.wait_for_function("""() => Object.keys(cities).every(id => {
        const pin = document.querySelector('[data-pin-city="' + id + '"]');
        return Array.from(pin.children).every(el => {
            const r = el.getBoundingClientRect();
            return r.width && document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===pin;
        });
    })""")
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
    press('[data-pin-city="ky"] i')
    assert page.evaluate("code==='ky' && !cityPicker.active() && !filters.priority")
    press(opener)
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
        press('[data-pin-city="am"] i')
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
    print("Checked globe targets, city search, switching and returning to a filtered list.")


def check_map(page, phone):
    page.evaluate("chooseCity('sh')")
    page.wait_for_function("!mapFrame && groups.some(m => m.label)")
    point = page.evaluate("groups.find(m => m.label && m.rows[0].rank === 1)?.label")
    assert point, "Missing top place label"
    tap = page.touchscreen.tap if phone else page.mouse.click
    tap(point["x"], point["y"])
    page.wait_for_selector('#placeBody h2:text-is("The Bund")')
    page.go_back()
    page.wait_for_selector("#results .open-place")
    assert page.evaluate("!selected && code==='sh'")
    group = page.evaluate("""() => {
        const m = groups.find(m => m.rows.length > 1 &&
            document.elementFromPoint(m.x,m.y-20)?.closest('.marker') === m.el);
        return {x:m.x, y:m.y-20, zoom:V.z};
    }""")
    tap(group["x"], group["y"])
    page.wait_for_function("zoom=>V.z>zoom || activeModal==='group'", arg=group["zoom"])
    assert page.evaluate("selected===null")
    print("Checked map labels, Back and pin groups.")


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
    page.locator('[data-act="position"]').click()
    assert page.evaluate("window.readings===0 && !userPoint")
    page.locator('[data-act="myLocation"]').click()
    page.wait_for_function("activeModal==='positionError'")
    page.locator('[data-act="useCenter"]').click()
    assert page.evaluate("filters.sort==='near' && !userPoint")
    page.locator('[data-act="position"]').click()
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--browser", default=shutil.which("chromium"))
    args = parser.parse_args()
    html = args.html.read_text(encoding="utf-8")
    data = read_tag(html, INDEX)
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
            check_visits(page, phone)
            if not phone:
                check_files(page, data)
                check_position(page)
            page.context.close()
        browser.close()
    assert not errors, errors
    print("No browser errors or external requests.")


if __name__ == "__main__":
    main()
