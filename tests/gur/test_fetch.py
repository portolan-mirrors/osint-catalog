from pathlib import Path
from gur.fetch import fetch, cache_path

def test_cache_path_is_stable(tmp_path):
    p1 = cache_path("https://x/en/transport/ships/1547", tmp_path)
    p2 = cache_path("https://x/en/transport/ships/1547", tmp_path)
    assert p1 == p2 and p1.parent == tmp_path

def test_fetch_reads_cache_without_network(tmp_path):
    cp = cache_path("https://x/en/transport/ships/1", tmp_path)
    cp.write_text("<html>cached</html>", encoding="utf-8")
    # session=None and no monkeypatch: if it tried network it would fail on host x
    assert fetch("https://x/en/transport/ships/1", tmp_path, throttle=0) == "<html>cached</html>"
