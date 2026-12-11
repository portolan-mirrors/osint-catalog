import duckdb
from gur.parse_vessel import parse_vessel
from gur.tables import write_tables

def test_write_and_read(fixtures, tmp_path):
    vs = [parse_vessel((fixtures / f).read_text(encoding="utf-8"), g)
          for f, g in [("vessel_starlight_1547.html", "1547"),
                       ("vessel_paros_1571.html", "1571")]]
    for v in vs:
        v["shadow_fleet"] = True
    paths = write_tables({"vessels": vs, "masters": []}, tmp_path)
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    gt = con.execute(
        f"SELECT DISTINCT ST_GeometryType(geometry) FROM "
        f"read_parquet('{paths['ports']}')").fetchall()
    assert ("POINT",) in gt or ("ST_Point",) in gt
    n = con.execute(f"SELECT count(*) FROM read_parquet('{paths['vessels']}')").fetchone()[0]
    assert n == 2
