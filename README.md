# City Atlas

An interactive guide to **2,982 places in 19 cities** across Asia and Europe. Find a place worth planning a day around, see what’s nearby and save your picks on the map.

**[Open City Atlas](https://achrysaetos.github.io/city-attractions-v3/)** · [Walks](#walks) · [Choose a city](#choose-a-city) · [How places are chosen](#how-places-are-chosen) · [Research](#how-thorough-is-the-research) · [Offline map and data](#offline-map-and-data)

[![Shanghai on desktop, with a ranked list of 183 places beside a map of both banks of the Huangpu](docs/screenshots/shanghai.png)](https://achrysaetos.github.io/city-attractions-v3/#sh)

## Plan a day

Start at [The Bund](https://achrysaetos.github.io/city-attractions-v3/#sh-c75611) in Shanghai. Walk south along the waterfront to East Jinling Road and catch the [Dongjin ferry](https://achrysaetos.github.io/city-attractions-v3/#sh-bundferry) to Pudong. Check **Nearby** at either stop for lunch.

- **Set your pace.** Each city starts on **All**. Check **Best** for just the Essentials, or use **Filters → Trip length** for a two- or four-week shortlist.
- **Explore a neighborhood.** Pan the map, select **Search this area**, then browse Areas, Sights, Food & Drink, Shops or Experiences. Search also works with local names.
- **Tap a pin.** See why to go and what to book. The [Tower of London](https://achrysaetos.github.io/city-attractions-v3/#lo-tower) entry explains which tours come with admission and why the Ceremony of the Keys needs a separate ticket. Tap **×** or empty map space to dismiss the pin.
- **Save your picks.** Tap the heart on any place. Your list stays in your browser. Use **Manage saved places** to back it up or move it to another device.

<p align="center">
  <img src="docs/screenshots/city-picker.png" width="31%" alt="Searching for Japan on a phone shows Kyoto, Osaka and Tokyo on the globe and in the city list">
  <img src="docs/screenshots/dongjin-ferry.png" width="31%" alt="The Dongjin ferry selected on the Shanghai Experiences map, with its local name and directions">
  <img src="docs/screenshots/tower-of-london.png" width="31%" alt="Tower of London visitor tips, booking advice, nearest station and nearby sights">
</p>

## Walks

**Walks** is on by default in all [12 Asian cities](walks/ASIA.md). Deep green marks exceptional stretches and light green marks worthwhile ones. Tap **Walks** to hide or show them.

Tap a green street to highlight a walk in yellow without moving the map. Tap another street to switch walks. Tap empty map space or **×** to clear the selection. On Shanghai’s Wukang Road, three walks share the same block. The map highlights the first match, and you can choose another in **Walks here**. Use **Show route** to fit the whole walk on screen.

![The garden houses walk highlighted in yellow on Wukang Road, with two other walks to choose from](docs/screenshots/wukang-road.jpg)

Select **Browse walks** at the bottom of the place list to search the city’s routes or **Plan a walk**. All **860 featured walks** include directions, an estimated walking time, sources and a GPX download.

Try the [Sumida River crossing in Tokyo](https://achrysaetos.github.io/city-attractions-v3/#ty/walks/railbridge), the [workshops and beer alleys of Seoul](https://achrysaetos.github.io/city-attractions-v3/#se/walks/nogari) or [Bangkok’s parks via the Green Mile](https://achrysaetos.github.io/city-attractions-v3/#bk/walks/mile). The planner also works from a single place. These examples start in Shanghai.

**Have 45 minutes after breakfast?** Choose **Plan a walk** and start at **Da Hu Chun, Middle Sichuan Road**. Leave the finish open. **Loop back here** takes you through Rockbund on Yuanmingyuan Road, turns by Suzhou Creek and brings you back along the building side of the Bund. Allow 38 minutes on foot plus six for crossings.

**Try a comparison.** Choose **Plan a walk → Try the Wukang walk**. With 20 minutes available, take the direct route. With 25, follow the garden houses on Wukang Road. With 45, continue to the theatre on Anfu Road and the grocers on Middle Wulumuqi. Both ends stay fixed. Tap a time to compare or a street to find it on the map.

![Comparing a 30-minute walk via Anfu Road with the 17-minute direct route, both starting at Wukang Mansion](docs/screenshots/shanghai-walks.jpg)

The planner can follow several walks in a row, turn onto a connecting street or take the direct route. Add visits and set aside time at each stop. The [offline build](#rebuild-the-map-app) includes all 12 walking networks. Use it to plan and check access on site. [Try one trip in each city](walks/ASIA.md#try-one-trip-in-each-city) · [Walking coverage and controls](docs/APP.md#walks) · [How we choose streets](walks/README.md)

**Adding walks to another city?** [Try the interactive guide](https://achrysaetos.github.io/city-attractions-v3/adding-walks.html) to compare routes, see how walks share streets and download the research templates. You can also [read the guide on GitHub](ADDING-WALKS.md).

## Choose a city

Tap the city name to open the globe. Pick a pin, browse by country or search in English or a local language. Try **Japan** or **日本**, then choose **Compare** to see how many places fit each trip length in Kyoto, Osaka and Tokyo.

[![The desktop city picker with all 19 cities on the globe, region filters and a list grouped by country with place and Essentials counts](docs/screenshots/city-picker-desktop.png)](https://achrysaetos.github.io/city-attractions-v3/)

### Asia

China · [Beijing][bj] · [Guangzhou][gz] · [Hong Kong][hk] · [Shanghai][sh] · [Shenzhen][sz]<br>
Japan · [Kyoto][ky] · [Osaka][os] · [Tokyo][ty]<br>
[Singapore][sg] · [Seoul][se] (South Korea) · [Taipei][tw] (Taiwan) · [Bangkok][bk] (Thailand)

### Europe

[Copenhagen][cp] (Denmark) · [Paris][pa] (France) · [Rome][rm] (Italy) · [Amsterdam][am] (Netherlands) · [Barcelona][bc] (Spain) · [Zurich][zh] (Switzerland) · [London][lo] (United Kingdom)

[Compare trip lists by city](docs/RESEARCH.md#trip-lists-by-city) · [Map controls, shortcuts and saved places](docs/APP.md)

## How places are chosen

**With two to four weeks in a city, what would you regret missing?**

We search public listings and editorial guides separately. For each of the five categories, we compare ratings and review counts with similar places in the same city. A place can also qualify through two independent recommendations for the same visit, including at least one strong endorsement. Translations and reprints count once.

| Evidence that qualified | Places | Shanghai example |
| --- | ---: | --- |
| Both reviews and guides | 1,398 | [The Bund](https://achrysaetos.github.io/city-attractions-v3/#sh-c75611) |
| Reviews alone | 705 | [Shanghai Museum East](https://achrysaetos.github.io/city-attractions-v3/#sh-c130847455) |
| Guides alone | 879 | [Dongjin ferry](https://achrysaetos.github.io/city-attractions-v3/#sh-bundferry) |

**53% of the places on the map passed just one of the two tests.** Requiring both would have ruled out Shanghai Museum East and the Dongjin ferry.

We weigh each qualifying place against other ways to spend the same walk, meal or evening. A stop that fits naturally into a larger visit can appear inside that entry. Open **Why we picked it** on a place card to see the reasoning and sources.

## How thorough is the research?

Across 19 cities, we recorded **9,275 selection decisions**. We chose **2,982 ranked visits** and kept **1,005 other candidates** on a watchlist for reconsideration.

| Evidence in the [research database](#offline-map-and-data) | Count |
| --- | ---: |
| Public listing observations | 130,770 |
| Citations for recommendations, access and conflicting evidence | 14,497 |
| Distinct URLs behind those citations | 7,591 |
| Independent recommendation pairs that met the editorial standard | 4,870 |

One place can have listings on several platforms, and a single guide can cover many places. These counts measure the scale of the search. We don’t know what share of all worthwhile places we found.

**Why drop a place?** Strong recommendations can still conflict with public reviews. For Rome’s Freni e Frizioni, Wanderlog showed a rounded Tripadvisor score of 4.0. When we checked the exact address on Tripadvisor, we found 3.8 from 1,260 reviews. We moved the bar from the ranking to the watchlist.

**How did we catch omissions?** We checked 111 districts across [seven European cities](docs/RESEARCH.md#seven-european-cities) for gaps. Then we compared the shortlists with 274 pages from publishers we’d held back from the first search. That added **34 visits**. Of those, 28 were new to our records and six came from reconsidering earlier decisions, including [London’s Hunterian Museum](https://achrysaetos.github.io/city-attractions-v3/#lo-hunt).

**How did we choose the walks?** We looked for streets worth walking before connecting places on the map. In the [11 cities where we added walks after Shanghai](walks/ASIA.md#where-the-streets-came-from), we found **31,572 street leads** on maps and **4,853 leads** in guides, itineraries and local accounts. We examined a subset closely and kept **1,925 source records**. We checked paths, crossings and detours on maps. We haven’t tested the walks in person.

[Read the selection method](ADDING-A-CITY.md) · [Explore the research and its limits](docs/RESEARCH.md) · [Try the SQL queries](queries.sql)

## Offline map and data

**[Download City-Atlas.html](https://github.com/achrysaetos/city-attractions-v3/releases/latest/download/City-Atlas.html)** and open it in a browser for all 19 city maps. The app runs offline without a database. In the Walks edition, you can plan a route and export a GPX track directly from the map. Check the [release notes](https://github.com/achrysaetos/city-attractions-v3/releases/latest) for the version and checksum.

The [place research archive](https://github.com/achrysaetos/city-attractions-v3/releases/tag/v2026.12.30) covers the 2,982 selections in this edition. Download the [SQLite database](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas.sqlite) to examine candidates, reviews, citations and decisions. Start with `atlas_list`. The same archive includes a [ranked CSV](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas.csv) and a [searchable report on the seven European cities](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas-research.html).

The repository includes the [editable walk descriptions and sources](walks/README.md) and the [compiled networks](data/) for all 12 Asian cities. The source code ZIP is enough to rebuild the app. Recompiling the networks from scratch requires the [matching OpenStreetMap extracts](walks/README.md#rebuild-the-walking-network).

Ratings and practical advice reflect the research date. Check opening times and reservations before you travel. Directions and external websites need an internet connection.

## Rebuild the map app

From the repository root, run this with Python 3.10 or newer. The bundled data and Python standard library are enough.

```sh
python3 app/build.py data/atlas.bin --csv outputs/City-Atlas.csv
```

Open `outputs/City-Atlas.html` in a browser. The [build guide](docs/APP.md#build-the-offline-map) also covers rebuilding from SQLite, testing the app and publishing to GitHub Pages.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · Globe from [Natural Earth](https://www.naturalearthdata.com/) · [Inter font license](data/Inter-OFL.txt) · [Additional credits](docs/APP.md#maps-and-type)

[bk]: https://achrysaetos.github.io/city-attractions-v3/#bk
[bj]: https://achrysaetos.github.io/city-attractions-v3/#bj
[gz]: https://achrysaetos.github.io/city-attractions-v3/#gz
[hk]: https://achrysaetos.github.io/city-attractions-v3/#hk
[ky]: https://achrysaetos.github.io/city-attractions-v3/#ky
[os]: https://achrysaetos.github.io/city-attractions-v3/#os
[se]: https://achrysaetos.github.io/city-attractions-v3/#se
[sh]: https://achrysaetos.github.io/city-attractions-v3/#sh
[sz]: https://achrysaetos.github.io/city-attractions-v3/#sz
[sg]: https://achrysaetos.github.io/city-attractions-v3/#sg
[tw]: https://achrysaetos.github.io/city-attractions-v3/#tw
[ty]: https://achrysaetos.github.io/city-attractions-v3/#ty
[am]: https://achrysaetos.github.io/city-attractions-v3/#am
[bc]: https://achrysaetos.github.io/city-attractions-v3/#bc
[cp]: https://achrysaetos.github.io/city-attractions-v3/#cp
[lo]: https://achrysaetos.github.io/city-attractions-v3/#lo
[pa]: https://achrysaetos.github.io/city-attractions-v3/#pa
[rm]: https://achrysaetos.github.io/city-attractions-v3/#rm
[zh]: https://achrysaetos.github.io/city-attractions-v3/#zh
