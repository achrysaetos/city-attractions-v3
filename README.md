# City Atlas

An interactive guide to **2,982 places in 19 cities** across Asia and Europe. Find a place worth planning a day around, see what’s nearby and save your picks on the map.

**[Open City Atlas](https://achrysaetos.github.io/city-attractions-v3/)** · [Shanghai walks](#walk-shanghai) · [Choose a city](#choose-a-city) · [Offline map and data](#offline-map-and-data) · [How places are chosen](#how-places-are-chosen)

[![Shanghai on desktop, with a ranked list of 183 places beside a map of both banks of the Huangpu](docs/screenshots/shanghai.png)](https://achrysaetos.github.io/city-attractions-v3/#sh)

## Plan a day

Start at [The Bund](https://achrysaetos.github.io/city-attractions-v3/#sh-c75611) in Shanghai. Walk south along the waterfront to East Jinling Road and catch the [Dongjin ferry](https://achrysaetos.github.io/city-attractions-v3/#sh-bundferry) to Pudong. Check **Nearby** at either stop for lunch.

- **Set your pace.** Each city starts on **All**. Check **Best** for just the Essentials, or use **Filters → Trip length** for a two- or four-week shortlist.
- **Explore a neighborhood.** Pan the map, select **Search this area**, then browse Areas, Sights, Food & Drink, Shops or Experiences. Search also works with local names.
- **Tap a pin.** See why to go and what to book. The [Tower of London](https://achrysaetos.github.io/city-attractions-v3/#lo-tower) entry explains which tours come with admission and why the Ceremony of the Keys needs a separate ticket.
- **Save your picks.** Tap the heart on any place. Your list stays in your browser. Use **Manage saved places** to back it up or move it to another device.

<p align="center">
  <img src="docs/screenshots/city-picker.png" width="31%" alt="Searching for Japan on a phone shows Kyoto, Osaka and Tokyo on the globe and in the city list">
  <img src="docs/screenshots/dongjin-ferry.png" width="31%" alt="The Dongjin ferry selected on the Shanghai Experiences map, with its local name and directions">
  <img src="docs/screenshots/tower-of-london.png" width="31%" alt="Tower of London visitor tips, booking advice, nearest station and nearby sights">
</p>

## Walk Shanghai

Open **Walks** in Shanghai for 44 walks, from the river at dusk to the bookshops near Fudan. Select a line or a title to see the streets, what to look for and where you could stop.

**Have 45 minutes after breakfast?** Choose **Plan a walk** and start at **Da Hu Chun, Middle Sichuan Road**. Leave the finish open. **Loop back here** takes you through Rockbund on Yuanmingyuan Road, turns by Suzhou Creek and brings you back along the building side of the Bund. Allow 38 minutes on foot plus six for crossings.

**Try a comparison.** Choose **Plan a walk → Try the Wukang walk**. With 20 minutes available, take the direct route. With 25, follow the garden houses on Wukang Road. With 45, continue to the theatre on Anfu Road and the grocers on Middle Wulumuqi. Both ends stay fixed. Tap a time to compare or a street to find it on the map.

![Comparing a 30-minute walk via Anfu Road with the 17-minute direct route, both starting at Wukang Mansion](docs/screenshots/shanghai-walks.jpg)

The planner can follow several walks in a row, turn onto a connecting street or take the direct route. Add visits and set aside time at each stop. It works offline in the [current build](#rebuild-the-map-app). Use it to plan and check access on site. [Walking coverage and controls](docs/APP.md#walk-shanghai) · [How we choose streets](walks/README.md)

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

We compare ratings and review counts among similar places in each city. Separately, we look for at least two independent guides recommending the same visit. A place can qualify either way.

| Evidence that qualified | Places | Shanghai example |
| --- | ---: | --- |
| Both reviews and guides | 1,398 | [The Bund](https://achrysaetos.github.io/city-attractions-v3/#sh-c75611) |
| Reviews alone | 705 | [Shanghai Museum East](https://achrysaetos.github.io/city-attractions-v3/#sh-c130847455) |
| Guides alone | 879 | [Dongjin ferry](https://achrysaetos.github.io/city-attractions-v3/#sh-bundferry) |

We then weigh each place against other ways to spend the same walk, meal or evening. A stop that fits naturally into a larger visit can appear inside that entry. Open **Why we picked it** on a place card to see the reasoning and sources.

[Read the selection method](ADDING-A-CITY.md) · [Explore the research and its limits](docs/RESEARCH.md) · [Try the SQL queries](queries.sql)

## Offline map and data

The [30 December 2026 release](https://github.com/achrysaetos/city-attractions-v3/releases/tag/v2026.12.30) covers all 19 cities. Its offline map predates Shanghai walks and uses the previous interface. The [local build](#rebuild-the-map-app) includes the latest features.

| Download | What you get |
| --- | --- |
| [Offline map](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas.html) | Open this single HTML file in a browser. Maps, search and place cards work offline. |
| [Ranked places](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas.csv) | One spreadsheet row per visit, with ranks, trip lists and coordinates. |
| [Research explorer](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas-research.html) | Search the 3,836 selection decisions for the seven European cities. |
| [SQLite database](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/City-Atlas.sqlite) | The full research archive for all 19 cities. Start with `atlas_list` for the published selections. |
| [Checksums](https://github.com/achrysaetos/city-attractions-v3/releases/download/v2026.12.30/SHA256SUMS.txt) | Verify the downloaded files against their SHA-256 hashes. |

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
