# ⚓ GUR Shadow Fleet — Ports

**1,244 rows** · Geometry: Point — the port location · PMTiles tileset

One row per port or terminal that at least one shadow-fleet vessel is recorded as having called at (~1,240 locations), geocoded to a point from GUR's embedded map. Each port carries its country, a flag for whether it lies in Russia (`is_russian`), and the count and IMO list of the vessels that visited. Also published as a PMTiles tileset for web mapping.

Use `vessel_count` to find the busiest hubs, or `is_russian` to isolate loading terminals inside Russia. Join `port_id` to the **visits** and **vessels** tables to expand the vessel lists.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/ports/) · [GeoParquet](https://data.source.coop/cholmes/gur-shadow-fleet/ports/ports.parquet) · [PMTiles](https://data.source.coop/cholmes/gur-shadow-fleet/ports/ports.pmtiles) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/ports/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/ports/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/ports/collection.json)

[⬆ Back to the catalog](https://data.source.coop/cholmes/gur-shadow-fleet/) · [Portolan browser](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/ports/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/ports/llms.txt)

## Schema

| Column | Type | Description |
|---|---|---|
| `port_id` | bigint | Unique port identifier |
| `name` | varchar | Port name |
| `country` | varchar | Country where the port / company is located |
| `is_russian` | boolean | Whether the port is in Russia |
| `lat` | double | Latitude (WGS84) |
| `lng` | double | Longitude (WGS84) |
| `vessel_count` | bigint | Number of distinct vessels linked to this row |
| `vessel_imos` | varchar | IMO numbers of the linked vessels (JSON array) |
| `geometry` | geometry | Point/MultiPoint geometry (WGS84) |

## Example query

```sql
INSTALL spatial; LOAD spatial;
-- Busiest ports outside Russia
SELECT name, country, vessel_count
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/ports/ports.parquet')
WHERE NOT is_russian
ORDER BY vessel_count DESC
LIMIT 10;
```

## Rights

Source data © Defence Intelligence of Ukraine (GUR). No open license is asserted — see [RIGHTS.md](https://data.source.coop/cholmes/gur-shadow-fleet/RIGHTS.md).
