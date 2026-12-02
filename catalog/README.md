# US Census Demographics — Cloud-Native Mirror

**[🗺️ Open in the data browser](https://browser.portolan-sdi.org/?catalog=https://data.source.coop/portolan-mirrors/us-census-catalog/catalog.json#/external/data.source.coop/portolan-mirrors/us-census-catalog/catalog.json)** · [🧭 Census Atlas](https://portolan-mirrors.github.io/us-census-catalog/) · [Source repository](https://github.com/portolan-mirrors/us-census-catalog) · [Agent guide](https://source.coop/portolan-mirrors/us-census-catalog/AGENTS.md) · [STAC root](https://data.source.coop/portolan-mirrors/us-census-catalog/catalog.json)

![census](https://img.shields.io/badge/census-blue) ![ACS](https://img.shields.io/badge/ACS-blue) ![American Community Survey](https://img.shields.io/badge/American_Community_Survey-blue) ![decennial census](https://img.shields.io/badge/decennial_census-blue) ![demographics](https://img.shields.io/badge/demographics-blue) ![United States](https://img.shields.io/badge/United_States-blue) ![GeoParquet](https://img.shields.io/badge/GeoParquet-blue) ![PMTiles](https://img.shields.io/badge/PMTiles-blue) ![STAC](https://img.shields.io/badge/STAC-blue) ![cloud-native](https://img.shields.io/badge/cloud--native-blue)

Nationwide United States census statistics as cloud-native GeoParquet and
PMTiles with STAC metadata, at every census geography from states down to
the 242,298 block groups and 8,174,955 blocks of the 2020 Census, plus the
33,791 ZIP Code Tabulation Areas, 32,612 places and 441 congressional
districts of the 119th Congress. Thirty-nine collections carry curated
[American Community Survey](https://www.census.gov/programs-surveys/acs.html)
2020–2024 5-year indicators — income, poverty, age, race and ethnicity,
education, housing cost and tenure, vehicles, commuting, internet access,
health insurance, disability, nativity — every estimate with its margin of
error at the 90% confidence level and the headline statistics with a
coefficient of variation. Every geography is a sub-catalog of themed
collections (income, people, housing, connectivity, wellbeing), and the
five coarse-or-sparse geographies — counties, states, ZCTAs, places,
congressional districts — add a sixth collection carrying all 135 columns
in one wide table. One further collection carries 2020 Decennial Census
P.L. 94-171 counts at block level, hive-partitioned by state. Six more,
beside the block-group and tract ACS collections, carry curated 2020
Census Demographic and Housing Characteristics (DHC) counts — age & sex,
household type and tenure — 100% counts with no margin of error and no
sampling error, protected instead by the Census Bureau's differential-
privacy disclosure avoidance system.
This is the analysis-ready statistics layer, one of two US Census catalogs
in the Portolan registry. The authoritative geometry layer is
[us-census-tiger](https://parquetry.geomermaids.com/census/catalog/catalog.json), which republishes the TIGER/Line 2026
national GeoPackages layer by layer with their columns unchanged, and adds
the 2020 census blocks, a lean ACS set and LODES. Go there for boundaries
and area measurement. It also publishes many census layers absent here. Stay
here for curated indicators with their error, their 2015–2024 trends and the
crosswalks between geography vintages. A collection whose geography has a
counterpart there points at it from its STAC document, and the
[agent guide](https://data.source.coop/portolan-mirrors/us-census-catalog/AGENTS.md) states the measured row count and
GEOID differences between the two.
Explore it all interactively — change maps, 2015–2019 / 2020–2024
comparison and place search — in the [Census Atlas](https://portolan-mirrors.github.io/us-census-catalog/), the
catalog's own map explorer.
[data.census.gov](https://data.census.gov/) is authoritative; this is a mirror, and
every collection links the exact upstream census.gov files it was built
from.

## Collections

### [2020 Census Counts — Blocks](https://source.coop/portolan-mirrors/us-census-catalog/blocks)

2020 Decennial Census counts for all **8,174,955** census blocks in the 50 states, the District of Columbia and Puerto Rico — the smallest geography the Census Bureau publishes anything for. From t...

## Coverage

**Spatial Extent**

- West: -179.2311, South: 17.8315, East: -65.1685, North: 71.4398

**Temporal Extent**

- 2020-04-01 to 2020-04-01

## Source

[https://data.census.gov/](https://data.census.gov/)

## Processing Notes

Built from the Census Bureau's own published files over plain HTTPS, with no
API key: the ACS 2020–2024 5-year table-based Summary File, the 2024
cartographic boundary files, the 2020 P.L. 94-171 redistricting archives,
and TIGER/Line 2024 TABBLOCK20 blocks. Extracted 2026-11-12.

Statistics follow the Census Bureau's own methods: margins of error at the
90% confidence level on every ACS estimate, quadrature for sums and the
proportion/ratio formulas for percentages, jam values converted to NULL,
coefficients of variation on headline columns, and every ACS table line
number pinned against the release's table shells so a vintage bump that
moves a line fails the build instead of publishing a mislabeled column.

Each collection's own processing notes name its upstream files, its
derivations and its known issues. Not an official Census Bureau product.


## Attribution

U.S. Census Bureau

## License

[CC0-1.0](https://www.census.gov/about/policies/open-gov/open-data.html)

## Contact

Chris Holmes <cholmes@9eo.org>

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
