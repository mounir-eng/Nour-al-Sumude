"""Génère static/pwa/curriculum/catalog.json à partir de curriculum/."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
import curriculum as c

def modules(level, stream=None):
    items = c.list_stream_subjects(level, stream) if stream else c.list_common_subjects(level)
    return [{**m, "chapters": c.load_chapters(level, m["id"], stream)} for m in items]

catalog = {"levels": [
    {**lv, "common": modules(lv["id"]),
     "streams": [{**s, "modules": modules(lv["id"], s["id"])} for s in c.list_streams(lv["id"])]}
    for lv in c.list_levels()]}
out = ROOT / "static/pwa/curriculum/catalog.json"
out.write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
print("OK", out)
