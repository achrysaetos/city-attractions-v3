"""Export the existing nine-city guide comparison. Read-only outside this directory.

Run from atlas3 after the study and final city files agree.
Use python -B release_guides/export.py with assertions enabled.
"""
from collections import Counter, defaultdict
from contextlib import ExitStack
import csv
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unicodedata
from urllib.parse import urlsplit

if not __debug__:
    raise SystemExit("Run without -O. The ledger readers require assertions.")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "books"))
from reconcile import CITIES, CODES, GROUPS, Review, guidekey, js, md, rows, order
from low import assess

DOSSIER = ROOT / "builds/proofs/guide-data.json"
DEST = HERE / "data"
RECENT = "2024–26"
SEP = " | "
PICK_CHANGES = ("Guide discovery", "Guide reconsideration", "Joint reconsideration", "Independent check")
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")
PREFIX = re.compile(r"^[\s\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]*[=+@-]")


def safe(value):
    if value is None:
        return ""
    value = CONTROL.sub(" ", str(value)).replace("\u200b", "")
    return "'" + value if PREFIX.match(unicodedata.normalize("NFKC", value)) else value


def url(value):
    if value:
        link = urlsplit(value)
        assert link.scheme == "https" and link.hostname and not link.username and not link.password, value
        assert not re.search(r"\s|(?:token|session|passwd|api_key|secret)=", value, re.I), value
    return value


def yn(value):
    return "Yes" if value else "No"


def join(values):
    return SEP.join(str(v) for v in values)


def chronology(a):
    first, update = a["published"], a["modified"]
    if not first or not update:
        return ""
    length = min(len(first), len(update))
    if update[:length] < first[:length]:
        return "Recorded update predates publication"
    return ""


def current_inputs(study):
    """Reject stale ranks before loading the larger name and proposal tables."""
    versions = {}
    for c in CITIES:
        final = ROOT / f"final/{c}.json"
        match = ROOT / ("guides" if c == "sh" else f"books/{c}") / "match"
        checks = [final, ROOT / f"candidate/{c}.json"]
        checks += [match / f for f in ("cases.tsv", "decisions.tsv", "newpool.json",
                                        "sample.tsv", "extra.tsv", "scope.tsv", "leftovers.json")]
        checks.extend((match.parent / "resolve" if c == "sh" else match / "manual").glob("*.txt"))
        versions.update({p: md(p) for p in checks if p.is_file()})
        expected = {x["k"]: x["i"] for x in study["places"] if x["c"] == c and x["z"]}
        actual = {x["key"]: x["rank"] for x in js(final)["rows"]}
        if actual != expected:
            raise SystemExit(f"{CITIES[c]} ranks differ from the study. Refresh the study before exporting.")
    return versions


class Tables:
    """Stream CSV rows, retaining column checks across city boundaries."""
    def __init__(self, path, files):
        self.path, self.files = path, files
        self.tables = {}
        self.counts = Counter()

    def add(self, table, columns, values):
        if table not in self.tables:
            fp = self.files.enter_context((self.path / (table + ".csv")).open(
                "w", encoding="utf-8-sig", newline=""))
            writer = csv.writer(fp, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
            labels = columns.split("|")
            assert len(labels) == len(set(labels)), table
            writer.writerow(labels)
            self.tables[table] = writer, columns, len(labels)
        writer, header, size = self.tables[table]
        assert columns == header and len(values) == size, (table, len(values), size)
        writer.writerow(map(safe, values))
        self.counts[table] += 1


def check_profile(b, profile, publications):
    """Fail on inconsistent sources or a stale study build."""
    m = b.manifest
    assert set(publications) == b.real
    for g, row in publications.items():
        assert all(b.guides[g][k] == v for k, v in row.items()), (b.c, g)
    assert profile["n"] == m["articles"] == len(b.real)
    assert profile["name"] == b.name
    assert profile["mentions"] == m["mentions"] == sum(r["guide"] in b.real for r in b.named.values())
    assert m["articles"] + m["otherSources"] == len(b.guides)
    assert m["mentions"] + m["otherMentions"] == len(b.named)
    assert profile["scope"] == sum(bool(v) for v in b.fam.values())
    assert profile["seal"] == m["sealed"][:10]
    assert len(b.flags) == m["flags"]
    assert set(b.rel) == set(b.units) == set(b.key) == set(b.basis)
    assert sum(map(len, b.units.values())) == len(b.named)
    for label, field in (("roles", "role"), ("lang", "language"), ("vintage", "ageClass"), ("pub", "family")):
        assert profile[label] == Counter(v[field] for v in publications.values()), (b.c, label)
    assert profile["top"] == sorted(profile["pub"], key=lambda p: (-profile["pub"][p], p))[:2]
    assert m["baseline"] == md(b.home / "ledger/baseline-v3.json")


class City:
    def __init__(self, c, study, tables):
        self.c, self.tables = c, tables
        self.study = study
        self.profile = study["cities"][c]
        self.places = {x["k"]: x for x in study["places"] if x["c"] == c}
        self.b = b = Review(c)
        check_profile(b, self.profile, study["src"][c])
        self.city = b.name
        self.families = self.profile["pub"]
        self.leaders = set(self.profile["top"])
        self.final = {x["key"]: x for x in js(ROOT / f"final/{c}.json")["rows"]}
        self.active = {x["key"]: x for x in js(ROOT / f"candidate/{c}.json")}
        self.alias = {o["key"]: k for k, x in self.active.items() for o in x["obs"]}
        self.earlier = b.picks
        self.cases = {k: (name, note) for k, name, note in rows(b.path / "cases.tsv")}
        self.changes = {k: (d, r) for k, d, r in rows(b.path / "decisions.tsv")}
        self.draw = js(b.path / "leftovers.json")
        self.sample = assess(b)
        self.proposals = js(b.home / "work/pairs.json") if c == "sh" else b.suggest
        self.register_hits = defaultdict(list)   # all direct rows, before article exclusions
        self.named = defaultdict(lambda: defaultdict(list))  # credited, after identity merges
        self.text = defaultdict(dict)
        self.extras = {}
        self.groups = defaultdict(list)
        self.by_unit = {}
        self.original_links = defaultdict(list)
        self.revised_links = defaultdict(list)
        self.check_inputs()
        self.index()

    def uid(self, key):
        return self.c + "-" + key if key else ""

    def ids(self, values):
        return join(self.uid(v) for v in values)

    def live(self, key):
        return key if key in self.active else self.alias.get(key, key)

    def candidate_name(self, key):
        return self.places.get(key, {}).get("n") or self.active.get(key, {}).get("name") or self.b.names.get(key, "")

    def check_inputs(self):
        b = self.b
        assert set(self.places) >= set(self.final) | set(self.earlier)
        assert set(self.proposals) == set(b.units)
        assert set(self.changes) == set(self.final) ^ set(self.earlier)
        assert set(self.cases) <= set(self.places)
        assert self.draw["digest"] == md(b.lock)
        assert len(self.sample) == self.profile["sample"] == 50
        assert all(s["why"].strip() for s in self.sample.values())
        assert not (set(b.units) & set(b.pool))
        for k, x in self.places.items():
            assert (x["b"], x["z"]) == (k in self.earlier, k in self.final)
            assert x["o"] == self.earlier.get(k, {}).get("rank", 0), (self.c, k, "original rank")
            assert x["i"] == self.final.get(k, {}).get("rank", 0), (self.c, k, "revised rank")
            assert (x["d"] == "Other guide lead") == (k in b.units)
            if x["b"] or x["z"]:
                expected = self.changes.get(k, ("Kept", ""))
                assert (x["d"], x["r"]) == expected, (self.c, k, expected)
                row = self.final.get(k) or self.earlier[k]
                assert (x["n"], x["l"], x["g"], x["a"], x["u"]) == (
                    row["name"], row.get("native", ""), row["group"], row["area"], row["proof"][0]["url"]
                ), (self.c, k)
                assert all(u in b.touched for u in b.direct[k]), (self.c, k)
                assert x["scope"] == {g: reason for (p, g), reason in b.scope.items() if p == k}
            else:
                assert x["r"]
                if k in self.cases:
                    name, note = self.cases[k]
                    assert x["n"] == name and note in x["r"], (self.c, k)
            if x["d"] in PICK_CHANGES[:3]:
                assert x["h"]
                assert (x["d"] == "Guide discovery") == (k not in b.original and k not in b.prior_evidence)
        for field in ("o", "i"):
            ranks = sorted(x[field] for x in self.places.values() if x[field])
            assert ranks == list(range(1, len(ranks) + 1))

    def index(self):
        b = self.b
        for m, row in b.named.items():
            u, g = b.un[m], row["guide"]
            self.groups[g].append(m)
            assert g in b.guides and row["layer"] == b.guides[g]["layer"]
            assert row["topic"] == u[0] and row["publisher"] == b.guides[g]["publisher"]
            k = b.key[u]
            if g in b.real and b.rel[u] == "=":
                assert k in b.pool and self.live(k) in self.active, (self.c, k, u)
                self.register_hits[k, g].append(m)
                if (k, g) not in b.scope:
                    p = self.live(k)
                    self.named[p][g].append(m)
                    if p in self.final or k in self.earlier:
                        assert u in b.touched, (self.c, k, u)
        for k, gs, flag, label, reason in rows(b.path / "extra.tsv"):
            for token in gs.split():
                g = guidekey(token)
                assert (k, g) not in self.extras and g in b.real and k in b.pool
                self.extras[k, g] = flag, label, reason
        for z in b.supplement():
            k, g = z["key"], z["guide"]
            assert z["flag"] == ("~" if (k, g) in b.scope else self.extras[k, g][0])
            if z["flag"] == "=":
                self.text[self.live(k)][g] = z["note"]
        assert set(b.scope) <= (set(self.register_hits) | set(self.extras))
        assert len(b.scope) == len(rows(b.path / "scope.tsv"))
        for k, x in self.places.items():
            if x["d"] == "Other guide lead":
                assert b.rel[k] != "="
                for m in b.units[k]:
                    g = b.named[m]["guide"]
                    if g in b.real:
                        self.named[k][g].append(m)
            assert sorted(set(self.named[k]) | set(self.text[k])) == x["h"], (self.c, k, "links")
            assert self.text[k] == x["add"], (self.c, k, "text")
            assert sorted({b.guides[g]["family"] for g in x["h"]}) == x["f"]
            assert x["hh"] == sorted(b.articles(k) if x["b"] else self.named[k]), (self.c, k)
            expected = sorted(b.articles(k) | {
                g for (p, g), (flag, _, _) in self.extras.items()
                if p == k and flag == "=" and (p, g) not in b.scope
            }) if x["b"] else []
            assert expected == x["orig"], (self.c, k)
            assert set(x["orig"]) <= set(x["h"]), (self.c, k)
            for g in x["orig"]:
                self.original_links[g].append(k)
            if x["z"]:
                for g in x["h"]:
                    self.revised_links[g].append(k)

    def register(self):
        b = self.b
        m = b.manifest
        top = self.profile["top"]
        add = self.tables.add
        group_methods = Counter(b.basis[u] for u in b.units if b.fam[u])
        literal = sum(count for field, count in group_methods.items() if field.startswith("Literal"))
        sample_hits = [self.live(b.key[u]) for u, row in self.sample.items()
                       if b.rel[u] == "=" and (b.key[u], row["source"]) not in b.scope]
        add("Sources",
            "City|Code|Study date|Register sealed UTC|Guide articles|Guide mentions|Guide name groups|"
            "Publisher labels|Publisher families|Largest family|Second family|Top two articles|"
            "Reference articles|Reference mentions|Pages used|Cautions|Name groups eligible|Sample size|"
            "Eligibility recorded UTC|Register digest|Original shortlist digest|"
            "Guide groups with editorial check|Guide groups with literal match|Guide groups with search only|"
            "Articles linked to original picks|Articles linked to revised picks|"
            "Sample groups with direct link|Sample groups linked to revised picks",
            [self.city, self.c, self.study["version"], m["sealed"], m["articles"], m["mentions"],
             self.profile["scope"], m["publisherLabels"], m["families"], *top, sum(self.families[f] for f in top),
             m["otherSources"], m["otherMentions"], m["pagesUsed"], m["flags"], len(self.draw["eligible"]),
             len(self.sample), self.draw["when"], self.draw["digest"], m["baseline"],
             group_methods["Editorial check"], literal, group_methods["Search"],
             len(self.original_links), len(self.revised_links), len(sample_hits),
             sum(k in self.final for k in sample_hits)])

        families = defaultdict(list)
        for g, a in b.guides.items():
            families[a["family"]].append(a)
            assert len(self.groups[g]) == int(a["stops"])
            if g in b.real:
                assert len(self.groups[g]) >= 3
            topics = Counter(b.named[i]["topic"] for i in self.groups[g])
            before = sorted(self.original_links.get(g, []), key=lambda k: self.places[k]["o"])
            after = sorted(self.revised_links.get(g, []), key=lambda k: self.places[k]["i"])
            add("Register",
                "Guide ID|City|Layer|Publisher|Publisher family|Role|Source type|Language|Title|URL|"
                "Byline|Published|Modified|Access date|Date basis|Age class|Date warning|Mentions|Coverage|Research note|"
                "Additional pages|Top two family|Area mentions|Sight mentions|Food and drink mentions|"
                "Shop mentions|Experience mentions|Original pick links|Revised pick links|Original pick IDs|Revised Atlas IDs",
                [self.uid(g), self.city, a["layer"], a["publisher"], a["family"], a["role"], a["kind"],
                 a["language"], a["title"], url(a["url"]), a["byline"], a["published"], a["modified"],
                 a["retrieved"], a["ageBasis"], a["ageClass"], chronology(a), a["stops"], a["coverage"], a["note"],
                 join(url(z) for z in a["otherPages"].split()), yn(a["family"] in self.leaders),
                 *(topics[t] for t in "ASFRE"), len(before), len(after), self.ids(before), self.ids(after)])
        rank = 0
        for family in sorted(families, key=lambda f: (-self.families.get(f, 0), f)):
            articles = families[family]
            guides = [v for v in articles if v["layer"] == "Guide"]
            references = [v for v in articles if v["layer"] == "Reference"]
            if guides:
                rank += 1
            add("Publishers",
                "City|Publisher family|Guide rank|Top two family|Guide articles|Guide mentions|Reference articles|"
                "Reference mentions|Publisher labels|Guide languages|Guide roles|Before 2020|2020–23|2024–26|Undated",
                [self.city, family, rank if guides else "", yn(family in self.leaders), len(guides),
                 sum(int(z["stops"]) for z in guides), len(references), sum(int(z["stops"]) for z in references),
                 join(sorted({z["publisher"] for z in articles})), join(sorted({z["language"] for z in guides})),
                 join(sorted({z["role"] for z in guides})),
                 *(sum(z["ageClass"] == age for z in guides) for age in ("Before 2020", "2020–23", RECENT, "Undated"))])
        for i, q in enumerate(b.flags, 1):
            g = q["guide"]
            a = b.guides.get(g)
            u = q.get("url") or a["url"]
            assert not a or u == a["url"], (self.c, g, u)
            add("Cautions",
                "Caution ID|City|Layer|Guide ID|Page ID|Topic|Name|Flag|Reason|URL",
                [self.uid(f"C{i:04d}"), self.city, a["layer"] if a else "Outside register",
                 self.uid(g) if a else "", self.uid(g), GROUPS[q["topic"]], q["name"], q["flag"],
                 q["reason"], url(u)])

    def names(self):
        b = self.b
        add = self.tables.add
        for u in sorted(b.units, key=order):
            ms = b.units[u]
            k = b.key[u]
            p = self.live(k)
            rel = CODES[b.rel[u]]
            basis = b.basis[u]
            assert (basis == "Editorial check") == (u in b.touched)
            prs = self.proposals[u]
            if self.c == "sh":
                proposed = [r[-1] for r in prs]
                rule, rule_target, lexical, address = "", "", "", ""
            else:
                proposed = [r[1] for r in prs]
                code, rule_target = b.auto[u]
                rule = CODES[code]
                lexical, address = prs[0][2:4] if prs else ("", "")
            assert len(proposed) == len(set(proposed)) and all(v in b.pool for v in proposed)
            top = proposed[0] if proposed else ""
            eligible = self.draw["eligible"].get(u)
            state = CODES[eligible] if eligible else ""
            guides = [i for i in ms if b.named[i]["guide"] in b.real]
            add("Name-groups",
                "Name ID|City|Topic|Search name|Guide mentions|Reference mentions|Guide families|Match status|"
                "Match basis|Editorial check|Assessed ID|Assessed name|Candidate ID|Candidate name|Match note|"
                "Top proposal ID|Top proposal name|Top search score|Name signal|Location signal|Rule status|"
                "Rule candidate ID|Proposal count|Assessed proposal rank|Other proposed IDs in order|"
                "Status at draw if eligible|Sampled",
                [self.uid(u), self.city, GROUPS[u[0]], b.title[u], len(guides), len(ms) - len(guides), len(b.fam[u]),
                 rel, basis, yn(u in b.touched), self.uid(k), b.names.get(k, ""), self.uid(p), self.candidate_name(p),
                 b.note.get(u, ""), self.uid(top), b.names.get(top, ""), prs[0][0] if prs else "", lexical, address,
                 rule, self.uid(rule_target), len(prs), proposed.index(k) + 1 if k in proposed else "",
                 self.ids(proposed[1:]), state, yn(u in self.sample)])
            self.by_unit[u] = k, p, rel, basis
        for m, r in b.named.items():
            g = r["guide"]
            a = b.guides[g]
            u = b.un[m]
            k, p, rel, basis = self.by_unit[u]
            blocked = b.scope.get((k, g), "") if b.rel[u] == "=" else ""
            credit = g in b.real and b.rel[u] == "=" and not blocked
            example = g in b.real and u in self.places
            comparison = u if example else p if credit and p in self.places else ""
            assert not (example and credit)
            if comparison:
                assert m in self.named[comparison][g]
            add("Mentions",
                "Mention ID|City|Guide ID|Layer|Topic|Source name|Search name|Branch or context|Name ID|"
                "Match status|Match basis|Candidate ID|Candidate name|Scope exclusion|Direct guide link|"
                "Comparison ID|Atlas ID|Publisher|Publisher family|URL",
                [self.uid(m), self.city, self.uid(g), a["layer"], GROUPS[r["topic"]], r["sourceName"],
                 r["searchName"], r["detail"], self.uid(u), rel, basis, self.uid(p), self.candidate_name(p),
                 blocked, yn(credit), self.uid(comparison), self.uid(p) if credit and p in self.final else "",
                 a["publisher"], a["family"], a["url"]])

    def checks(self):
        b = self.b
        for k, g in sorted(set(self.extras) | set(b.scope)):
            a = b.guides[g]
            p = self.live(k)
            reg = self.register_hits.get((k, g), [])
            flag, name, reason = self.extras.get((k, g), ("", "", ""))
            scope = b.scope.get((k, g), "")
            reg_credit = bool(reg and not scope)
            text_credit = flag == "=" and not scope
            add = self.tables.add
            add("Article-checks",
                "City|Assessed ID|Candidate ID|Place|Guide ID|Publisher family|Registered mention IDs|"
                "Text search name|Text finding before exclusions|Text note|Scope exclusion|"
                "Register link|Text link|Comparison ID|Atlas ID|URL",
                [self.city, self.uid(k), self.uid(p), self.candidate_name(p), self.uid(g),
                 a["family"], self.ids(reg), name, CODES.get(flag, ""), reason, scope, yn(reg_credit),
                 yn(text_credit), self.uid(p) if p in self.places else "", self.uid(p) if p in self.final else "",
                 a["url"]])

    def sample_rows(self):
        b = self.b
        position = Counter()
        for u, q in self.sample.items():
            topic = u[0]
            position[topic] += 1
            m, g, checked = q["mention"], q["source"], q["k"]
            if checked == "-":
                checked = ""
            assert not checked or checked in b.pool
            key, target, rel, basis = self.by_unit[u]
            a = b.guides[g]
            r = b.named[m]
            assert b.un[m] == u and a["family"] == q["family"]
            direct = rel == "Direct" and (key, g) not in b.scope
            comparison = u if u in self.places else target if direct and target in self.places else ""
            pick = self.places[comparison] if direct and (target in self.earlier or target in self.final) else {}
            self.tables.add("Sample",
                "City|Topic|Draw rank|Eligible groups|Name ID|Status at draw|Mention ID|Source name|Search name|"
                "Branch or context|Guide ID|Publisher family|Checked against ID|Checked against name|Finding|"
                "Match status|Match basis|Candidate ID|Candidate name|Atlas ID|URL|Comparison ID|"
                "Direct guide link|Pick decision|Original rank|Revised rank",
                [self.city, GROUPS[topic], position[topic], q["n"], self.uid(u), CODES[q["state"]],
                 self.uid(m), r["sourceName"], r["searchName"], r["detail"], self.uid(g), q["family"],
                 self.uid(checked), b.names.get(checked, ""), q["why"], rel, basis, self.uid(target),
                 self.candidate_name(target),
                 self.uid(target) if direct and target in self.final else "", a["url"], self.uid(comparison),
                 yn(direct), pick.get("d", ""), pick.get("o") or "", pick.get("i") or ""])

    def article_order(self, x):
        """Display the latest dated article from each family first, matching Places.csv."""
        guide = self.b.guides
        ordered = sorted(x["h"], key=lambda g: (guide[g]["modified"] or guide[g]["published"] or "0000", g),
                         reverse=True)
        first, later = [], []
        seen = set()
        for g in ordered:
            family = guide[g]["family"]
            (later if family in seen else first).append(g)
            seen.add(family)
        return first + later, set(first)

    def choices(self):
        b = self.b
        add = self.tables.add
        for k, x in sorted(self.places.items(), key=lambda pair: (
                pair[1]["i"] or 10000, pair[1]["o"] or 10000, pair[1]["g"], pair[1]["n"], pair[0])):
            articles, first = self.article_order(x)
            example = x["d"] == "Other guide lead"
            old, new = x["b"], x["z"]
            role = "Revised pick" if new else "Removed pick" if old else "Name example" if example else "Candidate example"
            source = ("" if example else "Original candidate" if k in b.original else
                      "Earlier listing" if k in b.prior_evidence else "Later record")
            atlas_id = self.uid(k) if new else ""
            registered = set(self.named[k])
            if example:
                registered = set()
            original_route = ("" if not old else "Register" if x["hh"] else
                              "Text only" if x["orig"] else "No match")
            supported = any(b.guides[g]["ageClass"] == RECENT for g in articles)
            other = bool(set(x["f"]) - self.leaders)
            earlier_name = self.earlier.get(k, {}).get("name", "")
            add("Choices",
                "Comparison ID|City|Category|Place|Local name|District|Record type|Candidate ID|Atlas ID|"
                "Original name|Original rank|Revised rank|Decision|Decision reason|Original evidence|"
                "Original match|Original register articles|Original articles|Revised articles|Revised families|"
                "Guide articles|Publisher groups|Recent guide match|Match outside top two publishers|"
                "Guide IDs|Publisher families|Registered IDs|Text IDs|Excluded IDs|Related names|Listing source|Listing URL",
                [self.uid(k), self.city, GROUPS[x["g"]], x["n"], x["l"], x["a"], role, "" if example else self.uid(k),
                 atlas_id, earlier_name, x["o"] or "", x["i"] or "", x["d"], x["r"], source,
                 original_route, len(x["hh"]) if old else "", len(x["orig"]) if old else "",
                 len(x["h"]) if new else "", len(x["f"]) if new else "", len(x["h"]), len(x["f"]),
                 yn(supported) if not example else "", yn(other) if not example else "",
                 self.ids(articles), join(x["f"]), self.ids(g for g in articles if g in registered),
                 self.ids(g for g in articles if g in self.text[k]), self.ids(sorted(x.get("scope", {}))),
                 join(x["j"]), x["w"], url(x["u"])])

            for g in articles:
                a = b.guides[g]
                mentions = self.named[k].get(g, [])
                groups = sorted({b.un[m] for m in mentions}, key=order)
                route = ("Name example" if example else "Register and text" if mentions and g in self.text[k]
                         else "Register" if mentions else "Text")
                methods = sorted({b.basis[u] for u in groups})
                if g in self.text[k]:
                    methods.append("Text check")
                if old or new:
                    assert set(methods) <= {"Editorial check", "Text check"}, (self.c, k, g)
                add("Article-links",
                    "Comparison ID|City|Place|Category|Record type|Atlas ID|Guide ID|Route|Match basis|"
                    "Original register link|Original link|Revised link|Family vote|Publisher family|Publisher|"
                    "Age class|Top two family|Title|URL|Mention IDs|Name IDs|Source names|Text note",
                    [self.uid(k), self.city, x["n"], GROUPS[x["g"]], role, atlas_id, self.uid(g), route,
                     join(methods), yn(old and g in x["hh"]), yn(old and g in x["orig"]), yn(new),
                     yn(g in first and not example), a["family"], a["publisher"], a["ageClass"],
                     yn(a["family"] in self.leaders), a["title"], a["url"], self.ids(mentions), self.ids(groups),
                     join(dict.fromkeys(b.named[m]["sourceName"] for m in mentions)), self.text[k].get(g, "")])

    def export(self):
        self.register()
        self.names()
        self.checks()
        self.sample_rows()
        self.choices()


def comparisons(study, tables):
    for c in [None, *CITIES]:
        for g in [None, *GROUPS]:
            places = [x for x in study["places"] if (not c or x["c"] == c) and (not g or x["g"] == g)]
            original = [x for x in places if x["b"]]
            revised = [x for x in places if x["z"]]
            reg = sum(bool(x["hh"]) for x in original)
            original_yes = sum(bool(x["orig"]) for x in original)
            revised_yes = sum(bool(x["h"]) for x in revised)
            multi = sum(len(x["f"]) >= 2 for x in revised)
            beyond = sum(bool(set(x["f"]) - set(study["cities"][x["c"]]["top"])) for x in revised)
            recent = sum(any(study["src"][x["c"]][i]["ageClass"] == RECENT for i in x["h"]) for x in revised)
            decisions = Counter(x["d"] for x in places)
            if c and not g:
                assert study["cities"][c]["stats"] == [
                    len(original), reg, original_yes, len(revised), revised_yes, multi, beyond, recent], c
            tables.add("Comparison",
                "City|Category|Original picks|Named in register|Text only|Original with match|Original without match|"
                "Revised picks|Revised with match|Revised without match|One family|Two or more families|"
                "Beyond top two|With 2024–26 source|Kept|Added|Removed|Guide discovery|Guide reconsideration|"
                "Joint reconsideration|Independent check|Candidate examples|Name examples",
                [CITIES.get(c, "All cities"), GROUPS.get(g, "All categories"),
                 len(original), reg, original_yes - reg, original_yes, len(original) - original_yes,
                 len(revised), revised_yes, len(revised) - revised_yes, revised_yes - multi, multi, beyond, recent,
                 decisions["Kept"], sum(decisions[k] for k in PICK_CHANGES), decisions["Removed"],
                 *(decisions[k] for k in PICK_CHANGES),
                 sum(not x["b"] and not x["z"] and x["d"] != "Other guide lead" for x in places),
                 decisions["Other guide lead"]])


def run():
    digest = md(DOSSIER)
    study = js(DOSSIER)
    assert set(study["cities"]) == set(study["src"]) == set(CITIES), "Nine completed cities are required"
    assert study["labels"] == GROUPS
    assert len({(x["c"], x["k"]) for x in study["places"]}) == len(study["places"])
    assert all(x["c"] in CITIES for x in study["places"])
    versions = current_inputs(study)
    for c in CITIES:
        folder = ROOT / ("guides" if c == "sh" else f"books/{c}")
        assert (folder / "match/manual").is_dir(), "Missing editorial files"
    with TemporaryDirectory(dir=HERE, prefix="check-") as tmpdir:
        tmp = Path(tmpdir)
        with ExitStack() as files:
            tables = Tables(tmp, files)
            comparisons(study, tables)
            for c in CITIES:
                print(f"Reading {CITIES[c]}", flush=True)
                City(c, study, tables).export()
        assert tables.counts["Choices"] == len(study["places"])
        assert tables.counts["Sample"] == 450
        print(dict(tables.counts), flush=True)
        for f in ["README.md", "verify.py"]:
            shutil.copyfile(HERE / f, tmp / f)
        hashes = "".join(md(f) + "  " + f.name + "\n" for f in sorted(tmp.iterdir()))
        (tmp / "checksums.sha256").write_text(hashes, encoding="utf-8")
        subprocess.run([sys.executable, "-I", "-B", str(tmp / "verify.py")], check=True)
        assert md(DOSSIER) == digest, "The comparison changed during export. Run this script again."
        assert versions == current_inputs(study), "A city changed during export. Run this script again."
        DEST.mkdir(exist_ok=True)
        assert {p.name for p in DEST.iterdir()} <= {p.name for p in tmp.iterdir()}, "Unexpected previous files"
        for p in sorted(tmp.iterdir()):
            os.replace(p, DEST / p.name)
    print(f"Verified tables are ready in {DEST}")


if __name__ == "__main__":
    run()
