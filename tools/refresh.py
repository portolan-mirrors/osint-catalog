#!/usr/bin/env python3
"""Re-extract mirrored collections on a schedule. No agent or person takes
part after setup: CI (.github/workflows/refresh.yml) or a human running this
by hand is the only thing that calls it.

Follows the portolan:automated-catalog-updates skill's "Steps in each run":
probe, decide, extract, compare row hash, check styles (folded into the full
gate below), archive, record, gate, publish. The commit step is deliberately
NOT here: a separate CI job with `contents: write` and no cloud credentials
commits whatever this script staged, per the skill's "Separate the commit."

    python3 tools/refresh.py --dry-run
    python3 tools/refresh.py --dry-run --collections gur-vessels,ofac-sdn-vessels-aircraft
    python3 tools/refresh.py --force --collections cir-sudan-witness
    python3 tools/refresh.py                       # the scheduled run: every due collection

Configuration lives in tools/refresh.json, one entry per collection, never in
tools/sources.d/*.json (owned by the collection builders, not by this
script). Probe state -- the last probe value seen, the date of the last
published version, the last row hash -- lives in tools/refresh_state.json,
which this script reads and rewrites. Commit it alongside catalog/ so the
next run, possibly on a different runner, knows what the last run saw.

A collection that fails at any step rolls back to its state before the run
(tools/refresh.py never leaves a half-written collection behind) and the run
continues with the other collections. See docs/refresh.md for the full
design, every failure mode, and the credential setup.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
CONFIG_PATH = TOOLS / "refresh.json"
STATE_PATH = TOOLS / "refresh_state.json"

sys.path.insert(0, str(TOOLS))
import osintcommon as mc  # noqa: E402

UA = {"User-Agent": "portolan-mirrors-osint-catalog-refresh"}
HTTP_TIMEOUT = 30


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def today() -> str:
    return dt.datetime.now(dt.timezone.utc).date().isoformat()


# --------------------------------------------------------------------------
# Config and state
# --------------------------------------------------------------------------
def load_config() -> dict[str, dict[str, Any]]:
    return json.loads(CONFIG_PATH.read_text())


def load_state() -> dict[str, dict[str, Any]]:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {}


def save_state(state: dict[str, dict[str, Any]]) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


# --------------------------------------------------------------------------
# HTTP helpers. Small, dependency-free, and forgiving: a probe failure must
# never crash the run (skill's "Failure handling": "The probe fails: skip
# the collection. The next run retries").
# --------------------------------------------------------------------------
def http_get(url: str, *, headers: dict | None = None) -> bytes | None:
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
            return r.read()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
        return None


def http_head(url: str) -> dict | None:
    req = urllib.request.Request(url, method="HEAD", headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT) as r:
            return dict(r.headers)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
        return None


def http_json(url: str) -> dict | None:
    raw = http_get(url)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


# --------------------------------------------------------------------------
# Probes. Each returns a probe "value" (a short string that changes only
# when the thing worth noticing changes) or None when the probe failed or
# the source carries no cheap signal at all. See docs/refresh.md "Probes"
# for the source-signal table this mirrors
# (portolan:automated-catalog-updates skill, "Source signals").
# --------------------------------------------------------------------------
_page_cache: dict[str, bytes | None] = {}


def _cached_page(url: str) -> bytes | None:
    if url not in _page_cache:
        _page_cache[url] = http_get(url)
    return _page_cache[url]


def probe_none(cfg: dict) -> tuple[str | None, str]:
    """No cheap edit signal exists. The caller decides on min_days alone;
    the row hash at extract time decides whether anything really changed."""
    return None, "no cheap edit signal for this source; due is decided by min_days alone"


def probe_http_header(cfg: dict) -> tuple[str | None, str]:
    headers = http_head(cfg["probe_url"])
    if headers is None:
        return None, f"HEAD {cfg['probe_url']} failed"
    value = headers.get("Last-Modified") or headers.get("ETag")
    if value is None:
        return None, f"HEAD {cfg['probe_url']} returned neither Last-Modified nor ETag"
    return value, f"Last-Modified/ETag = {value!r}"


def probe_arcgis_edit_date(cfg: dict) -> tuple[str | None, str]:
    data = http_json(cfg["probe_url"].rstrip("/") + "?f=json")
    if data is None:
        return None, f"GET {cfg['probe_url']}?f=json failed"
    editing = data.get("editingInfo") or {}
    value = editing.get("dataLastEditDate", editing.get("lastEditDate"))
    if value is None:
        return None, "layer has editingInfo off (no dataLastEditDate or lastEditDate)"
    return str(value), f"editingInfo.dataLastEditDate (or lastEditDate fallback) = {value}"


def probe_github_commit(cfg: dict) -> tuple[str | None, str]:
    data = http_json(cfg["probe_url"])
    if not data:
        return None, f"GET {cfg['probe_url']} failed or returned no commits"
    sha = data[0].get("sha")
    when = data[0]["commit"]["committer"]["date"]
    return f"{sha}@{when}", f"latest commit {sha[:8]} at {when}"


def probe_dataverse_version(cfg: dict) -> tuple[str | None, str]:
    data = http_json(cfg["probe_url"])
    if not data:
        return None, f"GET {cfg['probe_url']} failed"
    latest = (data.get("data") or {}).get("latestVersion") or {}
    value = latest.get("lastUpdateTime") or (
        f"{latest.get('versionNumber')}.{latest.get('versionMinorNumber')}"
    )
    if not value:
        return None, "response carried no latestVersion.lastUpdateTime or version number"
    return str(value), f"latestVersion.lastUpdateTime (or version number) = {value}"


def probe_page_pattern(cfg: dict) -> tuple[str | None, str]:
    raw = _cached_page(cfg["probe_url"])
    if raw is None:
        return None, f"GET {cfg['probe_url']} failed"
    matches = re.findall(cfg["probe_pattern"], raw.decode("utf-8", "replace"))
    if not matches:
        return None, f"pattern {cfg['probe_pattern']!r} matched nothing on the page"
    value = max(matches)
    return value, f"newest filename matching {cfg['probe_pattern']!r} = {value!r}"


def probe_text_probe(cfg: dict) -> tuple[str | None, str]:
    raw = http_get(cfg["probe_url"])
    if raw is None:
        return None, f"GET {cfg['probe_url']} failed"
    text = raw.decode("utf-8", "replace").strip()
    return text, f"probe file contents = {text[:120]!r}"


def probe_portolan_collection(cfg: dict) -> tuple[str | None, str]:
    data = http_json(cfg["probe_url"])
    if data is None:
        return None, f"GET {cfg['probe_url']} failed"
    value = data.get("updated")
    if value is None:
        return None, "upstream collection.json carries no `updated` field"
    return value, f"upstream collection.json `updated` = {value!r}"


PROBES = {
    "none": probe_none,
    "http_header": probe_http_header,
    "arcgis_edit_date": probe_arcgis_edit_date,
    "github_commit": probe_github_commit,
    "dataverse_version": probe_dataverse_version,
    "page_pattern": probe_page_pattern,
    "text_probe": probe_text_probe,
    "portolan_collection": probe_portolan_collection,
    # "derived" has no generic probe function; decide_due() special-cases it.
}


# --------------------------------------------------------------------------
# Due decision (skill's "Due collections")
# --------------------------------------------------------------------------
def days_since(iso_date: str) -> float:
    then = dt.datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
    return (dt.datetime.now(dt.timezone.utc) - then).total_seconds() / 86400.0


def collection_updated(cid: str) -> str | None:
    """The `updated` field of a built collection, or None if not built yet."""
    path = mc.catalog_dir(cid) / "collection.json"
    if not path.exists():
        return None
    return json.loads(path.read_text()).get("updated")


def decide_due(cid: str, cfg: dict, state: dict, *, force: bool) -> tuple[bool, str, str | None]:
    """Returns (due, reason, probe_value). probe_value is what to remember
    in state once this run has acted on the decision; None means "no cheap
    signal," which the caller must not overwrite state with blindly."""
    entry_state = state.get(cid, {})
    last_version_date = entry_state.get("last_version_date")

    if cfg["probe"] == "derived":
        if not (mc.catalog_dir(cid) / "collection.json").exists():
            return False, "not built yet (no builder, no collection.json); skipping", None
        own_updated = collection_updated(cid)
        stale_inputs = []
        for dep in cfg["depends_on"]:
            dep_updated = collection_updated(dep)
            if dep_updated is None:
                continue
            if own_updated is None or dep_updated > own_updated:
                stale_inputs.append((dep, dep_updated))
        if force:
            return True, f"--force (inputs newer than this derive: {stale_inputs or 'none'})", None
        if not stale_inputs:
            return False, "no input has a newer `updated` than this collection's own derive", None
        if last_version_date and days_since(last_version_date) < cfg["min_days"]:
            return False, (
                f"inputs changed ({stale_inputs}) but only "
                f"{days_since(last_version_date):.1f} of min_days={cfg['min_days']} have passed"
            ), None
        return True, f"input(s) newer than this derive: {stale_inputs}", None

    probe_fn = PROBES[cfg["probe"]]
    value, detail = probe_fn(cfg)

    if force:
        return True, f"--force ({detail})", value

    if cfg["probe"] == "none":
        if last_version_date is None:
            return True, "first version (no prior state)", value
        if days_since(last_version_date) < cfg["min_days"]:
            return False, (
                f"no cheap edit signal; only {days_since(last_version_date):.1f} of "
                f"min_days={cfg['min_days']} have passed since the last version"
            ), value
        return True, (
            f"no cheap edit signal, but {days_since(last_version_date):.1f} >= "
            f"min_days={cfg['min_days']}; extracting to check the row hash"
        ), value

    if value is None:
        return False, f"probe failed ({detail}); skipping, next run retries", None

    last_probe_value = entry_state.get("last_probe_value")
    if last_probe_value is None:
        return True, f"first version (no prior state); {detail}", value
    if value == last_probe_value:
        return False, f"probe unchanged since the last check ({detail})", value
    if last_version_date and days_since(last_version_date) < cfg["min_days"]:
        return False, (
            f"probe moved ({detail}) but only {days_since(last_version_date):.1f} of "
            f"min_days={cfg['min_days']} have passed since the last version"
        ), value
    return True, f"probe moved: {detail}", value


# --------------------------------------------------------------------------
# Row hash (skill's "Skip versions that change nothing")
# --------------------------------------------------------------------------
def row_hash(parquet: Path) -> str:
    import duckdb

    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    cols = [r[0] for r in con.execute(
        f"DESCRIBE SELECT * FROM read_parquet('{parquet.as_posix()}')"
    ).fetchall()]
    if "geometry" in cols:
        sql = f"""
            SELECT sum(hash(t)::HUGEINT)::VARCHAR || ':' || count(*)
            FROM (
                SELECT * REPLACE (ST_AsWKB(ST_Normalize(geometry)) AS geometry)
                FROM read_parquet('{parquet.as_posix()}')
            ) AS t
        """
    else:
        sql = f"""
            SELECT sum(hash(t)::HUGEINT)::VARCHAR || ':' || count(*)
            FROM read_parquet('{parquet.as_posix()}') AS t
        """
    return con.execute(sql).fetchone()[0]


# --------------------------------------------------------------------------
# Backup / rollback. Nothing here touches tools/sources.d, tools/osintcommon.py,
# tools/make_catalog.py, tools/thumbnail_render.py, tools/derived_common.py, or
# any tools/collections/*.py builder -- it only copies the *output* directories
# those scripts already write (catalog/<path>/ and staging/publish/<path>/).
# --------------------------------------------------------------------------
class CollectionBackup:
    def __init__(self, cid: str):
        self.cid = cid
        self.cat_dir = mc.catalog_dir(cid)
        self.pub_dir = mc.publish_dir(cid)
        self.cat_backup = ROOT / "staging" / "tmp" / f"refresh-backup-{cid}-catalog"
        self.pub_backup = ROOT / "staging" / "tmp" / f"refresh-backup-{cid}-publish"

    def save(self) -> None:
        for backup in (self.cat_backup, self.pub_backup):
            if backup.exists():
                shutil.rmtree(backup)
        if self.cat_dir.exists():
            shutil.copytree(self.cat_dir, self.cat_backup)
        if self.pub_dir.exists():
            shutil.copytree(self.pub_dir, self.pub_backup)

    def restore(self) -> None:
        if self.cat_dir.exists():
            shutil.rmtree(self.cat_dir)
        if self.cat_backup.exists():
            shutil.copytree(self.cat_backup, self.cat_dir)
        if self.pub_dir.exists():
            shutil.rmtree(self.pub_dir)
        if self.pub_backup.exists():
            shutil.copytree(self.pub_backup, self.pub_dir)

    def discard(self) -> None:
        for backup in (self.cat_backup, self.pub_backup):
            if backup.exists():
                shutil.rmtree(backup)


# --------------------------------------------------------------------------
# Extract: run the existing, unmodified builder as a subprocess.
# --------------------------------------------------------------------------
# GUR scrape groups share one scraped.json / scraped_mic.json cache (see
# tools/collections/gur_common.py and gur_mic_common.py, read-only here).
# GUR_REFRESH=1 is set for at most the FIRST builder run per group per
# refresh.py invocation, never once per collection: a run due on 3 of the 5
# "gur-main" ids scrapes GUR once, not 3 times.
_scraped_this_run: set[str] = set()


def run_builder(cid: str, cfg: dict) -> None:
    builder = TOOLS / "collections" / f"build_{cid}.py"
    if not builder.exists():
        raise RuntimeError(f"no builder tools/collections/build_{cid}.py")
    env = None
    group = cfg.get("scrape_group")
    if group:
        import os
        env = os.environ.copy()
        if group not in _scraped_this_run:
            env["GUR_REFRESH"] = "1"
            _scraped_this_run.add(group)
        else:
            env.pop("GUR_REFRESH", None)
    result = subprocess.run([sys.executable, str(builder)], cwd=ROOT, env=env)
    if result.returncode != 0:
        raise RuntimeError(f"builder for {cid} exited {result.returncode}")


def current_data_file(cid: str) -> Path | None:
    """Where this collection's current GeoParquet is staged, if it exists."""
    candidate = mc.publish_dir(cid) / f"{cid}.parquet"
    return candidate if candidate.exists() else None


# --------------------------------------------------------------------------
# Archive + record (skill's "Versions")
# --------------------------------------------------------------------------
def version_label(state: dict, cid: str) -> str:
    label = today()
    used_today = state.get(cid, {}).get("last_version_label", "")
    if used_today.startswith(label):
        n = 2
        while f"{label}-{n}" == used_today:
            n += 1
        return f"{label}-{n}"
    return label


def archive_outgoing(cid: str, old_parquet: Path, label: str) -> Path:
    """Copy the outgoing current file into versions/ under staging, never
    under catalog/ (AGENTS.md: 'No data file sits inside catalog/'; only
    collection.json, a small JSON file, ever lives there)."""
    versions_dir = mc.publish_dir(cid) / "versions"
    versions_dir.mkdir(parents=True, exist_ok=True)
    dest = versions_dir / f"{label}.parquet"
    shutil.copy2(old_parquet, dest)
    return dest


def record_version(cid: str, archived: Path | None, label: str, new_hash: str) -> None:
    """Patch the collection.json the builder just wrote: add a version-<label>
    archive asset for the file this run displaced, and keep every earlier
    version-* asset the old collection.json already carried (the builder
    itself knows nothing about version history)."""
    coll_path = mc.catalog_dir(cid) / "collection.json"
    coll = json.loads(coll_path.read_text())
    backup = CollectionBackup(cid)
    old_coll_path = backup.cat_backup / "collection.json"
    if old_coll_path.exists():
        old = json.loads(old_coll_path.read_text())
        for key, asset in old.get("assets", {}).items():
            if key.startswith("version-"):
                coll["assets"].setdefault(key, asset)
    if archived is not None:
        coll["assets"][f"version-{label}"] = {
            "href": f"./versions/{label}.parquet",
            "roles": ["archive"],
            "file:size": archived.stat().st_size,
            "file:checksum": mc.checksum(archived),
            "osint:row_hash": new_hash,
        }
    coll_path.write_text(json.dumps(coll, indent=1, ensure_ascii=False) + "\n")


# --------------------------------------------------------------------------
# Gate (skill step 8: "the same checks CI runs on a pull request")
# --------------------------------------------------------------------------
def run_make_catalog() -> bool:
    """Rebuild the root catalog, the group catalogs and the root README.

    A builder writes only its own collection. tools/make_catalog.py writes
    everything above it, and it adds the `osint:mode` field to each
    collection.json. Without this step a refresh publishes a collection with
    no `osint:mode`, and a root catalog whose row counts and license table
    describe the data from before the refresh.
    """
    result = subprocess.run([sys.executable, str(TOOLS / "make_catalog.py")], cwd=ROOT)
    return result.returncode == 0


def run_gate() -> bool:
    """Run the gate the way the CI and Publish workflows run it.

    CI_LIGHT=1 states that the data bytes are not in git. test_links.py then
    exempts an asset href with a data suffix, test_boundary.py skips the data
    checksums, and test_queries.py skips. A refresh runs on a fresh runner,
    which stages only the collection it just built, so without CI_LIGHT the
    gate fails on the other 36 collections. It failed that way for 7
    collections in run 52755552822.

    The new data is still checked. refresh.yml runs test_queries.py with
    OSINT_QUERY_REMOTE=1 against the bucket after the publish.
    """
    import os

    env = os.environ.copy()
    env["CI_LIGHT"] = "1"
    result = subprocess.run(
        [sys.executable, str(ROOT / "tests" / "run_all.py")], cwd=ROOT, env=env)
    return result.returncode == 0


# --------------------------------------------------------------------------
# Publish (reuses tools/upload_data.py and tools/publish.py unmodified)
# --------------------------------------------------------------------------
def publish() -> bool:
    for script in ("upload_data.py", "publish.py"):
        result = subprocess.run(
            [sys.executable, str(TOOLS / script), "--confirm"], cwd=ROOT
        )
        if result.returncode != 0:
            return False
    return True


# --------------------------------------------------------------------------
# One collection, start to finish
# --------------------------------------------------------------------------
def seed(cid: str, cfg: dict, state: dict) -> str:
    """Record an already published collection as the refresh baseline.

    A collection with no state entry is always due, because decide_due()
    cannot tell a new collection from a published one. That rule is right
    for a new collection. It is wrong for a collection this catalog already
    built and published, and it makes the first scheduled run re-extract
    every one of them at once.

    This records what a successful run would have recorded, and it extracts
    nothing. It reads the probe, the staged GeoParquet and the published
    `updated` date. Run it once, after the first manual build.
    """
    if not (mc.catalog_dir(cid) / "collection.json").exists():
        print(f"{cid:38s} skipped   not built yet")
        return "skipped"

    entry = state.setdefault(cid, {})
    recorded = []

    # The probe value, so the next run compares against today's source.
    # The `none` and `derived` probes have no value to compare.
    if cfg["probe"] not in ("none", "derived"):
        value, detail = PROBES[cfg["probe"]](cfg)
        if value is None:
            print(f"{cid:38s} SKIPPED   probe failed ({detail}); run --seed again")
            return "probe-failed"
        entry["last_probe_value"] = value
        recorded.append("probe")

    # The date the published version was built, not now. min_days counts
    # from the real version date.
    updated = collection_updated(cid)
    if updated:
        entry["last_version_date"] = updated
        recorded.append("version date")

    # The row hash, so the next extract can tell an unchanged source from a
    # changed one and roll back instead of publishing an identical version.
    parquet = current_data_file(cid)
    if parquet is not None:
        entry["last_row_hash"] = row_hash(parquet)
        recorded.append("row hash")

    entry["last_checked"] = now_iso()
    print(f"{cid:38s} seeded    probe={cfg['probe']:20s} {', '.join(recorded)}")
    return "seeded"


def process(cid: str, cfg: dict, state: dict, *, force: bool, dry_run: bool, do_publish: bool) -> str:
    due, reason, probe_value = decide_due(cid, cfg, state, force=force)
    if dry_run:
        status = "DUE" if due else "not due"
        print(f"{cid:38s} {status:9s} probe={cfg['probe']:20s} {reason}")
        return "dry-run"

    if not due:
        print(f"[{cid}] not due: {reason}")
        return "not-due"

    print(f"[{cid}] due: {reason}")
    entry_state = state.setdefault(cid, {})
    backup = CollectionBackup(cid)
    backup.save()
    try:
        run_builder(cid, cfg)
        new_parquet = current_data_file(cid)
        old_parquet = backup.pub_backup / f"{cid}.parquet"
        new_hash = row_hash(new_parquet) if new_parquet else None
        old_hash = entry_state.get("last_row_hash")

        if new_parquet is not None and new_hash == old_hash and old_hash is not None:
            print(f"[{cid}] row hash unchanged ({new_hash}); rolling back, recording the check")
            backup.restore()
            entry_state["last_checked"] = now_iso()
            if probe_value is not None:
                entry_state["last_probe_value"] = probe_value
            backup.discard()
            return "unchanged"

        if new_parquet is not None and old_parquet.exists() and old_hash is not None:
            label = version_label(state, cid)
            archived = archive_outgoing(cid, old_parquet, label)
            record_version(cid, archived, label, old_hash)
        else:
            label = version_label(state, cid)

        # Before the gate, so the gate sees the catalog a publish would upload.
        if not run_make_catalog():
            raise RuntimeError("tools/make_catalog.py failed on the new version")

        if not run_gate():
            raise RuntimeError("gate (tests/run_all.py) failed on the new version")

        if do_publish:
            if not publish():
                raise RuntimeError("publish (upload_data.py / publish.py) failed")

        entry_state["last_checked"] = now_iso()
        entry_state["last_version_date"] = now_iso()
        entry_state["last_version_label"] = label
        entry_state["last_row_hash"] = new_hash
        if probe_value is not None:
            entry_state["last_probe_value"] = probe_value
        backup.discard()
        print(f"[{cid}] published version {label}")
        return "published"
    except Exception as exc:  # noqa: BLE001 - one failure must not stop the rest
        print(f"[{cid}] FAILED: {exc}; rolling back", file=sys.stderr)
        backup.restore()
        backup.discard()
        return f"failed: {exc}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true",
                     help="print what is due and why; change nothing")
    ap.add_argument("--collections", default="",
                     help="comma-separated collection ids; default is every entry in tools/refresh.json")
    ap.add_argument("--force", action="store_true",
                     help="ignore the probe and min_days; still skips a version whose row hash is unchanged")
    ap.add_argument("--seed", action="store_true",
                    help="Record the current build as the refresh baseline and "
                         "change nothing else. Extracts nothing, publishes "
                         "nothing. Use once, when a collection is already built "
                         "and published but tools/refresh_state.json has no "
                         "entry for it.")
    ap.add_argument("--no-publish", action="store_true",
                     help="extract and gate, but do not call upload_data.py/publish.py (for local testing)")
    args = ap.parse_args()

    config = load_config()
    ids = [c.strip() for c in args.collections.split(",") if c.strip()] or list(config.keys())
    unknown = [c for c in ids if c not in config]
    if unknown:
        sys.exit(f"not in tools/refresh.json: {', '.join(unknown)}")

    state = load_state()
    results: dict[str, str] = {}

    if args.seed:
        for cid in ids:
            results[cid] = seed(cid, config[cid], state)
        save_state(state)
        counts: dict[str, int] = {}
        for r in results.values():
            counts[r] = counts.get(r, 0) + 1
        print("\n" + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())))
        print(f"wrote {STATE_PATH.relative_to(ROOT)}; commit it")
        return 0 if not counts.get("probe-failed") else 1

    for cid in ids:
        results[cid] = process(
            cid, config[cid], state,
            force=args.force, dry_run=args.dry_run, do_publish=not args.no_publish,
        )

    if args.dry_run:
        return 0

    save_state(state)
    failed = {cid: r for cid, r in results.items() if r.startswith("failed")}
    published = [cid for cid, r in results.items() if r == "published"]
    print(f"\n{len(published)} published, {len(failed)} failed, "
          f"{sum(1 for r in results.values() if r == 'not-due')} not due, "
          f"{sum(1 for r in results.values() if r == 'unchanged')} unchanged")
    if failed:
        for cid, r in failed.items():
            print(f"  FAILED  {cid}: {r}", file=sys.stderr)
        # 3 states that the loop completed and every failed collection rolled
        # back, so what is staged is complete and safe to publish. Run
        # 52953104313 staged 8 good versions and published none, because the
        # workflow read the old exit 1 as fatal. Any other nonzero exit means
        # the run died before the loop completed.
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
