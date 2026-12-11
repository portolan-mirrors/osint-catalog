# AGENTS.md — GDELT event archive

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `gdelt/gdelt-conflict-events` | GDELT: conflict and political-violence events (CAMEO slice) | other | `open` | `mirror` | 468,487 | `https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `gdelt/gdelt-conflict-events`, not `gdelt-conflict-events`.
