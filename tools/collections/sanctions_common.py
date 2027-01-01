#!/usr/bin/env python3
"""Shared helpers for the sanctions-list builders (OFAC, UK).

Both ofac-sdn-vessels-aircraft and uk-sanctions-list are tabular
(no geometry) and both carry an `imo` column meant to join to
gur-vessels.imo. This module holds the one piece of logic both builders
need identically: cleaning a producer's IMO field down to the bare
7-digit string GUR uses, and reporting how many of those bare IMOs are
also in gur-vessels.

Neither producer's IMO field is as clean as the draft registry notes
claimed (tools/sources.d/shadow-fleet-sanctions.json `join_role`):

- OFAC's IDRegistrationNo is usually "IMO " + 7 digits, but a few rows
  carry "IMO  " with two spaces, and a handful carry a non-IMO registry
  number ("RS 130280") or a too-short number ("15411") under the same
  IDRegDocTypeID. Those do not become an imo value: `clean_imo` returns
  None rather than guessing.
- The UK list's "IMO number" field is usually "IMO" + 7 digits with NO
  space ("IMO9562233"), not the bare digits the draft registry note
  claimed. A smaller set of rows there are bare 7-digit numbers with no
  prefix at all. `clean_imo` handles both.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import duckdb

IMO_PREFIX = re.compile(r"(?i)^\s*imo\s*")


def clean_imo(raw: str | None) -> str | None:
    """A bare 7-digit IMO string, or None when `raw` is not one.

    Strips a leading "IMO" (any case, any amount of whitespace after it,
    including none). What is left must be exactly 7 digits, or this
    returns None rather than keeping a non-IMO registry number.
    """
    if raw is None:
        return None
    if isinstance(raw, float):
        # The source column parsed as numeric. NaN is an empty cell, and
        # an integral float is the number itself. This happened in run
        # 52953104313 on the UK list's "IMO number" column.
        if raw != raw or raw != int(raw):
            return None
        raw = str(int(raw))
    if not isinstance(raw, str) or not raw:
        return None
    s = IMO_PREFIX.sub("", raw.strip()).strip()
    return s if re.fullmatch(r"\d{7}", s) else None


def json_text(df, cols: list[str]):
    """Write a list or dict column as JSON text, as gur_common does.

    AGENTS.md's recipes rely on this: a JSON array stored as a DuckDB
    LIST would need a different unnest idiom than the one gur-companies
    and gur-ports already document, so this catalog keeps every nested
    column as JSON text across every table that has one.
    """
    for c in cols:
        if c in df.columns:
            df[c] = df[c].apply(
                lambda x: json.dumps(x, ensure_ascii=False)
                if isinstance(x, (list, dict)) else x)
    return df


def gur_vessels_path() -> str:
    import osintcommon as mc
    return mc.sibling_parquet("gur-vessels")


def imo_overlap(parquet_path: Path, imo_col: str = "imo") -> dict:
    """How many distinct IMOs in `parquet_path` also appear in gur-vessels.

    Run against the published files at build time, per AGENTS.md "every
    SQL fence must run": this is the same query exercised by the README
    number and the AGENTS.md recipe, not a separate estimate.
    """
    gv = gur_vessels_path()
    con = duckdb.connect()
    # gv may be a published URL. See mc.sibling_parquet.
    con.execute("INSTALL httpfs; LOAD httpfs;")
    row = con.execute(f"""
        SELECT count(DISTINCT {imo_col}) AS with_imo,
               count(DISTINCT CASE WHEN {imo_col} IN
                     (SELECT imo FROM read_parquet('{gv}') WHERE imo IS NOT NULL)
                     THEN {imo_col} END) AS overlap
        FROM read_parquet('{parquet_path}')
        WHERE {imo_col} IS NOT NULL
        """).fetchone()
    gur_total = con.execute(
        f"SELECT count(DISTINCT imo) FROM read_parquet('{gv}') WHERE imo IS NOT NULL"
    ).fetchone()[0]
    con.close()
    return {"with_imo": row[0], "overlap_with_gur": row[1], "gur_total_imo": gur_total}
