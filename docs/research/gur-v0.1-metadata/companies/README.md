# 🏢 GUR Shadow Fleet — Companies

**1,518 rows** · non-spatial

One row per company (~1,500) that appears as a ship owner, commercial manager or safety manager of a shadow-fleet vessel — typically the single-vessel shell structures in jurisdictions like Hong Kong and the Seychelles that obscure beneficial ownership. Carries the company IMO id, name, country, the role(s) it plays and the vessels it is tied to. Non-spatial plain Parquet.

Join `company_imo` back to the nested `ship_owner` / `commercial_manager` / `safety_manager` structs in **vessels**. `roles` is a JSON array because a company can play more than one role across the fleet.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/companies/) · [Parquet](https://data.source.coop/cholmes/gur-shadow-fleet/companies/companies.parquet) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/companies/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/companies/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/companies/collection.json)

[⬆ Back to the catalog](https://data.source.coop/cholmes/gur-shadow-fleet/) · [Portolan browser](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/companies/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/companies/llms.txt)

## Schema

| Column | Type | Description |
|---|---|---|
| `company_imo` | varchar | IMO company identifier |
| `name` | varchar | Company name |
| `country` | varchar | Country where the port / company is located |
| `roles` | varchar | Company roles: owner, manager, etc. (JSON array) |
| `vessel_count` | bigint | Number of vessels this company is linked to |
| `vessel_imos` | varchar | IMO numbers of the linked vessels (JSON array) |

## Example query

```sql
INSTALL spatial; LOAD spatial;
-- Companies tied to the most vessels
SELECT name, country, roles, vessel_count
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/companies/companies.parquet')
ORDER BY vessel_count DESC
LIMIT 10;
```

## Rights

Source data © Defence Intelligence of Ukraine (GUR). No open license is asserted — see [RIGHTS.md](https://data.source.coop/cholmes/gur-shadow-fleet/RIGHTS.md).
