from pathlib import Path
from gur.publish import plan_uploads

def test_plan_excludes_internal(tmp_path):
    (tmp_path / "vessels").mkdir()
    (tmp_path / "vessels" / "vessels.parquet").write_bytes(b"x")
    (tmp_path / ".portolan").mkdir()
    (tmp_path / ".portolan" / "metadata.yaml").write_text("x")
    files = plan_uploads(tmp_path, exclude=[".portolan"])
    rels = {str(p.relative_to(tmp_path)) for p in files}
    assert "vessels/vessels.parquet" in rels
    assert not any(r.startswith(".portolan") for r in rels)
