# ICIJ Offshore Leaks: entities

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA 3.0 (contents); database structure under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1.0/)](http://creativecommons.org/licenses/by-sa/3.0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What a row is

One **entity** node from the [ICIJ Offshore Leaks Database]
(https://offshoreleaks.icij.org/pages/database): a company, trust,
foundation or other legal entity that one of ICIJ's leak investigations
names, registered in an offshore (or in some rows, onshore) jurisdiction.
ICIJ's own definition: "a legal entity, such as a company, trust, or
foundation, registered in an offshore jurisdiction"
([offshoreleaks.icij.org/schema/oldb/entity](https://offshoreleaks.icij.org/schema/oldb/entity)).
A row is ICIJ's own published record, not an independent finding by this
catalog.

## Scope and geometry

ICIJ's full export holds 6 files: `nodes-entities.csv` (this collection),
`nodes-officers.csv` (people and companies holding a role such as
beneficiary, director or shareholder), `nodes-intermediaries.csv` (law
firms and other go-betweens), `nodes-addresses.csv` (registered addresses),
`nodes-others.csv` and `relationships.csv` (the edges connecting all of
these; verified live 2026-12-11 from the zip's own central directory).
**This build mirrors `nodes-entities.csv` only.** The registry entry for
this collection defines one collection id, and entities are the table ICIJ
itself foregrounds as its database's headline list. The other 5 files
remain directly available from ICIJ at the same
[download page](https://offshoreleaks.icij.org/pages/database); a future
registry entry could mirror officers, intermediaries or the relationship
graph as its own collection, with its own privacy review (officer rows name
real people, which raises different considerations than this entities
table does).

This collection carries **no geometry column**. ICIJ publishes no
coordinate for an entity: `address` is a single free-text string with no
separate street, city or postal fields, and even `country_codes` is null
for 38.0% of rows. HANDOFF.md's open decision 1 weighed 3
options: geocode the free-text address with an open geocoder, resolve to a
country centroid from `country_codes`, or skip geometry. This builder skips
geometry, for 2 reasons: (1) AGENTS.md's rule against geocoding more
precisely than the source rules out parsing `address`, since no geocoder is
configured in this catalog and ICIJ's addresses are registered-agent
addresses, not necessarily where any real activity happened; (2) even a
country centroid invites a reader to place an individual entity on a map at
a precision ICIJ never claimed, and `country_codes` is absent for more than
a third of rows besides. `jurisdiction`, `country_codes` and `countries`
stay as structured text columns, so a reader can filter or join on country
without this catalog inventing a point.

## Coverage

| Measure | Value |
|---|---|
| Entities | 814344 |
| Distinct `node_id` | 814344 (the primary key; see Keys) |
| Distinct `name` | 781568 (32776 rows share a name with another row) |
| With a `jurisdiction` | 806780 (99.1%) |
| With a `country_codes` | 504991 (62.0%) |
| With more than 1 country in `country_codes` | 54432 |
| With a `status` | 358036 (44.0%) |
| With a `valid_until` note | 814137 |

By `source_id` (which leak investigation): Panama Papers (213634), Bahamas Leaks (175888), Offshore Leaks (105516), Paradise Papers - Malta corporate registry (83896), Paradise Papers - Nevis corporate registry (70501), Paradise Papers - Aruba corporate registry (49047), Paradise Papers - Barbados corporate registry (40838), Paradise Papers - Appleby (24936).

By `jurisdiction_description`, most common: Bahamas (209713), British Virgin Islands (172389), Malta (83939), Saint Kitts and Nevis (70604), Undetermined (53571), Aruba (49050), Panama (48691), Barbados (40846).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`name` is not a unique key.** 781568 distinct names
  across 814344 rows: a generic name (a common trustee or nominee company
  name) can recur across different jurisdictions and leaks. Use `node_id`.
- **`jurisdiction` is ICIJ's own code, not ISO 3166.** Codes are 2 or 3
  letters inconsistently (`BM` for Bermuda, `BAH` for Bahamas, `XXX` for
  'Undetermined'); use `jurisdiction_description` for the plain-language
  name and never assume a fixed code length.
- **`country_codes` and `countries` are semicolon-joined**, not comma-joined
  and not a Parquet LIST, when an entity carries more than one country
  (confirmed at build time: comma never appears as the separator). They can
  disagree with `jurisdiction`: a country associated with the entity is not
  necessarily where it is registered.
- **`ibc_ruc` and `internal_id` meanings vary by source registry** and are
  not documented by ICIJ on the pages this builder could reach; both are
  carried through unchanged rather than interpreted.
- **3 rows carry an `incorporation_date` after this
  build's own run date**, as a literal value in ICIJ's own CSV, not a
  parsing artefact of this builder (checked against the raw CSV cell, not
  just the parsed value): node 82013618 ('Globe Trade Trust') reads 2157-05-09; node 82013619 ('AMBER TRADE TRUST') reads 2157-05-09; node 85000387 ('POPULAR TAILORS & DRY CLEANERS') reads 2029-04-15. This mirror keeps them exactly as
  ICIJ published them rather than guessing a correction, the same choice
  bellingcat-ukraine-civilian-harm makes for its Null Island rows.
- **This table names no person as such.** `name` is an entity's registered
  name. `note` is ICIJ's own free-text annotation and can occasionally name
  a real person in the context of ICIJ's own published reporting (e.g. an
  identified beneficial owner); this catalog carries it exactly as
  published and adds no derived column about anyone it names.
- **No geometry.** See "Scope and geometry" above.

## What this must not be used for

Do not use this collection to identify, target or harass any individual.
ICIJ's own FAQ states plainly: "there are legitimate uses for offshore
companies and trusts. We do not intend to suggest or imply that any
individuals, companies or other entities included in the ICIJ Offshore
Leaks Database have broken the law or otherwise acted improperly," and asks
a reader to confirm identity through other sources before relying on a name
match, since many entities and people share the same or similar names
([FAQ](https://offshoreleaks.icij.org/pages/faq), verified 2026-12-11). This
catalog has not independently verified any row.

## Licence

License: [CC BY-SA 3.0 (contents); database structure under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1.0/)](http://creativecommons.org/licenses/by-sa/3.0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## Where to fix the data

An error in ICIJ's own data belongs with ICIJ, through
[contact@icij.org](mailto:contact@icij.org) (from the Offshore Leaks
database page). A conversion error in this mirror belongs in
[an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`icij-offshore-leaks.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet) | 21.9 MB |

Row count: 814,344 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Source and license

Producer: [International Consortium of Investigative Journalists (ICIJ)](https://www.icij.org/).
Original source: [ICIJ Offshore Leaks Database](https://offshoreleaks.icij.org/pages/database).
Original files:

- [Full CSV export](https://offshoreleaks-data.icij.org/offshoreleaks/csv/full-oldb.LATEST.zip)

Mirrored release: **see collection.json `updated`**.

License: [CC BY-SA 3.0 (contents); database structure under ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1.0/)](http://creativecommons.org/licenses/by-sa/3.0/). Database ODbL; contents CC BY-SA. 'Always cite the International Consortium of Investigative Journalists'.

Attribution: *Always cite the International Consortium of Investigative Journalists when using this data. (https://offshoreleaks.icij.org/pages/database)*

Cite as: *ICIJ Offshore Leaks Database.*

Changes from the source: format conversion to Parquet with zstd compression and snake_case column names; incorporation_date, inactivation_date, struck_off_date and dorm_date parsed from the source's DD-Mon-YYYY text to a DATE type. This collection carries no geometry and no PMTiles (see the README 'Scope and geometry'). Every value is as ICIJ published it; this mirror only mirrors the nodes-entities.csv table of ICIJ's full export (see the README 'Scope and geometry').
The producer does not endorse this mirror.
