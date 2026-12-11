# Research: conflict and political-violence events

Research date: 2026-12-11, by web research agents. Tags: **[A]** read on
the producer's page, **[R]** from another page or a search snippet,
**UNVERIFIED**. Row counts are mostly **UNVERIFIED**. Compute them at
build time.

## ACLED: rejected

- EULA (https://acleddata.com/eula, §1.2 and §3.1) **[A]**. Licensees may
  "develop, publish, and distribute materials incorporating the Licensed
  Content for non-commercial purposes". External materials "must be
  transformative, such that they cannot be reverse engineered to recreate
  the Licensed Content".
- Content-usage terms (https://acleddata.com/contentusage) **[A]** bar a
  "functional substitute" and ML or LLM training use.
- Commercial entities need a corporate license.
- ACLED aggregates on HDX carry ACLED's terms, not CC **[R]**.
- Verdict: no mirror and no aggregate. Name it in the root README under
  "Sources assessed".

## UCDP (Uppsala Conflict Data Program): tier 1

- License: "licensed under CC BY 4.0" **[A]**
  (https://ucdp.uu.se/downloads/). Attribution: cite Sundberg and Melander
  (2013) and Davies et al. (current year), per the download page. Copy
  the exact citation at build time.
- **UCDP GED 26.1**:
  - Download: https://ucdp.uu.se/downloads/ged/ged261-csv.zip **[A]**.
  - Format: CSV and XLSX.
  - Points, with these fields:
    - `latitude` and `longitude`;
    - `geom_wkt`;
    - `where_prec` (1 = exact location to 7 = country; see the codebook);
    - `event_clarity`;
    - `adm_1` and `adm_2`;
    - `type_of_violence` (1 state-based, 2 non-state, 3 one-sided);
    - the fatality estimates `best`, `high` and `low`;
    - `deaths_a`, `deaths_b` and `deaths_civilians`;
    - `deaths_unknown`;
    - `conflict_name`, `dyad_name`, `side_a` and `side_b`;
    - `date_start` and `date_end`;
    - `source_article`.

    Check each field against the GED codebook PDF on the download page.
  - Coverage: 1989 to 2025. Annual release.
  - Rows: about 0.4M **UNVERIFIED**.
- **UCDP Candidate 26.0.10**:
  - Download: https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_10.csv **[A]**.
  - Same schema as GED. Monthly, near real time. Preliminary, and revised
    in the next annual GED.
  - Keep the version in every row (`ucdp_version`). Tell readers that
    rows can change or vanish.
- **UCDP Violent Political Protest GED**:
  - Download: https://ucdp.uu.se/downloads/vpp/GEDEvent_v26_1_4_1101_2512.csv **[A]**.
  - Points, GED schema. Tier 2.
- Other UCDP datasets (ACD, Dyadic, BRD, Actor, Peace Agreements) are
  country or dyad level with no geometry. Link them from the README. Do
  not build them.
- A third party has published GED as GeoParquet (yuiseki/ucdp-ged on
  GitHub) **[R]**. Build from UCDP's own CSV.

## POLECAT: tier 2

- Harvard Dataverse: https://dataverse.harvard.edu/dataverse/POLECAT.
  CC0 1.0 on the weekly record, DOI 10.7910/DVN/AJGVIT **[R]** (search
  snippet). Confirm on the record.
- Machine-coded with the PLOVER ontology, from 2018, weekly. ICEWS's
  successor.
- Open decision (HANDOFF 2): check the size and the duplication rate first.

## ICEWS: assessed, not planned

- Discontinued in April 2023 and superseded by POLECAT. Default CC0 waiver
  on the Dataverse weekly record **[R]**, main record **UNVERIFIED**.
  DOI 10.7910/DVN/28075.

## Crowd Counting Consortium (CCC): tier 2

- https://dataverse.harvard.edu/dataverse/crowdcountingconsortium. CC0
  **[R]**. Citation requested.
- US protests from 2017, with lat/lon. Monthly. There is also a
  Palestine–Israel solidarity protest set. Confirm the file format and
  size on the record.

## VIEWS forecasts and PRIO-GRID: tier 2

- VIEWS:
  - https://viewsforecasting.org/data/. License "CC by-SA 4.0
    (Share-Alike)" **[A]**.
  - `pgm` is PRIO-GRID cell by month, `cm` is country by month.
  - Example file:
    https://viewsforecasting.org/wp-content/uploads/2026/11/fatalities003_2026_10_t01_pgm.csv
    **[A]**.
  - A 36-month forecast horizon, monthly runs.
- PRIO-GRID:
  - https://grid.prio.org/ and https://github.com/prio-data/priogrid.
  - The dataset is "ODC-By v.1.0", the code MIT. Source variables keep
    their own licenses **[R]**.
  - 0.5° cells, 259,200 globally. Build the cell polygons as
    `priogrid-cells` (ODC-By) and join VIEWS to them on `priogrid_gid`.
  - `views-forecasts` is share-alike.

## Other datasets assessed

| Dataset | Verdict | Reason |
|---|---|---|
| Global Terrorism Database (START) | rejected | revocable, non-transferable license; commercial use needs an agreement **[R]** |
| Airwars | rejected | data by email request only (https://github.com/Airwars-org/codebook) **[A]** |
| Mass Mobilization | not planned | CC0 **[R]**, but no coordinates and it stopped in 2020 |
| SCAD (Strauss Center) | not planned | no license stated; stalled at 2017 |
| PITF Atrocities | not planned | license **UNVERIFIED** |
| Tech for Palestine | not planned | non-geo; license **UNVERIFIED** |
| Yale HRL / Conflict Observatory | rejected | reports only, no data release found |
| Cross-National Time-Series | rejected | paid product |

Not investigated: Mapping Militants, ISP-Myanmar, Myanmar Peace Monitor,
Syria-specific sets, and OCHA Gaza on HDX. A builder with time can check
them.
