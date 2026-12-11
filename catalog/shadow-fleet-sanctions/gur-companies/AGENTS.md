# gur-companies

## Keys

- `company_imo` is GUR's own company IMO id and the primary key.
- `vessel_imos` holds the IMO numbers of every linked vessel as a JSON
  array of strings, stored as text.

## No geometry

This collection carries no `geometry` column and no map. GUR publishes a
country for a company, not a position, so there is nothing to tile or
style here. Join to `gur-vessels` and use the vessel's own position for
anything that needs a map.

## Quirks that change a query

- `roles` and `vessel_imos` are JSON arrays stored as text, not a DuckDB
  LIST. Unnest them with `regexp_extract_all`, shown below, rather than
  `len()`, which returns the character count of the text, not the number
  of elements.
- `vessel_count` can be smaller than the number of rows a naive unnest of
  `vessel_imos` across the table would produce, because one vessel can
  name the same company in more than one role.
- There is no date column. GUR gives no date for when a company was
  recorded as an owner or manager.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS companies,
       count(DISTINCT country) AS countries,
       sum(CASE WHEN roles LIKE '%"owner"%' THEN 1 ELSE 0 END) AS owners,
       sum(CASE WHEN roles LIKE '%"commercial_manager"%' THEN 1 ELSE 0 END) AS commercial,
       sum(CASE WHEN roles LIKE '%"safety_manager"%' THEN 1 ELSE 0 END) AS safety,
       min(vessel_count) AS min_vessels,
       max(vessel_count) AS max_vessels,
       round(avg(vessel_count), 1) AS mean_vessels
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet');
```

Join this collection to another collection in this catalog. This table
has no geometry, so the join runs on IMO, not on space: unnest
`vessel_imos` and match it to `gur-vessels.imo`.

```sql
SELECT c.name AS company, c.country, v.name AS vessel, v.imo, v.vessel_type
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet') c,
     UNNEST(regexp_extract_all(c.vessel_imos, '\d{7}')) AS t(imo)
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') v ON v.imo = t.imo
ORDER BY c.name, v.name
LIMIT 20;
```

Companies with both an owner role and a commercial-manager role:

```sql
SELECT name, country, vessel_count
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet')
WHERE roles LIKE '%"owner"%' AND roles LIKE '%"commercial_manager"%'
ORDER BY vessel_count DESC, name
LIMIT 20;
```
