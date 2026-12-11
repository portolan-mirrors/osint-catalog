# icij-offshore-leaks

## Keys

- `node_id` is ICIJ's own node id and the primary key: 814344
  distinct values across 814344 rows (verified at build time:
  `count(*) = count(DISTINCT node_id)`).
- `name` is not unique: 32776 of 814344 rows share a name with
  another row. Use `node_id` to identify a specific entity.

## No geometry

This collection carries no `geometry` column and no map, tiles or styles.
See the README "Scope and geometry" for why: ICIJ gives no coordinate for an
entity, only a free-text address and country-level fields, and this catalog
does not geocode beyond the source. Join to another collection in this
catalog by country (`country_codes`/`countries`, semicolon-joined), not by
position.

## Scope

This collection mirrors `nodes-entities.csv` only, out of the 6 files in
ICIJ's full export. See the README "Scope and geometry" for the other 5 and
why they are out of this build's scope.

## Quirks that change a query

- `country_codes` and `countries` are semicolon-joined text when an entity
  carries more than one country, not a DuckDB LIST. Split on `;`, shown
  below.
- `jurisdiction` is ICIJ's own code, not ISO 3166; lengths vary (`BM`,
  `BAH`, `XXX`). Use `jurisdiction_description` to match on a plain-language
  name instead.
- `incorporation_date` holds a handful of rows with a value after this
  build's own run date, a literal value in ICIJ's own CSV: node 82013618 ('Globe Trade Trust') reads 2157-05-09; node 82013619 ('AMBER TRADE TRUST') reads 2157-05-09; node 85000387 ('POPULAR TAILORS & DRY CLEANERS') reads 2029-04-15.
  See the README Quirks.
- There is no `fatalities` column and no `event_date`: this is an entity
  registry, not an incident table. `incorporation_date`,
  `inactivation_date`, `struck_off_date` and `dorm_date` are the closest
  date fields, and most rows carry none of them.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(DISTINCT node_id) AS distinct_ids,
       count(DISTINCT name) AS distinct_names,
       count(jurisdiction) AS with_jurisdiction,
       count(country_codes) AS with_country,
       count(status) AS with_status
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet');
```

Unnest `country_codes` to count entities by country (splitting the
semicolon-joined text):

```sql
SELECT trim(value) AS country_code, count(*) AS entities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet'), UNNEST(string_split(country_codes, ';')) AS t(value)
WHERE country_codes IS NOT NULL
GROUP BY 1
ORDER BY entities DESC
LIMIT 20;
```

Entities by leak investigation and jurisdiction:

```sql
SELECT source_id, jurisdiction_description, count(*) AS entities
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet')
GROUP BY 1, 2
ORDER BY entities DESC
LIMIT 20;
```

Join this collection to another collection in this catalog. This table has
no geometry, so the join runs on country name, not on space: `countries`
(the plain-language counterpart of `country_codes`, split on `;`) against
another collection's own country column, for example GUR's shadow-fleet
companies
([shadow-fleet-sanctions/gur-companies](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json)),
which gives a company's own country directly. This is a name match, not a
code match (see Quirks on `jurisdiction`), so treat it as a lead to check,
not a confirmed link; ICIJ's own FAQ warns that many entities and people
share the same or similar names (README "What this must not be used for"):

```sql
SELECT i.name AS icij_entity, i.jurisdiction_description, g.name AS gur_company, g.country
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet') i,
     UNNEST(string_split(i.countries, ';')) AS t(country_name)
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet') g
  ON lower(trim(g.country)) = lower(trim(t.country_name))
LIMIT 20;
```
