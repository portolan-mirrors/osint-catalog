# ref-unosat

## What this collection carries

Nothing. `mc.has_data("ref-unosat")` is `False`: this collection's `mode` is
`reference`. The `upstream-data` asset names UNOSAT's own combined table;
this catalog hosts no copy of it (the Gaza and Ukraine slices this catalog
does host are filtered copies of parts of it, built by their own
builders).

## The upstream collection

[UNOSAT combined damage sites](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json), 5,916,005
rows, 114 events, columns: `event`, `event_code`,
`collection`, `source_layer`, `source_file`, `license`, `damage_class`,
`damage_class_code`, `sensor_date`, `sensor`, `confidence`,
`assessment_epoch`, `geometry`, `bbox`.

## Recipe

Tested against the live upstream file. No geometry column is selected, so
there is no row-group decode cost from decoding WKB; the query is a plain
scalar `GROUP BY` and runs in well under the catalog's 30-second budget
even though it scans the whole 5,916,005-row table.

```sql
INSTALL spatial; LOAD spatial; INSTALL httpfs; LOAD httpfs;

SELECT event_code, event, license, count(*) AS rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/damage-sites.parquet')
WHERE event_code NOT IN ('CE20231007PSE', 'CE20210515PSE', 'CE20220223UKR')
GROUP BY 1, 2, 3 ORDER BY 4 DESC LIMIT 20;
```

Confirm this catalog's own slices are a true subset, by event code:

```sql
SELECT event_code, count(*) AS upstream_rows
FROM read_parquet('https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/damage-sites.parquet')
WHERE event_code IN ('CE20231007PSE', 'CE20210515PSE', 'CE20220223UKR')
GROUP BY 1 ORDER BY 1;
```

## Quirks that change a query

- `event_code` is upstream's own event identifier, lowercase in some
  derived columns of this catalog's own slices (`event` on
  `unosat-gaza-damage` is lowercase `ce20231007pse`) but uppercase on this
  upstream table (`CE20231007PSE`); normalise case before comparing the
  two.
- Selecting `geometry` from this table pulls real decode cost: the two
  queries above deliberately select no geometry, to stay fast. Add a
  `sensor_date` or `event_code` filter before adding `geometry` to a
  `SELECT` against the full table.
- CE20140715PSE (the 2014 Gaza war) is in this archive's broader
  `complex-emergencies` catalog but is CC BY-NC-SA-3.0 only there, and is
  correctly absent from `combined/damage-sites` and from this catalog's
  own Gaza slice (`license_class: noncommercial` data is out of scope for
  a `share-alike` collection; see docs/research/signals-damage.md).
