# AGENTS.md — Reference layers

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/reference/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `reference/ref-fieldmaps-admin` | Reference: FieldMaps Ukraine (UKR) admin boundaries (ADM1) | ODbL-1.0 | `share-alike` | `reference` | — | none (`reference`) |
| `reference/ref-ghsl-population` | Reference: GHSL population 2025 (100 m, Mollweide) | CC-BY-4.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-worldpop-h3` | Reference: WorldPop 2025 on H3 (WorldPop R2025A) | CC-BY-4.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-gem-energy` | Reference: Global Energy Monitor LNG terminals | CC-BY-4.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-overture` | Reference: Overture Maps divisions (place names and centroids) | ODbL-1.0 | `share-alike` | `reference` | — | none (`reference`) |
| `reference/ref-unosat` | Reference: UNOSAT Rapid Mapping Archive, combined damage sites | other | `share-alike` | `reference` | — | none (`reference`) |
| `reference/ref-firms` | Reference: NASA FIRMS all-time fire detection count (A5 grid) | CC0-1.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-maritime` | Reference: UN/LOCODE port locations (maritime-data-catalog) | other | `share-alike` | `reference` | — | none (`reference`) |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `reference/ref-fieldmaps-admin`, not `ref-fieldmaps-admin`.
