"""Column documentation shared by ucdp-ged, ucdp-candidate and
ucdp-violent-political-protest.

All 3 collections carry the identical 49-column UCDP GED schema (verified
against the real downloaded CSVs, 2026-12-11: all 3 have exactly the same
header, in the same order), plus the columns this catalog adds. One list
serves all 3 builders.

Every description below is either:
- **attested**: UCDP's own wording from the GED Codebook, Version 26.1
  (https://ucdp.uu.se/downloads/ged/ged261.pdf, read 2026-12-11), or, for
  type_of_violence code 4, the UCDP VPP Dataset Codebook v.20.1
  (https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf, read
  2026-12-11), quoted or closely paraphrased, with the page noted where it
  helps;
- **derived**: a column this catalog computes, marked "Derived." per
  osintcommon.HOST_PROVIDER's convention, with the rule stated.

See ucdp_common.py for the where_prec, type_of_violence, event_clarity,
date_prec and country decoders this module's descriptions refer to.
"""
from __future__ import annotations
from ucdp_common import TYPE_OF_VIOLENCE_DEF

CODEBOOK = "https://ucdp.uu.se/downloads/ged/ged261.pdf"
VPP_CODEBOOK = "https://ucdp.uu.se/downloads/vpp/vpp_codebook_v20_1.pdf"

TABLE_SUMMARY = {
    "ucdp-ged": (
        "One row per organized-violence event in the UCDP Georeferenced "
        "Event Dataset (GED), UCDP's own curated, annually released archive "
        "of state-based conflict, non-state conflict and one-sided violence "
        "events with a geocoded location, 1989 to 2025."
    ),
    "ucdp-candidate": (
        "One row per organized-violence event in the UCDP Candidate Events "
        "Dataset, the same GED schema published monthly, close to real "
        "time, ahead of the next annual GED release. Rows are preliminary: "
        "`code_status` marks which are still under review, and every row "
        "can be revised, replaced or dropped when UCDP folds it into the "
        "next annual GED."
    ),
    "ucdp-violent-political-protest": (
        "One row per event in the UCDP Violent Political Protest (VPP) GED, "
        "UCDP's 4th, separately-defined category of organized violence "
        "(type_of_violence 4): a contested incompatibility over government "
        "or territory where armed force used in civil protest, between a "
        "state government and an informally organized protest group, "
        "kills at least 25 people in a calendar year, 2011 to 2025. "
        "Mutually exclusive with the state-based, non-state and one-sided "
        "categories ucdp-ged and ucdp-candidate carry."
    ),
}

COLUMNS: list[dict] = [
    # --- UCDP's own 49 columns, in CSV order ---------------------------------
    {"name": "id", "type": "bigint",
     "description": ("A unique numeric ID identifying each event. UCDP's "
                      "codebook: rely on `id`, not `relid`, for persistent "
                      "event identification across dataset versions.")},
    {"name": "relid", "type": "varchar",
     "description": ("UCDP's structured event key, country-year-type-dyad-"
                      "sequence. Can change when an event is revised; use "
                      "`id` instead for a stable key.")},
    {"name": "year", "type": "bigint", "description": "The year of the event."},
    {"name": "active_year", "type": "boolean",
     "description": ("True if the event belongs to an active conflict, dyad "
                      "or actor-year, false otherwise. UCDP's codebook field "
                      "dictionary calls this an integer 1/0 column, but the "
                      "real CSV encodes it as the text 'true'/'false'; this "
                      "catalog keeps the file's own true/false "
                      "representation rather than the codebook's stated "
                      "type.")},
    {"name": "code_status", "type": "varchar",
     "description": ("Status flag from UCDP's API. In the Candidate feed "
                      "this distinguishes events still under review ('Check', "
                      "'Check dyad', 'Check deaths', etc.) from events fully "
                      "coded ('Clear'). In the annual GED release it is "
                      "always 'Clear'.")},
    {"name": "type_of_violence", "type": "bigint",
     "description": ("UCDP's conflict-type code: 1 state-based conflict, 2 "
                      "non-state conflict, 3 one-sided violence. See "
                      "type_of_violence_desc for UCDP's quoted definition of "
                      "each code.")},
    {"name": "conflict_dset_id", "type": "varchar",
     "description": ("UCDP's codebook: 'only used in older versions of the "
                      "dataset ... should not be used in the API 26.1 "
                      "version.' Present in this CSV release regardless; "
                      "kept as UCDP publishes it. Stored as text, not a "
                      "number: in the Candidate feed a row still under "
                      "review can carry a placeholder such as 'XXX771' "
                      "instead of a number.")},
    {"name": "conflict_new_id", "type": "bigint",
     "description": ("UCDP's conflict identification code, unique across "
                      "state-based, non-state and one-sided conflicts, "
                      "compatible with the UCDP/PRIO Armed Conflict Dataset, "
                      "UCDP Non-State Dataset and UCDP One-Sided Violence "
                      "Dataset versions 17.1 and later.")},
    {"name": "conflict_name", "type": "varchar",
     "description": ("Name of the UCDP conflict the event belongs to. For "
                      "non-state conflicts and one-sided violence, the same "
                      "as dyad_name.")},
    {"name": "dyad_dset_id", "type": "varchar",
     "description": "Legacy identifier; same caveat as conflict_dset_id, including the placeholder-text quirk in the Candidate feed."},
    {"name": "dyad_new_id", "type": "bigint",
     "description": "UCDP's conflict-dyad identification code."},
    {"name": "dyad_name", "type": "varchar",
     "description": ("Name of the conflict dyad creating the event, the two "
                      "sides separated by an ASCII dash, e.g. 'Government of "
                      "Russia - Caucasus Emirate'.")},
    {"name": "side_a_dset_id", "type": "varchar",
     "description": "Legacy identifier; same caveat as conflict_dset_id, including the placeholder-text quirk in the Candidate feed."},
    {"name": "side_a_new_id", "type": "bigint",
     "description": ("A unique ID of side A. Not the Gleditsch and Ward "
                      "number; see gwnoa for that.")},
    {"name": "side_a", "type": "varchar",
     "description": ("Name of Side A in the dyad. In state-based conflicts "
                      "always a government; in one-sided violence always "
                      "the perpetrating party.")},
    {"name": "side_b_dset_id", "type": "varchar",
     "description": "Legacy identifier; same caveat as conflict_dset_id, including the placeholder-text quirk in the Candidate feed."},
    {"name": "side_b_new_id", "type": "bigint",
     "description": ("A unique ID of side B. Not the Gleditsch and Ward "
                      "number; see gwnob for that.")},
    {"name": "side_b", "type": "varchar",
     "description": ("Name of Side B in the dyad. In state-based conflicts "
                      "always the rebel movement or rivaling government; in "
                      "one-sided violence always 'civilians'.")},
    {"name": "number_of_sources", "type": "bigint",
     "description": ("Number of total sources consulted for the event. "
                      "Systematically available from 2014 onward; -1 for "
                      "older events, which does not mean the source is "
                      "unknown (see source_article).")},
    {"name": "source_article", "type": "varchar",
     "description": ("Citation text (name, date, title) of the source "
                      "material the event is drawn from. Available for "
                      "every event. Not a URL; see source_url.")},
    {"name": "source_office", "type": "varchar",
     "description": ("Name of the organization that published the source "
                      "material. Empty for older events.")},
    {"name": "source_date", "type": "varchar",
     "description": ("Date the source material was published. UCDP uses "
                      "1753-01-01 as a default placeholder when the date is "
                      "missing.")},
    {"name": "source_headline", "type": "varchar",
     "description": "Title of the source material. Empty for older events."},
    {"name": "source_original", "type": "varchar",
     "description": ("Type or name of the person or organization the "
                      "information originates from in the original report, "
                      "e.g. 'police', 'eyewitnesses'.")},
    {"name": "where_prec", "type": "bigint",
     "description": ("UCDP's geo-precision code, 1 (exact) to 7 (at sea or "
                      "in the air). See geo_precision for this catalog's "
                      f"normalized value and where_prec_desc for UCDP's own "
                      f"wording of each code ({CODEBOOK}).")},
    {"name": "where_coordinates", "type": "varchar",
     "description": "Name of the location assigned to the event, standardized and normalized by UCDP."},
    {"name": "where_description", "type": "varchar",
     "description": ("UCDP's free-text comment on the coded location, "
                      "sometimes empty; can note the area of a capital or an "
                      "unlocated village name.")},
    {"name": "adm_1", "type": "varchar",
     "description": "Name of the first-order (largest) administrative division where the event took place."},
    {"name": "adm_2", "type": "varchar",
     "description": "Name of the second-order administrative division where the event took place."},
    {"name": "latitude", "type": "double",
     "description": "Latitude in decimal degrees, to 6 decimal places."},
    {"name": "longitude", "type": "double",
     "description": "Longitude in decimal degrees, to 6 decimal places."},
    {"name": "geom_wkt", "type": "varchar",
     "description": ("UCDP's own OGC well-known-text point for the event "
                      "location (no SRID). This catalog's `geometry` column "
                      "is built from latitude/longitude, not parsed from "
                      "this field.")},
    {"name": "priogrid_gid", "type": "bigint",
     "description": ("The PRIO-GRID cell id containing the event, compatible "
                      "with PRIO-GRID 1 and 2. UCDP's codebook warns every "
                      "point is assigned to the PRIO-GRID cell that contains "
                      "it, even when that differs from the country the cell "
                      "is officially assigned to: do not subset PRIO-GRID by "
                      "country before joining on this id.")},
    {"name": "country", "type": "varchar",
     "description": ("Name of the country where the event took place, in "
                      "UCDP's own Gleditsch-and-Ward-style naming, which can "
                      "differ from current ISO country names and keep a "
                      "historical name in parentheses, e.g. 'DR Congo "
                      "(Zaire)'. See iso3 for this catalog's normalized "
                      "code.")},
    {"name": "country_id", "type": "bigint",
     "description": "Gleditsch and Ward number of the country. Not an ISO code; see iso3."},
    {"name": "region", "type": "varchar",
     "description": "UCDP's region for the event: Africa, Americas, Asia, Europe or Middle East."},
    {"name": "event_clarity", "type": "bigint",
     "description": ("1 (high) when the source reporting lets the coder "
                      "identify the event in full as a single incident; 2 "
                      "(lower) when the source already aggregates multiple "
                      "incidents over more than a day into one total. See "
                      "event_clarity_desc for UCDP's quoted wording.")},
    {"name": "date_prec", "type": "bigint",
     "description": ("UCDP's date-precision code, 1 (exact date) to 5 "
                      "(within a year). See date_prec_desc for UCDP's quoted "
                      "wording.")},
    {"name": "date_start", "type": "timestamp",
     "description": "Earliest possible date the event took place. This catalog's event_date is date_start, cast to DATE."},
    {"name": "date_end", "type": "timestamp",
     "description": "Last possible date the event took place. The gap to date_start is set by date_prec."},
    {"name": "deaths_a", "type": "bigint",
     "description": "Best estimate of deaths sustained by side A. Always 0 for one-sided violence events."},
    {"name": "deaths_b", "type": "bigint",
     "description": "Best estimate of deaths sustained by side B. Always 0 for one-sided violence events."},
    {"name": "deaths_civilians", "type": "bigint",
     "description": ("Best estimate of civilian deaths: collateral deaths in "
                      "state-based or non-state fighting between side A and "
                      "side B, or civilians killed by side A in one-sided "
                      "violence.")},
    {"name": "deaths_unknown", "type": "bigint",
     "description": "Best estimate of deaths of persons whose civilian or combatant status could not be determined."},
    {"name": "best", "type": "bigint",
     "description": ("UCDP's best (most likely) estimate of total "
                      "fatalities; always the sum of deaths_a, deaths_b, "
                      "deaths_civilians and deaths_unknown. This catalog's "
                      "fatalities column copies this value.")},
    {"name": "high", "type": "bigint", "description": "Highest reliable estimate of total fatalities."},
    {"name": "low", "type": "bigint", "description": "Lowest reliable estimate of total fatalities."},
    {"name": "gwnoa", "type": "varchar",
     "description": ("Gleditsch and Ward number for Side A, when Side A is "
                      "a state. Empty when Side A is not a state. UCDP's "
                      "own type is text, not numeric: a multi-state "
                      "coalition side holds more than one number, "
                      "semicolon-separated, e.g. '2;200;900' for an "
                      "Australia/UK/US coalition side.")},
    {"name": "gwnob", "type": "varchar",
     "description": ("Gleditsch and Ward number for Side B, when Side B is "
                      "a state. Empty when Side B is not a state. Same "
                      "semicolon-separated-list quirk as gwnoa.")},
    # --- this catalog's additions --------------------------------------------
    {"name": "event_id", "type": "varchar",
     "description": ("Derived. This collection's event key: "
                      "'<collection-id>-' || id, e.g. 'ucdp-ged-12345'. "
                      "Unique within this collection. The shared "
                      "conflict-events core key (AGENTS.md 'The shared "
                      "event core').")},
    {"name": "event_date", "type": "date",
     "description": ("Derived. Alias of date_start, cast to DATE. The "
                      "shared conflict-events core date column. UCDP "
                      "reports a date range (date_start to date_end) whose "
                      "width date_prec gives; see date_prec_desc.")},
    {"name": "iso3", "type": "varchar",
     "description": ("Derived. ISO 3166-1 alpha-3 code for `country`, "
                      "hand-matched by this catalog against UCDP's own "
                      "Gleditsch-and-Ward-style country names (e.g. "
                      "'Myanmar (Burma)' to MMR, 'DR Congo (Zaire)' to COD). "
                      "The shared conflict-events core country column. The "
                      "full mapping is ucdp_common.ISO3_BY_COUNTRY.")},
    {"name": "geo_precision", "type": "varchar",
     "description": ("Derived. The shared conflict-events core precision "
                      "column, normalized from where_prec: exact (code 1), "
                      "locality (2), adm2 (3), adm1 (4), country (6). NULL "
                      "for where_prec 5 (a linear feature or fuzzy polygon) "
                      "and 7 (at sea or in the air): this catalog's "
                      "five-value scale has no tier for either, so neither "
                      "is guessed. See where_prec_desc and the README's "
                      "mapping table.")},
    {"name": "where_prec_desc", "type": "varchar",
     "description": ("Derived. UCDP's own codebook wording for this row's "
                      f"where_prec code (GED Codebook v26.1, {CODEBOOK}).")},
    {"name": "type_of_violence_desc", "type": "varchar",
     "description": ("Derived. The short label for this row's "
                      "type_of_violence code, which is one of "
                      "'state-based conflict', 'non-state conflict' or "
                      "'one-sided violence'. A legend and a popup show this "
                      "label. UCDP's own definitions follow, from GED "
                      f"Codebook v26.1 Appendix 1 ({CODEBOOK}). "
                      + " ".join(
                          f"Code {k}: {v}"
                          for k, v in sorted(TYPE_OF_VIOLENCE_DEF.items())))},
    {"name": "event_clarity_desc", "type": "varchar",
     "description": ("Derived. UCDP's own codebook wording for this row's "
                      f"event_clarity code (GED Codebook v26.1, {CODEBOOK}).")},
    {"name": "date_prec_desc", "type": "varchar",
     "description": ("Derived. UCDP's own codebook wording for this row's "
                      f"date_prec code (GED Codebook v26.1, {CODEBOOK}).")},
    {"name": "fatalities", "type": "bigint",
     "description": "Derived. Alias of best. The shared conflict-events core fatality column."},
    {"name": "source_url", "type": "varchar",
     "description": ("Derived. Always NULL. UCDP cites a source by name, "
                      "office and date (source_article, source_office, "
                      "source_date), not by URL, so this catalog has no URL "
                      "to put here. The shared conflict-events core carries "
                      "this column only where the source has it.")},
    {"name": "ucdp_version", "type": "varchar",
     "description": ("Derived. The UCDP release this row was mirrored from: "
                      "'26.1' in ucdp-ged, or the current monthly version "
                      "(e.g. '26.0.10') in ucdp-candidate. Candidate rows "
                      "are preliminary and get revised, replaced or dropped "
                      "in the next annual GED; this column records which "
                      "snapshot a row came from.")},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. Point in CRS84 (longitude, latitude), built "
                      "from latitude and longitude. Every row in both "
                      "downloaded releases has one: neither has a null "
                      "latitude or longitude.")},
]
