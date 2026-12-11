# 👤 GUR Shadow Fleet — Masters

**534 rows** · non-spatial

One row per ship master (captain) GUR names in connection with a shadow-fleet vessel (534 individuals), with name, date of birth, tax id (TIN), citizenship and the vessel they command (name, GUR id, IMO). This is personal data published by GUR — handle it accordingly. Non-spatial plain Parquet; join to **vessels** on `vessel_imo` / `vessel_gur_id`.

Grouping by `citizenship` shows which nationalities crew the fleet; joining to **vessels** attaches each master to the tanker's sanctions and ownership context.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/masters/) · [Parquet](https://data.source.coop/cholmes/gur-shadow-fleet/masters/masters.parquet) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/masters/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/masters/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/masters/collection.json)

[⬆ Back to the catalog](https://data.source.coop/cholmes/gur-shadow-fleet/) · [Portolan browser](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/masters/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/masters/llms.txt)

## Schema

| Column | Type | Description |
|---|---|---|
| `name` | varchar | Ship master's full name |
| `dob` | varchar | Date of birth of the ship master |
| `tin` | varchar | Tax identification number |
| `citizenship` | varchar | Citizenship of the ship master |
| `vessel_name` | varchar | Name of the vessel |
| `vessel_gur_id` | varchar | GUR ID of the vessel |
| `source_url` | varchar | URL of the GUR source page for this master |
| `vessel_imo` | varchar | IMO number of the vessel the master commands |

## Example query

```sql
INSTALL spatial; LOAD spatial;
-- Masters grouped by citizenship
SELECT citizenship, count(*) AS masters
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/masters/masters.parquet')
GROUP BY citizenship
ORDER BY masters DESC;
```

## Rights

Source data © Defence Intelligence of Ukraine (GUR). No open license is asserted — see [RIGHTS.md](https://data.source.coop/cholmes/gur-shadow-fleet/RIGHTS.md).
