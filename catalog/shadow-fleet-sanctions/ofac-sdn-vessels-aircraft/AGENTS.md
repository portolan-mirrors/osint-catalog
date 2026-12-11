# ofac-sdn-vessels-aircraft

## Keys

- `party_id` is OFAC's own `FixedRef` / `Profile` id and the primary key.
- `imo` is a bare 7-digit string, cleaned from OFAC's `IMO 9013701`-style
  registration text by `tools/collections/sanctions_common.clean_imo`. It
  joins to `gur-vessels.imo` and to `uk-sanctions-list.imo`.
- `subtype` is `"vessel"` or `"aircraft"`. Filter on it before reading a
  vessel-only or aircraft-only column; the other kind's value is NULL.

## No geometry

This collection carries no `geometry` column and no map. OFAC publishes
a flag or an operator, not a position.

## Quirks that change a query

- `aliases` and `sanctions_programs` are JSON arrays stored as text, not
  a DuckDB LIST. Use `from_json(col, '["VARCHAR"]')` to unnest them, shown
  below, not `len()`, which counts characters, not array elements.
- `imo` is NULL for every aircraft row and for the small number of vessel
  rows where OFAC's registration text was not a 7-digit IMO (see README
  "Quirks").
- `tonnage` and `tonnage_gross` are text, not numbers, because some
  values carry comma thousands separators.
- `year_built` is the one feature column cast to a number (`BIGINT`): the
  raw values are digits-only across the whole file.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS n,
       sum(CASE WHEN subtype = 'vessel' THEN 1 ELSE 0 END) AS vessels,
       sum(CASE WHEN subtype = 'aircraft' THEN 1 ELSE 0 END) AS aircraft,
       count(imo) AS with_imo,
       count(DISTINCT imo) AS distinct_imo
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet');
```

Join this collection to `gur-vessels` on IMO, and count the overlap:

```sql
SELECT count(DISTINCT o.imo) AS ofac_imos,
       count(DISTINCT CASE WHEN g.imo IS NOT NULL THEN o.imo END) AS also_in_gur
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet') o
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') g ON g.imo = o.imo
WHERE o.imo IS NOT NULL;
```

Vessels OFAC lists that GUR also lists, with both sides' names:

```sql
SELECT o.name AS ofac_name, o.flag, g.name AS gur_name, g.imo
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet') o
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') g ON g.imo = o.imo
WHERE o.subtype = 'vessel'
ORDER BY o.name
LIMIT 20;
```

Sanctions programs named for aircraft, unnested from the JSON array:

```sql
SELECT program, count(*) AS n
FROM (
    SELECT unnest(from_json(sanctions_programs, '["VARCHAR"]')) AS program
    FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet')
    WHERE subtype = 'aircraft'
)
GROUP BY program
ORDER BY n DESC
LIMIT 10;
```
