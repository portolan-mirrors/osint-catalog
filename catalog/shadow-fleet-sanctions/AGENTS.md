# AGENTS.md — Shadow fleet and sanctions

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `shadow-fleet-sanctions/gur-vessels` | GUR shadow fleet: vessels | other | `rights-reserved` | `mirror` | 1,488 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet` |
| `shadow-fleet-sanctions/gur-ports` | GUR shadow fleet: ports visited | other | `rights-reserved` | `mirror` | 1,286 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet` |
| `shadow-fleet-sanctions/gur-port-visits` | GUR shadow fleet: port visits | other | `rights-reserved` | `mirror` | 20,987 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet` |
| `shadow-fleet-sanctions/gur-companies` | GUR shadow fleet: owners, managers and operators | other | `rights-reserved` | `mirror` | 1,529 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet` |
| `shadow-fleet-sanctions/gur-masters` | GUR shadow fleet: ship masters | other | `rights-reserved` | `mirror` | 545 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet` |
| `shadow-fleet-sanctions/ofac-sdn-vessels-aircraft` | OFAC SDN list: vessels and aircraft | other | `open` | `mirror` | 1,906 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet` |
| `shadow-fleet-sanctions/uk-sanctions-list` | UK Sanctions List: ships | OGL-UK-3.0 | `open` | `mirror` | 694 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet` |
| `shadow-fleet-sanctions/sanctioned-vessels` | Sanctioned vessels: which lists name this ship? | other | `rights-reserved` | `mirror` | 2,377 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.parquet` |
| `shadow-fleet-sanctions/gur-weapon-components` | GUR: enterprises supplying foreign weapon components | other | `rights-reserved` | `mirror` | 685 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/gur-weapon-components.parquet` |
| `shadow-fleet-sanctions/gur-unmanned-systems` | GUR: Russian UAV manufacturers | other | `rights-reserved` | `mirror` | 179 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/gur-unmanned-systems.parquet` |
| `shadow-fleet-sanctions/gur-rostec` | GUR: Rostec-linked entities | other | `rights-reserved` | `mirror` | 836 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-rostec/gur-rostec.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `shadow-fleet-sanctions/gur-vessels`, not `gur-vessels`.
