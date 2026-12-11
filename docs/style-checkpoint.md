# Style checkpoint

The maintainer approves this document once. No tiling and no style file
happens before that approval. Every number here comes from a DuckDB query
against the built file in `staging/publish`, run on 2026-12-11.

10 built collections carry a geometry and need styles. 8 `reference`
collections and the group catalogs need none, because they hold no data.

| Collection | Rows |
|---|---|
| `signals/firms-conflict-fires` | 7,231,852 |
| `damage-assessments/unosat-gaza-damage` | 804,562 |
| `gdelt/gdelt-conflict-events` | 466,941 |
| `conflict-events/ucdp-ged` | 417,968 |
| `shadow-fleet-sanctions/gur-port-visits` | 20,987 |
| `damage-assessments/unosat-ukraine-damage` | 15,754 |
| `investigations/bellingcat-ukraine-civilian-harm` | 2,517 |
| `conflict-events/ucdp-candidate` | 2,418 |
| `shadow-fleet-sanctions/gur-vessels` | 1,488 |
| `shadow-fleet-sanctions/gur-ports` | 1,286 |

## 4 blockers

Each one makes a style in `docs/research/styles-plan.md` impossible or
wrong as that plan writes it. Each needs a decision.

### 1. UNOSAT damage_class has 2 spellings for 3 of its classes

`unosat-gaza-damage` holds 21 distinct `damage_class` values. The same
class appears twice.

| Code | Spellings in the data | Rows |
|---|---|---|
| 3 | `Moderate Damage`, `Moderately damaged` | 301,663 |
| 2 | `Severe Damage`, `Severely damaged` | 114,170 |
| 4 | `Possible Damage`, `Possibly damaged` | 106,938 |

A style on `damage_class` makes a legend of 21 entries, and it draws the
same class in 2 colors. `damage_class` is also NULL for 1,494 Gaza rows
that carry a code.

`damage_class_code` is consistent. Every code maps to exactly 1 meaning,
and the variants are spelling and case only. No code mixes 2 classes.

**Proposal.** Add a derived `damage_class_label` from the code, and style
on the code. The producer's own `damage_class` stays in the file, so
nothing is lost. The column description says the label is derived.

This merges no classes. It renames nothing that the producer sends.

### 2. UCDP type_of_violence_desc holds a paragraph

The value for code 1 is 294 characters. It starts `1: state-based
conflict. UCDP defines state-based armed conflict as "a contested
incompatibility that concerns government and/or territory ...`.

A legend cannot show it. A popup cannot show it. Every other `_desc`
column in this catalog holds a short label. `geo_precision` holds
`exact`, `locality`, `adm1`, `adm2`, `country`.

**Proposal.** Shorten `type_of_violence_desc` to the label, which is
`state-based conflict`, `non-state conflict` or `one-sided violence`.
Move the definition to the column description in `collection.json`, which
is where the other long definitions live. This affects `ucdp-ged` and
`ucdp-candidate`.

### 3. Bellingcat impact and weapon_system hold JSON arrays

The values are JSON array strings. `["Residential"]` has 847 rows.
`["Residential", "Commercial"]` has 54. A style on the raw string makes 1
category per combination.

`weapon_system` is a weak driver. 1,295 rows hold `["Unknown"]` and 625
hold `[]`. About 600 rows of 2,517 name a real weapon.

**Proposal.** Add a derived `impact_primary` from the first array element,
and keep the full array. Style `impact_primary`. Do not style
`weapon_system` as a top-level style. Put it in a popup.

### 4. source_url is not consistent across the event collections

`AGENTS.md` documents a shared event core of `event_id`, `event_date`,
`iso3`, `geo_precision`, `fatalities` and `source_url`.

| Collection | Type | Non-null |
|---|---|---|
| `gdelt-conflict-events` | VARCHAR | 466,941 of 466,941 |
| `ucdp-ged` | INTEGER | 0 of 417,968 |
| `ucdp-candidate` | INTEGER | 0 of 2,418 |
| `bellingcat-ukraine-civilian-harm` | absent | none |

UCDP publishes no URL per event. It publishes `source_article`,
`source_headline` and `source_original`. So an empty column is honest,
but INTEGER is wrong, and an all-null column named `source_url` tells a
reader nothing.

This blocks `all-conflict-events`, the featured collection, which unions
these 4. A union of INTEGER and VARCHAR fails or coerces badly.

**Proposal.** Make `source_url` VARCHAR in every collection that
documents the core. Leave it NULL where the producer gives no URL, and
say so in the column description. Add it to Bellingcat, which carries a
`sources` column to derive it from.

This is not a style decision. It is the reason to decide it now, before
`all-conflict-events` is built on top of it.

## The style set

5 or more styles per collection, as `BUILDER_BRIEF` asks. Bold marks the
default. Every driver below is measured.

### signals/firms-conflict-fires

**zone** (sudan 5,517,071 · ukraine 1,171,295 · syria 511,969 ·
gaza-israel-lebanon 31,517) · FRP step, 0 to 1,456 MW, median 5.36 ·
confidence (n 5,624,960 · l 1,168,308 · h 438,584) · day or night
(D 5,561,735 · N 1,670,117) · year, 2013 to 2026 · sensor, 3 values.

7.2 million points. The tiling needs the point defaults in the brief.

### damage-assessments/unosat-gaza-damage and unosat-ukraine-damage

**damage class**, on the code, red ramp · sensor date · assessment epoch
(Gaza 10, Ukraine 2) · confidence, 3 values · sensor (Gaza 6, Ukraine 3).

Gaza spans 2021-05-16 to 2025-09-23. Ukraine spans 2022-03-14 to
2022-06-29, which is 2 epochs and 3 months. The epoch style is weak for
Ukraine and strong for Gaza.

### gdelt/gdelt-conflict-events

**geo precision** (locality 300,772 · country 89,219 · adm1 76,950) ·
CAMEO root, 5 values · QuadClass, 2 values · Goldstein, 9 values from
-10 to -5 · media attention, 1 to 400, median 4 · tone, -33.33 to 16.88.

The precision style is the default. 35.6% of rows sit on a country or a
province centroid, and that style is the only one that stops a reader
from reading a centroid as a real place.

### conflict-events/ucdp-ged

**fatalities** step (0 → 32,778 · 1 to 9 → 337,358 · 10 to 99 → 44,682 ·
100 to 999 → 2,828 · 1,000+ → 322) · violence type, 3 values · geo
precision (exact 194,544 · locality 101,236 · adm2 59,437 · adm1 38,531 ·
NULL 18,911 · country 5,309) · year band, 1989 to 2025 · region, 5 values ·
civilian deaths step, max 40,000.

Circle radius by fatalities, square-root scaled. The range is 0 to
121,848, so a linear radius is unreadable.

### conflict-events/ucdp-candidate

**violence type** (state-based 1,440 · non-state 715 · one-sided 263) ·
fatalities step · geo precision · region · recency.

CORRECTED 2026-12-11. This document first made recency the default, and
said that it reads well over the release's 6-month span. The span is
real, from 2026-04-19 to 2026-10-31, but the rows are not spread over
it. 2,389 of 2,418 rows fall in October 2026, which is 98.8%. The months
count 1, 0, 0, 0, 1, 27 and 2,389. A recency default paints almost every
point 1 colour.

The cause is how the feed works. UCDP revises a candidate month and
moves it into the annual GED, so the provisional feed holds mostly the
newest month. The span was read from the minimum and maximum date, and
not from the distribution between them.

Violence type is the default instead, because it is the one reading that
separates this release. Recency stays as a style, and its description
states the skew.

### shadow-fleet-sanctions/gur-port-visits

**visits per position** · Russian or foreign port · vessel type (Crude Oil
Tanker 10,184) · vessel build-year band · AIS shutdown flag.

Every row sits exactly on its port's coordinate. 20,987 points occupy
1,286 positions, and 4 ports hold 1,842 of them. This is the worst case
for cell-winner thinning, and the brief forbids jitter, because
`AGENTS.md` says not to geocode more precisely than the source.

So the default must be a count per position, not a point per visit.

### shadow-fleet-sanctions/gur-ports

**visits per port** step · Russian or foreign · distinct vessels ·
country · a plain single-colour backdrop.

CORRECTED 2026-12-11. This document listed a latest-visit-year style. No
such style is possible. `gur-ports` holds no date column, and
`gur-port-visits` holds only `vessel_build_year`. GUR publishes no date
for a port call, and the collection's own AGENTS.md already records
that. A single-colour backdrop takes its place.

`country` mixes `russia`, `PRC` and `USA`. Normalize the label in the
style, not in the data.

### shadow-fleet-sanctions/gur-vessels

**sanctioning bodies** · vessel type · build-year band · flag ·
AIS shutdown flag.

2 weak drivers, measured. `ais_shutdown` is 1,297 true against 191
false, so it separates little. The sanctioning-authority count is 0 for
1,049 of 1,488 vessels. `flag_current` mixes case, with 653 rows of
`russian federation` beside `Sierra Leone`, and 295 rows of `unknown`.

The geometry is a MultiPoint of the vessel's port calls, so a vessel
draws as several points.

### investigations/bellingcat-ukraine-civilian-harm

**impact primary**, derived · date band · graphic flag (false 2,159 ·
true 358) · oblast · number of sources.

2 rows sit at Null Island, and 3 ids repeat. Both are recorded in the
collection's own `known_issues`.

## Palette

Red is for fatalities and destruction only. 1 hue family per group, so a
card grid tells the groups apart.

| Group | Hue |
|---|---|
| `conflict-events` | red for fatalities, orange otherwise |
| `gdelt` | purple, and gray for a centroid |
| `shadow-fleet-sanctions` | teal, and red for a sanctioned vessel |
| `damage-assessments` | red ramp only |
| `signals` | amber, which differs from the upstream FIRMS catalog |
| `investigations` | blue |

## Not in scope

`docs/research/styles-plan.md` also proposes styles for collections that
no builder has run. Those stay proposals. They are `gdelt-events`,
`gdelt-event-grid`, `unosat-sudan-damage`, `unosat-syria-damage`,
`cir-sudan-witness`, `geoconfirmed`, `ukraine-air-raid-alerts`,
`all-conflict-events`, `priogrid-cells` and `views-forecasts`.
