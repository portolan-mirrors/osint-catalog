# AGENTS.md — Conflict signals

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/signals/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `signals/firms-conflict-fires` | FIRMS conflict-zone fire detections (VIIRS slice) | CC0-1.0 | `open` | `slice` | 7,231,852 | `https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `signals/firms-conflict-fires`, not `firms-conflict-fires`.
