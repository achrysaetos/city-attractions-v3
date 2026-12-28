# Tracing a place to its guides

Start with [Choices.csv](Choices.csv) for both shortlists and the unselected examples. Each revised pick’s `Comparison ID` matches its `Atlas ID`. Import IDs and dates as text. Short codes inside notes inherit the row’s city.

1. Find **The Bund** with `sh-c75611`. Filter [Article-links.csv](Article-links.csv) on that ID for the articles, publishers and public URLs.
2. Find `sh-G025.02` in [Mentions.csv](Mentions.csv) for the name recorded from Rough Guides. Follow its `Name ID` to [Name-groups.csv](Name-groups.csv) for the identity check and its `Guide ID` to [Register.csv](Register.csv) for the article.
3. In [Article-checks.csv](Article-checks.csv), see why the cycling route in `sh-G616` did not count. This file includes accepted and rejected text checks. A scope exclusion overrides a match.

To start from a guide, filter **Register** by city and topic. Try shop mentions above zero. Topic counts describe the original extraction. The final columns give linked picks in rank order, including accepted text checks.

## Reading the counts

[Comparison.csv](Comparison.csv) gives totals and breakdowns. Filter both city and category before summing. Overlap is the number of picks with a match divided by all picks on that shortlist. Citywide ranks are blank for absent places.

* **Original with match** combines picks named in the locked register and those found only by targeted searches of the same articles. **Revised with match** applies to the updated picks. Both require a direct recommendation for the same visit. A missing match describes only this search. Editorial mentions add no rating or review volume.
* **Family vote** marks one article per matched record and publisher family, choosing the latest update or publication. **Beyond top two** drops each city’s two largest families by article count, breaking ties by family name. **With 2024–26 source** uses first publication when known, otherwise the update.
* **Guide discovery** means both candidate and listing were new. **Guide reconsideration** revisits existing evidence. **Joint reconsideration** also had a separate reviewer challenge. **Independent check** records a different trigger.
* **Candidate examples** include matched areas, multi-family leads and selected cases. **Name examples** show unresolved names and carry no family vote. Both kinds of example sit outside shortlist counts.

## Reading the evidence

[Sources.csv](Sources.csv) and [Publishers.csv](Publishers.csv) describe each city’s register. Count the **Guide** layer once per article, including its additional pages. Each guide supplied at least three stops. Some lists were sampled. References supply background. Commercial and institutional sources are included. Publishers can share information and families can recur across cities.

**Date warning** flags updates dated before publication. [Cautions.csv](Cautions.csv) includes concerns about registered and excluded pages. Check current access before visiting.

A mention is a recorded name. Groups combine normalized spellings with matching topic and location detail. One place can have several groups. `Sources.csv` counts groups with at least one guide mention. A guide topic can differ from the atlas category.

**Top proposal** and **Rule status** describe machine searches. Scores rank possible identities and can exceed 100. Shanghai used a different matcher without a preliminary rule status. **Match basis** distinguishes editorial checks, automatic literal matches and unresolved searches. Every direct register link for a shortlist pick received an editorial check. The assessed ID precedes any merges. The candidate ID follows them. Related or uncertain IDs are leads.

[Sample.csv](Sample.csv) covers ten unresolved groups per city and topic, each with one guide mention. A separate check can leave the search result unchanged. Read the finding and match status together. Within each eligible pool, sort by ascending `SHA-256(register digest + "::" + local name ID)` using UTF-8. This diagnostic cannot estimate citywide omissions.

## Verify offline

Run `python verify.py` here with Python 3.8 or later. Add `--places` and the path to `Places.csv` for an atlas cross-check. The script verifies file hashes, IDs, record links, family counts, ranks, totals and draws. The digests in Sources identify the original research snapshots. The checksum file covers this export.

The CSV files use UTF-8 with a byte order mark. Multiple IDs use ` | `. An apostrophe protects spreadsheet cells with formula-like prefixes.
