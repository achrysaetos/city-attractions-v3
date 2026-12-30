# City Atlas

**2,982 ranked visits · 19 cities · 5 categories · 30 December 2026**

[Build the 19-city map](#rebuild-the-map-app) · [Research guide](ADDING-A-CITY.md) · [Database queries](queries.sql)

Paris, Rome, London, Barcelona, Amsterdam, Copenhagen and Zurich add **1,113 visits** and **484 named stops** inside larger visits. The first 12 cities keep their existing data, including ranks, IDs, trip selections and maps. The [hosted atlas](https://achrysaetos.github.io/city-attractions-v3/) follows the deployed version of `main`. Check the city count when choosing a [download](https://github.com/achrysaetos/city-attractions-v3/releases).

Choose a city, then filter by Areas, Sights, Food & Drink, Shops or Experiences. The two-week and four-week lists are cumulative pools of choices. Both include the Essentials. Optional places suit a particular interest, season or occasion.

The offline HTML contains the maps and place cards. The live site and external links need an internet connection. Review scores and practical details reflect the date of research.

| City | Essential | Two weeks | Four weeks | Full list |
|---|---:|---:|---:|---:|
| Shanghai | 24 | 86 | 147 | 183 |
| Tokyo | 28 | 92 | 174 | 220 |
| Kyoto | 24 | 81 | 139 | 166 |
| Osaka | 18 | 68 | 109 | 126 |
| Shenzhen | 16 | 54 | 83 | 90 |
| Beijing | 22 | 71 | 117 | 131 |
| Taipei | 24 | 85 | 154 | 168 |
| Hong Kong | 26 | 89 | 160 | 176 |
| Singapore | 29 | 95 | 183 | 203 |
| Bangkok | 29 | 77 | 151 | 160 |
| Seoul | 28 | 89 | 152 | 161 |
| Guangzhou | 19 | 50 | 79 | 85 |
| Paris | 34 | 100 | 196 | 198 |
| Rome | 34 | 93 | 157 | 158 |
| London | 38 | 113 | 248 | 251 |
| Barcelona | 30 | 78 | 131 | 138 |
| Amsterdam | 32 | 91 | 145 | 151 |
| Copenhagen | 28 | 79 | 130 | 132 |
| Zurich | 18 | 48 | 79 | 85 |
| **Total** | **501** | **1,539** | **2,734** | **2,982** |

### Rebuild the map app

From a clone of this revision, run the following command with Python 3.10 or newer. It uses the standard library and works offline. The compressed web data contains all 19 maps, the selected visits, sources and comparison notes. The full research database is optional for this step.

```sh
python3 app/build.py data/atlas.bin --csv outputs/City-Atlas.csv
```

To regenerate both outputs and the web data from the 19-city SQLite database, use the command below. The older nine-city database predates the embedded map layers. To reproduce that edition, pass its matching HTML as input.

```sh
python3 app/build.py City-Atlas.sqlite --csv outputs/City-Atlas.csv --web-data data/atlas.bin
```

GitHub Pages uses **Deploy from a branch → main → / (root)**. Jekyll assembles [index.html](index.html) from the same app sources. The [web loader](app/pages.js) downloads [data/atlas.bin](data/atlas.bin) from the same site, checks the SHA-256 digest of its uncompressed JSON and caches the verified copy when permitted. For a new edition, put the digest printed by the builder in `app/pages.js` and commit both files together. Keep the generated HTML, CSV and large database outside Git.

Open `outputs/City-Atlas.html` in a browser with JavaScript enabled. The app opens with all 183 Shanghai places. Select the city name to open the globe. Drag to rotate, pinch or scroll to zoom, and choose a pin, a label or a city in the list. Search accepts English and local names. On a phone, pull up the list for more room. Close the globe or select the current city to keep your filters and map position.

With the globe focused, use the arrow keys to rotate, **+** and **−** to zoom, and **Home** to fit the cities. Press **/** to search. In the search field, use **↓** to reach a result and **Enter** to open it.

Each city starts on **All**. Use **Filters → Trip length** to choose All, 2 weeks, or 4 weeks. Choose a category on the map. Check **Best** beside the sort control to see only Essentials. Uncheck it to return to the same trip length and category. Reset inside Filters clears just that menu. Reset next to the place count restores the whole city. Select a place or its map label for details. A numbered pin opens its group. Search includes local names and stops within larger visits. Press `/` to search and Escape to go back. The menu contains city comparisons, selection history, and CSV export.

Saved hearts and display preferences use browser storage. Before changing browsers or moving the file, use **Saved places → Manage saved places → Back up saved places**. Importing a backup merges matching IDs. **Map position → Use my location** is optional and requests one reading. The app keeps it in memory until you clear it, change cities, or reload. You can also pan and sort by the map center. Directions and source websites require a connection.

To run the optional offline browser tests with [Playwright for Python](https://playwright.dev/python/) and Chromium installed, run `python3 app/check.py outputs/City-Atlas.html`. Pass `--browser /path/to/chromium` to select an executable. Generated maps belong in release assets. The build leaves the original HTML and database unchanged.

The [globe](app/globe.js) uses the [bundled vector layer](app/world-data.js) from [Natural Earth](https://www.naturalearthdata.com/). It works offline. Pins use the city centers in the atlas, with a little spacing for nearby cities at low zoom. Adding a city does not require rebuilding the world layer. The optional [geography generator](app/make_world.py) documents the data sources and dependencies for updating the layer itself.

### Research and methodology

- **[How to add a city](ADDING-A-CITY.md)** covers both discovery searches, five category tests, review thresholds, independent recommendations and the final time trade-offs. The [offline handbook](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/Adding-a-city.html) includes a calculator, seven examples and reusable templates.
- The earlier [nine-city selection audit](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/City-Atlas-selection-audit.html) explores omissions, contested choices and reliance on individual sources.

### Seven European cities

The optional `City-Atlas-research.html` report lets you search all 3,836 European decisions offline. You can compare the sources behind a choice, see why a place missed the cut and find stops listed within another visit. Save it beside `City-Atlas.html` to open a selected place on the map.

| City | Areas | Sights | Food & Drink | Shops | Experiences | Both tests | Reviews only | Editorial only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Paris | 27 | 49 | 75 | 21 | 26 | 98 | 45 | 55 |
| Rome | 21 | 43 | 62 | 12 | 20 | 80 | 26 | 52 |
| London | 35 | 69 | 91 | 20 | 36 | 142 | 43 | 66 |
| Barcelona | 17 | 34 | 49 | 15 | 23 | 63 | 38 | 37 |
| Amsterdam | 21 | 37 | 50 | 13 | 30 | 77 | 33 | 41 |
| Copenhagen | 19 | 32 | 46 | 13 | 22 | 57 | 36 | 39 |
| Zurich | 9 | 20 | 26 | 8 | 22 | 41 | 22 | 22 |
| **Europe** | **149** | **284** | **399** | **102** | **179** | **558** | **243** | **312** |

The first comparison used 46,504 public listing observations and 2,131 guide and reference pages from 155 source families. After follow-up research the seven studies contain 50,945 public observations, 40,493 extracted mentions and 3,836 explicit decisions. The discovery totals include duplicates, passing references and leads that went no further. Only specific recommendations from independent origins can form a qualifying pair.

The first ranking contained 1,011 visits. Checks of branches, weak evidence and district gaps added 69 and removed one. At Rome’s Freni e Frizioni, the direct restaurant listing contradicted the rounded rating elsewhere. A final comparison against 274 pages from publishers held out of each city’s earlier search added 34 visits. Of these, 28 were new to the decision register and six were reconsiderations, including the Hunterian Museum in London. Another 484 stops have directions inside larger visits. For example, look for the Ceremony of the Keys under the Tower of London.

Evidence and traveler judgment answer different questions. Among the 149 areas, 70 relied on independent recommendations alone. Among the 179 experiences, 76 relied on reviews alone. A rating belongs to a particular visit, so a stadium’s popularity cannot qualify a match. Weak public feedback kept Freetown Christiania and Porta Portese on the watchlist. A change in access or visitor experience could justify a new assessment.

The search covered 111 districts, with ranked visits in 99. The city boundaries include Vatican City with Rome and Frederiksberg with Copenhagen. Paris follows the commune and London covers Greater London. Day trips such as Versailles, Windsor and the Louisiana Museum in Humlebæk fall outside these guides. Coverage is less certain for changing performances, seasonal visits and smaller businesses. Zurich had the smallest initial set of guide and reference pages. Check the venue before making a special trip.

European map layers use [OpenStreetMap](https://www.openstreetmap.org/copyright) under ODbL 1.0, with extracts from [BBBike](https://download.bbbike.org/osm/bbbike/) and [OpenStreetMap France](https://download.openstreetmap.fr/). District data also comes from the [City of Amsterdam](https://data.amsterdam.nl/) and [City of Copenhagen](https://data.kk.dk/). Some Paris addresses use the [Base Adresse Nationale](https://adresse.data.gouv.fr/) from 30 December 2026 under [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).

### Bangkok, Seoul and Guangzhou

| City | Areas | Sights | Food & Drink | Shops | Experiences | Both tests | Reviews only | Editorial only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bangkok | 33 | 34 | 52 | 14 | 27 | 79 | 43 | 38 |
| Seoul | 31 | 41 | 49 | 13 | 27 | 63 | 46 | 52 |
| Guangzhou | 18 | 29 | 22 | 4 | 12 | 24 | 37 | 24 |

Public listings and editorial recommendations were collected separately before matching by location, branch and activity. The three studies contain 25,659 listing observations, 10,629 extracted mentions and 1,952 individual decisions. Counts include duplicates, related venues and unconfirmed leads. A guide mention earns credit only after its origin, date and recommendation are checked. Each visit also competes for limited travel time against similar options.

The first ranking had 403 visits. Follow-up checks added Miro Sikdang. Opening six reserved publishers and validating their leads added Dapsimni Antiques Market and moved Yongma Land from the watchlist to Optional. The two passes added 15 stops to existing visits and left the Essentials unchanged. This is a check on omissions, with no estimate of complete coverage.

Scope follows municipal boundaries. The search had public candidates in all 86 districts. The strongest remaining uncertainties are small neighborhood businesses in Bangkok, Korean-language places outside the accessible review platforms in Seoul, and craft retailers, workshops and small kitchens in Guangzhou. Guangzhou had the thinnest cross-platform coverage. Shopping streets and markets appear under Areas when the draw is exploring the district.

## Using the updated database

**Start with `atlas_list`.** The original 1,679-place public review study remains available in `places`. The original `metadata` entry dates that study. See `atlas_readme` for the newer selection date, evidence rules and history.

```sql
SELECT city_rank, place, category, desirability, priority_reason, visit_id
FROM atlas_list
WHERE city = 'Shanghai' AND two_week_pick = 1
ORDER BY city_rank;
```

| Question | Where to look |
|---|---|
| What earned a spot? | `atlas_list` contains ranks, priorities, trip flags, practical advice and pins. `atlas_city_summary` and `atlas_balance` give totals. |
| How did it qualify? | 1,398 pass both tests, 705 qualify on public reviews alone and 879 on independent editorial support alone. `admission` holds `Both`, `Reviews` or `Editorial`. |
| Which ratings and recommendations apply? | Read `atlas_reviews` by `visit_id` and `atlas_evidence` by `case_id`. `in_valid_pair = 1` identifies passages in qualifying pairs. Aggregate these separately to avoid multiplying rows. |
| Which alternatives lost their place? | `atlas_selection_review` records the latest comparison for each city. `atlas_decisions` includes earlier assessments, `atlas_watchlist` preserves promising cases and `atlas_inclusions` records named stops inside larger visits. |
| How can I trace prior versions? | `atlas_prior_*`, `atlas_previous` and `shanghai_*` preserve intermediate stages. `atlas_previous` uses the 214-place comparison for Shanghai and the pre-balance lists for the other eight cities. |
| How do I compare all 19 cities? | Use `atlas_listings` for the listing pool and `atlas_rules` for all 380 review rules. Historical tables such as `listings` and `admission_rules` retain their original rows. |
| How were the ten additions researched? | Start with `atlas_city_research`, `atlas_district_coverage` and `atlas_checklist`. Inspect `atlas_screening`, `atlas_observations` and `atlas_nominations` for discovery, including tentative matches. |
| Why was a lead dropped? | Join `atlas_decisions` to `atlas_assessments` by `case_id`. See `atlas_case_reviews` for counted and excluded ratings, `atlas_challenge` for changes and `atlas_source_quality` for sensitivity to individual sources. |
| What can I recover? | `atlas_data_files` indexes the new research archive. It includes the opening registers, normalized observations, rules and decision checkpoints. The database preserves citations, locators and judgments. Full third-party articles are outside this archive. |

See [example queries](queries.sql) for current and historical records. The two-week and four-week selections are editorial judgments. Neither agreement between sources nor the audit gives a measured completeness rate.

## Verify a copy

From the folder containing the supplied files, use `sha256sum --check SHA256SUMS.txt`. From the repository root, point these commands at the corresponding database. The last command extracts the European scope and the original plan for the independent check from the 19-city database.

```sh
python3 atlas.py summary City-Atlas.sqlite
python3 atlas.py verify City-Atlas.sqlite
python3 atlas.py extract City-Atlas.sqlite research::europe/notes/scope.md outputs/europe-scope.md
```

The summary selects the appropriate tables for each release. Verification checks the current trip selections when present, then the preserved research. The build command below reproduces only the earlier public review study.

## December 28 archive

The [previous database release](https://github.com/achrysaetos/city-attractions-v3/releases/tag/v2026.12.28) preserves 1,679 places and 252 outings. [Earlier maps and travel files](https://github.com/achrysaetos/city-attractions-v3/tree/v2026.12.28/outputs/five-category-atlas) include the workbook, field guide, GeoJSON and KML from that edition. [Browse the 4,037-file research snapshot](https://github.com/achrysaetos/city-attractions-v3/tree/research-2026-12-28).

### How to follow a place in the original study

| Question | Where to look |
|---|---|
| What made the final list? | `places` has all 73 published fields. The key is `atlas_id`. |
| Why was a place included or excluded? | `candidates` contains 37,925 decisions. A selected place’s `atlas_id` equals its `candidate_id`. |
| Which ratings support that decision? | `listings` has 54,166 source rows. `place_listings` gives the 3,590 supporting rows for the selected places. |
| Who recommended the place? | `place_guides` has 6,378 direct links to 1,218 selected places. See `guide_links` and `guide_assessments` for prior and indirect comparisons. |
| What was named in the sources? | `guides` and `mentions` distinguish 2,661 guides and 31,782 mentions from 715 supporting references and 4,702 reference mentions. `name_groups` includes unresolved names. |
| What happened to a search lead? | `search_leads` and `lead_links` retain the supplied keys. Four references resolved through listing IDs. |
| Where are the walks and exceptions? | `outings`, `outing_stops`, `area_notes` and `area_guides` describe routes and unranked areas. `second_look` keeps the 13 Shanghai follow-up cases separate. |
| Where are the other checks? | `datasets` indexes all 60 release tables. `study_rows` stores supporting tables row by row as JSON with SQL-friendly field names. |

Each listing has a `candidate_keys` identity. The 10,213 rows in `unassessed_listings` carried an outside-scope or closure flag without a separate decision. A flag reflects the observation at the time of research. It does not establish current operating status.

For example, The Bund is `sh-c75611`. It has three supporting listings and 31 direct article links. Query each relationship separately or aggregate before joining. Joining both one-to-many tables first would inflate the counts. [Example queries](queries.sql) cover this and other common lookups.

### Discovery and preservation

- `discovery_files` indexes 37,613 original paths across the five archived research sets. A path can represent repeated content, a list, an unsuccessful lookup or a snapshot. File counts do not count places.
- `raw_observations` exposes the 25,479 JSON paths from three rounds plus 44 tourism extracts. `observations_by_content` collapses byte-identical repeats. `listing_files` is an exact URL join, so it cannot establish identity on its own.
- `documents` stores each distinct payload once. Raw observations are SQL-readable JSON. Larger supporting files can be extracted without changing their stored bytes.
- The source archive already documented 2,794 changes, such as removing page text, masking URL parameters and shortening error traces. `source_sha256` records the earlier digest. `sha256` identifies the archived bytes actually available. All 4,225 JSON files from the current observation round retain their original bytes.
- `repository_files` inventories the 4,037 original tracked paths, with `embedded` indicating whether a file can be recovered from the database. All CSVs and structured research files are included. `edition_files` preserves earlier tabular releases. The Git snapshot retains the complete source, design assets, original ZIPs and rendered outputs.
- The database covers the checked-in research, including its documented redactions. It does not reconstruct temporary downloads, private workspace material, or text removed before archival. See the [research method](https://github.com/achrysaetos/city-attractions-v3/blob/6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339/atlas3/delivery/City-Atlas/Method/Notes.md) and [credits](https://github.com/achrysaetos/city-attractions-v3/blob/6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339/atlas3/delivery/City-Atlas/Credits.txt). Map data © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).

### Rebuild the original snapshot

To build from the original research, use a full Git clone containing [commit 6c3bf4e](https://github.com/achrysaetos/city-attractions-v3/tree/6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339), Python 3.12 and SQLite with JSON support. All data checks run offline. Use a new filename so the current database stays intact.

```sh
python3 atlas.py build Review-study.sqlite
python3 atlas.py verify Review-study.sqlite
python3 atlas.py summary Review-study.sqlite
python3 atlas.py extract Review-study.sqlite atlas3/delivery/City-Atlas/Places.csv saved-places.csv
```

Verification checks database integrity, foreign keys, ranks, guide and listing membership, every field in the published tables and the embedded file hashes. It tests fidelity to the stored research. Current conditions and the quality of recommendations require separate judgment. To compare the underlying research with a future edition, preserve this snapshot and use stable IDs to identify changes.
