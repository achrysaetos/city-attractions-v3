# Discovery records

You can skip this folder when using the [map](../outputs/five-category-atlas/City-Atlas.html), [ranked dataset](../outputs/five-category-atlas/Places.csv) or [workbook](../outputs/five-category-atlas/City-Atlas.xlsx). The [build steps](../BUILD.md) for the published interactive pages also work without these archives.

For a specific inclusion or rejection, start with the [37,925 candidate decisions](../atlas3/delivery/City-Atlas/Evidence/Decisions.csv). Match the candidate ID to the [54,166 source listings](../atlas3/delivery/City-Atlas/Evidence/All-listings.csv). The [guide tables](../atlas3/delivery/City-Atlas/Guides) include the article register, mentions, matches and unresolved names.

## What was collected before selection

Each CSV is a searchable index of the ZIP beside it. A file can contain many observations, an unsuccessful lookup or a repeated snapshot. File counts do not measure the number of places or independent sources.

| Index | Download | Original paths | Contents |
|---|---|---:|---|
| [Observations](observations.csv) | [ZIP](observations.zip) | 25,523 | Three rounds of structured source observations, including 25,479 JSON paths and 44 supplemental tourism link files |
| [Leads](leads.csv) | [ZIP](leads.zip) | 565 | Guide queues, lead lists, exclusions, matching work and request records |
| [Screening](screening.csv) | [ZIP](screening.zip) | 50 | Intermediate candidate snapshots and draft comparison tables |
| [Sources](sources.csv) | [ZIP](sources.zip) | 8,105 | Source URLs, status records, metadata, link lists and independent checks |
| [Earlier work](earlier.csv) | [ZIP](earlier.zip) | 3,370 | Earlier candidate pools, local checks, editorial decisions and geographic coverage |

The three top-level observation folders contain 4,225 JSON files from `atlas3/raw`, 11,153 from `atlas2/raw` and 10,101 from `research/raw`. They represent 15,386 distinct original JSON files by content. All 4,225 in the current round match their originals byte for byte.

## Reading an index

Look up the original file in **Original path**, then open **ZIP member** in the corresponding ZIP. Identical contents share a copy within each archive. **Source URL** and **Observed** are populated when a single URL or date is available at the top level.

**SHA256** identifies the archived bytes. **Original SHA256** identifies the source before any changes. Across the five archives, 34,819 paths retain their original bytes. The **Changes** column identifies the other 2,794. These adjustments remove raw page text from page captures, mask selected URL parameters, summarize request errors or remove a local path prefix.

This is a record of the discovery data. It excludes full website downloads, images, bulky original map extracts, private working instructions, machine logs and temporary files. The [release](../atlas3/delivery/City-Atlas) remains the authoritative source for published ranks.

## Verify or restore

From the repository root, verify all five archives and indexes with Python 3.

```sh
python3 -B discovery/verify.py
```

To restore the indexed paths, use `python3 -B discovery/verify.py --restore /path/to/new-directory`. The destination must be new. This restores the published copies and preserves the documented changes.
