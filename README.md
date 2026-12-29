# City Atlas

**1,463 ranked visits · 9 cities · 5 categories · 29 December 2026**

[**Open the interactive atlas**](https://achrysaetos.github.io/city-attractions-v3/)

[Download the offline map](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/City-Atlas.html) · [Ranked CSV](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/City-Atlas.csv) · [SQLite database, 480 MiB](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/City-Atlas.sqlite) · [Database checksum](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/SHA256SUMS.txt) · [All six downloads and release notes](https://github.com/achrysaetos/city-attractions-v3/releases/tag/v2026.12.29)

Open the live atlas or download the offline edition. Tap the current city name in the live atlas to open the globe. Tap any city label to switch, or choose **Grid** for illustrated cards with local names and place counts.

Filter by Areas, Sights, Food & Drink, Shops or Experiences. The two-week and four-week lists are cumulative pools of choices. Both include the Essentials. Optional places suit a particular interest, season or occasion.

Download the map for offline use. The live site and external links need an internet connection. Review scores and practical details reflect the date of research.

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
| **Total** | **211** | **721** | **1,266** | **1,463** |

### Rebuild the map app

Each push to `main` updates the [live atlas](https://achrysaetos.github.io/city-attractions-v3/) through GitHub Pages’ built-in **pages build and deployment** workflow. Keep the Pages source set to **Deploy from a branch → main → / (root)**. Jekyll assembles [index.html](index.html) from the same app sources as the offline build. No generated map needs to be committed.

The first visit needs a connection. The [web loader](app/pages.js) reads the map from the exact commit tagged `v2026.12.29`, checks its SHA-256 checksum and uses only its JSON data. Browsers that allow local storage can reuse the verified copy. For a new edition, update the source URL, checksum and offline link in the loader together.

The [app source](app/) builds a single offline HTML file. It reads the structured data block from the 29 December map linked above, including the simplified OpenStreetMap geometry, ranks, annotations, and sources. You can also rebuild from an HTML file made by this version. The builder uses Python 3.10 or newer and the standard library.

The globe uses [Natural Earth 1 with shaded relief and water](https://naturalearth.s3.amazonaws.com/50m_raster/NE1_50M_SR_W.zip), a public-domain world map. Pages loads [the terrain](assets/earth.webp) on first use. The offline builder embeds it directly. The original December release predates the globe.

```sh
python3 app/build.py City-Atlas.html
```

Open `outputs/City-Atlas.html` in a browser with JavaScript enabled. The app opens with all 183 Shanghai places. Tap Shanghai to open the globe. Drag or use the arrow keys to rotate it. Pinch, scroll or use + and − to zoom. **Show all cities** or the Home key restores the opening view.

Each city starts on **All**. Use **Filters → Trip length** to choose All, 2 weeks, or 4 weeks. Choose a category on the map. Check **Best** beside the sort control to see only Essentials. Uncheck it to return to the same trip length and category. Reset inside Filters clears just that menu. Reset next to the place count restores the whole city. Select a place or its map label for details. A numbered pin opens its group. Search includes local names and stops within larger visits. Press `/` to search and Escape to go back. The menu contains city comparisons, selection history, and CSV export.

Saved hearts and display preferences use browser storage. Before changing browsers or moving the file, use **Saved places → Manage saved places → Back up saved places**. Importing a backup merges matching IDs. **Map position → Use my location** is optional and requests one reading. The app keeps it in memory until you clear it, change cities, or reload. You can also pan and sort by the map center. Directions and source websites require a connection.

To run the optional offline browser tests with [Playwright for Python](https://playwright.dev/python/) and Chromium installed, run `python3 app/check.py outputs/City-Atlas.html`. Pass `--browser /path/to/chromium` to select an executable. Generated maps belong in release assets. The build leaves the original HTML and database unchanged.

### Research and methodology

- **[How to add a city](ADDING-A-CITY.md)** covers both discovery searches, five category tests, review thresholds, independent recommendations and the final time trade-offs. The [offline handbook](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/Adding-a-city.html) includes a calculator, seven examples and reusable templates.
- The [selection audit](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.29/City-Atlas-selection-audit.html) explores omissions, contested choices and reliance on individual sources. Its second opinions leave the published selections unchanged.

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
| How did it qualify? | 674 pass both tests, 336 qualify on public reviews alone and 453 on independent editorial support alone. `admission` holds `Both`, `Reviews` or `Editorial`. |
| Which ratings and recommendations apply? | Read `atlas_reviews` by `visit_id` and `atlas_evidence` by `case_id`. `in_valid_pair = 1` identifies passages in qualifying pairs. Aggregate these separately to avoid multiplying rows. |
| Which alternatives lost their place? | `atlas_selection_review` records the latest comparison for each city. `atlas_decisions` includes earlier assessments, `atlas_watchlist` preserves promising cases and `atlas_inclusions` records named stops inside larger visits. |
| How can I trace prior versions? | `atlas_prior_*`, `atlas_previous` and `shanghai_*` preserve intermediate stages. `atlas_previous` uses the 214-place comparison for Shanghai and the pre-balance lists for the other eight cities. |

See [example queries](queries.sql) for current and historical records. The two-week and four-week selections are editorial judgments. Neither agreement between sources nor the audit gives a measured completeness rate.

## Download and verify

From a clean directory, with GitHub CLI access to the repository, download the database and its SHA-256 checksum. Run the Python commands from a clone of this revision with the downloaded database in the working directory, or provide its path.

```sh
gh release download v2026.12.29 --repo achrysaetos/city-attractions-v3 --pattern City-Atlas.sqlite --pattern SHA256SUMS.txt
sha256sum --check SHA256SUMS.txt
python3 atlas.py summary City-Atlas.sqlite
python3 atlas.py verify City-Atlas.sqlite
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
