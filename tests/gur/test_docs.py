from pathlib import Path
from gur.docs import write_docs

def test_docs(tmp_path):
    for n in ["vessels", "ports", "visits", "companies", "masters"]:
        (tmp_path / n).mkdir(parents=True)
        (tmp_path / n / f"{n}.parquet").write_bytes(b"x")
    write_docs(tmp_path, {n: tmp_path / n / f"{n}.parquet"
                          for n in ["vessels","ports","visits","companies","masters"]})
    rights = (tmp_path / "RIGHTS.md").read_text()
    assert "GUR" in rights and "all rights remain with GUR" in rights
    llms = (tmp_path / "ports" / "llms.txt").read_text()
    assert "data.source.coop/cholmes/gur-shadow-fleet/ports/ports.parquet" in llms
