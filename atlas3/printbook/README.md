# Nine cities, eighteen outings

The file `Field-Guide.pdf` is the A5 print sampler for the December 2026 City Atlas. The 18 outings match the atlas sequences exactly. Each city has a pair of consecutive pages for double-sided printing and one optional stop on pages 21–23. The sampler draws on 74 approved records, covering all five categories in every city.

## Rebuild and check

Run from the repository root.

```sh
cd atlas3/printbook
python3 build.py && python3 verify.py
```

The build reads nine `../final/*.json` files and their corresponding `../staging/*.walks.tsv` files. The map artwork comes from `../tiles/*.bin`, `../tiles/*.roads` and station or landmark records under `../../atlas2/geo/`. Font instances derive from the OFL-licensed files under `../../atlas2/fonts/`. Both scripts work offline. Required Python packages are ReportLab, fontTools, Pillow, PyMuPDF and pypdf. Verification also uses the installed Poppler utilities and ZBar library.

All derived files except the PDF are under `tmp/pdfs/`. Removing this directory after checking the proof is safe. The next build recreates it. The Python applications only read the atlas inputs.

## Editorial choices

- `fieldnotes.py` holds the outing choices, display labels, practical notes, and suggested time allowances. The times are planning estimates. The sampler draws on published information. It does not represent a field visit.
- `bookdata.py` resolves each record by its atlas key. A ranking adjustment does not change a plan. If the sequence changes or a stop drops out, compare the current routes and update `fieldnotes.py` accordingly. Check the positioning of station labels and landmarks in `localmaps.py` when changing a route.
- `reviewed-access.json` is the set of 14 published access notes checked against the printed advice. The build flags a change to one of these notes so the corresponding printed wording can be reviewed and the snapshot updated together. Current map links, source links, notice dates, and station context should also be checked when preparing a new edition.
- Every numbered pin and Map link uses the atlas navigation URL. The two separate entry points in the extra stops are Central Star Ferry Pier 7 and Tanglin Gate. Text labels link to the source site or supporting listing. Separate access links appear where the advisory has a different source. The printed maps are north-up locators with a local scale. Distinct numbered pins avoid suggesting a surveyed path between stops.
- The main maps use the same simplified OpenStreetMap geometry as the full atlas. Page 24 gives the mapping attribution, licence links and data source. Each map page also links to the OpenStreetMap attribution.

## Proof

`verify.py` checks the actual PDF against the nine city records. It compares every destination, every link rectangle, bookmark order, projected points, glyph extents, native labels and narrative text. It tests the QR patterns against source targets at five resolutions using MuPDF and once more with Poppler. These checks establish target consistency and offline decodability. They do not test live website availability.

- `tmp/pdfs/qa.json` contains verification counts and hashes of the PDF, build scripts and the source files used for the check.
- `tmp/pdfs/overview-*.png` shows all 24 pages in six proof sheets.
- `tmp/pdfs/proof-*.png` shows a single page at 180 dpi.
- `tmp/pdfs/scripts.png` shows neighbouring Poppler and MuPDF renderings of selected Chinese and Japanese name lines.
- `tmp/pdfs/manifest.json` records the measured layout and link destinations.
