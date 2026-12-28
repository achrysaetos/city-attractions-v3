# City Atlas

**Nine cities · 1,679 ranked visits · 252 outings · December 2026**

Extract the whole folder. Open [START.html](START.html) in a browser and type a place name, dish or district. Search includes local names and alternate spellings. Click a city to browse, or choose a result to go straight to its pin.

[City-Atlas.html](City-Atlas.html) is the complete interactive atlas. It also works as a standalone file. The map shows one city at a time. The opening page, map, decision search and guide comparison work offline with JavaScript enabled. External maps, booking sites and source links need a connection. Use an actual browser if a file preview displays a blank page.

## Planning a day

1. **For a first visit**, choose a city and filter for Signature visits. These earned the highest marks for both distinctiveness and the payoff for a traveler. Each card explains what to look for, try or order. The city rank stays on the card when you change the sort.
2. **For a neighborhood walk**, choose Areas. Follow the link to more areas covered by walks, or open the walks menu. The 186 ranked areas have their own review evidence. A further 175 area notes help locate streets, districts and markets that have no separate rank. Try the former French Concession in Shanghai or Nakazakicho in Osaka.
3. **For a specific interest**, use the five category filters, district choices and search box. Try a dish, a craft or a nearby station. Select a place to see its review sources and guide links. Use Evidence index to see the order from review data alone. Strongest support is a particularly strict filter for agreement and stability.
4. **To keep a shortlist**, use the bookmark beside a place. In Saved, use Export all to keep a CSV. Use Import CSV in the new copy to bring back recognized IDs. This also works for an earlier nine-city export. Browser storage for downloaded files varies with the browser, file path and device. A removed ID may be skipped.
5. **Before leaving**, check dates, reservations, last admission, cost and current access. Map lines and distances join pins directly. A bridge, gate, hill or building entrance can change the real journey. Treat the suggested order as a starting point.

## What is in each city

| City | Areas | Sights | Food & Drink | Shops | Experiences | Total | Signature | Outings |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Shanghai | 26 | 53 | 40 | 9 | 20 | 148 | 44 | 22 |
| Tokyo | 32 | 128 | 110 | 43 | 55 | 368 | 73 | 63 |
| Kyoto | 12 | 88 | 58 | 9 | 29 | 196 | 68 | 28 |
| Osaka | 13 | 26 | 47 | 6 | 24 | 116 | 21 | 15 |
| Shenzhen | 14 | 19 | 13 | 3 | 7 | 56 | 16 | 13 |
| Beijing | 18 | 81 | 41 | 5 | 17 | 162 | 42 | 23 |
| Taipei | 32 | 90 | 45 | 11 | 19 | 197 | 52 | 26 |
| Hong Kong | 23 | 59 | 55 | 7 | 21 | 165 | 47 | 24 |
| Singapore | 16 | 81 | 116 | 14 | 44 | 271 | 72 | 38 |
| **Total** | **186** | **625** | **525** | **107** | **236** | **1,679** | **435** | **252** |

Rank starts at one in each city. Each visit has one primary category. The city limit is 500, with no minimum. The evidence is strongest for established sights and central walks. Small operators, specialist shops and individual food stalls are easier to miss. The Shenzhen list has especially thin coverage.

## Pick the right file

| I want to… | Open |
|---|---|
| See all nine cities at once in my own map viewer | [All-cities.kml](Maps/All-cities.kml) or [All-cities.geojson](Maps/All-cities.geojson). Each captures every ranked visit. The [Maps](Maps/) folder also has smaller files for individual cities. |
| Plan in Excel | [City-Atlas.xlsx](City-Atlas.xlsx). Start on Guide. Try a review volume weight from 0 to 90 in the gold cell C19. Compare Trial rank in each city with the published order. |
| Print two pages for one city | [Field-Guide.pdf](Field-Guide.pdf). The A5 sampler has 18 mapped outings and 9 extra stops, with 74 selected places across all five categories. |
| Find a missing place or understand a rejection | [Coverage.html](Coverage.html#lookup). Search the 37,925 candidate decisions and additional guide examples. Expand a result for the evidence. Try a short local name if the English spelling fails. |
| Compare recommendations with ratings | [Guide-Comparison.html](Guide-Comparison.html). Switch city or category and inspect original picks, revisions, article links and omissions. |
| Work with the full data | [Places.csv](Places.csv) has one row per ranked visit. [Selected-listings.csv](Selected-listings.csv) has one row per supporting rating and count pair. [Outings.csv](Outings.csv) has one row per ordered stop. |

The workbook is designed for recalculation in Excel. Some preview apps display only saved values. When planning with the workbook, make a copy so the original can still pass the file integrity check.

## Follow an example

The Bund has Atlas ID `sh-c75611`. Open [its pin](City-Atlas.html#sh/c75611) or search that ID in [the decision search](Coverage.html#lookup). The same ID connects its row in Places, its three rating sources in Selected-listings, the decision in [Evidence/Decisions.csv](Evidence/Decisions.csv) and the articles in [Guides/Article-links.csv](Guides/Article-links.csv). The guide files track both an initial comparison list and the final list.

- [Area-notes.csv](Area-notes.csv) connects unranked areas to specific outings. [Features-on-a-visit.csv](Features-on-a-visit.csv) points out 133 features within visits. [Separate-activities.csv](Separate-activities.csv) shows why the Shilin pineapple cake class can stand separately from its host museum.
- [City-and-category-totals.csv](City-and-category-totals.csv) contains city totals and their five components. Filter to “All five” for totals. [Checks/Districts.csv](Checks/Districts.csv) shows coverage by district, including places with no ranked visit.
- [Checks/Review-stages.csv](Checks/Review-stages.csv) follows every visit selected at any stage. [Checks/Alternatives.csv](Checks/Alternatives.csv) helps find a ranked stop when a better-known name was left out.
- [Method/Notes.md](Method/Notes.md) explains the tests, choices, changes and blind spots. [Guides/README.md](Guides/README.md) explains the article records. [Bib/README.md](Bib/README.md) covers a separate restaurant check. See [Credits.txt](Credits.txt) for data and licenses.

## Import and verify

CSV files use UTF-8 with a byte order mark. Keep IDs as text and use the header row. Several files separate multiple values with ` | `. Cells that resemble formulas may have a protective apostrophe. Place coordinates use WGS84. GeoJSON and KML put longitude first. Use the supplied mainland China map links for local navigation. They account for the local coordinate convention.

No installation is needed for the atlas. To check an unchanged copy of the full archive, run `python3 verify.py` in this folder with Python 3.9 or later. It works offline and verifies file digests, evidence calculations, list membership, links between records, map exports, ranks, workbook values, guide comparisons and the restaurant check. These checks establish internal consistency. Public sources and travel conditions can change.
