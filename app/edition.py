"""Read the map layers and visit data from the atlas database, offline."""

from collections import defaultdict
from contextlib import closing
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3


def _url(value):
    return value if value and value.startswith(("https://", "http://")) else ""


def _fields(text):
    return text.split(" | ") if text else []


def _guide_credits(db, city, visits):
    """Keep one citation per qualifying origin, including for embedded historical rows."""
    by_id = defaultdict(list)
    for row in db.execute("""
        SELECT case_id, grade, url, origin_family, in_valid_pair
        FROM atlas_evidence WHERE city=? AND selected=1 ORDER BY case_id, position
    """, (city,)):
        by_id[row["case_id"]].append(row)
    for visit in visits:
        chosen = {}
        evidence = zip(visit["s"], by_id[visit["i"]], strict=True)
        for i, (ref, row) in enumerate(evidence):
            if ref[0] != row["grade"] or ref[4] != _url(row["url"]):
                raise ValueError(f"Unexpected citation order at {visit['i']}")
            if row["in_valid_pair"]:
                chosen.setdefault(row["origin_family"], i)
        if (len(chosen) >= 2) != (visit["e"] != "Reviews"):
            raise ValueError(f"Guide qualification mismatch at {visit['i']}")
        visit["guides"] = list(chosen.values())


def _subjects(db, city, codes):
    """Load each one-to-many relationship separately so ratings never multiply."""
    def query(sql):
        return db.execute(sql, (city,))

    ratings, citations = defaultdict(list), defaultdict(list)
    stops, aliases = defaultdict(list), defaultdict(list)
    families = defaultdict(set)
    for r in query("""
        SELECT * FROM atlas_case_reviews WHERE city=? AND counted=1
        ORDER BY case_id, count DESC, source_id
    """):
        ratings[r["case_id"]].append([
            r["source"], r["stars"], r["count"], _url(r["listing_url"]) or _url(r["rating_page"]),
            r["access_date"], r["rounded"] == "Yes",
        ])
    for r in query("SELECT * FROM atlas_evidence WHERE city=? ORDER BY case_id,position"):
        uid = r["case_id"]
        if r["grade"] in ("A", "B"):
            families[uid].add(r["origin_family"])
        citations[uid].append([
            r["grade"], r["publisher"], (r["vintage"] or "")[:4], r["assessment"],
            _url(r["url"]), r["locator"], "", r["title"],
        ])
    for uid, note in query("""
        SELECT i.visit_id, i.tip FROM atlas_inclusions i JOIN atlas_visits USING(visit_id)
        WHERE city=? ORDER BY i.visit_id, i.position
    """):
        stops[uid].append(note)
    for uid, alias in query("""
        SELECT a.visit_id, a.alias FROM atlas_aliases a JOIN atlas_visits USING(visit_id)
        WHERE city=? ORDER BY a.visit_id, a.rowid
    """):
        aliases[uid].append(alias)
    cases = {d["case_id"]: d for d in query("""
        SELECT * FROM atlas_decisions WHERE city=? ORDER BY place COLLATE NOCASE,case_id
    """)}
    rows = []
    for v in query("""
        SELECT a.*, v.distinctiveness, v.payoff FROM atlas_list a JOIN atlas_visits v USING(visit_id)
        WHERE a.city=? ORDER BY a.city_rank
    """):
        uid = v["visit_id"]
        d = cases[uid]
        if not d["selected"] or len(ratings[uid]) != v["rating_platforms"]:
            raise ValueError(f"Evidence mismatch for {uid}")
        rows.append(dict(
            i=uid, n=v["place"], l=v["local_name"], c=codes[v["category"]], z=v["district"],
            g=f'{v["distinctiveness"]}{v["payoff"]}', t="", o=None, a=v["action"], e=v["admission"],
            w=v["why_go"], p=v["visit_tip"], b=v["caution"], d=v["address_or_start"],
            x=v["longitude"], y=v["latitude"], m=v["map"], gg=v["google_maps"],
            v=v["visitor_information"], h=v["calendar_note"], u=v["advisory_url"],
            pt=v["pin_type"], pn=v["pin_note"], pu=v["pin_source"], st=v["station"],
            di=v["straight_line_metres"], notice=v["access_note"], r=ratings[uid], rn=d["review_note"],
            s=citations[uid], j=v["decision"], f=sorted(families[uid]), weak=_fields(d["necessary_families"]),
            aliases=aliases[uid], within=stops[uid], rank=v["city_rank"], cr=v["category_rank"],
            level=v["desirability"], band=v["shortlist"], two=v["two_week_pick"], four=v["four_week_pick"],
            reason=v["priority_reason"], priorAction="",
        ))
    history = []
    for uid, d in cases.items():
        if not d["selected"]:
            other = d["related_case"]
            history.append(dict(
                i=uid, n=d["place"], local=d["native_name"], c=d["category"], d=d["reason"], why=d["caution"],
                s=d["action"], to=other if other in cases and cases[other]["selected"] else "",
                refs=citations[uid], aliases=_fields(d["editorial_search_names"]), r=ratings[uid],
            ))
    if len(cases) != len(rows) + len(history):
        raise ValueError(f"Missing decisions in {city}")
    return rows, history


def read_database(path: Path):
    """The nine original cities include historical context preserved in their map blocks."""
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='atlas_map_data'").fetchone():
            raise ValueError("This database predates embedded maps. Use the matching HTML export instead.")
        data = {k: json.loads(v) for k, v in db.execute("SELECT * FROM atlas_export_metadata")}
        codes = {v: k for k, v in data["cats"].items()}
        data["cities"] = {}
        for record in db.execute("SELECT * FROM atlas_map_data ORDER BY sequence"):
            city = record["city"]
            raw = gzip.decompress(record["map_and_context"])
            if hashlib.sha256(raw).hexdigest() != record["sha256"]:
                raise ValueError(f"Damaged map for {city}")
            item = json.loads(raw)
            if "rows" not in item:
                item["rows"], item["delta"] = _subjects(db, city, codes)
                item["summary"] = dict(db.execute("SELECT * FROM atlas_rollup WHERE city=?", (city,)).fetchone())
                item["balance"] = {b["category"]: dict(b) for b in db.execute(
                    "SELECT * FROM atlas_balance WHERE city=?", (city,))}
            rows = db.execute("""
                SELECT visit_id,city_rank,category_rank,place,category,latitude,longitude,
                       desirability,two_week_pick,four_week_pick,admission
                FROM atlas_list WHERE city=? ORDER BY city_rank
            """, (city,))
            for row, p in zip(rows, item["rows"], strict=True):
                if tuple(row) != (
                    p["i"], p["rank"], p["cr"], p["n"], data["cats"][p["c"]], p["y"], p["x"],
                    p["level"], p["two"], p["four"], p["e"],
                ):
                    raise ValueError(f"Map and ranking disagree on {row['visit_id']}")
            _guide_credits(db, city, item["rows"])
            data["cities"][record["code"]] = item
        if len(data["cities"]) != db.execute("SELECT count(*) FROM atlas_rollup").fetchone()[0]:
            raise ValueError("Missing city map")
        return data


def write_csv(data, stream):
    """Keep the column order and spreadsheet escaping of the balanced map."""
    out = csv.writer(stream)
    out.writerow([
        "City", "City rank", "Category rank", "Place", "Local name", "Category", "District",
        "Desirability", "First shortlist", "Two-week pick", "Four-week pick", "Why this priority",
        "Why go", "Visit tip", "Included stops", "Caution", "Access", "Calendar", "Address or start",
        "Station", "Straight line metres", "Pin type", "Pin note", "Latitude", "Longitude", "Map",
        "Google Maps", "Visitor information", "Advisory", "Evidence", "Leading rating", "Rating count",
        "Approximate count", "Source", "Public sources", "Editorial recommendations", "Action", "Visit ID",
    ])

    def safe(x):
        return "'" + x if isinstance(x, str) and re.match(r"^\s*[=+@-]", x) else x

    for city in data["cities"].values():
        for p in city["rows"]:
            review = p["r"][0] if p["r"] else None
            top = [review[1], review[2], "Yes" if review[5] else "No", review[0]] if review else [""] * 4
            out.writerow(map(safe, [
                city["city"], p["rank"], p["cr"], p["n"], p["l"], data["cats"][p["c"]], p["z"],
                p["level"], p["band"], "Yes" if p["two"] else "No", "Yes" if p["four"] else "No",
                p["reason"], p["w"], p["p"], " ".join(p["within"]), p["b"], p["notice"], p["h"], p["d"],
                p["st"], p["di"], p["pt"], p["pn"], p["y"], p["x"], p["m"], p["gg"], p["v"], p["u"],
                p["e"], *top, " | ".join(r[3] for r in p["r"] if r[3]),
                " | ".join(s[4] for s in p["s"] if s[0] in ("A", "B") and s[4]), p["a"], p["i"],
            ]))
