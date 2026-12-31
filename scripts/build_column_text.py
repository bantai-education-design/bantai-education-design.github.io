"""Rebuild the lazy-loaded column body index alongside site search."""
import json
from build_site_search_index import ROOT, Extract, squash


def build_text():
    bodies = {}
    for item in json.loads((ROOT / "data/columns.json").read_text(encoding="utf-8")):
        if not item.get("url"):
            continue  # Modal articles already carry their body in columns.json.
        path = ROOT / item["url"].strip("/") / "index.html"
        parser = Extract()
        parser.feed(path.read_text(encoding="utf-8"))
        body = squash(" ".join(parser.main_text))
        if not body:
            raise ValueError(f"Missing column body: {path}")
        bodies[item["id"]] = body
    return json.dumps(bodies, ensure_ascii=False, separators=(",", ":")) + "\n"


if __name__ == "__main__":
    (ROOT / "data/column-text.json").write_text(build_text(), encoding="utf-8")
