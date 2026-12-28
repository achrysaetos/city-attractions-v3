# City Atlas

**1,679 ranked places · 9 cities · 5 categories · 252 outings**

**[Download City-Atlas.sqlite](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.28/City-Atlas.sqlite)** · 460 MiB · [Release notes](https://github.com/achrysaetos/city-attractions-v3/releases/tag/v2026.12.28) · [SHA-256 checksum](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.28/SHA256SUMS.txt)

Open the downloaded database in an SQLite client. Start with **`places`** for the ranked list or **`city_summary`** to compare coverage across cities. This edition reflects the research available on 28 December 2026. [Browse the original 4,037-file research snapshot](https://github.com/achrysaetos/city-attractions-v3/tree/research-2026-12-28).

```sql
SELECT city_rank, place, district, category, lead_stars, lead_count, guide_matches
FROM places
WHERE city = 'Shanghai'
ORDER BY city_rank
LIMIT 10;
```

You can also download the [offline map](outputs/five-category-atlas/City-Atlas.html), [ranked CSV](outputs/five-category-atlas/Places.csv), [Excel workbook](outputs/five-category-atlas/City-Atlas.xlsx) or [published travel package](outputs/five-category-atlas/City-Atlas-complete.zip). The travel package predates the SQLite project. The [Shanghai follow-up](outputs/five-category-atlas/Shanghai-second-look.html) is a separate study.

## How to follow a place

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

## Discovery and preservation

- `discovery_files` indexes 37,613 original paths across the five archived research sets. A path can represent repeated content, a list, an unsuccessful lookup or a snapshot. File counts do not count places.
- `raw_observations` exposes the 25,479 JSON paths from three rounds plus 44 tourism extracts. `observations_by_content` collapses byte-identical repeats. `listing_files` is an exact URL join, so it cannot establish identity on its own.
- `documents` stores each distinct payload once. Raw observations are SQL-readable JSON. Larger supporting files can be extracted without changing their stored bytes.
- The source archive already documented 2,794 changes, such as removing page text, masking URL parameters and shortening error traces. `source_sha256` records the earlier digest. `sha256` identifies the archived bytes actually available. All 4,225 JSON files from the current observation round retain their original bytes.
- `repository_files` inventories the 4,037 original tracked paths, with `embedded` indicating whether a file can be recovered from the database. All CSVs and structured research files are included. `edition_files` preserves earlier tabular releases. The Git snapshot retains the complete source, design assets, original ZIPs and rendered outputs.
- The database covers the checked-in research, including its documented redactions. It does not reconstruct temporary downloads, private workspace material, or text removed before archival. See the [research method](https://github.com/achrysaetos/city-attractions-v3/blob/6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339/atlas3/delivery/City-Atlas/Method/Notes.md) and [credits](https://github.com/achrysaetos/city-attractions-v3/blob/6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339/atlas3/delivery/City-Atlas/Credits.txt). Map data © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright).

## Rebuild, check or extract

The database is a release asset. To download it from a terminal with the GitHub CLI and check its integrity, run the following in a folder without an existing copy.

```sh
gh release download v2026.12.28 --repo achrysaetos/city-attractions-v3 --pattern City-Atlas.sqlite --pattern SHA256SUMS.txt
sha256sum --check SHA256SUMS.txt
```

To build from the original research, use a full Git clone containing [commit 6c3bf4e](https://github.com/achrysaetos/city-attractions-v3/tree/6c3bf4efc1d7c8d4bb91bec7ffe8bf76df063339), Python 3.12 and SQLite with JSON support. All data checks run offline. Skip the build command if you already downloaded the database.

```sh
python3 atlas.py build City-Atlas.sqlite
python3 atlas.py verify City-Atlas.sqlite
python3 atlas.py summary City-Atlas.sqlite
python3 atlas.py extract City-Atlas.sqlite atlas3/delivery/City-Atlas/Places.csv saved-places.csv
```

Verification checks database integrity, foreign keys, ranks, guide and listing membership, every field in the published tables and the embedded file hashes. It tests fidelity to the stored research. Current conditions and the quality of recommendations require separate judgment. To compare the underlying research with a future edition, preserve this snapshot and use stable IDs to identify changes.
