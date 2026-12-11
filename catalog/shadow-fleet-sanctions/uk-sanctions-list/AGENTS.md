# uk-sanctions-list

## Keys

- `unique_id` is the FCDO's own `Unique ID` and the primary key.
- `imo` is a bare 7-digit string, cleaned from the source's `IMO number`
  field by `tools/collections/sanctions_common.clean_imo`. It joins to
  `gur-vessels.imo` and to `ofac-sdn-vessels-aircraft.imo`.

## No geometry

This collection carries no `geometry` column and no map. The UK Sanctions
List gives a ship's flag and owner, not a position.

## Quirks that change a query

- `aliases` is a JSON array stored as text, not a DuckDB LIST. Use
  `from_json(aliases, '["VARCHAR"]')` to unnest it, shown below, not
  `len()`, which counts characters, not array elements.
- The source CSV's real header is its second line; the first is a
  `Report Date:` stamp. The builder reads it with `skip=1`.
- The source file carries exact-duplicate rows (652 across the whole
  file). Querying the raw CSV directly, rather than this published
  Parquet, needs a `SELECT DISTINCT` first.
- `imo` is cleaned from two different raw formats (`IMO9562233` with no
  space, and a bare 7-digit number). Do not assume the raw field always
  carries an `IMO` prefix.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS n, count(imo) AS with_imo,
       count(DISTINCT imo) AS distinct_imo,
       count(DISTINCT regime_name) AS regimes
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet');
```

Join this collection to `gur-vessels` on IMO, and count the overlap:

```sql
SELECT count(DISTINCT u.imo) AS uk_imos,
       count(DISTINCT CASE WHEN g.imo IS NOT NULL THEN u.imo END) AS also_in_gur
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet') u
LEFT JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') g ON g.imo = u.imo
WHERE u.imo IS NOT NULL;
```

Ships the UK lists that GUR also lists, with both sides' names:

```sql
SELECT u.name AS uk_name, u.current_flag, g.name AS gur_name, g.imo
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet') u
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') g ON g.imo = u.imo
ORDER BY u.name
LIMIT 20;
```

Aliases unnested from the JSON array, for ships that have one:

```sql
SELECT u.name, alias
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet') u,
     UNNEST(from_json(u.aliases, '["VARCHAR"]')) AS t(alias)
ORDER BY u.name
LIMIT 20;
```
