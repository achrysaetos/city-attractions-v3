# Using and building City Atlas

[Open the atlas](https://achrysaetos.github.io/city-attractions-v3/) · [Trip lists by city](RESEARCH.md#trip-lists-by-city) · [Back to the README](../README.md)

## Find a place

Open the [web map](https://achrysaetos.github.io/city-attractions-v3/) or the [offline build](#build-the-offline-map) in a browser with JavaScript enabled. The map starts with all 183 places in Shanghai. Select the city name to open the globe. Drag to rotate, pinch or scroll to zoom, and choose a pin, a label or a city in the list. When dots overlap, tap a dot to choose between nearby cities or tap a city name to open it directly. Close the globe or select the current city to keep your filters and map position.

The globe and list start on **All cities**. Choose **Asia** or **Europe** to narrow both. Cities are grouped by country, with the country beside the name when there’s only one city. Search accepts city and country names, including local names such as **København** and **日本**. Clear the search to stay in the same region. **Compare** shows the matching cities by trip length and category. Select a number to open that list.

On a phone, tap or drag the handle to expand the list. Searching expands it automatically. With several matches, press **Enter** to see them on the globe. A single match opens directly.

With the globe focused, use the arrow keys to rotate, **+** and **−** to zoom, and **Home** to fit the cities. Press **/** to search. In the search field, use **↓** to reach a result and **Enter** to open it.

## Narrow the list

Each city starts on **All**. Use the filter button in search to choose a trip length of All, 2 weeks or 4 weeks. Check **Best** beside the sort control to see only Essentials. Uncheck it to return to the same trip length and category. Reset inside Filters clears just that menu. Reset next to the place count restores the whole city.

Select a category above the map to see its ranked list. Select it again to return to all five. Ranks stay in the list. The map pairs category icons with place names wherever they fit. In tight spaces the name drops away first, then the icon becomes a small colored dot. Tap a pin or name to open a place at the current zoom. Tap a shared dot to choose from the places there.

## Read a place card

One floating panel shows the list or the selected place. Use the back arrow to return to the same spot in the list with your filters intact. If the panel would cover the pin you tapped on a wide screen, it opens on the other side. On a phone, tap **Place details** or drag the handle up to read the full card. Search includes local names and stops within larger visits. **Nearby** draws from the full city list within 2 km of the pin. Distances to stations and other places are straight-line estimates.

**Why we picked it** shows the selection rationale, ranks, dated public ratings and source links. The headline rating comes from the recorded platform with the largest sample. The guide count credits one source per independent origin represented in a qualifying pair. Other references remain available separately. The app skips missing ratings and visitor links. Rebuilding from a legacy export without qualifying-source indices keeps the references and omits the count.

Press **Escape** to go back. The **More options** menu includes map appearance, location, city comparisons, selection history and CSV export.

## Walk Shanghai

In Shanghai, select the walking figure in the toolbar or **Plan a walk here** on a place card. The walks take over the same panel. Back returns to the previous place or list. Other cities keep the regular guide.

- **Browse** the 44 walks by name, street or nearby place. The short filter means 20 minutes of walking or less. Choose **Loops** to get back to the start. Select a section to find it on the map. Use the fit button to see the whole route again.
- **Choose one end** in **Plan a walk**. Use **My location** for one reading or pick a place, a street junction or a point on the map. Leave the finish open and set the time available for up to three ideas. **Loop back here** appears when a good circuit fits. You can also start with a finish to get ideas ending there. Open an idea to see the streets, then use **Back** to compare it with the others.
- **Compare** the recommended line with the shortest mapped option. A route can follow parts of several walks. The planner favors long, interesting stretches and changes of scene that justify the extra time. When the direct street is already a good walk, it can be the first choice. Tap a time, the gray line or its badge. Blue marks the selected walk. **Along this route** describes the sections you’ll actually follow. **Street by street** lists the mapped roads and paths in order.
- **Edit** with **Add stop**, or choose a place along the route. Up to six intermediate stops stay in your chosen order. Use a stop’s clock for visit time. With two or more stops, tap a name to move it earlier or later. If the shortest route won’t fit, you can allow more time or explicitly choose an earlier finish. Reversing a walk also reverses the order of visits.
- **Save** with the heart. Open **Walks → Saved** to return to the walk on this device. Walks are separate from the saved-place backup. A saved plan stores street points and its path, including a nearby point if you used your location. Use **Share → Download GPX** to keep a portable track. Sharing that file reveals these points. Featured walks also have links, such as `#sh/walks/bund`. Personal stops stay out of URLs. After a map update, if the saved line no longer matches, you can replan using any matching stops or remove the walk.

**Coverage.** The first edition includes central Shanghai, each bank of the Huangpu separately, and three separate networks in Qibao, Zhujiajiao and Nanxiang. Of the 183 Shanghai places, 157 have a mapped approach within 160 metres. A pin and a public street entrance can differ. The planner shows the gap and measures from street to street. Where the East Nanjing crossing is a better approach to the Bund, you can choose it explicitly. Look for the last steps to the raised promenade on site. Split a trip across the river around a ferry or metro ride.

**Time and access.** Times assume 4.2 km/h. The planner adds 15% for crossings, rounded up to at least three minutes, plus any visit times. The walk library and idea cards show walking time alone. Ideas fit the budget including crossings, with up to 90 minutes on foot. You can plan longer trips by setting both ends. Street lines may represent road centers. Check entrances, opening hours, crossings, stairs and closures locally. These are planning suggestions without live navigation or a step-free guarantee. [Sources, routing and tests](../walks/README.md)

## Saved places and location

Saved hearts and display preferences use browser storage. Before changing browsers or moving the file, use **Saved places → Manage saved places → Back up saved places**. Importing a backup merges matching IDs. **Map position → Use my location** is optional and requests one reading. The map keeps this reading in memory until you clear it, change cities or reload. When you choose it as a walking stop, the planner retains the nearby street point in your draft. You can also pan and sort by the map center. Directions and source websites require a connection.

## Build the offline map

Run the build from the repository root with Python 3.10 or newer. It uses the standard library and works offline. The compressed web data contains all 19 maps, the selected visits, sources and comparison notes. The full research database is optional for this step. The builder embeds the separate [walking network](../data/walks-sh.bin) in the same HTML file.

```sh
python3 app/build.py data/atlas.bin --csv outputs/City-Atlas.csv
```

To regenerate both outputs and the web data from the 19-city SQLite database, use the command below. The older nine-city database predates the embedded map layers. To reproduce that edition, pass its matching HTML as input.

```sh
python3 app/build.py City-Atlas.sqlite --csv outputs/City-Atlas.csv --web-data data/atlas.bin
```

Open `outputs/City-Atlas.html` directly in a browser. The CSV contains one row per ranked place.

## Publish on GitHub Pages

GitHub Pages uses **Deploy from a branch → main → / (root)**. Jekyll assembles [index.html](../index.html) from the same app sources. The [web loader](../app/pages.js) downloads [data/atlas.bin](../data/atlas.bin) from the same site, checks the SHA-256 digest of its uncompressed JSON and caches the verified copy when permitted. For a new edition, put the digest printed by the builder in `app/pages.js` and commit both files together. The Shanghai network downloads only when a user opens Walks, including through a direct link. Update its [own checksum](../app/walks.js) when rebuilding [the walking data](../walks/README.md#rebuild-the-walking-network). Keep the generated HTML, CSV and large database outside Git.

## Test the app

With [Playwright for Python](https://playwright.dev/python/) and Chromium installed, run the offline browser tests from the repository root.

```sh
python3 app/check.py outputs/City-Atlas.html
node walks/check.js
```

Pass `--browser /path/to/chromium` to select an executable. The browser tests include desktop and phone planning, GPX and saving. The second check needs Node 18 or newer. Use `node walks/check.js --audit` to exercise every nearby pair of Shanghai approaches. Generated maps belong in release assets. The build leaves the original HTML and database unchanged.

## Maps and type

City maps use data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under ODbL 1.0. See the [regional sources](RESEARCH.md#seven-european-cities) for additional datasets.

The [globe](../app/globe.js) uses the [bundled vector layer](../app/world-data.js) from [Natural Earth](https://www.naturalearthdata.com/). It works offline. Green accents mark the cores of mountain ranges, thin blue lines follow major rivers and white lines show national boundaries in light mode. Dots stay at the city centers in the atlas. Labels move to make room for one another. Adding a city does not require rebuilding the world layer. The optional [geography generator](../app/make_world.py) documents the data sources and dependencies for updating the layer itself.

City Atlas uses the Apple system font where available and bundles [Inter](../data/inter.woff2) under the [SIL Open Font License](../data/Inter-OFL.txt). The offline builder embeds the font and its license in the HTML.
