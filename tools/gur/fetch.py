import hashlib
import time
from pathlib import Path
import requests

# This client identifies itself honestly. It names the catalog and gives a
# contact URL, so GUR can see who fetches and can reach the maintainer.
# The earlier value here copied a Chrome User-Agent string, which told the
# server this was a person in a browser. The maintainer changed it on
# 2026-12-11. If GUR refuses an honest client, report that and stop. Do not
# restore a browser string to get past it.
UA = ("portolan-mirrors-osint-catalog/1.0 "
      "(+https://github.com/portolan-mirrors/osint-catalog)")

def cache_path(url: str, cache_dir: Path) -> Path:
    h = hashlib.sha256(url.encode()).hexdigest()[:16]
    return Path(cache_dir) / f"{h}.html"

def fetch(url, cache_dir, *, refresh=False, throttle=0.7, session=None) -> str:
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cp = cache_path(url, cache_dir)
    if cp.exists() and not refresh:
        return cp.read_text(encoding="utf-8")
    sess = session or requests.Session()
    last = None
    for attempt in range(4):
        try:
            r = sess.get(url, headers={"User-Agent": UA, "Accept-Language": "en"}, timeout=30)
            if r.status_code == 200:
                cp.write_text(r.text, encoding="utf-8")
                if throttle:
                    time.sleep(throttle)
                return r.text
            last = f"HTTP {r.status_code}"
        except requests.RequestException as e:
            last = str(e)
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"fetch failed for {url}: {last}")
