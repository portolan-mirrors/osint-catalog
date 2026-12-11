# AGENTS.md — OSINT investigations

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `investigations/bellingcat-ukraine-civilian-harm` | Bellingcat: civilian harm in Ukraine | other | `rights-reserved` | `mirror` | 2,517 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet` |
| `investigations/cir-sudan-witness` | CIR Sudan Witness incidents | other | `rights-reserved` | `mirror` | 2,162 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet` |
| `investigations/icij-offshore-leaks` | ICIJ Offshore Leaks: entities | ODbL-1.0 | `share-alike` | `mirror` | 814,344 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `investigations/bellingcat-ukraine-civilian-harm`, not `bellingcat-ukraine-civilian-harm`.
