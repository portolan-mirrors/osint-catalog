import json
from pathlib import Path
import duckdb, pytest

CATALOG = Path(__file__).parents[1] / "catalog"

@pytest.mark.skipif(not (CATALOG / "vessels" / "collection.json").exists(),
                    reason="catalog not built yet")
def test_columns_match():
    for col_json in CATALOG.rglob("collection.json"):
        col = json.loads(col_json.read_text())
        pq = col_json.parent / f"{col['id']}.parquet"
        declared = {c["name"] for c in col["table:columns"]}
        actual = {r[0] for r in duckdb.connect().execute(
            f"DESCRIBE SELECT * FROM read_parquet('{pq}')").fetchall()}
        assert declared == actual, f"{col['id']}: {declared ^ actual}"
