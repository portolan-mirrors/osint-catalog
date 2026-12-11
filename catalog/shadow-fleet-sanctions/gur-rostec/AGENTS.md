# gur-rostec

## Keys

- `gur_id` is GUR's own id for the entity and the primary key.

## No geometry

This collection carries no `geometry` column and no map. GUR gives an
entity's registration details and a description, not a position.

## Quirks that change a query

- `sanctions` and `description` are JSON arrays stored as text, not a
  DuckDB LIST. Unnest them with `from_json(col, '["VARCHAR"]')`, shown
  below; `regexp_extract_all` on the raw quote characters breaks on any
  value that itself contains an escaped `"`, which some `description`
  text does.
- Most rows carry a null `sanctions`: GUR's basis for listing an entity
  here is Rostec affiliation, not a per-jurisdiction sanctions list.
- There is no date column beyond `scrape_date`, which is this catalog's
  own fetch date, not a date GUR publishes for the entity.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(registration_number) AS with_reg_number,
       count(tin) AS with_tin,
       count(sanctions) AS with_sanctions,
       count(description) AS with_description
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-rostec/gur-rostec.parquet');
```

Sanctioning jurisdictions named most often, among rows that carry one:

```sql
SELECT auth, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-rostec/gur-rostec.parquet'),
     UNNEST(from_json(sanctions, '["VARCHAR"]')) AS u(auth)
GROUP BY auth
ORDER BY n DESC, auth
LIMIT 20;
```
