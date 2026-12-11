# gur-unmanned-systems

## Keys

- `gur_id` is GUR's own id for the entity and the primary key.

## No geometry

This collection carries no `geometry` column and no map. GUR gives a
product list and sometimes a sanctions list, not a position.

## Quirks that change a query

- `products` and `sanction_jurisdictions` are JSON arrays stored as text,
  not a DuckDB LIST. Unnest them with `from_json(col, '["VARCHAR"]')`,
  shown below; `regexp_extract_all` on the raw quote characters breaks on
  any value that itself contains an escaped `"`, which some `products`
  entries do (for example 'Small-sized cruise missile "Geran-5"').
- A UAV product name can repeat across several entity rows, one per
  manufacturer, supplier or developer GUR names for it.
- There is no date column beyond `scrape_date`, which is this catalog's
  own fetch date, not a date GUR publishes for the entity.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(DISTINCT tin) AS distinct_tins,
       count(sanction_jurisdictions) AS with_sanctions,
       count(DISTINCT p) AS distinct_products
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/gur-unmanned-systems.parquet'),
     UNNEST(from_json(products, '["VARCHAR"]')) AS u(p);
```

Entities linked to one named UAV product:

```sql
SELECT name, tin
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/gur-unmanned-systems.parquet')
WHERE products LIKE '%Shahed-136%'
ORDER BY name;
```

Sanctioning jurisdictions named most often, among rows that carry one:

```sql
SELECT auth, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/gur-unmanned-systems.parquet'),
     UNNEST(from_json(sanction_jurisdictions, '["VARCHAR"]')) AS u(auth)
GROUP BY auth
ORDER BY n DESC, auth
LIMIT 20;
```
