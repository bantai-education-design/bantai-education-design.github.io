"""Read-only repair planner. Never writes site files."""
import json
import sys
from pathlib import Path
from collections import defaultdict
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"

def plan(xml):
    root = ET.fromstring(xml)
    if root.tag != NS + "urlset":
        raise ValueError("unsupported sitemap")
    grouped = defaultdict(list)
    for el in root:
        if el.tag != NS + "url":
            raise ValueError("unexpected sitemap element")
        locs = el.findall(NS + "loc")
        if len(locs) != 1 or not locs[0].text:
            raise ValueError("invalid loc")
        grouped[locs[0].text.strip()].append(el)
    candidates = []
    for url, entries in grouped.items():
        if len(entries) < 2:
            continue
        exact = len({ET.tostring(e, encoding="unicode").strip() for e in entries}) == 1
        candidates.append({"type": "duplicate_sitemap_url", "url": url,
            "count": len(entries), "decision": "candidate_only" if exact else "human_review",
            "reason": "identical elements" if exact else "metadata differs"})
    return {"mode": "read_only", "urls": sum(map(len, grouped.values())),
            "candidates": candidates, "applied": 0}

def main():
    try:
        result = plan((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    except (ValueError, ET.ParseError, OSError) as exc:
        print(json.dumps({"mode": "read_only", "status": "blocked", "reason": str(exc)}))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
