# gur-masters

## Keys

- No column is a reliable primary key on its own; GUR's captains listing
  gives a master no id of its own. Treat (`name`, `vessel_gur_id`) as the
  working key for a single run of this catalog.
- `vessel_gur_id` joins to `gur-vessels.gur_id`.

## No geometry

This collection carries no `geometry` column and no map. GUR gives a
master's citizenship and commanded vessel, not a position, so there is
nothing to tile or style here. Join to `gur-vessels` or
`gur-port-visits` and use the vessel's own position for anything that
needs a map.

## Personal data

`dob` and `tin` are absent from this table by design, and must stay
absent. See `docs/HANDOFF.md` decision 2 and `AGENTS.md` "Personal data
and safety". Do not add either field back, and do not add a column that
would let a reader locate a named master more precisely than GUR's own
listing does.

## Quirks that change a query

- There is no date column anywhere in this table.
- `vessel_gur_id` can be null when GUR's listing carries no nearby vessel
  link for a master's card. Filter it out before joining.
- This table has no geometry, so it cannot be joined spatially. Join by
  `vessel_gur_id` instead.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS masters,
       count(DISTINCT citizenship) AS citizenships,
       count(vessel_gur_id) AS with_vessel_link,
       count(DISTINCT vessel_gur_id) AS distinct_vessels
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet');
```

Join this collection to another collection in this catalog. This table
has no geometry, so the join runs on the vessel's GUR id, not on space:

```sql
SELECT m.citizenship, v.name AS vessel, v.imo, v.vessel_type, v.flag_current
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet') m
JOIN read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet') v ON v.gur_id = m.vessel_gur_id
ORDER BY v.name
LIMIT 20;
```

Citizenships with the most masters:

```sql
SELECT citizenship, count(*) AS n
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet')
WHERE citizenship IS NOT NULL
GROUP BY citizenship
ORDER BY n DESC, citizenship
LIMIT 20;
```
