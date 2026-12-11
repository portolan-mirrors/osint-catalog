# Research: conflict and political-violence events

Research date: 2026-12-11, by web research agents. Tags: **[A]** read on
the producer's page, **[R]** from another page or a search snippet,
**UNVERIFIED**. Row counts are mostly **UNVERIFIED**. Compute them at
build time.

Verification pass, 2026-12-11: every URL in `tools/sources.d/conflict-events.json`
was checked live (HTTP status, and page content where a WAF did not block
it). Findings are folded into the sections below and marked **[V]**
(verified this pass, with the source). One finding changes a maintainer
decision: **POLECAT's license is not CC0**. See the POLECAT section.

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

- License: **[V]** confirmed 2026-12-11, exact text on
  https://ucdp.uu.se/downloads/: "All datasets are free of charge and
  licensed under CC BY 4.0 — you are free to use and redistribute them
  provided you cite the relevant publications listed with each dataset."
  Each dataset has its own cite box on that page. Exact citations, read
  2026-12-11:
  - GED: Shawn Davies, Thérése Pettersson, Magnus Öberg, Organized
    violence 1989–2025, and violent political protests, Journal of Peace
    Research, 2026 (https://doi.org/10.1093/jopres/xjag046); and Sundberg,
    Ralph and Erik Melander (2013) Introducing the UCDP Georeferenced
    Event Dataset. Journal of Peace Research 50(4).
  - Candidate: Hegre, Håvard, Mihai Croicu, Kristine Eck, and Stina
    Högbladh (July 2020) Introducing the UCDP Candidate Events Dataset.
    Research & Politics.
  - VPP: Svensson, Isak, Susanne Schaftenaar & Marie Allansson (2022).
    Violent Political Protest: Introducing a New Uppsala Conflict Data
    Program Data Set on Organized Violence, 1989-2019. Journal of
    Conflict Resolution (https://doi.org/10.1177/00220027221109791).
- **UCDP GED 26.1**:
  - Download: https://ucdp.uu.se/downloads/ged/ged261-csv.zip **[V]**:
    resolves 200, 39,122,522 bytes, last-modified 2026-06-08. Still the
    current release as of 2026-12-11.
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
  - Download: https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_0_10.csv
    **[V]**: resolves 200, 1,963,135 bytes, last-modified 2026-11-21.
    The downloads page's Candidate section heading reads "version
    26.0.X" and lists "October 2026 | Version 26.0.10 (global)" as the
    newest monthly release as of 2026-12-11 (no November release posted
    yet, consistent with "not more than a month's lag"). A second,
    older file on the same page, `GEDEvent_v26_01_26_09.csv`
    ("January-September 2026 | Version 26.01.26.09", last-modified
    2026-10-20), is a superseded cumulative snapshot. Do not use it.
  - Same schema as GED. Monthly, near real time. Preliminary, and revised
    in the next annual GED.
  - Keep the version in every row (`ucdp_version`). Tell readers that
    rows can change or vanish.
- **UCDP Violent Political Protest GED**:
  - Download: https://ucdp.uu.se/downloads/vpp/GEDEvent_v26_1_4_1101_2512.csv
    **[V]**: resolves 200, 1,210,790 bytes, last-modified 2026-04-07. The
    downloads page's version badge reads "version 26.1.4.1101.2512",
    matching this filename exactly: current as of 2026-12-11. Coverage
    per the page: individual violent-protest events, 2011-2025.
  - Points, GED schema. Tier 2.
- Other UCDP datasets (ACD, Dyadic, BRD, Actor, Peace Agreements) are
  country or dyad level with no geometry. Link them from the README. Do
  not build them.
- A third party has published GED as GeoParquet (yuiseki/ucdp-ged on
  GitHub) **[R]**. Build from UCDP's own CSV.

## POLECAT: tier 2

**License changed. POLECAT is not CC0 in practice.** **[V]** Confirmed
2026-12-11 via the Dataverse REST API for the dataset
(doi:10.7910/DVN/AJGVIT, "POLECAT Weekly Data";
`dataverse.harvard.edu/dataverse/POLECAT` itself returns an AWS WAF
bot-challenge, HTTP 202 with an empty body, to a plain fetch, so use the
API endpoint `/api/datasets/:persistentId/?persistentId=doi:...`
instead). The record's structured license field says CC0 1.0. But the
same record's `notesText` field reads, verbatim: "THESE MATERIALS ARE
SUBJECT TO COPYRIGHT PROTECTION AND MAY ONLY BE USED AND COPIED FOR
RESEARCH AND EDUCATIONAL PURPOSES." The record also states "Copyright ©
2023 Leidos" and disclaims warranties. A public-domain tag and a
no-commercial-use notice do not agree. Treat this as noncommercial, not
open, until the maintainer decides. `tools/sources.d/conflict-events.json`
now records `license_class: noncommercial` for this reason.

Other facts confirmed this pass:

- The dataset is 7 annual text files, 2018 through a partial 2024 (104 MB
  to 198 MB each). No 2025 or 2026 file exists in this record as of
  2026-12-11.
- Despite the project's own description, "updated hourly and posted
  weekly," this specific Dataverse record has not been updated since
  2024-08-16 (version 62 of 62; the 2024 file's creation date is
  2024-07-22). A builder should not assume this record is current.
- The Dataverse record states funding "by the Central Intelligence
  Agency through the Program on Geostrategic Risk." Worth flagging for a
  research/journalism catalog that also hosts GUR and OFAC sanctions
  data.
- A companion record, "POLECAT Documentation" (doi:10.7910/DVN/LMFPIP),
  holds the codebook.
- Machine-coded with the PLOVER ontology, from 2018, weekly (per the
  project description, not necessarily this record's actual cadence).
  ICEWS's successor.
- Open decision (HANDOFF 2), facts for the maintainer: the mirrored data
  itself is not large (roughly 1 GB across the 7 files found), but it is
  stale against the "weekly" claim and its license is contradictory. No
  duplication-rate check was done this pass (would require downloading
  and diffing full-year files, out of scope for a verification pass).

## ICEWS: assessed, not planned

- Discontinued in April 2023 and superseded by POLECAT. Default CC0 waiver
  on the Dataverse weekly record **[R]**, main record **UNVERIFIED**.
  DOI 10.7910/DVN/28075.

## Crowd Counting Consortium (CCC): tier 2

- https://dataverse.harvard.edu/dataverse/crowdcountingconsortium (this
  collection page itself returns an AWS WAF bot-challenge, HTTP 202, to
  a plain fetch, like POLECAT's dataverse). **[V]** Confirmed 2026-12-11
  via the Dataverse REST API: CC0 1.0 on the current dataset
  (doi:10.7910/DVN/RI9JFU, "Crowd Counting Consortium U.S. Protest Event
  Data, 2025-"), license field `{"name":"CC0 1.0", "uri":"http://
  creativecommons.org/publicdomain/zero/1.0"}`, with no restricting
  `notesText` (unlike POLECAT above, on the same platform). The
  collection actually holds three period datasets, not one:
  2017-2020 (doi:10.7910/DVN/6OPP7H), 2021-2024
  (doi:10.7910/DVN/9MMYDI), and 2025- (doi:10.7910/DVN/RI9JFU, published
  2026-09-10, last updated 2026-09-10 — no update recorded since, so
  "monthly" describes the project's intent, not a confirmed recent
  Dataverse update). The current dataset is 2 files: a coding-guidelines
  `.docx` and `ccc-phase3-public.csv` (47,231,658 bytes).
- Citation guidance **[V]**, from https://ash.harvard.edu/programs/crowd-counting-consortium/,
  read 2026-12-11: "Please include a citation to the Crowd Counting
  Consortium such as: Crowd Counting Consortium, crowdcounting.org,
  accessed [date]." That page also confirms Harvard Dataverse as the
  canonical host: "The data and associated documentation are shared via
  the Harvard Dataverse."
- US protests from 2017, with lat/lon. There is also a Palestine–Israel
  solidarity protest set (not independently confirmed this pass).

## VIEWS forecasts and PRIO-GRID: tier 2

- VIEWS:
  - https://viewsforecasting.org/data/. **[V]** Confirmed 2026-12-11,
    exact text: "Dataset: fatalities003_2026_10_t01 License: CC by-SA
    4.0 (Share-Alike) For uses beyond what the license above permits,
    please contact info@viewsforecasting.org." No separate citation
    string found on this page; check the API User Guide or codebook
    before publishing.
  - `pgm` is PRIO-GRID cell by month, `cm` is country by month.
  - Example file:
    https://viewsforecasting.org/wp-content/uploads/2026/11/fatalities003_2026_10_t01_pgm.csv
    **[V]**: resolves 200, 13,576,163 bytes, last-modified 2026-11-27.
    The data page names this exact dataset ("fatalities003_2026_10_t01")
    as current, described as "Download our latest conflict forecasts
    spanning Nov 2026–Oct 2029, based on input data up to Oct 2026":
    confirmed current as of 2026-12-11, not stale.
  - A 36-month forecast horizon, monthly runs.
- PRIO-GRID:
  - https://grid.prio.org/ and https://github.com/prio-data/priogrid.
  - **[V]** Confirmed 2026-12-11 on github.com/prio-data/priogrid's
    LICENSE.md: the code is MIT, and the PRIO-GRID dataset itself is ODC-By
    v.1.0; source variables keep their own licenses.
  - **[V]** Version: production distribution is PRIO-GRID 2.0
    (grid.prio.org, confirmed live 2026-12-11; it is a JS single-page
    app that did not fully render for an automated fetch, so citation
    details beyond the version/nav labels were not extractable this
    pass). github.com/prio-data/priogrid's README separately describes
    "PRIOGRID v.3.0.2" as "a Beta version" — not yet the production
    release. Use 2.0 unless the maintainer wants the 3.0.2 beta.
  - Citation (researched, not read directly on grid.prio.org this pass):
    Tollefsen, Andreas Forø; Håvard Strand & Halvard Buhaug (2012)
    PRIO-GRID: A Unified Spatial Data Structure, Journal of Peace
    Research 49(2): 363–374. Confirm on the site's About/Codebook page
    before publishing.
  - 0.5° cells, 259,200 globally **[R]**, not independently re-verified
    this pass. Build the cell polygons as `priogrid-cells` (ODC-By) and
    join VIEWS to them on `priogrid_gid`.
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
