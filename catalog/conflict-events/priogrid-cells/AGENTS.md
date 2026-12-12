# priogrid-cells

## Keys

- `gid` is PRIO-GRID's own cell identifier and this collection's primary
  key. It is also the id every `priogrid_gid` column in this catalog's
  UCDP collections (`ucdp-ged`, `ucdp-candidate`,
  `ucdp-violent-political-protest`) and, once built, `views-forecasts`
  joins against.
- `col` and `row` reconstruct `gid` directly: `gid = (row - 1) * 720 +
  col`. Verified against this build: 1 = (1-1)*720 + 1;
  259200 = (360-1)*720 + 720.

## CRS and geometry

Geometry is a single rectangular Polygon per cell in CRS84 (longitude,
latitude), read from PRIO's own shapefile (its `.prj` reads EPSG:4326, but
its coordinate order already matches CRS84; see the `convert()` docstring
in the builder). The file is GeoParquet 2.0, Hilbert-sorted, with a bbox
covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ✓ Data appears to be spatially ordered (a typical query reads 10% of the bytes, efficiency 0.97) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- This collection carries the full `259,200`-cell grid, not PRIO's own
  `64,818`-cell terrestrial-only release. A query that expects "every row is
  on land" will be wrong; many `gid` values here are open ocean.
- There is no attribute to join PRIO-GRID's own variable tables against
  (they are not included); a reader who needs one of those joins PRIO's
  own portal data (fetched separately, outside this catalog) to this
  collection's `gid` instead.

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS cells,
       min(gid) AS min_gid, max(gid) AS max_gid,
       min(col) AS min_col, max(col) AS max_col,
       min(row) AS min_row, max(row) AS max_row
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.parquet');
```

Join a UCDP event to its PRIO-GRID cell, by `priogrid_gid`:

```sql
SELECT e.event_id, e.event_date, e.country, g.gid, g.xcoord, g.ycoord
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet') e
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.parquet') g ON g.gid = e.priogrid_gid
ORDER BY e.event_date DESC
LIMIT 10;
```

Every cell is a simple rectangle, so no `ST_DWithin_Spheroid` or
`ST_Distance_Sphere` is needed for this join: it is an exact id match on
`priogrid_gid` = `gid`, not a distance query.
