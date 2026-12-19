#!/usr/bin/env python3
"""Build the nationwide cross-region search index for the university database.

Reads only data already published under tools/university-database/ and writes
tools/university-database/search/universities.json. Do not edit the output by hand;
re-run this script (CI checks that the committed file matches a fresh build).

Usage: python3 scripts/build_university_search_index.py [--check]
"""
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "tools/university-database"
OUT = ROOT / "search/universities.json"
BASE = "/tools/university-database/"

KANTO_PREFS = ["saitama", "chiba", "kanagawa", "ibaraki", "tochigi", "gunma"]
PROFILE_REGIONS = [
    ("north", "北海道・東北"),
    ("chubu", "中部"),
    ("kinki", "近畿"),
    ("chugoku", "中国"),
    ("shikoku", "四国"),
    ("kyushu", "九州・沖縄"),
]
EXPECTED_TOTAL = 781
PREF_ORDER = [
    "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県", "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県",
    "東京都", "神奈川県", "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県", "三重県",
    "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県", "徳島県",
    "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県",
]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def rows_of(data):
    if isinstance(data, list):
        return data
    for key in ("records", "universities", "faculties", "rows"):
        if isinstance(data.get(key), list):
            return data[key]
    raise ValueError("unknown data shape")


def uniq(xs):
    out = []
    for x in xs:
        if x and x not in out:
            out.append(x)
    return out


def entry(row, region, detail, faculties=(), units=(), tags=()):
    return {
        "id": row.get("university_id") or row["id"],
        "name": row["name"],
        "name_kana": row.get("name_kana") or "",
        "name_en": row.get("name_en") or "",
        "prefecture": row.get("prefecture") or "",
        "municipality": row.get("municipality") or (row.get("headquarters") or {}).get("municipality") or "",
        "type": row.get("establishment_type") or "",
        "region": region,
        "faculties": uniq(faculties),
        "units": uniq(units)[:60],
        "fields": uniq(list(tags) + list(row.get("academic_field_tags") or [])),
        "graduate_only": bool(row.get("graduate_schools")) and not row.get("academics") if "academics" in row else False,
        "official_url": row.get("official_url") or "",
        "detail_url": detail,
    }


def kanto_and_osaka():
    faculty_names, faculty_tags = {}, {}
    files = glob.glob(str(ROOT / "*/data/faculties_*_all.generated.json")) + [str(ROOT / "tokyo/data/faculties.json")]
    for f in files:
        for r in rows_of(load(f)):
            faculty_names.setdefault(r["university_id"], []).append(r["name"])
            faculty_tags.setdefault(r["university_id"], []).extend(r.get("academic_field_tags") or [])
    units = {}
    for f in sorted(glob.glob(str(ROOT / "tokyo/data/public-academic-baseline/academic_*.json"))):
        data = load(f)
        if not isinstance(data, dict) or not isinstance(data.get("universities"), list):
            continue
        for u in data["universities"]:
            for fac in u.get("faculties") or []:
                faculty_names.setdefault(u["university_id"], []).append(fac.get("name"))
                units.setdefault(u["university_id"], []).extend(x.get("name") for x in fac.get("units") or [])

    out = []
    tokyo = []
    for f in sorted(glob.glob(str(ROOT / "tokyo/data/tokyo_core_*.json"))):
        tokyo.extend(rows_of(load(f)))
    tokyo += rows_of(load(ROOT / "tokyo-additions/data/tokyo_additions_core_01.json"))
    kanto = tokyo + [r for p in KANTO_PREFS for r in rows_of(load(ROOT / f"{p}/data/{p}_core_01.json"))]
    for r in kanto:
        uid = r["id"]
        out.append(entry(r, "関東", f"{BASE}tokyo/detail.html?id={uid}", faculty_names.get(uid, []), units.get(uid, []), faculty_tags.get(uid, [])))
    for r in rows_of(load(ROOT / "osaka/data/osaka_core_01.json")):
        uid = r["id"]
        out.append(entry(r, "近畿", f"{BASE}osaka/detail.html?id={uid}", faculty_names.get(uid, []), units.get(uid, []), faculty_tags.get(uid, [])))
    return out


def profile_regions():
    out = []
    for slug, region in PROFILE_REGIONS:
        for p in load(ROOT / f"{slug}/profiles.json"):
            uid = p.get("university_id") or p["id"]
            facs = [a["name"] for a in p.get("academics") or []] + [g["name"] for g in p.get("graduate_schools") or []]
            units = [d["name"] for a in p.get("academics") or [] for d in a.get("departments") or []]
            tags = [t for a in p.get("academics") or [] for t in a.get("academic_field_tags") or []]
            out.append(entry(p, region, f"{BASE}{slug}/detail.html?id={uid}", facs, units, tags))
    return out


def merge_same_id(rows):
    """One card per university. A university listed in two prefectures (e.g. 東海大学 in 東京都 and
    神奈川県 in the Kanto data) keeps its first record and lists every prefecture it appears in."""
    merged = {}
    for r in rows:
        r.setdefault("prefectures", [r["prefecture"]])
        if r["id"] not in merged:
            merged[r["id"]] = r
            continue
        m = merged[r["id"]]
        assert m["name"] == r["name"], ("same id, different name", r["id"])
        m["prefectures"] = uniq(m["prefectures"] + [r["prefecture"]])
        for key in ("faculties", "units", "fields"):
            m[key] = uniq(m[key] + r[key])
    return list(merged.values())


def build():
    rows = merge_same_id(kanto_and_osaka() + profile_regions())
    assert len(rows) == EXPECTED_TOTAL, (len(rows), EXPECTED_TOTAL)
    bad = [r["id"] for r in rows if r["prefecture"] not in PREF_ORDER or r["type"] not in ("national", "public", "private")]
    assert not bad, ("missing prefecture/type", bad)
    rows.sort(key=lambda r: (PREF_ORDER.index(r["prefecture"]), r["id"]))
    regions = {}
    for r in rows:
        regions[r["region"]] = regions.get(r["region"], 0) + 1
    return {
        "schema": "university-search-index-v1",
        "generator": "scripts/build_university_search_index.py",
        "total": len(rows),
        "regions": regions,
        "universities": rows,
    }


def main():
    text = json.dumps(build(), ensure_ascii=False, separators=(",", ":")) + "\n"
    if "--check" in sys.argv:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            sys.exit("search/universities.json is stale or hand-edited. Run scripts/build_university_search_index.py")
        print("search index up to date")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print("wrote", OUT, json.loads(text)["total"], json.loads(text)["regions"])


if __name__ == "__main__":
    main()
