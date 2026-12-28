# How the atlas was built

**Edition of 28 December 2026**

The atlas asks whether a traveler with limited time would be glad they set some aside for this specific visit. A place had to clear three tests. It needed a usable identity and starting point, strong public ratings with a substantial audience, and a reason to choose it over realistic alternatives. The public numbers are observations. The cutoffs, comparisons and visitor judgments are editorial choices.

Use [the decision search](../Coverage.html#lookup) to inspect a favorite. [Places.csv](../Places.csv) contains the selected visits and [Evidence/Decisions.csv](../Evidence/Decisions.csv) records all outcomes.

## 1. Build two ways to find omissions

**From listings.** The review began with previously collected public listings, map references, co-reference work and closure signals. Earlier ranks and inclusion decisions were withheld for the first assessment. The search also used 4,010 ideas across the five categories, including local-script names, dishes, street walks, specialties and programs. A search idea can point to several candidates or none. Specialist searches, operator information and challenges to rejected or selected visits added evidence. Reusing a public source pool saves work and preserves some of its biases.

**From guides.** City registers were assembled separately before comparison with the recorded shortlists. The registers cover 2,661 guides and lists, each contributing at least three stops. They contain 31,782 recorded mentions. Another 715 references supplied background. Sources include local and international publications, visitor bureaus, specialist guides, operators and commercial sites. Some long lists were sampled. A count of articles overstates the number of independent opinions. We grouped publishers and related editions into families where identifiable.

The two searches share public information. A ratings directory can inform a guide, one writer can repeat another, and a popular venue has more chances to appear in either. Agreement helps identify a visit worth investigating. It earns zero points in the ranking.

**Boundaries.** Shanghai, Shenzhen and Beijing use city jurisdictions. Tokyo uses Tokyo Metropolis. Kyoto, Osaka and Taipei use city limits, including only Taipei City's twelve districts for Taipei. Hong Kong uses the SAR and Singapore uses the country. District coverage appears in [Checks/Districts.csv](../Checks/Districts.csv). A blank district in the selections can reflect limited sources or a strict threshold. There are no district or category quotas.

## 2. Define the visit before testing the numbers

One rank represents a specific public visit. Local names, address, outlet, map position, program scope and operator information help resolve identities. Multiple directories relaying the same platform count once per visit. A hotel, ticket seller, surrounding district or parent company cannot supply another visit's numbers. A visitor may have two distinct reasons to use one address, such as a museum and a separately reviewed class.

| Category | What to look for | Common false positive | Likely omission |
|---|---|---|---|
| Areas | Start a walk at a recognizable point, then find at least two different things to notice or do along it. Search markets, lanes, neighborhoods, waterfronts, old towns, shopping streets and mixed arts precincts. | A large administrative label, a transit corridor or a row of busy shops with no independent evidence for the street. | A district known by several names or a wonderful lane with reviews only for individual shops. The extra area notes connect many of these to walks. |
| Sights | Look for a surviving feature, collection, ritual, landscape, viewpoint or design that is difficult to substitute. Compare neighboring grounds, towers, gates and galleries. | Several ranks for the same view, an inaccessible interior or a photo stop whose appeal ends at the camera angle. | A seasonal garden, small museum or limited-access temple. |
| Food & Drink | Search by local dish, cooking method, specialty, drink and exact branch. Give an order or a distinctive way to experience it. Compare other kitchens serving the same thing. | A chain inheriting fame, a hotel setting, a popular room or a delivery rating with little evidence for the food at this address. | A stall with no independent listing, local-language favorites and places evaluated on specialist scales. A hall chosen for eating goes here. A market walk goes under Areas. |
| Shops | Look for this address's curation, craft, editions, collection, design or format. Test whether the visit would still be rewarding if the product could be ordered elsewhere. | A mall used as a shortcut, a standard branch or a retail format repeated nearby. | Tiny craft studios and specialists whose regular customers seldom leave public reviews. |
| Experiences | Identify a repeatable activity, performance, bath, class, ride or excursion. Check what happens, where it starts and what a visitor must arrange. | Ratings for a reseller, generic admission voucher, transfer service or a discontinued performance. | Small operators, programs split across sellers, infrequent events or workshops without a stable meeting point. |

A visit appears under its main purpose. Features that enrich another stop can be included in its notes. The 252 itineraries link 771 distinct picks in 794 stop positions. Walking past a place in an itinerary gives it no separate rank.

## 3. Apply the review thresholds

Take one rating and its own count per underlying platform. Counts can include star-only ratings. Reviewers can overlap across platforms, so never add the counts to prove popularity. Tripadvisor and Viator are treated as one family. Google figures displayed in several directories are one platform. A source having the largest count **N** supplies the leading stars. For equal counts the stable source ID resolves the tie. Calculate **Q**, the combined stars, by weighting each platform's rating by the square root of its count.

The city reference **B** is the 60th percentile of the largest review counts in the fixed mapped starting pool after closure flags were excluded. Round to hundreds, bounded from 100 to 1,000. This compensates partially for platform coverage and scale. It cannot make reviews in different cities interchangeable.

| Destination | B | Located in scope | Passed numbers | Ranked | Single platform | Sensitive to −0.1 |
|---|---:|---:|---:|---:|---:|---:|
| Shanghai | 100 | 2,580 | 446 | 148 | 39 | 14 |
| Tokyo | 600 | 8,755 | 1,161 | 368 | 130 | 95 |
| Kyoto | 500 | 2,156 | 616 | 196 | 40 | 35 |
| Osaka | 500 | 2,164 | 499 | 116 | 33 | 28 |
| Shenzhen | 100 | 1,758 | 305 | 56 | 14 | 14 |
| Beijing | 100 | 2,784 | 608 | 162 | 40 | 23 |
| Taipei | 1,000 | 2,552 | 659 | 197 | 59 | 41 |
| Hong Kong | 500 | 2,952 | 517 | 165 | 44 | 49 |
| Singapore | 900 | 3,758 | 986 | 271 | 96 | 54 |
| **Total** | | **29,459** | **5,797** | **1,679** | **495** | **353** |

Each category has four paths. A path requires N to meet both an absolute minimum and a multiple of B, rounded up. It also requires the leading rating and Q to meet their own floors. Standard is the usual test. Wide allows a slightly lower rating when the audience is unusually large. Agreement also needs two platforms, each with at least 100 reviews and the category's supporting rating. Exceptional allows a smaller audience with unusually high ratings.

[Admission-thresholds.csv](../Checks/Admission-thresholds.csv) gives all 180 city, category and path combinations. [policy.json](policy.json) gives the underlying constants. For example, Shanghai Areas on Standard needs 150 reviews, 4.2 leading stars and 4.10 combined stars. Food & Drink on Standard in Tokyo needs 900 reviews, 4.5 leading stars and 4.40 combined stars.

Any rating below 3.5 from at least 100 reviews vetoes admission. A rating below 3.9 from at least 100 reviews and at least a quarter of N does the same. No rounding up to cross a star cutoff. A place can qualify by several paths. The first path shown follows the order Standard, Wide, Agreement, Exceptional.

**Accounting.** Of 54,166 source records, 43,703 supplied rating and count pairs for assessed candidates. The other records carried an outside, closure or duplicate flag. There were 37,925 candidate records. Of these, 856 fell outside the scope and 7,610 lacked a usable pin. The five-category totals include 7,599 unverified records with a category. Another 11 unverified records had no applicable category. Of the unverified group, 88 would meet the numerical thresholds if located.

Of the 29,459 located candidates in scope, 23,662 missed the review test and 5,797 cleared it. The visitor test declined 4,118, including groups of comparable or interchangeable listings. The final 1,679 visits use 3,590 rating and count pairs. Candidate records can include aliases, overlapping scopes and providers. The decision count gives the size of this search, with no claim that every entry represents a unique physical destination.

## 4. Decide whether to set time aside

**Distinctiveness** gets 2 for a city signature or unusual example, 1 for a concrete differentiator and 0 for an interchangeable stop. **Payoff** gets 2 if a focused visit can justify the time and trouble even on a short trip, 1 for a strong reason for an interested traveler and 0 for convenience alone. Distance, price, access and reservation friction matter. A visit must score 2 on at least one axis and at least 1 on the other.

| Distinctiveness | Payoff | Priority | Visits |
|---:|---:|---|---:|
| 2 | 2 | Signature visit | 435 |
| 2 | 1 | For enthusiasts | 1,015 |
| 1 | 2 | Strong all-round visit | 229 |

A rating of 4.8 for hundreds of visits cannot determine whether you want to spend half a day at a railway museum. For a short stay, start with Signature visits and then look for the Enthusiast and All-round stops that line up with your interests or route. This is the most subjective stage of the selection. The explanations for high-volume omissions and the [alternatives](../Checks/Alternatives.csv) let you make a different choice.

## 5. Rank within a city

Signature visits come first. The other two priorities share the second group. Within each group the evidence index sorts visits in descending order. Ties use larger N, then higher Q, then stable ID. The separate Evidence rank removes the signature preference.

The index adjusts stars toward 4.0 using a baseline of 80 reviews. Popularity grows logarithmically, so a very large audience does not dominate indefinitely. Supporting platforms have at least 100 reviews and meet the category's Agreement rating. Limit each fraction inside clamp to the interval 0–1.

```
Adjusted stars = (N × Q + 320) / (N + 80)
Rating points = 45 × clamp((Adjusted stars − floor) / (4.90 − floor))
Volume points = 45 × clamp(log₂(1 + N / B) / 6)
Agreement points = 5 × min(2, supporting platforms)
Evidence index = Rating points + Volume points + Agreement points
```

The floors are 4.04 for Areas, 4.16 for Sights, 4.26 for Food & Drink, 4.14 for Shops and 4.22 for Experiences. The index is stored to eight decimal places and used only for ordering. The 500-place ceiling never bound a city. No list was lengthened to reach a target.

**Example.** The Bund in Shanghai has three paired observations. Ctrip showed 4.8 from 157,135, Tripadvisor 4.6 from 19,686 and Google via Wanderlog 4.8 from 8,176. N is 157,135. Q is about 4.7553. It clears all four Area paths. The river walk earns both high visitor marks. Its 92.406 evidence points put it second on numbers alone and first in the published order.

## 6. Measure what changed

Two early lists happened to have the same size. [Review-stages.csv](../Checks/Review-stages.csv) links all 1,725 visits that appeared at any stage.

1. The first review selected 1,615. A second look before the guide comparison removed 29 and added 29 different visits. Use [First-pass.csv](../Checks/First-pass.csv) for the first decisions.
2. The recorded pre-comparison list also had 1,615. This is the “Original” list in [the guide comparison](../Guide-Comparison.html). The fixed register named 1,157 directly. Targeted searches within article text confirmed another 26, for 1,183 matches.
3. The final comparison kept 1,598, removed 17 and added 81. Guides prompted 2 discoveries with new listings, Eden Café at Chinese Garden and Bedok Jetty in Singapore. They also prompted 13 reconsiderations of existing evidence and contributed to 19 more cases flagged by a separate check. Other checks prompted 47 additions. In total, guides participated in 34 additions. A guide match found later cannot tell us how a place was discovered.

| City | Guides and lists | Before comparison | Added | Removed | Final | Reviews and guide | Reviews without guide match |
|---|---:|---:|---:|---:|---:|---:|---:|
| Shanghai | 265 | 146 | 3 | 1 | 148 | 111 | 37 |
| Tokyo | 605 | 348 | 23 | 3 | 368 | 242 | 126 |
| Kyoto | 353 | 188 | 12 | 4 | 196 | 150 | 46 |
| Osaka | 278 | 107 | 13 | 4 | 116 | 70 | 46 |
| Shenzhen | 273 | 50 | 6 | 0 | 56 | 46 | 10 |
| Beijing | 209 | 158 | 5 | 1 | 162 | 119 | 43 |
| Taipei | 203 | 190 | 7 | 0 | 197 | 149 | 48 |
| Hong Kong | 214 | 161 | 5 | 1 | 165 | 121 | 44 |
| Singapore | 261 | 267 | 7 | 3 | 271 | 210 | 61 |
| **All** | **2,661** | **1,615** | **81** | **17** | **1,679** | **1,218** | **461** |

**Zero guide-only admissions** follows from the requirement for a paired rating and count. Of the 1,218 direct matches, 887 have two or more publishing families and 331 have one. Removing the two largest families by article count in each city still leaves 1,030 matches. A source dated 2024–26 supports 1,060 picks. A missing guide match only describes the material gathered and the identities confirmed here.

## 7. Test the main sources of regret

**Review sensitivity.** Test a 0.1-star drop on each source one at a time. A visit is sensitive if any such trial removes all qualifying paths or triggers a veto. This happens to 353 visits. In a separate trial, reducing every review count to 80% rounded down affects 139. There are 126 abbreviated lead counts. None lost eligibility using the tested lower estimate for count rounding. Two Kyoto picks, Ichikawaya Coffee and Arashiyama Yusai-tei, have alternative directory readings that reverse admission. The atlas flags them.

**Dependence on a platform.** There are 495 single-platform selections. For multi-platform visits, 324 survive removing any one platform. A spread of at least 0.4 stars between sources occurs in 535 visits, sometimes involving a very small sample. The 187 marked Strongest support survive removal of any one source, withstand the single-source 0.1-star test, have at least two supporting platforms and have a spread below 0.4 stars. This measures stability under specific tests. A stable restaurant can still disappoint, and a unique market can have only one listing.

**Order sensitivity.** Moving from 20 to 70 volume points, with rating points moving from 70 to 20 and agreement staying at 10, shifts 1,190 visits by at least ten ranks. The weights are a choice. Small differences in rank have limited practical meaning. Compare [Ranking-weights.csv](../Checks/Ranking-weights.csv), [Remove-one-platform.csv](../Checks/Remove-one-platform.csv) and [Directory-rereads.csv](../Checks/Directory-rereads.csv).

**Names that recur.** The 31,782 guide mentions form 27,062 name groups with guide mentions. Of these, 8,136 received an editorial identity decision, 1,512 had a literal match under the rules and 17,414 remained at the search stage. Direct links credited to a shortlist pick were checked. Different names can refer to one visit. Of 546 groups appearing in at least three publishing families, 488 linked directly, 43 referred to related places or wider areas, 14 remained uncertain or unlinked, and one referred to a former venue. The direct links collapse to 427 distinct candidates. Of these, 276 were ranked and 101 fell short on review evidence. Rechecking the other 50 produced 26 related stops or walks, 11 more precise visits and 13 alternatives. See [Recurring-guide-names.csv](../Checks/Recurring-guide-names.csv).

**Names that appear once.** A reproducible draw of ten unresolved single-mention groups for every city and topic gave 450 checks. Of those, 95 linked directly to candidates and seven to final picks. The draw surfaced Bedok Jetty. It is useful for finding mistakes in matching and gives equal weight to each city and topic even where the pools differ. It cannot measure the percentage of all worthwhile visits found.

**Independent lists.** The 679 entries in [Guide-comparison.csv](../Checks/Guide-comparison.csv) cover city and neighborhood checks for nine cities, shopping and activity checks for seven each, and a Michelin Bib Gourmand check for three. Within the 203 Bib entries for Taipei, Hong Kong and Singapore, 83 linked directly and only nine made the list. Of the 83, 73 missed a numerical threshold and one failed the visitor test. A second look at the remaining 120 found five plausible branch matches. None cleared the restaurant test and 115 remain unresolved. The [Bib supplement](../Bib/README.md) keeps these proposals separate. A further 60-name iFoodie check for Taipei linked 32 entries directly, including one selection. These results warrant caution when relying on the atlas for local food.

## 8. Where a traveler may choose differently

| City | A judgment worth checking |
|---|---|
| Shanghai | Anfu Road has its own audience and a distinct walk. The 118th-floor deck supplies the skyline visit at Shanghai Tower. A second rank for the whole tower would repeat it. |
| Tokyo | Takeshita Street would pass on Google alone. The combined evidence includes much less favorable feedback. Fashion and youth culture fans may still plan time in Harajuku. |
| Kyoto | Togetsukyō Bridge is part of the Arashiyama approach. A garden with a short public season can require more planning than its rank suggests. |
| Osaka | American Village appears in guides but misses the review threshold. Nakazakicho is covered by a walk. Search for an area even if it lacks a rank. |
| Shenzhen | Ctrip leads 46 of 56 selections. Local shops, food and emerging cultural districts are especially easy to miss. COCO Park's numbers cleared the threshold, while the case for a separate shopping trip fell short. |
| Beijing | Tiananmen Square falls short on its lead rating. Historical interest can outweigh that for a particular traveler. Check access independently. |
| Taipei | The observation deck at Taipei 101 qualifies separately from the building. An individual stall can lack the listing needed to qualify even inside a well-reviewed market. |
| Hong Kong | Temple Street Night Market has a large audience and mixed feedback. The Jordan walk provides a way to see the street. |
| Singapore | Little India has a mixed district rating. Specific visits around Tekka Centre and Campbell Lane give a practical way to explore. Hawker stalls can move or share names. |

These checks expose real blind spots. There is no complete reference set for a city, so neither a citywide recall percentage nor a reliable false-positive rate can be inferred. Confidence is greatest for established sights and central walks. For small kitchens, shops, classes and newly opened venues, use the explanations and source links alongside your own interests.
