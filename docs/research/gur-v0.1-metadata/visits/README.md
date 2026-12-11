# 🧭 GUR Shadow Fleet — Visits

**19,678 rows** · Geometry: Point — the visited port location · PMTiles tileset

The many-to-many link between vessels and ports — one row per recorded port call (~19,700 edges). Each row carries the vessel (IMO, GUR id, name), the port (id, name, country, Russian flag) and the port's point geometry, so it maps directly. Join to **vessels** on `imo` and to **ports** on `port_id`. Also published as PMTiles.

This is the table to query for movement patterns: which vessels touched a given port, how many calls a vessel made, or the share of calls landing at Russian terminals (`is_russian`).

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/visits/) · [GeoParquet](https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.parquet) · [PMTiles](https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.pmtiles) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/visits/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/visits/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/visits/collection.json)

[⬆ Back to the catalog](https://data.source.coop/cholmes/gur-shadow-fleet/) · [Portolan browser](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/visits/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/visits/llms.txt)

## Schema

| Column | Type | Description |
|---|---|---|
| `imo` | varchar | IMO vessel identifier number |
| `vessel_gur_id` | varchar | GUR ID of the vessel |
| `vessel_name` | varchar | Name of the vessel |
| `port_id` | bigint | Unique port identifier |
| `port_name` | varchar | Name of the port visited |
| `port_country` | varchar | Country of the port visited |
| `is_russian` | boolean | Whether the port is in Russia |
| `lat` | double | Latitude (WGS84) |
| `lng` | double | Longitude (WGS84) |
| `geometry` | geometry | Point/MultiPoint geometry (WGS84) |

## Example query

```sql
INSTALL spatial; LOAD spatial;
-- Every port call by one vessel (by IMO string)
SELECT vessel_name, port_name, port_country, is_russian
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.parquet')
WHERE imo = '9261657';
```

## Rights

Source data © Defence Intelligence of Ukraine (GUR). No open license is asserted — see [RIGHTS.md](https://data.source.coop/cholmes/gur-shadow-fleet/RIGHTS.md).
