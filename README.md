# City Atlas

**Nine cities · 1,679 ranked visits · 435 signature picks · 252 outings**

[Download the complete atlas](outputs/five-category-atlas/City-Atlas-complete.zip) using GitHub’s **Download raw file** button. Extract the ZIP and open `City-Atlas/START.html` in a browser. You can search places, districts and dishes, explore the map and save a shortlist offline. External links need an internet connection.

For just the map, download [City-Atlas.html](outputs/five-category-atlas/City-Atlas.html) and open it locally.

## Shanghai second look

[Illustrated notes](outputs/five-category-atlas/Shanghai-second-look.html) · [13 map pins](outputs/five-category-atlas/Shanghai-second-look.kml)

These 13 cases explore what a traveler might miss when review thresholds change or when a walk has no listing of its own. This supplement came after the ZIP and is separate from the 148 ranked Shanghai visits.

## Explore the release

| City | Ranked visits | Outings |
|---|---:|---:|
| Shanghai | 148 | 22 |
| Tokyo | 368 | 63 |
| Kyoto | 196 | 28 |
| Osaka | 116 | 15 |
| Shenzhen | 56 | 13 |
| Beijing | 162 | 23 |
| Taipei | 197 | 26 |
| Hong Kong | 165 | 24 |
| Singapore | 271 | 38 |

Each city uses the same five categories with separate selection rules for Areas, Sights, Food & Drink, Shops and Experiences. The ceiling is 500 visits per city. The evidence and judgment behind each selection are available for review.

- [Field guide](outputs/five-category-atlas/Field-Guide.pdf) · [Workbook](outputs/five-category-atlas/City-Atlas.xlsx) · [Ranked places CSV](outputs/five-category-atlas/Places.csv)
- [GeoJSON](outputs/five-category-atlas/All-cities.geojson) · [KML](outputs/five-category-atlas/All-cities.kml) · [Individual city maps](atlas3/delivery/City-Atlas/Maps)
- [Decision search](outputs/five-category-atlas/Coverage.html) · [Guide comparison](outputs/five-category-atlas/Guide-Comparison.html)
- [Reader’s guide](atlas3/delivery/City-Atlas/README.md) · [Method](atlas3/delivery/City-Atlas/Method/Notes.md) · [Credits and licenses](atlas3/delivery/City-Atlas/Credits.txt)
- [Review evidence](atlas3/delivery/City-Atlas/Evidence) · [Guide register and matches](atlas3/delivery/City-Atlas/Guides) · [Sensitivity checks](atlas3/delivery/City-Atlas/Checks)

## Verify the data

The [unpacked release](atlas3/delivery/City-Atlas) contains the same files as the complete ZIP. From the repository root, run the offline verifier with Python 3.

```sh
python3 -B atlas3/delivery/City-Atlas/verify.py
```

It checks file integrity, replays 37,925 decisions and compares the published lists across formats. It also checks 2,661 guides and 31,782 mentions. These checks establish internal consistency. Opening hours, access and individual preferences can change.

## Source and history

See the [build instructions](BUILD.md) for the code, research inputs and reproducibility checks. The [archive](archive) preserves the earlier editions and interim previews. Use the [current release](outputs/five-category-atlas) for trip planning.
