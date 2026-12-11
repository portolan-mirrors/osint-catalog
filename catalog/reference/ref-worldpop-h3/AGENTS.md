# ref-worldpop-h3

## What this collection carries

Nothing. `mc.has_data("ref-worldpop-h3")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names WorldPop's own per-country
file for Ukraine; this catalog hosts no copy of it.

## The upstream collection

[WorldPop 2025 on H3](https://parquetry.geomermaids.com/worldpop/catalog/worldpop_2025/collection.json) (CC BY 4.0). The collection
publishes one world file at H3 resolution 5 and one file per country (ISO3
code) at H3 resolution 7. Columns: `h3`, `country`,
`population`, `pop_0_14`, `pop_15_64`, `pop_65_plus`, `pop_80_plus`,
`female`, `male`, `area_km2`, `lon`, `lat`, `bbox`, `geometry`.

## Recipe

Tested against the live upstream per-country file and this catalog's own
published `ucdp-ged`. Needs the community `h3` extension, not `spatial`'s
own H3 support (there is none): `INSTALL h3 FROM community`.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;
INSTALL h3 FROM community; LOAD h3;

WITH events AS (
    SELECT event_id, event_date, best,
           h3_latlng_to_cell_string(latitude, longitude, 7) AS h3
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
    WHERE country = 'Ukraine'
), pop AS (
    SELECT h3, population FROM read_parquet('https://parquetry.geomermaids.com/worldpop/R2025A/2025/country=UKR/worldpop_2025.parquet')
)
SELECT e.h3, count(*) AS events, sum(e.best) AS deaths,
       any_value(p.population) AS cell_population
FROM events e JOIN pop p USING (h3)
GROUP BY 1 ORDER BY 2 DESC LIMIT 20;
```

## Quirks that change a query

- `h3_latlng_to_cell_string(lat, lon, resolution)` takes latitude first,
  longitude second: the opposite order from a GeoParquet point's
  `(longitude, latitude)`. Getting this backwards silently returns a cell
  on the wrong side of the world rather than erroring.
- Join on the `h3` text column, not on a cast to the H3 integer id: the
  upstream file stores `h3` as `VARCHAR`.
- A resolution-7 cell is about 5 km2. An event near a cell boundary can
  fall in a different cell from a nearby event a few hundred metres away;
  treat `cell_population` as a neighbourhood denominator, not a precise
  count for the event's exact point.
