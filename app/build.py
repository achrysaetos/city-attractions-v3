"""Build the offline City Atlas from a web data file, database with maps or HTML export."""

import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from collections import Counter

APP = Path(__file__).resolve().parent
INDEX = '<script id="data" type="application/json">'
CLIENT = ("icons.js", "skylines.js", "map.js", "guide.js", "places.js",
          "world-data.js", "globe.js", "walk-cities.js", "routing.js", "walk-map.js", "walks.js", "app.js")


def read_tag(text, start=INDEX):
    _, opening, rest = text.partition(start)
    raw, closing, _ = rest.partition("</script>")
    if not opening or not closing:
        raise ValueError("Expected a City Atlas HTML export with an embedded map.")
    return json.loads(raw)


def validate(data):
    seen = set()
    if "sh" not in data["cities"] or set(data["cats"]) != set("ASFRE"):
        raise ValueError("This file does not contain the expected five-category atlas.")
    for code, city in data["cities"].items():
        if not re.fullmatch("[a-z]{2}", code):
            raise ValueError(f"Invalid city code {code!r}")
        rows = city["rows"]
        if not base64.b64decode(city["geo"], validate=True):
            raise ValueError(f"Missing map for {code}")
        if not rows or len(rows) != city["summary"]["visits"]:
            raise ValueError(f"Visit count mismatch in {code}")
        categories = Counter()
        for rank, item in enumerate(rows, 1):
            uid, cat = item["i"], item["c"]
            if uid in seen or not re.fullmatch(code + r"-[\w.-]+", uid):
                raise ValueError(f"Unexpected visit ID {uid!r}")
            seen.add(uid)
            categories[cat] += 1
            if rank != item["rank"] or cat not in data["cats"] or categories[cat] != item["cr"]:
                raise ValueError(f"Unexpected category or rank at {uid}")
            if not (-90 < item["y"] < 90 and -180 < item["x"] < 180):
                raise ValueError(f"Invalid coordinates at {uid}")
            if not ((item["level"] == "Essential") <= item["two"] <= item["four"]):
                raise ValueError(f"Trip lists must be cumulative at {uid}")
            if "guides" in item:
                picks = item["guides"]
                if (
                    not isinstance(picks, list)
                    or any(type(i) is not int or not 0 <= i < len(item["s"]) for i in picks)
                    or len(set(picks)) != len(picks)
                    or len(picks) == 1
                    or any(item["s"][i][0] not in ("A", "B") for i in picks)
                    or bool(picks) != (item["e"] != "Reviews")
                ):
                    raise ValueError(f"Invalid guide references at {uid}")
        for key, name in data["cats"].items():
            if city["balance"][name]["total"] != categories[key]:
                raise ValueError(f"Category count mismatch for {code} {name}")
    return seen


def payload(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def render(data):
    # Keep the original data separate from the application code. Escape HTML
    # delimiters so that a quoted source passage cannot terminate the JSON tag.
    raw = payload(data)
    code = "\n".join((APP / src).read_text(encoding="utf-8") for src in CLIENT)
    if "</script" in code.lower():
        raise ValueError("Inline script contains an HTML end tag.")
    output = (APP / "index.html").read_text(encoding="utf-8")
    css = "\n".join((APP / name).read_text(encoding="utf-8") for name in ("style.css", "globe.css", "walks.css"))
    # The same typography works on Pages and when the downloaded file is opened offline.
    assets = APP.parent / "data"
    inter = base64.b64encode((assets / "inter.woff2").read_bytes()).decode("ascii")
    css = css.replace("./data/inter.woff2", "data:font/woff2;base64," + inter)
    css += "\n/* " + (assets / "Inter-OFL.txt").read_text(encoding="utf-8") + " */"
    catalog = (APP / "walk-cities.js").read_text(encoding="utf8")
    editions = json.loads(catalog.split(" = ", 1)[1].strip().rstrip(";"))
    books = []
    for key, edition in editions.items():
        compressed = (assets / f"walks-{key}.bin").read_bytes()
        if hashlib.sha256(gzip.decompress(compressed)).hexdigest() != edition['digest']:
            raise ValueError(f"Walks changed for {key}. Run python3 walks/catalog.py")
        blob = base64.b64encode(compressed).decode("ascii")
        books.append(f'<script id="walkData-{key}" type="application/octet-stream">{blob}</script>')
    for key, value in [
        ("WALKS", "\n    ".join(books)),
        ("CSS", css),
        ("CLIENT", code),
        ("DATA", raw.replace("<", r"\u003c")),
    ]:
        token = f"<!--{key}-->"
        if output.count(token) != 1:
            raise ValueError(f"Missing or repeated template slot {key}")
        output = output.replace(token, value)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="data/atlas.bin, City-Atlas.sqlite or City-Atlas.html")
    parser.add_argument("-o", "--output", type=Path, default=APP.parent / "outputs" / "City-Atlas.html")
    parser.add_argument("--csv", type=Path, help="Also write the ranked UTF-8 spreadsheet")
    parser.add_argument("--web-data", type=Path, help="Also write a gzip-compressed Pages asset (.bin)")
    args = parser.parse_args()
    if args.output.resolve() == args.source.resolve():
        parser.error("Choose an output different from the source.")
    if args.output.suffix.lower() != ".html":
        parser.error("Use an .html output filename.")
    if args.csv and (args.csv.suffix.lower() != ".csv" or args.csv.resolve() == args.source.resolve()):
        parser.error("Choose a separate .csv file for the spreadsheet.")
    if args.web_data and (args.web_data.suffix != ".bin" or args.web_data.resolve() == args.source.resolve()):
        parser.error("Choose a separate .bin file for the web data.")
    if args.source.suffix.lower() in {".db", ".sqlite", ".sqlite3"}:
        from edition import read_database

        data = read_database(args.source)
    elif args.source.suffix.lower() == ".bin":
        with gzip.open(args.source, "rt", encoding="utf-8") as source:
            data = json.load(source)
    else:
        data = read_tag(args.source.read_text(encoding="utf-8"))
    ids = validate(data)
    output = render(data).encode("utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as tmp:
        tmp.write(output)
    os.replace(tmp.name, args.output)
    print(f"{args.output} · {len(ids):,} places · {len(output)/1e6:.1f} MB")
    if args.csv:
        from edition import write_csv

        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=args.csv.parent, mode="w", encoding="utf-8-sig",
                                         newline="", delete=False) as tmp:
            write_csv(data, tmp)
        os.replace(tmp.name, args.csv)
        print(f"{args.csv} · {len(ids):,} rows")
    if args.web_data:
        raw = payload(data).encode("utf-8")
        args.web_data.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=args.web_data.parent, delete=False) as tmp:
            tmp.write(gzip.compress(raw, compresslevel=6, mtime=0))
        os.replace(tmp.name, args.web_data)
        print(f"{args.web_data} · SHA-256 of JSON for app/pages.js · {hashlib.sha256(raw).hexdigest()}")


if __name__ == "__main__":
    main()
