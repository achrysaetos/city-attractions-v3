# How Shanghai walks work

[Add walks to another city](../ADDING-WALKS.md) · [Use the planner](../docs/APP.md#walk-shanghai) · [Walk book](shanghai.py) · [Connecting streets](passages.py) · [Sources](sources.json) · [Routing engine](../app/routing.js)

A pin tells you why to visit a place. A walk needs a reason to spend time **between** places. For example, the direct route from Wukang Mansion to West Fuxing and Middle Wulumuqi roads starts right by the Wukang Road pin. Following Wukang for 822 metres gives a very different view of the neighborhood for three extra minutes on foot.

## Build the walk book

1. **Look for streets first.** Read neighborhood guides, walking itineraries, architectural reporting and local accounts for named stretches. Gather both ends of a stretch, what changes along it and anything that limits access. Also check for strong places missing a useful approach. A high place rank alone never increases the weight of adjacent streets.
2. **Choose the walk you would take a friend on.** Pick a start, direction and finish a visitor can identify. Trace a particular side of the river, bridge, corner or market lane. Include ordinary links where they’re necessary. Use the same beautiful street in several walks if it belongs in each. Avoid padded loops or a description that depends on entering a private building.
3. **Record the evidence.** Each walk in [shanghai.py](shanghai.py) and each graded street in [passages.py](passages.py) cites sources by ID, with publisher, title and URL in [sources.json](sources.json). The sources inform the street choice and descriptions. They do not certify our exact line or every crossing. Repeated reports can share an origin.
4. **Trace and review.** Anchor the walk with ordered OpenStreetMap node IDs. Each leg has a directional description and, for a worthwhile stretch, a second note that also works in reverse. Grade a connector 1, a worthwhile stretch 2 and an exceptional stretch 3. In `SCENES` record what a walker experiences on each leg. Use `PATH_NAMES` where the street or promenade has a better public name than the underlying map label. The compiler finds the shortest mapped connection between successive anchors. Inspect the resulting path for shortcuts, wrong banks, gates and false turns. A loop must be deliberate.
5. **Attach places separately.** `ALONG` links relevant atlas entries to the walk by stable ID. `APPROACHES` corrects misleading nearest points, such as park paths on the opposite side of a venue. `OTHER_APPROACHES` offers a traveler a choice at disconnected street levels. At the Bund, East Nanjing Road has a mapped crossing but no mapped steps onto the raised promenade. The two approaches stay separate.

The Shanghai library contains **44 walks** including five circuits, with 170 legs and 111 references across the network. An additional 33 short paths help the planner move between walks. Fifteen have something specific to look for, such as the former church on Gaolan Road. The other 18 earn no scenic credit. The grade 2 and 3 stretches cover **70.7 km** counting each physical edge once.

The grades reflect editorial judgment. An ungraded road may still be lovely. Source coverage favors central neighborhoods and promenades. The walks have not been checked end to end in the field.

## Make a recommendation

**Let the streets meet.** Combine all traced paths into a network. Where two walks share an edge, use its strongest grade once. Switch streets at an actual mapped junction, even halfway down a section. Lines that cross on screen may run at different levels. Neither a nearby pin nor a similar street name creates a connection.

- **One fixed end.** Find a short approach to each reachable walk or graded street. Follow the connected sections in either direction to a named point. For a circuit, choose a named point around halfway so the result stays editable. A short final side street can bring the walker home if the two approaches together take at most 450 m and a quarter of the circuit. A shared access path is allowed only for a genuine loop, capped at 125 m and 13% of the loop itself. An idea needs at least 245 m of highlighted walking, covering at least 51% of its length. Suggest up to three walks, giving a return, different streets and a shorter option a chance after the first choice. Cap ideas at 90 walking minutes.
- **Two ends or ordered stops.** Compute the shortest path on each leg. Search again from both ends with reduced costs on grades 2 and 3. At promising junctions, join those paths with each other or with the shortest approach from either end. Also try individual sections and whole walks in both directions. Reject unrequested loops. Before the time budget is known, keep the strongest alternatives and every route that could win with fewer minutes. A bounded search compares combinations across multiple stops and can miss the best one.
- **Read the whole walk.** Reward sustained stretches. An ordinary crossing up to 85 m keeps a run together. A quick crossing of a famous street earns nothing. A change of scene needs at least 145 m on both sides and earns full credit at three minutes on each. Count the strongest two, with less credit for the second. Returning to the same theme brings diminishing returns. Only show the specific observation after covering 80% of its section.
- **Decide if a detour pays.** Weigh that gain against distance, awkward turns, repeated ground and time on ordinary arterial roads. The case for a long diversion weakens if the direct route is already interesting, the alternative is fragmented or it goes well past the finish. Compare movement away from the destination with the shortest path on each leg, so a required bend in a river or a chosen stop is accounted for. Cap extra distance at 1.5 km with tighter bounds for short legs. An alternative may still be worth showing when the direct walk is the best choice.
- **Use time honestly.** Round walking minutes up at 70 metres per minute. Add the greater of three minutes or 15% rounded up, then add any visits the user specified. Leave spare time unspent. If even the shortest walk is over budget, name the shortfall and let the user decide whether to change the finish. A selected walk or saved line can be kept exactly, including a return from a side stop.
- **Check optional visits by walking distance.** Start a shortest-path search from the entire line. For a custom route, consider at most six suggestions with approaches no farther than 230 m along connected streets and within 110 m of their pins. Favor saved places and Essentials. A pin across a canal can be close in a straight line but too far on foot.

## Rebuild the walking network

The [compressed network](../data/walks-sh.bin) is independent of the place catalog and SQLite research database. Both the web and offline builds consume the same file. Ordinary app builds require no OpenStreetMap tools.

For this edition the [Geofabrik Shanghai extract](https://download.geofabrik.de/asia/china/shanghai.html) has replication time `2026-12-25T21:21:35Z` and SHA-256 `8aa4b25911d087ae701ae74be0d9d08f5bf5936ce42557c8a6abbde07b014930`. The current download changes over time. On a new extract recheck the anchor IDs, entrances, text, directions and route tests before replacing the file.

From the repository root, use Python 3.10+ with `osmium` and Node.js 18+.

```sh
python3 -m pip install osmium==4.4.0
python3 walks/compile.py /path/to/shanghai.osm.pbf
```

Copy the uncompressed SHA-256 printed by the compiler into `checksum` in [app/walks.js](../app/walks.js). For repeated editorial changes you can pass `--cache PATH` with a new empty directory. Change directories or omit the cache after changing the source extract, bounds or filters in [streets.py](streets.py).

```sh
node walks/check.js
node walks/check.js --audit
python3 app/build.py data/atlas.bin
python3 app/check.py outputs/City-Atlas.html
```

The optional audit tests both one-end directions and every unordered pair of mapped atlas approaches within 5 km at 20, 30, 45, 60 and 90 minutes. It checks continuity, ordered stops, budgets and whether a suggested detour beats the direct score. The output separates same-node pairs, disconnected networks and rejected diversions. These tests cannot verify real-world safety, access or the appeal of a street.

## What the Shanghai audit found

The 25 December 2026 street extract supports a mapped approach for **157 of 183** places. With one end fixed and 45 minutes available, **141** of those places have at least one suggestion, including **45** with a circuit back to the start. The other 16 are available for point-to-point planning. A long approach for a token glimpse of a featured street does not qualify.

Of 8,028 pairs within 5 km, 6,796 had a usable connection between the default approaches, 1,219 were on separate networks, 11 shared a node and 2 required an excessive diversion. The alternate Bund approach was useful for 53 pairs, including both rejected diversions. The figures below keep the default approaches fixed.

| Time available | Shortest exceeds budget | Direct chosen | Detour chosen | Median extra walking | Median gain on selected streets |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 min | 6,124 | 431 | 241 | 1 min | 362 m |
| 30 min | 5,397 | 656 | 743 | 2 min | 517 m |
| 45 min | 4,127 | 783 | 1,886 | 3 min | 722 m |
| 60 min | 2,713 | 902 | 3,181 | 5 min | 990 m |
| 90 min | 430 | 830 | 5,536 | 7 min | 1,349 m |

Both medians compare a recommended detour with its shortest mapped route. Three minutes can buy much more than 210 metres of featured street because a detour can exchange a long ordinary block for a parallel street of similar length.

### Did the routes improve?

The first pilot knew 36 walks and about 55 km of featured streets. To separate the effect of finding more streets from the effect of choosing a better path, we ran the old and new 45-minute recommendations through the **same updated street descriptions**. Street geometry, endpoints and the 2,669 feasible trips stayed fixed.

| Measure at 45 minutes | First pilot | Revised planner |
| --- | ---: | ---: |
| Mean share of each walk on selected streets | 48.8% | 54.5% |
| Average length of the longest continuous featured stretch | 750 m | 863 m |
| Trips with no selected stretch | 253 | 185 |
| Average extra walking across all trips | 2.20 min | 2.65 min |
| Trips adding 10 or more walking minutes | 116 | 87 |
| Origins offering a circuit, tested separately | 4 | 45 |

The old walks scored 41.3% with their original descriptions. Crediting them for streets recognized later accounts for much of the increase. The remainder comes from actually taking different streets. The new planner makes more small diversions and fewer long ones. The average cost across all 2,669 trips is an additional 27 seconds compared with the pilot.

For example, from Fotografiska to Taste of China, the shortest walk takes 37 minutes. With 44 minutes available the planner finds 38 minutes of walking along the warehouse frontage and across the creek, plus six minutes for crossings. One minute more allows another block on East Nanjing Road. Both possibilities need to survive the search, even when several longer routes score better.

These are internal diagnostics. Neither an editorial grade nor an automated test can tell us whether a traveler will enjoy a street.

## Limits and attribution

The network keeps mapped junctions and curves. It filters out explicit restrictions, blocked nodes, indoor ways, tunnels, construction, motor roads and directed pedestrian infrastructure. This can miss usable links, including underpasses and paths with posted hours. A street centerline gives no assurance about pavements, crossings, safety or accessibility. Estimates exclude untraced distances between pins and street approaches. There are five disconnected networks, one per central bank plus three water towns. No path is inferred across water.

Street geometry and the derived walking network are © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The data is a gzip-compressed JSON file. Coordinates are longitude and latitude offsets from `base` in 0.00001° units. Each edge records the zero-based endpoints, decimetres, and a name index shifted left five bits with path, stairs, arterial, bridge and crossing flags in the low bits. Paths use signed one-based edge IDs, negative for reverse travel.
