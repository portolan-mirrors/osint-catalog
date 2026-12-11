# AGENTS.md — Conflict events

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `conflict-events/ucdp-ged` | UCDP Georeferenced Event Dataset (GED) | CC-BY-4.0 | `open` | `mirror` | 417,968 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet` |
| `conflict-events/ucdp-candidate` | UCDP Candidate Events Dataset | CC-BY-4.0 | `open` | `mirror` | 2,418 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `conflict-events/ucdp-ged`, not `ucdp-ged`.
