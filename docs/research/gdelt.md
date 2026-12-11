# Research: GDELT 2.0

Research date: 2026-12-11. Tags: **[A]** attested on the producer's page,
**[M]** measured by this project, **[R]** researched elsewhere,
**UNVERIFIED**.

## License

"You may redistribute, rehost, republish, and mirror any of the GDELT
datasets in any form." Citation and a link back are required **[A]**
(https://www.gdeltproject.org/about.html, read 2026-12-11 by a research
agent). License class `open`. Re-read the page and quote the full text in
the registry before publishing.

## Streams

| Stream | Unit | Files | Notes |
|---|---|---|---|
| Events 2.0 | one coded event (actor 1, action, actor 2) | `YYYYMMDDHHMMSS.export.CSV.zip` every 15 min, from 2015-02-18 | 61 tab-separated columns, no header. CAMEO event codes, Goldstein scale, tone, actor and action geography |
| Mentions | one article mentioning an event | `.mentions.CSV.zip` | Links `GlobalEventID` to `MentionIdentifier` (the article URL), with confidence and character offsets |
| GKG 2.1 | one article | `.gkg.csv.zip` | Themes, persons, organizations, locations, tone, GCAM, images. The multi-TB part |
| Events 1.0 | daily files 1979 to 2015-02 | `http://data.gdeltproject.org/events/` | Not planned now |

Manifests: `http://data.gdeltproject.org/gdeltv2/lastupdate.txt` (latest
three files, with size and MD5) and `.../masterfilelist.txt` (every file
since 2015) **[M]**. `http://` redirects (301), so use `curl -L`.

Codebooks (link these from `table:columns`):
- Event codebook V2.0: http://data.gdeltproject.org/documentation/GDELT-Event_Codebook-V2.0.pdf
- GKG codebook V2.1: http://data.gdeltproject.org/documentation/GDELT-Global_Knowledge_Graph_Codebook-V2.1.pdf
- CAMEO manual: http://data.gdeltproject.org/documentation/CAMEO.Manual.1.1b3.pdf
- Column headers: https://github.com/linwoodc3/gdelt2HeaderRows (third party, **[R]**)

## Measurements (2026-12-11) [M]

These come from the 44 Events files from 00:00 to 10:45 UTC on
2026-12-11, read with DuckDB. The files have no header, so DuckDB names the columns
`column00` to `column60`: `column51` is `ActionGeo_Type`, `column56` and
`column57` are lat and long, and `column28` is `EventRootCode`. In the
codebook, ActionGeo_Type 1 is a country, 2 a US state, 3 a US city, 4 a
world city and 5 a world state.

| Measure | Value |
|---|---|
| Events | 46,470 (about 100k a day) |
| With ActionGeo coordinates | 44,778 (96%) |
| ActionGeo_Type 1 (country centroid) | 9,978 (21%) |
| ActionGeo_Type 2 or 5 (ADM1 centroid) | 7,768 (17%) |
| ActionGeo_Type 3 or 4 (city or landmark) | 27,032 (58%) |
| CAMEO root codes 14, 17, 18, 19, 20 (protest, coerce, assault, fight, mass violence) | 5,286 (11%) |
| Distinct source URLs | 8,932 |
| Zipped size (GDELT's own) | 2.8 MB |
| CSV size | 18 MB |
| Parquet, zstd level 9, sorted by lon/lat | 1.9 MB |

Extrapolated to 2015 to the end of 2026, at higher volumes in 2015 to
2019:

| Stream | CSV | GDELT zips | Parquet (zstd) |
|---|---|---|---|
| Events | 200 to 300 GB | 30 to 45 GB | 20 to 30 GB |
| GKG | over 10 TB **UNVERIFIED** | about 1.5 TB (3.9 MB per 15 min, from the manifest) | about 1 TB **UNVERIFIED** |

The GKG zip downloads returned 0 bytes from the maintainer's network
(Events and the manifests worked), so the GKG column profile and
compression ratio are unmeasured. Measure them from the cloud workspace.

## Build design

- `gdelt-events`: every Events row. Partitioned `year=/month=` by
  `DATEADDED`. Add:
  - geometry from ActionGeo lat/long, NULL when missing;
  - `geo_precision` from `ActionGeo_Type`;
  - `event_root_desc`, `event_code_desc` and `quad_class_desc` from CAMEO;
  - `iso3` from the FIPS country code. GDELT uses FIPS 10-4, not ISO, so
    cite the crosswalk.

  Deduplicate on `GlobalEventID`.
- `gdelt-conflict-events`: root codes 14 and 17 to 20, geolocated only.
  Same schema. Tiled for all years.
- `gdelt-event-grid`: H3 r4 and r6 per month. Columns:
  - event count;
  - conflict count;
  - mean Goldstein;
  - mean tone;
  - `NumArticles` sum;
  - the precise-only count, which excludes country and ADM1 centroids so
    they do not create fake hotspots.

  It joins to `worldpop-h3` on the cell.
- `gdelt-mentions`: Mentions rows for conflict events only. Partitioned
  by month.
- `gdelt-gkg-conflict`: GKG rows whose `DocumentIdentifier` appears in
  `gdelt-mentions`. Drop GCAM, the bulk of the bytes. Sort by
  `DocumentIdentifier` so one URL lookup is a single range read.
  Measure one day first, and checkpoint the projected total with the
  maintainer.
- `gdelt-gkg-locations`: explode `V2Locations` (`type#name#country#adm1#
  adm2#lat#lon#featureID#offset;...`) into one point per place mention
  in those articles.
- `gdelt-gkg` (link-only, full): `masterfilelist.txt`, the URL pattern,
  and the public BigQuery table `gdelt-bq.gdeltv2.gkg_partitioned`.

Join chain, which goes in AGENTS.md as a recipe that has been run:
`GlobalEventID` → `gdelt-mentions.MentionIdentifier` →
`gdelt-gkg-conflict.DocumentIdentifier`.

## Caveats for the README

- GDELT is machine-coded from news. One real event can produce many
  rows, and coding errors are common. Treat counts as media attention,
  not ground truth. Point to `ucdp-ged` for curated events.
- Centroid stacking: 38% of geolocated events sit on a country or ADM1
  centroid. A map of raw points shows false hotspots at capitals and
  centroids. The default style dims centroid points.
- Volume changed over time with GDELT's source list. Never compare raw
  counts across years without normalizing by the total event count for
  that period.
