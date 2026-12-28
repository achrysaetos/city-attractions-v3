"""Verify the guide tables offline using Python 3.8 or later. No packages required."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys
from unicodedata import normalize

ROOT = Path(__file__).resolve().parent
TABLES = ("Sources", "Publishers", "Register", "Cautions", "Name-groups", "Mentions",
          "Article-checks", "Article-links", "Choices", "Comparison", "Sample")
TOPICS = {"A": "Areas", "S": "Sights", "F": "Food & Drink", "R": "Shops", "E": "Experiences"}
SEP = " | "
UNSAFE = re.compile(r"^[\s\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+@-]")
CHANGES = ("Guide discovery", "Guide reconsideration", "Joint reconsideration", "Independent check")


def check(ok, *message):
    if not ok:
        raise ValueError(" ".join(map(str, message)))


def yes(condition):
    return "Yes" if condition else "No"


def parts(text):
    return text.split(SEP) if text else []


def index(data, *columns):
    out = {}
    for row in data:
        key = tuple(row[k] for k in columns)
        check(all(key), "Blank key in", columns)
        key = key if len(key) > 1 else key[0]
        check(key not in out, "Duplicate", key)
        out[key] = row
    return out


def fields(row, label, **expected):
    for key, value in expected.items():
        name = key.replace("_", " ")
        check(row[name] == str(value), label, "failed on", name, "expected", repr(value), "found", repr(row[name]))


def files():
    known = {k + ".csv" for k in TABLES} | {"README.md", "verify.py"}
    saved = (ROOT / "checksums.sha256").read_text(encoding="utf-8").splitlines()
    check(len(saved) == len(known), "Incomplete checksum list")
    for line in saved:
        expected, name = line.split("  ", 1)
        check(name in known, "Unexpected checksum entry", name)
        known.remove(name)
        check(sha256((ROOT / name).read_bytes()).hexdigest() == expected, "File changed", name)
    for table in TABLES:
        with (ROOT / (table + ".csv")).open(encoding="utf-8-sig", newline="") as fp:
            reader = csv.DictReader(fp, strict=True)
            header = reader.fieldnames
            check(header and len(header) == len(set(header)), table, "invalid header")
            records = list(reader)
            check(records, "Empty table", table)
            for i, row in enumerate(records, 2):
                check(None not in row and None not in row.values(), table, "row width", i)
                for name, value in row.items():
                    check(not UNSAFE.match(normalize("NFKC", value)), table, "unsafe prefix", i, name)
                    if name in ("URL", "Listing URL", "Additional pages"):
                        check(all(p.startswith("https://") for p in parts(value)), table, "unexpected URL", i)
        yield table, records


def sources(t, cities, guides, names, by_name):
    counts = Counter(m["Guide ID"] for m in t["Mentions"])
    topics = Counter((m["Guide ID"], m["Topic"]) for m in t["Mentions"])
    picks = index(t["Choices"], "Comparison ID")
    original, revised = defaultdict(list), defaultdict(list)
    for link in t["Article-links"]:
        g, p = link["Guide ID"], link["Comparison ID"]
        if link["Original link"] == "Yes":
            original[g].append(p)
        if link["Revised link"] == "Yes":
            revised[g].append(p)
    flags = Counter(q["City"] for q in t["Cautions"])
    pubs = index(t["Publishers"], "City", "Publisher family")
    check(set(pubs) == {(a["City"], a["Publisher family"]) for a in guides.values()}, "Family register")
    index(t["Cautions"], "Caution ID")
    for q in t["Cautions"]:
        page = q["Page ID"]
        a = guides.get(page)
        fields(q, page, Guide_ID=page if a else "", Layer=a["Layer"] if a else "Outside register")
        check(q["Reason"] and q["URL"] and (not a or q["URL"] == a["URL"]), "Caution", page)
    check(len(cities) == len({x["Code"] for x in cities.values()}) == 9, "Expected nine cities")
    for city, meta in cities.items():
        articles = [a for a in guides.values() if a["City"] == city]
        core = [a for a in articles if a["Layer"] == "Guide"]
        refs = [a for a in articles if a["Layer"] == "Reference"]
        families = Counter(a["Publisher family"] for a in core)
        ranked = sorted(families, key=lambda f: (-families[f], f))
        top = ranked[:2]
        pages = [p for a in articles for p in [a["URL"]] + parts(a["Additional pages"])]
        check(len(pages) == len(set(pages)), "Duplicate source in", city)
        groups = [n for n in names.values() if n["City"] == city]
        active = [n for n in groups if int(n["Guide mentions"])]
        draws = [s for s in t["Sample"] if s["City"] == city]
        fields(meta, city, Guide_articles=len(core), Guide_mentions=sum(counts[a["Guide ID"]] for a in core),
               Guide_name_groups=len(active),
               Publisher_labels=len({a["Publisher"] for a in core}), Publisher_families=len(families),
               Largest_family=top[0], Second_family=top[1], Top_two_articles=sum(families[f] for f in top),
               Reference_articles=len(refs), Reference_mentions=sum(counts[a["Guide ID"]] for a in refs),
               Pages_used=len(pages), Cautions=flags[city],
               Name_groups_eligible=sum(bool(n["Status at draw if eligible"]) for n in groups),
               Sample_size=sum(n["Sampled"] == "Yes" for n in groups),
               Guide_groups_with_editorial_check=sum(n["Editorial check"] == "Yes" for n in active),
               Guide_groups_with_literal_match=sum(n["Match basis"].startswith("Literal") for n in active),
               Guide_groups_with_search_only=sum(n["Match basis"] == "Search" for n in active),
               Articles_linked_to_original_picks=sum(a["Guide ID"] in original for a in core),
               Articles_linked_to_revised_picks=sum(a["Guide ID"] in revised for a in core),
               Sample_groups_with_direct_link=sum(s["Direct guide link"] == "Yes" for s in draws),
               Sample_groups_linked_to_revised_picks=sum(bool(s["Atlas ID"]) for s in draws))
        for a in articles:
            g = a["Guide ID"]
            check(g.startswith(meta["Code"] + "-G"), "Article identity", g)
            check(counts[g] >= (3 if a["Layer"] == "Guide" else 1), "Too few entries", g)
            year = (a["Published"] or a["Modified"])[:4]
            age = "Undated" if not year else "Before 2020" if year < "2020" else "2020–23" if year < "2024" else "2024–26"
            basis = "First publication" if a["Published"] else "Update only" if a["Modified"] else "Undated"
            precision = min(len(a["Published"]), len(a["Modified"]))
            early_update = a["Modified"][:precision] < a["Published"][:precision]
            before = sorted(original.get(g, []), key=lambda p: int(picks[p]["Original rank"]))
            after = sorted(revised.get(g, []), key=lambda p: int(picks[p]["Revised rank"]))
            fields(a, g, Mentions=counts[g], Age_class=age, Date_basis=basis,
                   Date_warning="Recorded update predates publication" if early_update else "",
                   Top_two_family=yes(a["Publisher family"] in top),
                   Area_mentions=topics[g, "Areas"], Sight_mentions=topics[g, "Sights"],
                   Food_and_drink_mentions=topics[g, "Food & Drink"], Shop_mentions=topics[g, "Shops"],
                   Experience_mentions=topics[g, "Experiences"], Original_pick_links=len(before),
                   Revised_pick_links=len(after), Original_pick_IDs=SEP.join(before), Revised_Atlas_IDs=SEP.join(after))
        for family in {a["Publisher family"] for a in articles}:
            gs = [a for a in core if a["Publisher family"] == family]
            rs = [a for a in refs if a["Publisher family"] == family]
            fields(pubs[city, family], (city, family), Guide_rank=ranked.index(family) + 1 if gs else "",
                   Top_two_family=yes(family in top), Guide_articles=len(gs), Reference_articles=len(rs),
                   Guide_mentions=sum(counts[a["Guide ID"]] for a in gs),
                   Reference_mentions=sum(counts[a["Guide ID"]] for a in rs),
                   Publisher_labels=SEP.join(sorted({a["Publisher"] for a in gs + rs})),
                   Guide_roles=SEP.join(sorted({a["Role"] for a in gs})),
                   Guide_languages=SEP.join(sorted({a["Language"] for a in gs})),
                   **{age: sum(a["Age class"] == age for a in gs) for age in ("Before 2020", "2020–23", "2024–26", "Undated")})
    check(set(by_name) == set(names), "Missing name group")


def sample(t, cities, names, by_name, choices):
    draws = index(t["Sample"], "Name ID")
    check(len(draws) == 450, "Expected 450 sample rows")
    strata = defaultdict(list)
    for u, n in names.items():
        ms = by_name[u]
        gs = [m for m in ms if m["Layer"] == "Guide"]
        check(u.startswith(cities[n["City"]]["Code"] + "-"), "Name identity", u)
        check(n["Topic"] == TOPICS[u.split("-", 1)[1][0]], "Topic", u)
        props = parts(n["Top proposal ID"]) + parts(n["Other proposed IDs in order"])
        target = n["Assessed ID"]
        check(len(props) == len(set(props)), "Duplicate proposal", u)
        fields(n, u, Guide_mentions=len(gs), Reference_mentions=len(ms) - len(gs),
               Guide_families=len({m["Publisher family"] for m in gs}), Sampled=yes(u in draws),
               Editorial_check=yes(n["Match basis"] == "Editorial check"), Proposal_count=len(props),
               Assessed_proposal_rank=props.index(target) + 1 if target in props else "")
        if n["Editorial check"] == "No":
            fields(n, u, Match_status=n["Rule status"], Assessed_ID=n["Rule candidate ID"])
        if n["Status at draw if eligible"]:
            check(len(gs) == 1 and n["Status at draw if eligible"] in ("No link confirmed", "Unclear identity"),
                  "Ineligible sample group", u)
            strata[n["City"], n["Topic"]].append(u)
    check(len(strata) == 45, "Expected 45 draw pools")
    expected = set()
    for (city, topic), pool in strata.items():
        seed = cities[city]["Register digest"]
        def sort_key(u):
            return sha256((seed + "::" + u.split("-", 1)[1]).encode("utf-8")).hexdigest()
        for rank, u in enumerate(sorted(pool, key=sort_key)[:10], 1):
            expected.add(u)
            n = names[u]
            m = next(m for m in by_name[u] if m["Layer"] == "Guide")
            record = choices.get(m["Comparison ID"])
            pick = record if record and (record["Original rank"] or record["Revised rank"]) else {}
            fields(draws[u], u, City=city, Topic=topic, Draw_rank=rank, Eligible_groups=len(pool),
                   Pick_decision=pick.get("Decision", ""), Original_rank=pick.get("Original rank", ""),
                   Revised_rank=pick.get("Revised rank", ""),
                   Status_at_draw=n["Status at draw if eligible"], **{key: m[key] for key in (
                       "Mention ID", "Guide ID", "Source name", "Search name", "Branch or context",
                       "Publisher family", "Match status", "Match basis", "Candidate ID", "Candidate name",
                       "Atlas ID", "URL", "Comparison ID", "Direct guide link")})
            check(draws[u]["Finding"].strip(), "Missing sample finding", u)
    check(expected == set(draws), "Recomputed draw differs from Sample.csv")


def evidence(t, guides, names, choices):
    """Rebuild the article edges from the register, body checks and exclusions."""
    checks = index(t["Article-checks"], "Assessed ID", "Guide ID")
    all_hits = defaultdict(list)
    by_name = defaultdict(list)
    raw, text, old, old_raw = defaultdict(list), {}, set(), set()
    mentions = index(t["Mentions"], "Mention ID")
    for mid, m in mentions.items():
        u, g = m["Name ID"], m["Guide ID"]
        n, a = names[u], guides[g]
        by_name[u].append(m)
        fields(m, mid, **{k: a[k] for k in ("City", "Layer", "URL", "Publisher", "Publisher family")})
        fields(m, mid, **{k: n[k] for k in ("City", "Topic", "Match status", "Match basis", "Candidate ID", "Candidate name")})
        check(mid.startswith(g + "."), "Mention ID", mid)
        k, p = n["Assessed ID"], n["Candidate ID"]
        direct = a["Layer"] == "Guide" and n["Match status"] == "Direct"
        blocked = checks.get((k, g), {}).get("Scope exclusion", "") if direct else ""
        if direct:
            check(k and p, "Direct match lacks candidate", mid)
            all_hits[k, g].append(mid)
        if direct and not blocked:
            if choices.get(k, {}).get("Original rank"):
                old_raw.add((k, g))
            if p in choices:
                raw[p, g].append(mid)
                if choices[p]["Revised rank"] or choices[p]["Original rank"]:
                    check(n["Editorial check"] == "Yes", "Unchecked pick", mid)
        example = u in choices and a["Layer"] == "Guide"
        if example:
            check(not direct, "Example treated as direct", mid)
            raw[u, g].append(mid)
        link = u if example else p if direct and not blocked and p in choices else ""
        fields(m, mid, Comparison_ID=link, Scope_exclusion=blocked, Direct_guide_link=yes(direct and not blocked),
               Atlas_ID=choices.get(link, {}).get("Atlas ID", ""))
    old.update(old_raw)
    for (k, g), z in checks.items():
        p = z["Candidate ID"]
        a = guides[g]
        check(a["Layer"] == "Guide", "Background source in article checks", g)
        block = z["Scope exclusion"]
        extra = z["Text finding before exclusions"]
        check(extra or (block and (k, g) in all_hits), "Unexplained check", k, g)
        check(not extra or (z["Text note"] and z["Text search name"]), "Missing text-check evidence", k, g)
        accepted = extra == "Direct" and not block
        fields(z, (k, g), City=a["City"], Publisher_family=a["Publisher family"], URL=a["URL"],
               Registered_mention_IDs=SEP.join(all_hits.get((k, g), [])),
               Register_link=yes((k, g) in all_hits and not block), Text_link=yes(accepted),
               Comparison_ID=p if p in choices else "", Atlas_ID=choices.get(p, {}).get("Atlas ID", ""))
        if accepted:
            if p in choices:
                text[p, g] = z["Text note"]
            if choices.get(k, {}).get("Original rank"):
                old.add((k, g))
    links = index(t["Article-links"], "Comparison ID", "Guide ID")
    check(set(links) == set(raw) | set(text), "Guide links disagree with mentions or text checks")
    linked = defaultdict(list)
    for (p, g), row in links.items():
        a, x = guides[g], choices[p]
        ids = raw.get((p, g), [])
        groups = {mentions[m]["Name ID"] for m in ids}
        check(a["Layer"] == "Guide", "Reference received credit", p, g)
        check(set(parts(row["Name IDs"])) == groups and set(parts(row["Mention IDs"])) == set(ids),
              "Article references", p, g)
        methods = sorted({names[u]["Match basis"] for u in groups})
        if (p, g) in text:
            methods.append("Text check")
        route = ("Name example" if x["Record type"] == "Name example" else
                 "Register and text" if ids and (p, g) in text else "Register" if ids else "Text")
        fields(row, (p, g), Route=route, Match_basis=SEP.join(methods), Text_note=text.get((p, g), ""),
               Original_register_link=yes((p, g) in old_raw), Original_link=yes((p, g) in old),
               Revised_link=yes(x["Revised rank"]), **{key: x[key] for key in (
                   "City", "Category", "Place", "Record type", "Atlas ID")})
        fields(row, (p, g), **{key: a[key] for key in ("City", "Publisher", "Publisher family",
                                                     "Title", "URL", "Age class", "Top two family")})
        linked[p].append(g)
    for p, x in choices.items():
        ids = linked.get(p, [])
        original, revised = bool(x["Original rank"]), bool(x["Revised rank"])
        example = x["Decision"] == "Other guide lead"
        family_set = set()
        reg, supp, initial, named = set(), set(), set(), set()
        for g in sorted(ids, key=lambda i: (guides[i]["Modified"] or guides[i]["Published"] or "0000", i), reverse=True):
            family = guides[g]["Publisher family"]
            fields(links[p, g], (p, g), Family_vote=yes(not example and family not in family_set))
            family_set.add(family)
            if (p, g) in raw and not example:
                reg.add(g)
            if (p, g) in text:
                supp.add(g)
            if (p, g) in old:
                initial.add(g)
            if (p, g) in old_raw:
                named.add(g)
        check(set(parts(x["Registered IDs"])) == reg and set(parts(x["Text IDs"])) == supp, "Attribution", p)
        role = "Revised pick" if revised else "Removed pick" if original else "Name example" if example else "Candidate example"
        fields(x, p, Record_type=role, Candidate_ID="" if example else p, Atlas_ID=p if revised else "",
               Guide_articles=len(ids), Publisher_groups=len(family_set), Guide_IDs=SEP.join(ids),
               Publisher_families=SEP.join(sorted(family_set)), Original_articles=len(initial) if original else "",
               Original_register_articles=len(named) if original else "", Revised_articles=len(ids) if revised else "",
               Revised_families=len(family_set) if revised else "",
               Original_match=("" if not original else "Register" if named else "Text only" if initial else "No match"),
               Recent_guide_match="" if example else yes(any(guides[g]["Age class"] == "2024–26" for g in ids)),
               Match_outside_top_two_publishers="" if example else yes(any(guides[g]["Top two family"] == "No" for g in ids)))
        check((x["Decision"] == "Kept") == (original and revised), "Kept", p)
        check((x["Decision"] == "Removed") == (original and not revised), "Removed", p)
        check((x["Decision"] in CHANGES) == (revised and not original), "Addition", p)
        check(x["Decision"] == "Kept" or x["Decision reason"], "Missing decision reason", p)
        if x["Decision"] in CHANGES[:3]:
            check(ids and (x["Decision"] == "Guide discovery") == (x["Original evidence"] == "Later record"),
                  "Guide-led attribution", p)
        blocked = {g for (k, g), z in checks.items() if k == p and z["Scope exclusion"]}
        check(set(parts(x["Excluded IDs"])) == (blocked if original or revised else set()), "Exclusions", p)
    return by_name


def comparison(t, cities, choices):
    totals = index(t["Comparison"], "City", "Category")
    check(len(totals) == 60, "Expected city and category totals")
    for city in ["All cities", *cities]:
        for topic in ["All categories", *TOPICS.values()]:
            rows = [x for x in choices.values() if (city == "All cities" or city == x["City"])
                    and (topic == "All categories" or topic == x["Category"])]
            old = [x for x in rows if x["Original rank"]]
            new = [x for x in rows if x["Revised rank"]]
            if city != "All cities" and topic == "All categories":
                for group, col in ((old, "Original rank"), (new, "Revised rank")):
                    check(sorted(int(x[col]) for x in group) == list(range(1, len(group) + 1)), city, col)
            original_hits = sum(int(x["Original articles"]) > 0 for x in old)
            current_hits = sum(int(x["Revised articles"]) > 0 for x in new)
            changes = Counter(x["Decision"] for x in rows)
            fields(totals[city, topic], (city, topic), Original_picks=len(old), Revised_picks=len(new),
                   Named_in_register=sum(int(x["Original register articles"]) > 0 for x in old),
                   Text_only=sum(x["Original match"] == "Text only" for x in old),
                   Original_with_match=original_hits, Original_without_match=len(old) - original_hits,
                   Revised_with_match=current_hits, Revised_without_match=len(new) - current_hits,
                   One_family=sum(int(x["Revised families"]) == 1 for x in new),
                   Two_or_more_families=sum(int(x["Revised families"]) >= 2 for x in new),
                   Beyond_top_two=sum(x["Match outside top two publishers"] == "Yes" for x in new),
                   Kept=changes["Kept"], Added=sum(changes[k] for k in CHANGES), Removed=changes["Removed"],
                   Candidate_examples=sum(x["Record type"] == "Candidate example" for x in rows),
                   Name_examples=changes["Other guide lead"],
                   **{"With 2024–26 source": sum(x["Recent guide match"] == "Yes" for x in new)},
                   **{k: changes[k] for k in CHANGES})
    return totals["All cities", "All categories"]


def compare_places(path, choices):
    with path.open(encoding="utf-8-sig", newline="") as fp:
        places = index(csv.DictReader(fp), "Atlas ID")
    check(set(places) == {p for p, x in choices.items() if x["Revised rank"]}, "Atlas membership mismatch")
    for p, obj in places.items():
        x = choices[p]
        fields(obj, p, City_rank=x["Revised rank"], Guide_matches=x["Revised articles"],
               Change_since_first_shortlist=x["Decision"], Why_the_decision_changed=x["Decision reason"],
               **{k: x[k] for k in ("Place", "City", "Category", "Publisher groups", "Guide IDs",
                                    "Recent guide match", "Match outside top two publishers")})
    print(f"Confirmed {len(places):,} places against {path.name}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--places", type=Path, help="Optional path to the matching atlas Places.csv")
    args = parser.parse_args()
    t = dict(files())
    cities = index(t["Sources"], "City")
    guides = index(t["Register"], "Guide ID")
    names = index(t["Name-groups"], "Name ID")
    choices = index(t["Choices"], "Comparison ID")
    for table, rows in t.items():
        if table != "Comparison":
            check(all(r["City"] in cities for r in rows), "Unknown city in", table)
    by_name = evidence(t, guides, names, choices)
    sources(t, cities, guides, names, by_name)
    sample(t, cities, names, by_name, choices)
    all_rows = comparison(t, cities, choices)
    if args.places:
        compare_places(args.places, choices)
    print(f"Verified {len(cities)} cities, {sum(a['Layer'] == 'Guide' for a in guides.values()):,} guides, "
          f"{sum(m['Layer'] == 'Guide' for m in t['Mentions']):,} guide mentions and {len(t['Sample'])} sample draws.")
    for label in ["Original", "Revised"]:
        matched = int(all_rows[label + " with match"])
        picks = int(all_rows[label + " picks"])
        print(f"{label} picks with guide matches   {matched:,} / {picks:,}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, IndexError, OSError, csv.Error) as exc:
        sys.exit(f"Verification failed. {exc}")
