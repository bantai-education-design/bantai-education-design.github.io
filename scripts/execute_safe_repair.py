"""Generate a minimal, byte-preserving sitemap repair; never write production."""
import argparse
import difflib
import hashlib
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET
from plan_safe_repairs import plan, NS

MAX_REMOVALS = 5
BLOCK = re.compile(rb"(?m)^[ \t]*<url(?:[ \t][^<>\r\n]*)?>[\s\S]*?</url>[ \t]*(?:\r?\n|$)")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def repair(raw):
    text = raw.decode("utf-8")
    diagnosis = plan(text)
    result = {"status": "no_change", "removed": 0, "before_sha256": digest(raw),
              "after_sha256": digest(raw), "diagnosis": diagnosis}
    if not diagnosis["candidates"]:
        return raw, result
    if any(c["decision"] != "candidate_only" for c in diagnosis["candidates"]):
        result["status"] = "blocked_ambiguous"
        return raw, result
    # Only literal, identical, complete URL blocks may be removed.
    # Refuse any XML layout we cannot map unambiguously to parsed elements.
    root = ET.fromstring(raw)
    blocks = list(BLOCK.finditer(raw))
    if len(blocks) != len(root) or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
        result["status"] = "blocked_layout"
        return raw, result
    seen, drop = {}, []
    for match, expected in zip(blocks, root):
        block = match.group()
        wrapped = b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + block + b'</urlset>'
        parsed = ET.fromstring(wrapped)
        if len(parsed) != 1 or ET.tostring(parsed[0]).strip() != ET.tostring(expected).strip():
            result["status"] = "blocked_layout"
            return raw, result
        url = expected.find(NS+"loc").text.strip()
        if url in seen:
            if seen[url] != block:
                result["status"] = "blocked_nonidentical_bytes"
                return raw, result
            drop.append(match.span())
        else:
            seen[url] = block
    if not 0 < len(drop) <= MAX_REMOVALS:
        result["status"] = "blocked_limit"
        return raw, result
    repaired = raw
    for start,end in reversed(drop):
        repaired = repaired[:start] + repaired[end:]
    after = ET.fromstring(repaired)
    before_unique = {}
    for e in root:
        before_unique.setdefault(e.find(NS+"loc").text.strip(), ET.tostring(e).strip())
    after_rows = [(e.find(NS+"loc").text.strip(), ET.tostring(e).strip()) for e in after]
    if list(before_unique.items()) != after_rows or plan(repaired.decode("utf-8"))["candidates"]:
        raise ValueError("postcondition failed")
    result.update(status="patch_ready", removed=len(drop), after_sha256=digest(repaired))
    return repaired, result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source", type=Path, default=Path("sitemap.xml"))
    p.add_argument("--output-dir", type=Path, required=True)
    a=p.parse_args()
    if a.output_dir.resolve() == a.source.resolve().parent or a.output_dir.exists():
        raise SystemExit("use a new separate output directory")
    raw=a.source.read_bytes()
    a.output_dir.mkdir(parents=True)
    try:
        fixed,result=repair(raw)
    except (ValueError, ET.ParseError, UnicodeError) as exc:
        result={"status":"blocked_invalid","removed":0,"error":str(exc)}
        fixed=raw
    (a.output_dir/"repair-result.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    if result["status"]=="patch_ready":
        (a.output_dir/"sitemap.xml").write_bytes(fixed)
        patch="".join(difflib.unified_diff(raw.decode().splitlines(keepends=True),fixed.decode().splitlines(keepends=True),fromfile="a/sitemap.xml",tofile="b/sitemap.xml"))
        (a.output_dir/"repair.patch").write_text(patch,encoding="utf-8",newline="")
    print(json.dumps(result,ensure_ascii=False))
    return 1 if result["status"].startswith("blocked") else 0

if __name__=="__main__":
    raise SystemExit(main())
