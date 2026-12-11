# AGENTS.md — Damage assessments

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `damage-assessments/unosat-gaza-damage` | UNOSAT damage assessment: Gaza Strip | other | `share-alike` | `slice` | 804,562 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet` |
| `damage-assessments/unosat-ukraine-damage` | UNOSAT damage assessment: Ukraine | other | `share-alike` | `slice` | 15,754 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/unosat-ukraine-damage.parquet` |
| `damage-assessments/unosat-sudan-damage` | UNOSAT damage assessment: Sudan | other | `share-alike` | `slice` | 23,646 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.parquet` |
| `damage-assessments/unosat-syria-damage` | UNOSAT damage assessment: Syria | other | `share-alike` | `slice` | 315,025 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/unosat-syria-damage.parquet` |
| `damage-assessments/copernicus-ems-conflict` | Copernicus EMS damage grading: conflict activations | other | `open` | `mirror` | 46,160 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `damage-assessments/unosat-gaza-damage`, not `unosat-gaza-damage`.
