import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gur.scrape import scrape_all

if __name__ == "__main__":
    args = sys.argv[1:]
    refresh = "--refresh" in args
    args = [a for a in args if a != "--refresh"]
    limit = int(args[0]) if args else None
    cache = Path(__file__).parent / "cache"
    data = scrape_all(cache, limit=limit, refresh=refresh)
    out = Path(__file__).parent / "cache" / "scraped.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"vessels={len(data['vessels'])} masters={len(data['masters'])} -> {out}")
