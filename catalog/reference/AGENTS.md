# Agent guide — Reference Geography

Guidance for AI agents and automated clients working with this group.

**Every claim in this file is quoted from a source or measured from the data.**
The [catalog-level AGENTS.md](../AGENTS.md) covers what spans groups; each
collection's own `AGENTS.md` carries its schema and tested queries. If you
cannot point at where a fact came from, it does not belong here.

## What this group is

Geography that carries no demographic statistic, so it stays out of the
seven geography groups (block-groups, tracts, counties, states, zctas,
places, congressional-districts, blocks). Four collections, all from
TIGER/Line 2024 and the 2020 Census relationship files:

| collection | rows | geometry |
|---|---|---|
| [urban-areas](./urban-areas/AGENTS.md) | 2,644 | polygon |
| [landmarks-area](./landmarks-area/AGENTS.md) | 120,734 | polygon |
| [landmarks-point](./landmarks-point/AGENTS.md) | 1,088,085 | point |
| [crosswalks](./crosswalks/AGENTS.md) | 22,429,855 (29 tables) | none |

None of the four shares a geometry or a `geoid` with another, and none
joins to an ACS collection on `geoid` either — a `geoid` here is a TIGER
area, point or landmark ID, not a census tabulation geography. Join through
`crosswalks` or a spatial join, not a `geoid` string match.

## Shared quirks

- Every spatial collection keeps the **source CRS (NAD83, EPSG:4269)**,
  unlike the ACS collections' cartographic boundaries — do not assume
  WGS84 lon/lat without checking the GeoParquet `geo` metadata.
- `feature_type` on all three spatial collections is decoded from `mtfcc`
  through the 2022 MAF/TIGER Feature Class Code list (the nearest published
  vintage to TIGER2024); see each collection's `doc-mtfcc` source asset.
- `crosswalks` has no PMTiles — there is no geometry to tile.

## The geometry layer: `us-census-tiger`

The authoritative boundaries for these GEOIDs come from the other US Census
catalog in the Portolan registry,
[`us-census-tiger`](https://parquetry.geomermaids.com/census/catalog/catalog.json)
(geomermaids). This geography's counterpart there is
[`tiger-2026-nationgeo/uac20`](https://parquetry.geomermaids.com/census/catalog/tiger-2026-nationgeo/uac20/collection.json):
TIGER/Line 2026, columns unchanged, NAD83 (EPSG:4269). Join its `GEOID20` to
`geoid` here.

**2,644** rows here, **2,644** rows there. That is `urban-areas` against
TIGER's `uac20`, and the two GEOID sets are **identical** (measured
2026-12-01, DuckDB 1.4.1). Both keep NAD83, so unlike the ACS groups there is
no CRS step between them. `crosswalks`, `landmarks-area` and `landmarks-point`
have no counterpart there at all, because `us-census-tiger` republishes
neither the rel2020 relationship files nor the TIGER landmark layers. For
those three this catalog is the only cloud-native copy in the registry.

Go to TIGER for boundaries and for area measurement. The geometry here is
cartographic — shoreline-clipped, simplified, EPSG:4326 — and the two give
different answers near a coast. The catalog guide's [geometry-layer
section](../AGENTS.md#the-geometry-layer-us-census-tiger) compares the row
counts and GEOID sets at each geography, and against that catalog's own lean
ACS tables.

## Tested queries

1. Confirm no two spatial collections share a `geoid` namespace (sampled):
   ```sql
   SELECT geoid FROM read_parquet('urban-areas/urban-areas.parquet') LIMIT 3;
   -- 5-digit UACE20 codes, e.g. 00037
   SELECT geoid FROM read_parquet('landmarks-area/landmarks-area.parquet') LIMIT 3;
   -- long numeric AREAID strings, 13+ digits
   ```
2. Count rows across the whole group in one pass:
   ```sql
   SELECT 'urban-areas', count(*) FROM read_parquet('urban-areas/urban-areas.parquet')
   UNION ALL
   SELECT 'landmarks-area', count(*) FROM read_parquet('landmarks-area/landmarks-area.parquet')
   UNION ALL
   SELECT 'landmarks-point', count(*) FROM read_parquet('landmarks-point/landmarks-point.parquet');
   -- urban-areas 2644, landmarks-area 120734, landmarks-point 1088085
   ```
