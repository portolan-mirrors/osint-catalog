import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from gur.tables import write_tables

if __name__ == "__main__":
    data = json.loads((Path(__file__).parent / "cache" / "scraped.json").read_text("utf-8"))
    paths = write_tables(data, Path(__file__).parents[1] / "catalog")
    for k, v in paths.items():
        print(k, v)
