# AGENTS.md — US Census Demographics Mirror

Guidance for AI agents and automated clients working with this catalog.

**One rule survives every edit to this file.** Every claim here is either quoted
from a source or measured from the data. If you cannot point at where a fact
came from, it does not belong in this file. An agent acting on an invented join
key or an invented column name produces a confident wrong answer, and nothing
downstream catches it.

## What this catalog holds

U.S. Census Bureau demographics as GeoParquet + PMTiles, rooted at
`https://data.source.coop/portolan-mirrors/us-census-catalog/catalog.json`.
ACS 2020–2024 5-year indicators at block group, tract, county, state, ZCTA,
place and congressional-district level, plus 2020 Decennial counts at block
level. Each collection's own `AGENTS.md` documents its columns and carries
tested queries; this file covers what spans collections.

## Before you write a query

Read the column list before you write SQL, and use only names you have read.
Each collection's `collection.json` carries its schema, and each collection's
own `AGENTS.md` documents every column with the census table it comes from. A
plausible name is not a real one: this catalog has `pct_no_internet`, not
`pct_broadband`, and the two run in opposite directions. A query against a
column that does not exist fails loudly, which is the good case; a query
against the wrong real column returns a confident wrong answer.

Four habits keep an answer honest, and the sections below give the detail:

1. Report the margin of error with any ACS estimate, and do not rank on a
   difference smaller than it.
2. Gate a ranking on `*_cv` so small, unreliable areas do not win it.
3. Filter `geo_change = 'identical'` before reporting change over time at
   tract or block-group level.
4. Say what the number is about. These are statistics about places, not
   about the people in them.

## Shape: seven geographies, five themes

**Every ACS geography is a sub-catalog of themed collections**, and the
themes are the same everywhere: income, people, housing, connectivity,
wellbeing. One theme is one file, so a consumer who wants median income
reads 23 columns rather than 112.

| sub-catalog | themed collections | wide table | rows |
|---|---|---|---|
| [block-groups/](block-groups/AGENTS.md) | `bg-{income,people,housing,connectivity}` | — | 242,298 |
| [tracts/](tracts/AGENTS.md) | `tract-{income,people,housing,connectivity,wellbeing}` | — | 85,184 |
| [counties/](counties/AGENTS.md) | `county-{income,people,housing,connectivity,wellbeing}` | `counties` | 3,235 |
| [states/](states/AGENTS.md) | `state-…` | `states` | 56 |
| [zctas/](zctas/AGENTS.md) | `zcta-…` | `zctas` | 33,791 |
| [places/](places/AGENTS.md) | `place-…` | `places` | 32,612 |
| [congressional-districts/](congressional-districts/AGENTS.md) | `cd-…` | `congressional-districts` | 441 |
| [blocks](blocks/AGENTS.md) | — (2020 Decennial, hive-partitioned by state) | — | 8,174,955 |

The five coarse-or-sparse geographies add a sixth collection carrying **all
112 columns** on the same rows: at 441 to 33,791 features width costs little,
so a cross-theme question there needs no join. Block groups and tracts have
no wide table — a 112-column file over 242,298 rows would make every
consumer download all of it — and block groups have no wellbeing chunk,
because the Census Bureau does not publish health insurance, disability,
nativity or income by race below tract.

**The URL patterns, which differ for the wide tables:**

```
<base>/<group>/<cid>/<cid>.parquet        every themed chunk
<base>/<group>/<group>.parquet            the five wide tables — NOT <group>/<group>/
```

A wide table's `collection.json`, `README.md` and `styles/` sit in
`<group>/<group>/` beside the themed chunks, but its GeoParquet and PMTiles
stayed one directory up, so every data URL this catalog has published keeps
working. `counties/counties.parquet` is right;
`counties/counties/counties.parquet` is a 404.

## Join keys

Every collection has a `geoid` column (string): the full census GEOID.
Lengths by geography — state 2, **congressional district 4**, county 5,
**ZCTA 5**, **place 7**, tract 11, block group 12, block 15.

GEOIDs nest by prefix wherever a geography is built from the one below it: a
block group's county is `substr(geoid, 1, 5)`, its tract
`substr(geoid, 1, 11)`, its state `substr(geoid, 1, 2)`; a block's block group
is `substr(geoid, 1, 12)`. Collections at the same geography join 1:1 on
`geoid`.

Three geographies break the prefix rule, and each breaks it differently:

- **ZCTAs nest in nothing.** A ZCTA can cross county and state lines, and
  `substr(geoid, 1, 2)` is a postal region, not a state FIPS code — a prefix
  join there returns wrong rows rather than no rows. The `state` column is
  **NULL on all 33,791 rows** (measured), so `WHERE state = 'CA'` silently
  returns nothing. Relate ZCTAs spatially; see
  [zctas/AGENTS.md](zctas/AGENTS.md).
- **Places** carry no county component: `substr(geoid, 1, 2)` reaches
  `states`, and nothing reaches `counties` (one place can intersect several —
  Houston intersects five, measured). Places also do not tile the country, so
  they must never be summed to a total.
- **Congressional districts** are `state FIPS (2) + district (2)`:
  `substr(geoid, 1, 2)` reaches `states`, and relating a district to the
  tracts inside it is spatial.

## The geometry layer: `us-census-tiger`

Two US Census catalogs sit in the Portolan registry, and they divide the work.

- **This catalog is the statistics layer.** Curated ACS 2020–2024 indicators
  with their margins of error and reliability columns, 2020 Decennial counts,
  2015–2019 → 2020–2024 trends, and the rel2020 crosswalks between geography
  vintages. The geometry under its ACS collections is the Census Bureau's
  **cartographic boundary files**: shoreline-clipped, simplified for mapping,
  EPSG:4326. [blocks](blocks/AGENTS.md) differs: it uses TIGER/Line 2024
  `TABBLOCK20` reprojected to EPSG:4326, because the Bureau publishes no
  cartographic edition for blocks. The [reference](reference/AGENTS.md) group
  differs too, and keeps TIGER's own NAD83 (EPSG:4269).
- **[`us-census-tiger`](https://parquetry.geomermaids.com/census/catalog/catalog.json)
  (geomermaids) is the geometry layer.** The TIGER/Line 2026 national
  GeoPackages republished layer by layer with their columns and codes
  unchanged, NAD83 (EPSG:4269), plus the 2020 census blocks, a lean ACS set
  and LODES 2024.

Go to that catalog for boundaries and area measurement. It also publishes
census layers absent here:

- county subdivisions and consolidated cities;
- metropolitan, micropolitan and combined statistical areas;
- state legislative districts;
- school districts;
- tribal geographies;
- LODES commute flows.

Stay here for curated indicators with their error, the trends and the
crosswalks. No collection here republishes a TIGER/Line layer unchanged, and
no table there propagates sampling error the way these collections do.

A collection whose geography has a counterpart there points at it from its
STAC document, with a `rel: related` link, so a client need not guess which
layer that is. The crosswalk and landmark collections have no such link,
because they have no counterpart.

### Which layer each geography keys to

| this catalog | `us-census-tiger` layer | its join column | its vintage |
|---|---|---|---|
| [states](states/AGENTS.md) | `tiger-2026-substategeo/state` | `GEOID` | TIGER/Line 2026 |
| [counties](counties/AGENTS.md) | `tiger-2026-substategeo/county` | `GEOID` | TIGER/Line 2026 |
| [tracts](tracts/AGENTS.md) | `tiger-2026-substategeo/tract` | `GEOID` | TIGER/Line 2026 |
| [block groups](block-groups/AGENTS.md) | `tiger-2026-substategeo/bg` | `GEOID` | TIGER/Line 2026 |
| [places](places/AGENTS.md) | `tiger-2026-substategeo/place` | `GEOID` | TIGER/Line 2026 |
| [ZCTAs](zctas/AGENTS.md) | `tiger-2026-nationgeo/zcta520` | `GEOID20` | TIGER/Line 2026, 2020 ZCTAs |
| [congressional districts](congressional-districts/AGENTS.md) | `tiger-2026-legislative/cd120` | `GEOID` | TIGER/Line 2026, **Congress 120** |
| [blocks](blocks/AGENTS.md) | `tiger-2020-block/tabblock20` | `GEOID20` | 2020 tabulation blocks |
| [reference/urban-areas](reference/urban-areas/AGENTS.md) | `tiger-2026-nationgeo/uac20` | `GEOID20` | TIGER/Line 2026, 2020 urban areas |
| [trends](trends/catalog.json) | the county, state and tract layers listed here | `GEOID` | TIGER/Line 2026 |

Our column is `geoid` in each collection. `us-census-tiger` republishes
neither the rel2020 relationship files nor the TIGER landmark layers, so
`crosswalks`, `landmarks-area` and `landmarks-point` in
[reference](reference/AGENTS.md) have no counterpart there.

A layer URL is
`https://parquetry.geomermaids.com/census/catalog/<sub-catalog>/<layer>/collection.json`.
The join, for counties:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT c.geoid, c.name, c.median_hh_income, t.ALAND
FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/counties/counties.parquet' c
JOIN 'https://parquetry.geomermaids.com/census/tiger/2026/substategeo/county.parquet' t
  ON t.GEOID = c.geoid
WHERE c.geoid = '26163';
```

### Vintage alignment, measured

Row counts and GEOID sets, measured against both catalogs' published parquet
with DuckDB 1.4.1 on **2026-12-01**. "only here" and "only in TIGER" are the
`EXCEPT` of the two GEOID sets in each direction.

| geography | rows here | rows in TIGER | only here | only in TIGER |
|---|---|---|---|---|
| states | 56 | 56 | 0 | 0 |
| counties | 3,235 | 3,235 | 0 | 0 |
| ZCTAs | 33,791 | 33,791 | 0 | 0 |
| urban areas | 2,644 | 2,644 | 0 | 0 |
| tracts | 85,184 | 85,529 | 0 | 345 |
| block groups | 242,298 | 242,748 | 0 | 450 |
| congressional districts | 441 | 444 | 0 | 3 |
| places | 32,612 | 32,642 | 26 | 56 |

Where the sets differ, and why:

- **States, counties, ZCTAs and urban areas agree exactly.** No GEOID sits on
  one side only, so the join is total in both directions. Connecticut's
  county equivalents are the 9 planning regions (`09110`–`09190`) in both.
- **Tracts and block groups here are a strict subset.** Of the 345 extra
  TIGER tracts, 344 are **water tracts** with a `TRACTCE` of `99xx`, which the
  cartographic boundary files omit. The remaining one is `12057980100` in
  Hillsborough County, Florida (`ALAND` 507,364 m² against `AWATER`
  16,127,412 m²). Of the 450 extra TIGER block groups, 344 sit in those water
  tracts, 105 more hold `BLKGRPCE = '0'` in a land tract, and the last is
  `120579801001` in that Florida tract.
- **Congressional districts here are a strict subset.** The 3 extra TIGER
  rows are `09ZZ`, `17ZZ` and `33ZZ`, named "Congressional Districts not
  defined", each with `ALAND = 0`.
- **Places differ in both directions.** The vintages are two years apart, and
  places are created, renamed, renumbered and retired continuously. Five of
  the 26 here that TIGER 2026 omits are military CDPs renamed and recoded in
  between, and both codes were read from the two files: Fort Rucker `0127640`
  → Fort Novosel `0127604`, Fort Polk North `2226746` → Fort Johnson North
  `2226674`, Fort Polk South `2226757` → Fort Johnson South `2226676`, Fort
  Hood `4826736` → Fort Cavazos `4826666`, Fort Lee `5129152` → Fort
  Gregg-Adams `5129098`. The rest, in both directions, are places
  incorporated, disincorporated or renumbered between the two vintages.

**The congressional districts are a different Congress, and the join does not
say so.** This catalog publishes Congress 119 (`cb_2024_us_cd119_500k`);
`cd120` publishes Congress 120 (`CDSESSN = '120'`, read from the file). A
GEOID is a state FIPS code plus a district number. The GEOID sets agree
exactly and the join succeeds. It then returns a boundary from a later
redistricting for any state that redistricted in between. Do not map these
estimates on `cd120` geometry. Neither catalog can detect the mismatch,
because it lies in what the GEOID means rather than in whether it matches.

**Geometry is not interchangeable even where the keys agree.** Ours is
cartographic: clipped to the shoreline, simplified, EPSG:4326. Theirs is
TIGER/Line: unclipped out to the 3-mile limit, full resolution, EPSG:4269.
Areas and point-in-polygon answers differ between them near a coast. `aland_sqkm` here comes from the boundary file's own `ALAND` field
rather than from the polygon, so it stays comparable to TIGER's `ALAND`.

### Their ACS tables, next to ours

`us-census-tiger` also publishes its own lean ACS 2020–2024 set. It holds 33
indicators, each with its margin. That is 70 columns at county level, read
from its `table:columns`. It comes both as a table and as a copy joined to
the outlines. The wide tables here hold 135 columns. Measured the same day:

| geography | rows here | rows in their ACS table | only here | only there |
|---|---|---|---|---|
| states | 56 | 52 | 4 | 0 |
| counties | 3,235 | 3,222 | 13 | 0 |
| ZCTAs | 33,791 | 33,772 | 19 | 0 |
| places | 32,612 | 32,330 | 282 | 0 |
| tracts | 85,184 | 85,382 | 140 | 338 |
| block groups | 242,298 | 242,297 | 444 | 443 |

At every geography the difference has the same three parts:

- **This catalog keeps the island areas with NULL values; theirs drops them.**
  American Samoa (`60`), Guam (`66`), the Northern Mariana Islands (`69`) and
  the U.S. Virgin Islands (`78`) have cartographic boundaries and no ACS
  5-year estimates. That accounts for the whole county difference — exactly
  13 county equivalents, 5 + 1 + 4 + 3 — and the whole state difference, and
  279 of the 282 places, 126 of the 140 tracts and 405 of the 444 block
  groups. Here those rows publish with geometry and NULL estimates rather
  than being dropped, so a row count is not a count of rows with data.
- **Their tables include water tracts and block groups; this catalog does
  not.** 337 of the 338 tracts and 337 of the 443 block groups they have and
  we do not are `99xx` water geographies. That follows from their keying on
  TIGER/Line rather than on the cartographic files.
- **The rest is the two-year boundary gap**, almost all of it in Suffolk
  County, New York (`36103`): 14 tracts and 39 block groups here are absent
  there. Those rows hold NULL estimates here too.

The 19 extra ZCTAs here are Puerto Rico and island-area ZCTAs plus `11717`
and `11798`. All 19 have a NULL `population` here, so none of them is a
missing estimate.

The 13 county equivalents, which is the difference the issue behind this
section started from:

```sql
INSTALL httpfs; LOAD httpfs;
SELECT geoid, name, population
FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/counties/counties.parquet'
WHERE geoid NOT IN (
  SELECT GEOID FROM 'https://parquetry.geomermaids.com/census/acs/2024/county.parquet')
ORDER BY geoid;
```

→ 13 rows, `60010` … `78030`, every `population` NULL.

So: join to `us-census-tiger` for geometry, and read its ACS tables when 33
indicators are enough and the island areas do not matter. Stay here when the
question needs the full 135-column set, the reliability columns, the trends,
the crosswalks, or a row for every geography the Bureau draws.

## Quirks that produce silently wrong answers

- ACS margins of error are published at the **90% confidence level**. To sum
  estimates across geographies, add MOEs in quadrature; never sum medians at
  all (a median of a region is not derivable from its parts).
- **Two ACS estimates are not different because the numbers differ.** Each is
  an interval. Before reporting that A is higher than B, check whether
  `A - A_moe > B + B_moe`; if the intervals overlap, the honest answer is
  "no measurable difference". The margins grow sharply as the geography
  shrinks: the median `pct_below_poverty` is **13.35% ± 2.37 points at county
  level, 10.70% ± 5.68 at tract level and 9.28% ± 7.36 at block-group level**
  (measured over every row carrying a margin). At block-group level the
  interval is wider than most of the differences anyone wants to rank, so a
  top-10 list there is mostly noise unless it is gated on `*_cv`.
- **A 2015–2019 tract is not always the same ground as its 2020–2024
  namesake.** The Census Bureau redrew tract and block-group boundaries for
  2020, and a GEOID can be reused for a different polygon. The trends
  collections carry a `geo_change` column for exactly this, with one row per
  geography per period. Measured over `tract-trends`: `identical` on 116,818
  rows, `subdivided` on 46,136, `mixed` on 6,150, `absorbed` on 806 and
  `no_acs_data` on 458 — so **roughly a third of tract rows are not a
  like-for-like comparison** and a change figure there mixes real change with
  a boundary edit. Filter to `geo_change = 'identical'` before reporting
  change at tract level. Counties are far more stable: 6,422 of 6,470
  `county-trends` rows are `identical` (measured).
- **An area statistic is not a fact about a person.** Two indicators moving
  together across tracts says nothing about any individual in them, and the
  income of a tract is not the income of anyone who lives there. Report these
  as properties of places. Treating them as properties of people is the
  ecological fallacy, and it is the most common way this data is misread.
- Jam values (e.g. `-666666666`) in Census files mean "no estimate"; they
  are already `NULL` here. A query that averages a column needs no jam
  filtering, but remember NULLs reduce the row count.
- **At county, state and district level a whole family of margins is NULL,
  not just `population_moe`.** Measured: `population_moe` and the margins of
  `pct_under_18`, `pct_65_plus`, the four non-Hispanic race shares,
  `pct_hispanic`, `pct_people_of_color` and `pct_foreign_born` are NULL on
  **all 56 rows** at state level (`group_quarters_pop_moe` too), carried on
  only **132 of 3,235** counties, and carried on **423 of 441** districts.
  Every column in that list comes from a total-population table (B01001,
  B01003, B03002, B05002, plus B26001 at state level), and the NULL is
  upstream rather than suppression: the release's own `.dat` carries
  `-555555555` there, the **controlled-MOE** jam value a controlled estimate
  gets in place of a sampling margin (`0500000US01001|59947|-555555555` in
  `acsdt5y2024-b01003.dat`, read 2026-11-15), and the build turns it into
  NULL instead of publishing it as a number. The rows that do keep a margin
  are the ones too small to be controlled — all 132 such counties have a
  population under 7,000 (measured) — and at ZCTA, place, tract and
  block-group level the whole family is populated normally (33,161 of 33,791
  ZCTAs, 31,755 of 32,612 places, 84,419 of 85,184 tracts). Every chunk at a
  geography carries the same margins, so this is a property of the geography,
  not of a theme. `sqrt(sum(moe*moe))` over a NULL-bearing column returns
  NULL, so check before putting one in a quadrature sum — and an interval you
  cannot draw is not the same as a difference that is not real.
- **`median_hh_income` is bottom-coded at 2,499 and top-coded at 250,001**,
  and `median_home_value` at 2,000,001. Those are published ceilings and
  floors, not jam values, so they are not NULL — and at block-group level the
  3,458 coded rows carry **no margin of error at all** (measured). A top-N on
  a median returns ties on the code; exclude it or filter on `*_cv IS NOT
  NULL` before ranking.
- A share whose `*_moe` is exactly `0.0` is a flag to inspect, not high
  precision — it usually means a tiny or group-quarters universe. `population`
  is not a household count, so gate household-denominated shares on
  `households`, not on `population`.
- Coarse zooms of a PMTiles archive are **a coarser census geography**, not
  the collection's own: counties at z0–z5, tracts in the middle (z6–z7 in the
  `bg-*` archives, z6–z9 in `blocks`), the collection's own features below
  that. In the ACS archives those bands carry the Census Bureau's own county
  and tract estimates under the same column names — official values, not an
  aggregation of the file — so a feature clicked at a coarse zoom is a real
  county or tract with its own `geoid` and `name`. The county, state and
  congressional-district archives — the wide tables and their themed chunks
  alike — are real polygons at every zoom and need no such band, while the
  `zcta-*` and `place-*` chunks take the same county band at z0–z5 as their
  wide parents. `*_moe` columns are excluded from every tile; use the
  GeoParquet, not tiles, for statistics.
- Geometries are the Census cartographic boundary files (500k, shoreline-
  clipped), in EPSG:4326 — good for mapping and point-in-polygon, not for
  legal-boundary or area-measurement work. Blocks use TIGER/Line (not
  shoreline-clipped).

## Example queries

Five cross-collection recipes, each run with DuckDB 1.4.1 immediately before
it was written down, with its real output quoted beside it. Recipes 1–4 were
run against the published URLs, and their numbers were re-verified against
the same files on 2026-11-15. Recipe 5 reads the themed chunks at the coarse
geographies, which had not been uploaded to the mirror when it was run, so it
was run against the local build with the `catalog/` paths swapped in and
quotes no wall-clock time. Each collection's own `AGENTS.md` carries 4–5 more
that go deeper into that collection; these are the ones that span
collections.

Start every session with `INSTALL httpfs; LOAD httpfs;` (and `LOAD spatial;`
for geometry). Nothing below downloads a file — DuckDB range-reads the columns
it needs.

### 1. The richest counties in the country, reliable estimates only

```sql
INSTALL httpfs; LOAD httpfs;
SELECT geoid, name, population, median_hh_income::int AS income,
       round(median_hh_income_cv, 3) AS cv
FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/counties/counties.parquet'
WHERE population > 65000 AND median_hh_income_cv < 0.05
ORDER BY median_hh_income DESC LIMIT 10;
```

→ `51107 Loudoun County, Virginia | 432998 | 181765 | 0.011`, `06085 Santa
Clara County, California | 1902047 | 164281 | 0.007`, `06081 San Mateo County,
California | 742340 | 158855 | 0.011`, `51059 Fairfax County, Virginia |
1147837 | 153637 | 0.006`, `24027 Howard County, Maryland | 336328 | 149763 |
0.013`, `08035 Douglas County, Colorado | 377150 | 149594 | 0.01`, `06041
Marin County, California | 257969 | 149091 | 0.018`, `36059 Nassau County, New
York | 1389591 | 146202 | 0.006`, `13117 Forsyth County, Georgia | 267287 |
143784 | 0.012`, `51013 Arlington County, Virginia | 236254 | 142114 | 0.015`.
**5.3 s**.

The two filters are the recipe. `population > 65000` keeps out small counties
whose medians swing on a few households; `median_hh_income_cv < 0.05` keeps out
estimates whose margin would reorder the list. Drop them and the top of the
ranking fills with counties of a few thousand people.

### 2. The most rent-burdened large cities, each against its own state

```sql
LOAD httpfs;
SELECT p.name, p.population, p.pct_rent_burdened AS place_pct,
       round(p.pct_rent_burdened_cv, 3) AS cv, s.pct_rent_burdened AS state_pct
FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/places/places.parquet' p
JOIN 'https://data.source.coop/portolan-mirrors/us-census-catalog/states/states.parquet' s
  ON substr(p.geoid, 1, 2) = s.geoid
WHERE p.population > 200000 AND p.pct_rent_burdened_cv < 0.05
ORDER BY p.pct_rent_burdened DESC LIMIT 5;
```

→ `Hialeah city, Florida | 226165 | 64.03 | 0.032 | 60.09`, `Sunrise Manor
CDP, Nevada | 200218 | 63.07 | 0.029 | 55.85`, `San Bernardino city,
California | 222724 | 63.04 | 0.026 | 55.31`, `Miami city, Florida | 459745 |
62.92 | 0.017 | 60.09`, `Port St. Lucie city, Florida | 232491 | 62.72 | 0.049
| 60.09`. 8.7 s.

`substr(geoid, 1, 2)` is the whole join: a place GEOID is state FIPS + place
FIPS, so its first two characters are the state row's `geoid`. The same prefix
works from counties (5), tracts (11), block groups (12) and districts (4).
Carrying `state_pct` is what makes the numbers mean something: Hialeah is 4
points above a Florida that is already the most rent-burdened state in the
country (60.09%, measured — ahead of Hawaii 56.67 and Nevada 55.85).

### 3. Density against car ownership, nationally

```sql
LOAD httpfs;
WITH j AS (
  SELECT ntile(10) OVER (ORDER BY p.pop_density) AS d,
         c.pct_hh_no_vehicle, c.pct_commute_transit, c.pct_commute_drive_alone
  FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-people/tract-people.parquet' p
  JOIN 'https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-connectivity/tract-connectivity.parquet' c
    USING (geoid)
  WHERE p.pop_density IS NOT NULL AND c.pct_hh_no_vehicle IS NOT NULL)
SELECT d AS density_decile, round(avg(pct_hh_no_vehicle), 1) AS no_vehicle,
       round(avg(pct_commute_transit), 1) AS transit,
       round(avg(pct_commute_drive_alone), 1) AS drive_alone
FROM j GROUP BY 1 ORDER BY 1;
```

→

```
 1 |  4.8 |  0.4 | 76.9
 2 |  4.6 |  0.4 | 77.5
 3 |  4.9 |  0.6 | 75.3
 4 |  5.6 |  0.9 | 73.2
 5 |  6.4 |  1.3 | 71.6
 6 |  6.9 |  1.6 | 70.7
 7 |  7.6 |  2.1 | 69.4
 8 |  8.1 |  2.6 | 67.8
 9 | 10.3 |  4.4 | 64.8
10 | 27.5 | 19.3 | 45.7
```

8.6 s over two 56 MB files and 85,184 tracts.

The relationship is almost entirely in the top decile: deciles 1–8 are within 4
points of each other on car-free households, and then the tenth triples. That
is the finding, and it is invisible in a correlation coefficient. These are
unweighted means over tracts — the right unit for "what is a dense
neighbourhood like", and **not** national household shares, because tracts
differ in size.

### 4. Drilling from the national ranking down to a neighbourhood

```sql
LOAD httpfs;
WITH rich AS (
  SELECT geoid, name
  FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/counties/counties.parquet'
  WHERE population > 65000 AND median_hh_income_cv < 0.05
  ORDER BY median_hh_income DESC LIMIT 1)
SELECT rich.name AS county, t.geoid, t.median_hh_income::int AS tract_income,
       round(t.median_hh_income_cv, 2) AS cv
FROM rich
JOIN 'https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-income/tract-income.parquet' t
  ON substr(t.geoid, 1, 5) = rich.geoid
WHERE t.median_hh_income IS NOT NULL
ORDER BY t.median_hh_income LIMIT 5;
```

→ `Loudoun County, Virginia | 51107611010 | 79583 | 0.15`, `… | 51107610505 |
85616 | 0.14`, `… | 51107610603 | 87096 | 0.09`, `… | 51107611018 | 93315 |
0.15`, `… | 51107611602 | 95341 | 0.06`. 11.2 s.

The poorest tract in the country's richest county still has a median household
income of $79,583 — above the national tract median of $77,004 (measured in
[tract-income](tracts/tract-income/AGENTS.md)). This is the pattern for any
"zoom in on the winner" question: pick the row at one geography, then join down
by GEOID prefix. Carry the `_cv` all the way down, because it grows as the
geography shrinks — the county's was 0.011, these tracts' run to 0.15.

### 5. One theme at all seven geographies, and where it stops meaning anything

```sql
LOAD httpfs;
WITH q AS (
  SELECT 'states' AS geography, 1 AS ord, pct_rent_burdened AS v, pct_rent_burdened_cv AS cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/states/state-housing/state-housing.parquet'
  UNION ALL SELECT 'congressional districts', 2, pct_rent_burdened, pct_rent_burdened_cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/congressional-districts/cd-housing/cd-housing.parquet'
  UNION ALL SELECT 'counties', 3, pct_rent_burdened, pct_rent_burdened_cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/counties/county-housing/county-housing.parquet'
  UNION ALL SELECT 'ZCTAs', 4, pct_rent_burdened, pct_rent_burdened_cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/zctas/zcta-housing/zcta-housing.parquet'
  UNION ALL SELECT 'places', 5, pct_rent_burdened, pct_rent_burdened_cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/places/place-housing/place-housing.parquet'
  UNION ALL SELECT 'tracts', 6, pct_rent_burdened, pct_rent_burdened_cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/tracts/tract-housing/tract-housing.parquet'
  UNION ALL SELECT 'block groups', 7, pct_rent_burdened, pct_rent_burdened_cv
    FROM 'https://data.source.coop/portolan-mirrors/us-census-catalog/block-groups/bg-housing/bg-housing.parquet')
SELECT geography, count(v) AS published,
       round(quantile_cont(v, 0.10), 1) AS p10,
       round(quantile_cont(v, 0.50), 1) AS p50,
       round(quantile_cont(v, 0.90), 1) AS p90,
       round(quantile_cont(cv, 0.50), 3) AS median_cv
FROM q GROUP BY geography, ord ORDER BY ord;
```

→

```
states                  |     52 | 44.0 | 48.7 | 52.9 | 0.008
congressional districts |    437 | 43.9 | 50.2 | 58.0 | 0.021
counties                |   3222 | 30.9 | 44.8 | 55.6 | 0.103
ZCTAs                   |  30087 |  8.4 | 45.4 | 69.4 | 0.242
places                  |  27852 |  0.0 | 45.1 | 77.1 | 0.338
tracts                  |  83901 | 23.7 | 49.4 | 73.1 | 0.256
block groups            | 223130 |  0.0 | 48.7 | 90.3 | 0.419
```

The same column, the same theme file, the same seven column names at every
geography — that is what the themed split buys you. The median barely moves
(44.8 to 50.2 across all seven); the **spread** goes from 44.0–52.9 at state
level to 0.0–90.3 at block group, and the median coefficient of variation
from 0.008 to 0.419. Choose the geography by what you intend to say: a
ranking of block groups by rent burden is a ranking of noise, and a ranking
of states hides every neighbourhood.

The ordering is not monotonic in unit size, which is the other lesson. ZCTAs
and places spread wider than tracts because a ZCTA or a place can be a
handful of renter households, while every tract holds 1,200–8,000 people —
those two geographies are population-sorted by nothing at all. Note also how
many rows drop out: `pct_rent_burdened` is published on 27,852 of 32,612
places.

### Where to go from here

Every geography is a sub-catalog whose own `AGENTS.md` covers what its six
collections share, and each collection's `AGENTS.md` carries its schema,
NULL rates and tested recipes.

| question | where |
|---|---|
| one number for a state or county | [states/](states/AGENTS.md), [counties/](counties/AGENTS.md) — pick a theme, or the wide table for all 112 columns |
| a city, town or CDP | [places/](places/AGENTS.md) — and never sum them to a total |
| a congressional district | [congressional-districts/](congressional-districts/AGENTS.md) — 119th Congress, and not comparable to an earlier one |
| a ZIP code | [zctas/](zctas/AGENTS.md) — read the ZCTA≠ZIP caveat first |
| inside a city or county | [tracts/](tracts/AGENTS.md), then [block-groups/](block-groups/AGENTS.md) |
| health, disability, income by race | any geography's `*-wellbeing` chunk — [tract](tracts/tract-wellbeing/AGENTS.md), [county](counties/county-wellbeing/AGENTS.md), [state](states/state-wellbeing/AGENTS.md), [ZCTA](zctas/zcta-wellbeing/AGENTS.md), [place](places/place-wellbeing/AGENTS.md), [district](congressional-districts/cd-wellbeing/AGENTS.md) — never below tract |
| a cross-theme profile of one row | the wide table at [counties](counties/counties/AGENTS.md), [states](states/states/AGENTS.md), [ZCTAs](zctas/zctas/AGENTS.md), [places](places/places/AGENTS.md) or [districts](congressional-districts/congressional-districts/AGENTS.md) |
| an exact count for a small area | [blocks](blocks/AGENTS.md) — 2020 Decennial, no margins of error |

## Structure

Assets and structural links resolve relative to the object that carries them.
STAC browsers and `pystac` both resolve them. The data browser at
[source.coop](https://source.coop/portolan-mirrors/us-census-catalog) renders
each collection with map previews, legends, schema, and download links.
