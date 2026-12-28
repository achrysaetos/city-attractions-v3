# Rebuild the December 2026 edition

You can use all the published files offline without installing build dependencies. For the release integrity check, run `python3 -B atlas3/delivery/City-Atlas/verify.py` from the repository root.

## Interactive pages

The following commands use Python 3.12 and the saved public observations and editorial decisions. Run them in order from the repository root. The edition date keeps the guide comparison reproducible when run later.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-map.txt
ATLAS_EDITION_DATE=2026-12-28 python3 -B atlas3/books/study.py
python3 -B atlas3/tools/web.py final builds/City-Atlas.html
python3 -B atlas3/tools/report.py
python3 -B atlas3/tools/entrance.py
python3 -B atlas3/analysis_shanghai/build.py
```

The first three HTML files go to `atlas3/builds`. The launch page goes to `atlas3/documentation/START.html`. The Shanghai supplement goes to `outputs/five-category-atlas`. To compare the four rebuilt pages with the release on macOS or Linux, run

```sh
for name in City-Atlas Guide-Comparison Coverage
do
  cmp "atlas3/builds/$name.html" "atlas3/delivery/City-Atlas/$name.html" || exit 1
done
cmp atlas3/documentation/START.html atlas3/delivery/City-Atlas/START.html
```

## Research records

- [The release method](atlas3/delivery/City-Atlas/Method/Notes.md) describes the five categories, admission tests, ranking, identity matching and sensitivity analysis.
- `atlas3/guides` holds the Shanghai guide study. `atlas3/books` holds the eight later city studies and reconciliation code. Their original manifests preserve the sampling seeds. The manifests also record hashes for collection instructions. The replay checks all data files and skips absent instruction documents.
- The original review inputs are in `atlas3/archive`. The comparison pools, corrections and selected records are in `atlas3/candidate`, `atlas3/staging` and `atlas3/final`. Map data and fonts are in `atlas3/tiles`, `atlas3/common/geo` and `atlas2`. See the [credits](atlas3/delivery/City-Atlas/Credits.txt) for attributions.
- The [print sampler](atlas3/printbook/README.md) has a separate build. The [workbook source](atlas3/workbook) uses the original spreadsheet environment with `@oai/artifact-tool` and its `container_tools` styling and validation scripts. Those environment dependencies are external. The finished XLSX and offline release verifier are included.
- The collection scripts record the original research process. Some reference workspace paths and live services. Downloaded pages, large raw map extracts, local packages, browser profiles and temporary files are excluded. The rebuild above does not need them.
