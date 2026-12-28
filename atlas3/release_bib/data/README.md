# Bib Gourmand branch checks

The original comparison has **203 controls** across Taipei, Hong Kong and Singapore. It links 83 directly, including 9 selected visits. The other 120 comprise 114 gaps, three possible links and three related places.

The follow-up proposes **five additional branch matches** to preserved directory records. Four began as gaps. Lau Sum Kee began as a related place because the original candidate was on Kweilin Street. The new directory entry names the Fuk Wing Street branch. **No new visit qualifies.** The original comparison, ratings and guide votes remain unchanged.

| City | Controls | Original direct | Original selections | Proposed branch matches | Still unresolved |
|---|---:|---:|---:|---:|---:|
| Taipei | 37 | 18 | 2 | 1 | 18 |
| Hong Kong | 69 | 41 | 3 | 3 | 25 |
| Singapore | 97 | 24 | 4 | 1 | 72 |
| Total | 203 | 83 | 9 | 5 | 115 |

## How to trace an entry

Start in [Bib-review.csv](Bib-review.csv) and use the same **Test ID** throughout. Original candidate IDs refer to the atlas evidence tables. Supplementary evidence IDs identify individual source records in [Bib-pairs.csv](Bib-pairs.csv). The evidence role matters when one control has several records. [Bib-context.csv](Bib-context.csv) connects selected names and branch conflicts to guide mention IDs and public URLs. These links supply context only.

* [Bib-remaps.csv](Bib-remaps.csv) contains the five proposals. Each has an explicit branch name or a street address corroborated by a map or guide.
* [Bib-unresolved.csv](Bib-unresolved.csv) contains the other 115 cases. Three likely names lack a street in the rating index. Six have other identity questions. One article quotes two platforms for Trusty Congee King. Both quotes share one secondary source. The remaining cases lack suitable evidence for the branch.
* [Bib-additions.csv](Bib-additions.csv) has a header and zero records. [Bib-thresholds.csv](Bib-thresholds.csv) records the Food & Drink cutoffs used in this check.

For example, **sgM87** links Un-Yang-Kor-Dai on South Bridge Road to Ctrip at 4.4 from eight reviews. A Google index lists the same name at 4.4 from about 1,400 ratings, with no street. Even accepting that link, Agreement requires 100 reviews on each platform, Standard requires 4.5 stars, Wide requires 4,500 reviews and Exceptional requires 4.7 stars.

## Scope and limits

Names, aliases, Chinese script variants and nearby coordinates were checked against the three cities’ candidates, listings, guide mentions and preserved directory extracts. Map points, addresses, stall numbers and guide context helped separate branches. The 83 direct links were checked for ID continuity. Their original selection decisions stand. The focused search covered the other 120. This diagnostic measures coverage of the captured controls only.

The panel test allows even uncertain links for a deliberately generous check. It excludes known different outlets and location-only records. Each route requires at least one panel meeting its lead rating and review count. Agreement also requires two qualifying platforms. No new case clears those necessary conditions, so combined ratings and later visitor checks cannot change the outcome. Michelin distinctions, map points and guide mentions add no rating or review volume. An unresolved case says little about quality.

K counts are rounded. A plus sign indicates a quoted lower bound. The date is when a page was captured. Directory pages can change. A blank street, coordinate or listing URL means it was unavailable in that record. Michelin and map coordinates belong to those sources. A neighbouring food centre does not identify a stall. Distances are approximate straight-line metres.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Import the UTF-8 CSVs with IDs as text. Multiple IDs use a spaced vertical bar. Run `python3 verify.py` in this folder to validate the local files, joins, counts and numerical screen without network access.
