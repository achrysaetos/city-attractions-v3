"""Build a standalone offline City Atlas using a map from the same data edition."""

import argparse
import base64
import json
import os
from pathlib import Path
import re
import tempfile
from collections import Counter

APP = Path(__file__).resolve().parent
INDEX = '<script id="data" type="application/json">'
CLIENT = ("icons.js", "skylines.js", "map.js", "globe.js", "guide.js", "places.js", "app.js")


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
        for key, name in data["cats"].items():
            if city["balance"][name]["total"] != categories[key]:
                raise ValueError(f"Category count mismatch for {code} {name}")
    return seen


def render(data):
    # Keep the original data separate from the application code. Escape HTML
    # delimiters so that a quoted source passage cannot terminate the JSON tag.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    code = "\n".join((APP / src).read_text(encoding="utf-8") for src in CLIENT)
    # Pages can load the globe on demand. The portable file must also work offline.
    asset = "assets/earth.webp"
    if code.count(asset) != 1:
        raise ValueError("Expected one globe texture reference.")
    texture = base64.b64encode((APP.parent / asset).read_bytes()).decode("ascii")
    code = code.replace(asset, "data:image/webp;base64," + texture)
    if "</script" in code.lower():
        raise ValueError("Inline script contains an HTML end tag.")
    output = (APP / "index.html").read_text(encoding="utf-8")
    for key, value in [
        ("CSS", (APP / "style.css").read_text(encoding="utf-8")),
        ("CLIENT", code),
        ("DATA", payload.replace("<", r"\u003c")),
    ]:
        token = f"<!--{key}-->"
        if output.count(token) != 1:
            raise ValueError(f"Missing or repeated template slot {key}")
        output = output.replace(token, value)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original or rebuilt City-Atlas.html")
    parser.add_argument("-o", "--output", type=Path, default=APP.parent / "outputs" / "City-Atlas.html")
    args = parser.parse_args()
    if args.output.resolve() == args.source.resolve():
        parser.error("Choose an output different from the source.")
    if args.output.suffix.lower() != ".html":
        parser.error("Use an .html output filename.")
    data = read_tag(args.source.read_text(encoding="utf-8"))
    ids = validate(data)
    output = render(data).encode("utf-8")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as tmp:
        tmp.write(output)
    os.replace(tmp.name, args.output)
    print(f"{args.output} · {len(ids):,} places · {len(output)/1e6:.1f} MB")


if __name__ == "__main__":
    main()
