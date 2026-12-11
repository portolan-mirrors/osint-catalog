# tools/gur

The scraper and parser from the unpublished `gur-shadow-fleet` repository,
which was built in June 2026 and never pushed to a remote. They were
copied here on 2026-12-11. Port instructions are in
[../../docs/BUILDER_BRIEF.md](../../docs/BUILDER_BRIEF.md), under "The GUR
shadow-fleet port".

The modules keep their old imports (`gur.<module>`, originally under
`scripts/`). `stac.py`, `docs.py`, `tiles.py` (tippecanoe) and
`publish.py` are superseded by sibling tooling. Delete them once the new
builders pass `tests/gur/`.
