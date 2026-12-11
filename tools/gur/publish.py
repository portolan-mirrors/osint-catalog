from pathlib import Path

def plan_uploads(catalog_dir, exclude=(".portolan",)):
    catalog_dir = Path(catalog_dir)
    out = []
    for p in catalog_dir.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(catalog_dir)
        if any(part in exclude for part in rel.parts):
            continue
        out.append(p)
    return out
