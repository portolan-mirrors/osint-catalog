# sanctioned-vessels

## Keys

- `imo` is this collection's join key: a bare 7-digit IMO number, or NULL
  for a row whose source published no parseable IMO (kept, not dropped).
- `named_by_gur`, `named_by_ofac` and `named_by_uk` are this collection's
  own booleans, computed at build time; they are not columns any input
  collection carries.

## CRS and geometry

MultiPoint in CRS84 (longitude, latitude), aliased unchanged from
gur-vessels.geometry (itself derived from gur-port-visits). NULL for a
row that is not named by GUR, or that is named by GUR but has no
geocoded visited port. The file is GeoParquet 2.0, Hilbert-sorted, with
a bbox covering column.

`gpio check all` on the published file: Spatial Order Analysis: | ℹ️  Spatial ordering not judged: this file has 1 row group. gpio checks spatial order from row-group statistics only from 8 row groups; a conformance validator such as rashid judges smaller files by their rows | Row groups: 1 | A typical query reads 100% of the bytes (efficiency undefined, area sum 1.00) | Spec Validation: | ✓ 40 checks passed

## Quirks that change a query

- `list_count` is never 0; every row comes from at least 1 of the 3
  lists.
- `gur_shadow_fleet` is NULL for every row where `named_by_gur` is
  false, not false. Filter `named_by_gur` first if you need a clean
  true/false read of GUR's own shadow-fleet flag.
- Do not join this collection back to `gur-vessels`, `ofac-sdn-vessels-aircraft`
  or `uk-sanctions-list` on `name`: use `gur_id`, `ofac_party_id` or
  `uk_unique_id`, or `imo` where it is not NULL. Name matching is not
  used anywhere in this collection and the 3 lists do not always spell a
  name the same way.

## Which lists name this vessel

The query this collection exists to answer:

```sql
SELECT imo, name, list_combo, list_count,
       named_by_gur, named_by_ofac, named_by_uk
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.parquet')
ORDER BY list_count DESC, name
LIMIT 20;
```

## Recipes

Load the spatial extension first:

```text
INSTALL spatial; LOAD spatial;
```

Reproduce every number in the README:

```sql
SELECT count(*) AS vessels,
       sum(named_by_gur::int) AS gur,
       sum(named_by_ofac::int) AS ofac,
       sum(named_by_uk::int) AS uk,
       sum(CASE WHEN list_count = 1 THEN 1 ELSE 0 END) AS on_1_list,
       sum(CASE WHEN list_count = 2 THEN 1 ELSE 0 END) AS on_2_lists,
       sum(CASE WHEN list_count = 3 THEN 1 ELSE 0 END) AS on_3_lists,
       count(geometry) AS with_position
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.parquet');
```

Vessels named by all 3 lists, with a position, joined back to
`gur-vessels` for its own fuller column set:

```sql
INSTALL spatial; LOAD spatial;
SELECT s.imo, s.name, s.list_combo, g.vessel_type, g.sanctioning_bodies
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.parquet') s
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') g ON g.imo = s.imo
WHERE s.list_count = 3
ORDER BY s.name
LIMIT 20;
```
