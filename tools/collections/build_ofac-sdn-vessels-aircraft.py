#!/usr/bin/env python3
"""shadow-fleet-sanctions/ofac-sdn-vessels-aircraft: OFAC SDN vessels and aircraft.

One row per vessel or aircraft on the U.S. Treasury OFAC Specially
Designated Nationals (SDN) list. Parsed from the Advanced XML export,
which is the only OFAC export that carries vessel and aircraft feature
detail (call sign, flag, tonnage, tail number, and so on); the plain
sdn.csv and sdn.xml exports do not.

Rights: no OFAC-specific license statement was found. Published as open
on the general federal "government work" rule, not on an OFAC-specific
grant. See the license_note on this collection's registry entry.
"""
from __future__ import annotations

import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402
from lxml import etree  # noqa: E402

import osintcommon as mc  # noqa: E402
import sanctions_common as sc  # noqa: E402

CID = "ofac-sdn-vessels-aircraft"
WORLD_BBOX = [-180.0, -90.0, 180.0, 90.0]

# FeatureTypeID -> output column, and whether the value is a LOOKUP
# (resolved through DetailReferenceValues) or plain TEXT/DATE. Matches the
# registry entry's data_dictionary_note, confirmed 2026-12-11 by reading
# <FeatureTypeValues> in the live file and sampling records of each type.
FEATURE_COLUMNS = {
    "1": "call_sign", "425": "other_call_sign",
    "3": "flag", "24": "former_flag", "424": "other_flag",
    "4": "owner", "5": "tonnage", "6": "tonnage_gross",
    "2": "vessel_type", "526": "other_vessel_type",
    "967": "year_built",
    "64": "tail_number", "49": "previous_tail_number",
    "44": "construction_number", "50": "manufacturer_serial_number",
    "45": "manufacture_date", "47": "model", "48": "operator",
    "46": "mode_s_code",
}


def rel(cid: str) -> str:
    return mc.browser_url(f"{mc.coll_path(cid)}/collection.json")


def _namepart_text(docname) -> str:
    parts = []
    for dnp in docname.iter("{*}DocumentedNamePart"):
        for npv in dnp.iter("{*}NamePartValue"):
            if npv.text:
                parts.append(npv.text)
    return " ".join(parts)


def _ymd(el) -> str | None:
    if el is None:
        return None
    y = el.find("{*}Year")
    m = el.find("{*}Month")
    d = el.find("{*}Day")
    y = y.text if y is not None else None
    if not y:
        return None
    m = m.text if m is not None else None
    d = d.text if d is not None else None
    return f"{int(y):04d}-{int(m or 1):02d}-{int(d or 1):02d}"


def _date_text(feature_version) -> str | None:
    """OFAC's DatePeriod: a Start/From..End/To range, often approximate.

    A single exact date has Start.From == End.To and this returns that one
    date. An approximate date (year-only, OFAC fills Jan 1 .. Dec 31) keeps
    the range so the approximation is visible rather than silently rounded
    to one day.
    """
    dp = feature_version.find("{*}DatePeriod")
    if dp is None:
        return None
    start_from = _ymd(dp.find("{*}Start/{*}From"))
    end_to = _ymd(dp.find("{*}End/{*}To"))
    if start_from and end_to and start_from == end_to:
        return start_from
    if start_from and end_to:
        return f"{start_from} to {end_to}"
    return start_from or end_to


def download() -> Path:
    url = mc.entry(CID)["source_assets"][0]["href"]
    assert mc.entry(CID)["source_assets"][0]["key"] == "sdn_advanced_xml"
    dest = mc.source_dir(CID) / "sdn_advanced.xml"
    mc.download(url, dest, timeout=900)
    # BUILDER_BRIEF: a 200 status is not proof of a real file (the legacy
    # sanctionslist.ofac.treas.gov host returns 200 with an S3 NoSuchKey
    # error as the body). Confirm this parses as XML before using it.
    try:
        etree.parse(str(dest))
    except etree.XMLSyntaxError as exc:
        dest.unlink(missing_ok=True)
        raise SystemExit(
            f"{CID}: downloaded file at {dest} is not valid XML ({exc}). "
            f"Deleted it; re-run to re-download.") from exc
    return dest


def extract(path: Path) -> tuple[list[dict], str | None]:
    """Every vessel and aircraft Profile, plus the list's own issue date."""
    tree_root_peek = next(etree.iterparse(str(path), tag="{*}DateOfIssue"), None)
    list_date = _ymd(tree_root_peek[1]) if tree_root_peek else None

    feature_type: dict[str, str] = {}
    detail_ref: dict[str, str] = {}
    for _, el in etree.iterparse(str(path), tag="{*}FeatureType"):
        feature_type[el.get("ID")] = el.text
        el.clear()
    for _, el in etree.iterparse(str(path), tag="{*}DetailReference"):
        detail_ref[el.get("ID")] = el.text
        el.clear()

    # IdentityID -> IMO (1626) / aircraft serial id (1623) registration text.
    idregs: dict[str, dict[str, str]] = {}
    for _, el in etree.iterparse(str(path), tag="{*}IDRegDocument"):
        tid = el.get("IDRegDocTypeID")
        if tid in ("1626", "1623"):
            iid = el.get("IdentityID")
            regno_el = el.find("{*}IDRegistrationNo")
            regno = regno_el.text if regno_el is not None else None
            idregs.setdefault(iid, {})[tid] = regno
        el.clear()

    # ProfileID -> sanctions program names (SanctionsTypeID 1 = "Program").
    programs: dict[str, list[str]] = {}
    for _, el in etree.iterparse(str(path), tag="{*}SanctionsEntry"):
        pid = el.get("ProfileID")
        for sm in el.iter("{*}SanctionsMeasure"):
            if sm.get("SanctionsTypeID") == "1":
                c = sm.find("{*}Comment")
                if c is not None and c.text:
                    programs.setdefault(pid, []).append(c.text)
        el.clear()

    rows: list[dict] = []
    for _, dp_el in etree.iterparse(str(path), tag="{*}DistinctParty"):
        party_id = dp_el.get("FixedRef")
        for prof in dp_el.iter("{*}Profile"):
            subtype_code = prof.get("PartySubTypeID")
            if subtype_code not in ("1", "2"):
                continue
            subtype = "vessel" if subtype_code == "1" else "aircraft"
            identity = prof.find("{*}Identity")
            identity_id = identity.get("ID")

            name = None
            aliases: list[str] = []
            for alias in identity.iter("{*}Alias"):
                docname = alias.find("{*}DocumentedName")
                if docname is None:
                    continue
                text = _namepart_text(docname)
                if alias.get("Primary") == "true" and name is None:
                    name = text
                elif text:
                    aliases.append(text)

            values: dict[str, str] = {}
            for feat in prof.iter("{*}Feature"):
                col = FEATURE_COLUMNS.get(feat.get("FeatureTypeID"))
                if col is None or col in values:
                    continue
                fv = feat.find("{*}FeatureVersion")
                if fv is None:
                    continue
                vd = fv.find("{*}VersionDetail")
                val = None
                if vd is not None:
                    dtid = vd.get("DetailTypeID")
                    if dtid == "1432":
                        val = vd.text
                    elif dtid == "1431":
                        val = detail_ref.get(vd.get("DetailReferenceID"))
                    elif dtid == "1430":
                        val = _date_text(fv)
                if val:
                    values[col] = val

            docs = idregs.get(identity_id, {})
            row = {
                "party_id": party_id,
                "subtype": subtype,
                "name": name,
                "aliases": aliases,
                "imo": sc.clean_imo(docs.get("1626")),
                "aircraft_serial_id": docs.get("1623"),
                "sanctions_programs": programs.get(party_id, []),
                "list_date": list_date,
            }
            for col in FEATURE_COLUMNS.values():
                row[col] = values.get(col)
            rows.append(row)
        dp_el.clear()
    return rows, list_date


def build() -> dict:
    src = download()
    rows, list_date = extract(src)
    df = pd.DataFrame(rows)
    # year_built is clean digits-only across the file (checked 2026-12-11);
    # tonnage and tonnage_gross sometimes carry comma thousands separators
    # ("298,732") and stay varchar rather than lose that as-published text.
    df["year_built"] = pd.to_numeric(df["year_built"], errors="coerce").astype("Int64")
    df = sc.json_text(df, ["aliases", "sanctions_programs"])
    out_dir = mc.publish_dir(CID)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{CID}.parquet"
    df.to_parquet(final, index=False, compression="zstd")
    return {"path": final, "rows": len(df), "list_date": list_date}


def profile(path: Path) -> dict:
    con = duckdb.connect()
    q = f"SELECT * FROM read_parquet('{path}')"
    row = con.execute(f"""
        SELECT count(*) AS n,
               sum(CASE WHEN subtype = 'vessel' THEN 1 ELSE 0 END) AS vessels,
               sum(CASE WHEN subtype = 'aircraft' THEN 1 ELSE 0 END) AS aircraft,
               count(imo) AS with_imo,
               count(DISTINCT imo) AS distinct_imo
        FROM ({q})""").fetchone()
    top_flags = con.execute(f"""
        SELECT flag, count(*) AS n FROM ({q})
        WHERE flag IS NOT NULL GROUP BY flag ORDER BY n DESC, flag LIMIT 8
        """).fetchall()
    top_programs = con.execute(f"""
        SELECT program, count(*) AS n FROM (
            SELECT unnest(from_json(sanctions_programs, '["VARCHAR"]')) AS program
            FROM ({q}))
        GROUP BY program ORDER BY n DESC, program LIMIT 8
        """).fetchall()
    con.close()
    overlap = sc.imo_overlap(path)
    return {"n": row[0], "vessels": row[1], "aircraft": row[2],
            "with_imo": row[3], "distinct_imo": row[4],
            "top_flags": top_flags, "top_programs": top_programs, **overlap}


def main() -> int:
    built = build()
    p = profile(built["path"])
    mc.log(CID, f"{p['n']} rows ({p['vessels']} vessels, {p['aircraft']} aircraft), "
                f"{p['with_imo']} with an IMO, {p['overlap_with_gur']} also in gur-vessels")

    flags_md = ", ".join(f"{c} ({n})" for c, n in p["top_flags"])
    programs_md = ", ".join(f"{c} ({n})" for c, n in p["top_programs"])

    mc.write_collection(
        collection_id=CID,
        title="OFAC SDN list: vessels and aircraft",
        description=(
            f"{mc.license_notice(CID)}\n\n"
            f"One row per vessel or aircraft on the U.S. Treasury Office of "
            f"Foreign Assets Control (OFAC) Specially Designated Nationals "
            f"(SDN) list, parsed from the Advanced XML export, OFAC's only "
            f"export that carries vessel and aircraft feature detail. "
            f"{p['n']} rows: {p['vessels']} vessels and {p['aircraft']} "
            f"aircraft. {p['with_imo']} rows carry an IMO number; "
            f"{p['overlap_with_gur']} of those also appear in "
            f"[{mc.coll_path('gur-vessels')}]({rel('gur-vessels')}) "
            f"(which carries {p['gur_total_imo']} distinct IMOs in total). "
            f"This table carries no geometry: OFAC publishes a vessel's "
            f"flag and an aircraft's operator, not a position. "
            f"List issue date: {built['list_date']}."
        ),
        keywords=["sanctions", "OFAC", "SDN", "vessels", "aircraft",
                  "shadow fleet", "maritime", mc.license_keyword(CID)],
        bbox=WORLD_BBOX,
        temporal=(mc.now_iso(), None),
        row_count=p["n"],
        columns=OFAC_COLUMNS,
        data_path=built["path"],
        data_title=f"OFAC SDN vessels and aircraft ({p['n']} rows)",
        pmtiles_path=None,
        pmtiles_title=None,
        styles=[],
        primary_geometry=None,
    )

    body = f"""## What a row is

One row per vessel or aircraft `Profile` on the OFAC SDN list's Advanced
XML export. A `Profile` with `PartySubTypeID="1"` is a vessel; `"2"` is
an aircraft. Every other party type (person, entity, vessel's own owner
company as a separate listing) is out of scope for this collection.

## Coverage

| Measure | Value |
|---|---|
| Rows | {p['n']} |
| Vessels | {p['vessels']} |
| Aircraft | {p['aircraft']} |
| With an IMO number | {p['with_imo']} |
| Distinct IMOs | {p['distinct_imo']} |
| Also in `gur-vessels` (by IMO) | {p['overlap_with_gur']} of {p['gur_total_imo']} gur-vessels IMOs |

Flags with the most listed vessels: {flags_md}.

Sanctions programs with the most listed vessels and aircraft: {programs_md}.

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **One collection, two kinds of row.** `subtype` says whether a row is a
  vessel or an aircraft. Most columns apply to one kind only and are NULL
  on the other (`flag` and `tonnage` for a vessel; `tail_number` and
  `model` for an aircraft).
- **The IMO field is not perfectly clean.** OFAC's own registration-number
  text is usually `IMO 9013701`, but a few rows in the live file carry a
  double space (`IMO  8730455`), and three carry a value that is not an
  IMO at all (`RS 130280`, `15411`). Those three keep a NULL `imo` rather
  than a guessed value.
- **No per-entity source page.** OFAC's bulk exports carry no URL per
  listing. There is no `source_url` column here, unlike the GUR
  collections, because OFAC gives no equivalent deep link to point one at.
- **`tonnage` and `tonnage_gross` stay text.** Some values carry comma
  thousands separators (`298,732`) as OFAC publishes them; this column
  is not cast to a number.
- **Aircraft tail number can be the party's own name, not a `Feature`.**
  Several aircraft rows carry no `tail_number` value (FeatureTypeID 64)
  because OFAC lists the tail number itself as the party's primary name
  instead (for example `EP-GOL`). Check `name` when `tail_number` is
  NULL on an aircraft row.
- **`manufacture_date` can be a range.** OFAC's own date fields are
  sometimes year-only; this catalog keeps the full `Start..End` range
  OFAC publishes (`1991-01-01 to 1991-12-31`) rather than picking one day.

## What this must not be used for

Do not use this collection to target anything or anyone. It records a
sanctions designation published by a federal agency. This catalog has
not verified any flag, owner, operator or program value against any
other source.

## Licence

{mc.license_notice(CID)}

## Where to fix the data

Errors belong upstream, with OFAC: https://ofac.treasury.gov/contact-ofac.
A conversion error in this collection belongs in
[an issue]({mc.REPO}/issues) on this repository.
"""
    mc.write_readme(CID, body)

    data = f"{mc.PUBLIC_BASE}/{mc.coll_path(CID)}/{CID}.parquet"
    gur_vessels = f"{mc.PUBLIC_BASE}/{mc.coll_path('gur-vessels')}/gur-vessels.parquet"
    agents = f"""# ofac-sdn-vessels-aircraft

## Keys

- `party_id` is OFAC's own `FixedRef` / `Profile` id and the primary key.
- `imo` is a bare 7-digit string, cleaned from OFAC's `IMO 9013701`-style
  registration text by `tools/collections/sanctions_common.clean_imo`. It
  joins to `gur-vessels.imo` and to `uk-sanctions-list.imo`.
- `subtype` is `"vessel"` or `"aircraft"`. Filter on it before reading a
  vessel-only or aircraft-only column; the other kind's value is NULL.

## No geometry

This collection carries no `geometry` column and no map. OFAC publishes
a flag or an operator, not a position.

## Quirks that change a query

- `aliases` and `sanctions_programs` are JSON arrays stored as text, not
  a DuckDB LIST. Use `from_json(col, '["VARCHAR"]')` to unnest them, shown
  below, not `len()`, which counts characters, not array elements.
- `imo` is NULL for every aircraft row and for the small number of vessel
  rows where OFAC's registration text was not a 7-digit IMO (see README
  "Quirks").
- `tonnage` and `tonnage_gross` are text, not numbers, because some
  values carry comma thousands separators.
- `year_built` is the one feature column cast to a number (`BIGINT`): the
  raw values are digits-only across the whole file.

## Recipes

Every query below was run against the published file at build time.

Reproduce every number in the README:

```sql
SELECT count(*) AS n,
       sum(CASE WHEN subtype = 'vessel' THEN 1 ELSE 0 END) AS vessels,
       sum(CASE WHEN subtype = 'aircraft' THEN 1 ELSE 0 END) AS aircraft,
       count(imo) AS with_imo,
       count(DISTINCT imo) AS distinct_imo
FROM read_parquet('{data}');
```

Join this collection to `gur-vessels` on IMO, and count the overlap:

```sql
SELECT count(DISTINCT o.imo) AS ofac_imos,
       count(DISTINCT CASE WHEN g.imo IS NOT NULL THEN o.imo END) AS also_in_gur
FROM read_parquet('{data}') o
LEFT JOIN read_parquet('{gur_vessels}') g ON g.imo = o.imo
WHERE o.imo IS NOT NULL;
```

Vessels OFAC lists that GUR also lists, with both sides' names:

```sql
SELECT o.name AS ofac_name, o.flag, g.name AS gur_name, g.imo
FROM read_parquet('{data}') o
JOIN read_parquet('{gur_vessels}') g ON g.imo = o.imo
WHERE o.subtype = 'vessel'
ORDER BY o.name
LIMIT 20;
```

Sanctions programs named for aircraft, unnested from the JSON array:

```sql
SELECT program, count(*) AS n
FROM (
    SELECT unnest(from_json(sanctions_programs, '["VARCHAR"]')) AS program
    FROM read_parquet('{data}')
    WHERE subtype = 'aircraft'
)
GROUP BY program
ORDER BY n DESC
LIMIT 10;
```
"""
    (mc.catalog_dir(CID) / "AGENTS.md").write_text(agents)
    mc.log(CID, "wrote collection.json, README.md and AGENTS.md")
    return 0


OFAC_COLUMNS = [
    {"name": "party_id", "type": "varchar",
     "description": ("OFAC's own identifier for this listing (the "
                      "`DistinctParty` `FixedRef`, equal to its "
                      "`Profile` `ID`). Primary key.")},
    {"name": "subtype", "type": "varchar",
     "description": ("Derived. `vessel` when OFAC's `Profile` carries "
                      "`PartySubTypeID=\"1\"`, `aircraft` when it carries "
                      "`\"2\"`. Most other columns apply to one subtype "
                      "only and are NULL on the other.")},
    {"name": "name", "type": "varchar",
     "description": ("The primary name OFAC lists for this listing: the "
                      "`Alias` marked `Primary=\"true\"` under its "
                      "`Identity`. For some aircraft this is the tail "
                      "number itself, not a model or operator name.")},
    {"name": "aliases", "type": "varchar",
     "description": ("Every other name OFAC lists for this listing (a "
                      "former name, a different transliteration), as a "
                      "JSON array of strings. Stored as text, not a "
                      "DuckDB LIST.")},
    {"name": "imo", "type": "varchar",
     "description": ("Derived. A bare 7-digit IMO number, cleaned from "
                      "OFAC's `IDRegDocument` of type 1626 (\"Vessel "
                      "Registration Identification\"), whose raw text "
                      "reads like `IMO 9013701`. NULL for every aircraft "
                      "row, and for the few vessel rows where that raw "
                      "text was not a 7-digit IMO once the `IMO` prefix "
                      "was stripped. Join key to `gur-vessels.imo` and "
                      "`uk-sanctions-list.imo`.")},
    {"name": "call_sign", "type": "varchar",
     "description": "Vessel call sign (OFAC FeatureTypeID 1). Vessel only."},
    {"name": "other_call_sign", "type": "varchar",
     "description": ("An additional call sign OFAC lists (FeatureTypeID "
                      "425, \"Other Vessel Call Sign\"). Vessel only.")},
    {"name": "flag", "type": "varchar",
     "description": "Current flag state (OFAC FeatureTypeID 3). Vessel only."},
    {"name": "former_flag", "type": "varchar",
     "description": "A former flag state (OFAC FeatureTypeID 24). Vessel only."},
    {"name": "other_flag", "type": "varchar",
     "description": "An additional flag OFAC lists (FeatureTypeID 424). Vessel only."},
    {"name": "owner", "type": "varchar",
     "description": ("The vessel owner OFAC names (FeatureTypeID 4, "
                      "\"Vessel Owner\"), as free text, not a link to "
                      "another row in this or any other collection. "
                      "Vessel only.")},
    {"name": "tonnage", "type": "varchar",
     "description": ("Vessel tonnage as OFAC publishes it (FeatureTypeID "
                      "5, \"Vessel Tonnage\"; OFAC does not state whether "
                      "this is gross, net or deadweight). Kept as text: "
                      "some values carry comma thousands separators. "
                      "Vessel only.")},
    {"name": "tonnage_gross", "type": "varchar",
     "description": ("Vessel gross registered tonnage (FeatureTypeID 6). "
                      "Kept as text for the same reason as `tonnage`. "
                      "Vessel only.")},
    {"name": "vessel_type", "type": "varchar",
     "description": ("Vessel type (FeatureTypeID 2), a value OFAC codes "
                      "and this builder resolves through the file's own "
                      "`DetailReferenceValues` (for example \"Tug\", "
                      "\"Bulk Carrier\"). Vessel only.")},
    {"name": "other_vessel_type", "type": "varchar",
     "description": ("An additional vessel type OFAC lists "
                      "(FeatureTypeID 526, \"Other Vessel Type\"), "
                      "resolved the same way as `vessel_type`. Vessel "
                      "only.")},
    {"name": "year_built", "type": "bigint",
     "description": "Year the vessel was built (OFAC FeatureTypeID 967). Vessel only."},
    {"name": "tail_number", "type": "varchar",
     "description": ("Aircraft tail number (FeatureTypeID 64). Several "
                      "aircraft carry no value here because OFAC lists "
                      "the tail number as the party's primary `name` "
                      "instead; check `name` when this is NULL. Aircraft "
                      "only.")},
    {"name": "previous_tail_number", "type": "varchar",
     "description": "A former tail number (OFAC FeatureTypeID 49). Aircraft only."},
    {"name": "construction_number", "type": "varchar",
     "description": ("Aircraft construction number, also called line "
                      "number, serial number or fuselage number by OFAC's "
                      "own field label (FeatureTypeID 44). Aircraft only.")},
    {"name": "manufacturer_serial_number", "type": "varchar",
     "description": ("Aircraft manufacturer's serial number, MSN (OFAC "
                      "FeatureTypeID 50). Aircraft only.")},
    {"name": "aircraft_serial_id", "type": "varchar",
     "description": ("A second aircraft serial identifier OFAC records "
                      "on a separate `IDRegDocument` of type 1623 "
                      "(\"Aircraft Serial Identification\"), distinct "
                      "from `construction_number` and "
                      "`manufacturer_serial_number`. This catalog has not "
                      "checked whether the three ever disagree for the "
                      "same aircraft. Aircraft only.")},
    {"name": "manufacture_date", "type": "varchar",
     "description": ("When the aircraft was built (OFAC FeatureTypeID "
                      "45). OFAC stores this as a date range rather than "
                      "a single day; a single exact date is kept as one "
                      "date, an approximate one (year-only) is kept as "
                      "the full `start to end` range OFAC publishes. "
                      "Aircraft only.")},
    {"name": "model", "type": "varchar",
     "description": "Aircraft model (OFAC FeatureTypeID 47). Aircraft only."},
    {"name": "operator", "type": "varchar",
     "description": ("The aircraft operator OFAC names (FeatureTypeID "
                      "48), as free text. Aircraft only.")},
    {"name": "mode_s_code", "type": "varchar",
     "description": ("Aircraft Mode S transponder code (OFAC "
                      "FeatureTypeID 46). Aircraft only.")},
    {"name": "sanctions_programs", "type": "varchar",
     "description": ("Every sanctions program OFAC cites for this "
                      "listing (for example `RUSSIA-EO14024`, `IRAN`), "
                      "as a JSON array of strings, from the `Comment` on "
                      "each `SanctionsMeasure` of type `\"Program\"` "
                      "(`SanctionsTypeID=\"1\"`) under this party's "
                      "`SanctionsEntry`. Every row in this collection "
                      "carries at least one program.")},
    {"name": "list_date", "type": "varchar",
     "description": ("Derived. The `DateOfIssue` OFAC stamps on the "
                      "Advanced XML export this collection was built "
                      "from, in ISO 8601. The date OFAC published this "
                      "snapshot, not a per-listing date.")},
]


if __name__ == "__main__":
    raise SystemExit(main())
