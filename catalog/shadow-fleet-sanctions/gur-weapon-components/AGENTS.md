# gur-weapon-components

## Keys

- `gur_id` is GUR's own id for the entity and the primary key.

## Not a component-level table

Despite the collection's name, a row here is an enterprise, not a
component. GUR's weapon-centred view at
https://war-sanctions.gur.gov.ua/en/components/weapon is the one that
breaks a weapon down into individual parts, but its pages have no
consistent id scheme across the 38-odd weapon units it lists, so this
build does not parse it. `weapons` on a row is that enterprise's own
weapon-name list, not a joined component record.

## No geometry

This collection carries no `geometry` column and no map. GUR gives a
weapon-name list and a description, not a position.

## Quirks that change a query

- `weapons` and `description` are JSON arrays stored as text, not a
  DuckDB LIST. Unnest them with `from_json(col, '["VARCHAR"]')`, shown
  below; `regexp_extract_all` on the raw quote characters breaks on any
  value that itself contains an escaped `"`, which most weapon names do
  (for example 'Ballistic missile 9M723 "Iskander-M"').
- `weapons` is split on a plain ", " inside one GUR field, not rendered as
  separate items the way `gur-unmanned-systems.products` is. A weapon name
  containing ", " would split wrongly.
- There is no date column beyond `scrape_date`, which is this catalog's
  own fetch date, not a date GUR publishes for the entity.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS entities,
       count(registration_number) AS with_reg_number,
       count(tin) AS with_tin,
       count(weapons) AS with_weapons,
       count(DISTINCT w) AS distinct_weapons
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/gur-weapon-components.parquet'),
     UNNEST(from_json(weapons, '["VARCHAR"]')) AS u(w);
```

Entities linked to one named weapon unit:

```sql
SELECT name, registration_number, tin
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/gur-weapon-components.parquet')
WHERE weapons LIKE '%Iskander-M%'
ORDER BY name;
```

Weapon units named by the most entities:

```sql
SELECT w, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/gur-weapon-components.parquet'),
     UNNEST(from_json(weapons, '["VARCHAR"]')) AS u(w)
GROUP BY w
ORDER BY n DESC, w
LIMIT 20;
```
