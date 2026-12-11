# Styles plan

These are proposals. Each style must pass a DuckDB distribution check
before it is written (BUILDER_BRIEF "Styles"), and the maintainer approves
the plan at the style-plan checkpoint. Aim for 5 or more per collection
where the data supports distinct readings. Bold marks the proposed
default.

The palette rule across the catalog: red only for fatalities and
destruction, and a distinct hue family per group, so collections are
easy to tell apart in a card grid.

| Collection | Styles | Notes |
|---|---|---|
| `ucdp-ged` | **violence type** (`type_of_violence`: state-based, non-state, one-sided) · fatalities (`best`, step 0/1/10/100/1000) · geo precision (`where_prec` 1–7) · year band · civilian deaths (`deaths_civilians` step) · conflict-name labels at z8+ | Points. Circle radius by `best`, sqrt-scaled |
| `ucdp-candidate` | **months since event** · violence type · fatalities · precision · revision status (new vs carried from the previous release) | Same family as GED, different hue |
| `gdelt-conflict-events` | **CAMEO root** (14, 17–20) · QuadClass · Goldstein (step) · **geo precision**, which dims country and ADM1 centroids · media attention (`NumArticles`) · tone | The precision style is the honest one. Consider making it the default |
| `gdelt-events` (12-month tiles) | **QuadClass** (verbal and material, cooperation and conflict) · CAMEO root · Goldstein · precision · tone | |
| `gdelt-event-grid` (H3 fill) | **event count** (step, log) · conflict share · mean Goldstein (diverging) · mean tone (diverging) · precise-only count · month-over-month change | Fill polygons, so the legends are real |
| `gur-port-visits` | **Russian vs foreign port** · visit recency · vessel type · vessel AIS-shutdown flag · sanctioning bodies count · vessel build-year band | Points stack on ports. Use a cluster or a count-sized circle |
| `gur-ports` | **visits per port** (step) · Russian vs foreign · distinct vessels · country · latest visit year | |
| `unosat-gaza-damage`, `unosat-ukraine-damage`, `unosat-sudan-damage`, `unosat-syria-damage` | **damage class** · sensor date · assessment epoch · confidence · license (per row) · change since the previous epoch | Red ramp for damage class only |
| `firms-conflict-fires` | **recency** · FRP intensity (step) · confidence · day vs night · conflict zone · year | Use a different hue from upstream FIRMS |
| `bellingcat-ukraine-civilian-harm` | **category** · date band · number of sources · oblast · impact type, where present | Match only the categories that occur |
| `cir-sudan-witness` | **incident type** · date band · state · verification level, where present · source | |
| `geoconfirmed` | **theater** · date band · side or unit, where tagged · equipment type, where tagged · recency | Verify which fields the KML carries |
| `ukraine-air-raid-alerts` (ADM fill) | **total alert hours** · alert count · last 30 days hours · longest alert · official vs volunteer difference | Polygons |
| `all-conflict-events` | **source** · event class · fatalities · geo precision · year · curated vs machine-coded | The featured layer |
| `priogrid-cells` + `views-forecasts` | **forecast fatalities** (step, log) · probability of 25+ deaths · month · change vs the last run | Fill |
