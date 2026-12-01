#!/usr/bin/env python3
"""茨城県・栃木県・群馬県の大学パックを、文部科学省 令和7年度全国大学一覧の抜き出し
(_sources/mext_r7_north_kanto.json) と、確認済みの公式URL・設置者情報から作る。

推測で値を埋めない。確認できていない項目は空欄のまま出力する。
"""
import json, re, os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECKED = "2026-12-01"
MEXT_URL = {
    "01": "https://www.mext.go.jp/content/20260620-mxt_daigakuc01-000050331_01.xlsx",
    "02": "https://www.mext.go.jp/content/20260620-mxt_daigakuc01-000050331_02.xlsx",
    "03-1": "https://www.mext.go.jp/content/20260620-mxt_daigakuc01-000050331_03-1.xlsx",
    "03-2": "https://www.mext.go.jp/content/20261021-mxt_daigakuc01-000050331_03-2.xlsx",
}
KIND = {"国立": ("national", "国立"), "公立": ("public", "公立"), "私立": ("private", "私立")}
PORTRAIT = "大学ポートレート（私学版）"

# 公式サイト（国公立は大学サイトで確認、私立は大学ポートレート（私学版）の「ホームページ」欄）
OFFICIAL = {
    "茨城大学": "https://www.ibaraki.ac.jp/",
    "筑波大学": "https://www.tsukuba.ac.jp/",
    "筑波技術大学": "https://www.tsukuba-tech.ac.jp/",
    "茨城県立医療大学": "https://www.ipu.ac.jp/",
    "茨城キリスト教大学": "https://www.icc.ac.jp/",
    "流通経済大学": "https://www.rku.ac.jp/",
    "常磐大学": "https://www.tokiwa.ac.jp/",
    "つくば国際大学": "https://tius.ac.jp/",
    "日本国際学園大学": "https://www.japan-iu.ac.jp/",
    "日本ウェルネススポーツ大学": "https://www.nihonwellness.jp/",
    "アール医療専門職大学": "https://a-ru.ac.jp/university/",
    "宇都宮大学": "https://www.utsunomiya-u.ac.jp/",
    "足利大学": "https://ashikaga.ac.jp/",
    "白鴎大学": "https://hakuoh.jp/",
    "作新学院大学": "https://www.sakushin-u.ac.jp/",
    "国際医療福祉大学": "https://www.iuhw.ac.jp/",
    "宇都宮共和大学": "http://www.kyowa-u.ac.jp/",
    "文星芸術大学": "http://www.bunsei.ac.jp/",
    "自治医科大学": "https://www.jichi.ac.jp/",
    "獨協医科大学": "https://www.dokkyomed.ac.jp/",
    "群馬大学": "https://www.gunma-u.ac.jp/",
    "高崎経済大学": "https://www.tcue.ac.jp/",
    "前橋工科大学": "https://www.maebashi-it.ac.jp/",
    "群馬県立女子大学": "https://www.gpwu.ac.jp/",
    "群馬県立県民健康科学大学": "https://www.gchs.ac.jp/",
    "育英大学": "https://www.ikuei-g.ac.jp/university/",
    "ぐんま未来大学": "https://www.gmu.ac.jp/",
    "群馬パース大学": "https://www.paz.ac.jp/",
    "群馬医療福祉大学": "https://www.shoken-gakuen.jp/university/",
    "高崎健康福祉大学": "http://www.takasaki-u.ac.jp/",
    "高崎商科大学": "http://www.tuc.ac.jp/",
    "上武大学": "http://www.jobu.ac.jp/",
    "関東学園大学": "https://www.kanto-gakuen.ac.jp/univer/",
    "共愛学園前橋国際大学": "http://www.kyoai.ac.jp/",
    "東京福祉大学": "https://www.tokyo-fukushi.ac.jp/",
}
# 公式サイトのトップページから入試情報ページへのリンクを2026-12-01に確認したもの（残りは第2段階）
ADMISSIONS = {
    "茨城大学": "https://www.ibaraki.ac.jp/admission/index.html",
    "茨城県立医療大学": "https://www.ipu.ac.jp/entrance-exam-admission/",
    "流通経済大学": "https://www.rku.ac.jp/admissions/",
    "常磐大学": "https://www.tokiwa.ac.jp/admission/",
    "日本国際学園大学": "https://www.japan-iu.ac.jp/admission/",
    "日本ウェルネススポーツ大学": "https://www.nihonwellness.jp/admission/index.html",
    "アール医療専門職大学": "https://a-ru.ac.jp/university/admission/index.html",
    "宇都宮大学": "https://admission.utsunomiya-u.ac.jp/entrance-exam-info/",
    "足利大学": "https://ashikaga.ac.jp/examinee/",
    "白鴎大学": "https://hakuoh.jp/admission/",
    "国際医療福祉大学": "https://admissions.iuhw.ac.jp/exam/index.html",
    "自治医科大学": "https://www.jichi.ac.jp/exam/",
    "群馬大学": "https://www.gunma-u.ac.jp/admission",
    "前橋工科大学": "https://www.maebashi-it.ac.jp/examinee/admission/",
    "群馬県立県民健康科学大学": "https://www.gchs.ac.jp/admissionsinfo/",
    "ぐんま未来大学": "https://www.gmu.ac.jp/admission/",
    "群馬パース大学": "https://www.paz.ac.jp/juken/",
}
# 大学ポートレート（私学版）の「法人名」（学校法人を付けて表記）
PORTRAIT_OPERATOR = {
    "茨城キリスト教大学": "茨城キリスト教学園", "流通経済大学": "流通経済大学", "常磐大学": "常磐大学",
    "つくば国際大学": "霞ヶ浦学園", "日本国際学園大学": "日本国際学園", "日本ウェルネススポーツ大学": "タイケン学園",
    "足利大学": "足利大学", "白鴎大学": "白鴎大学", "作新学院大学": "船田教育会", "国際医療福祉大学": "国際医療福祉大学",
    "宇都宮共和大学": "須賀学園", "文星芸術大学": "宇都宮学園", "自治医科大学": "自治医科大学", "獨協医科大学": "獨協学園",
    "育英大学": "群馬育英学園", "ぐんま未来大学": "桐丘学園", "群馬パース大学": "群馬パース大学", "群馬医療福祉大学": "昌賢学園",
    "高崎健康福祉大学": "高崎健康福祉大学", "高崎商科大学": "高崎商科大学", "上武大学": "学文館", "関東学園大学": "関東学園",
    "共愛学園前橋国際大学": "共愛学園", "東京福祉大学": "開智",
}
PORTRAIT_URL = "https://up-j.shigaku.go.jp/"
NOTES = {
    "流通経済大学": "文部科学省一覧の本部所在地は千葉県松戸市。学校コード（茨城県）と龍ケ崎キャンパスに合わせ茨城県の大学として収録し、本部住所は文部科学省一覧どおりに記載。",
    "ぐんま未来大学": "2026年4月1日に桐生大学から名称変更。",
    "東京福祉大学": "文部科学省一覧の設置者は学校法人茶屋四郎次郎記念学園。大学ポートレート（私学版）の法人名は開智。令和9年度の設置者変更認可申請（開智学園へ）が文部科学省から公表されている。",
}
SLUG = {"茨城県": "ibaraki", "栃木県": "tochigi", "群馬県": "gunma"}
PREF_BY_CODE = {"08": "茨城県", "09": "栃木県", "10": "群馬県"}
ID_START = {"茨城県": 238, "栃木県": 249, "群馬県": 258}
NUM_PREFIX = {"茨城県": 5, "栃木県": 6, "群馬県": 7}  # f5xxxxx / d5xxxxx / g5xxxxx など

TAG_RULES = [
    ("医学", r"医学(部|科|専攻|研究科)|^医学"), ("歯学", r"歯学"), ("薬学", r"薬学|薬科"),
    ("看護・医療", r"看護|保健|医療|リハビリ|療法|言語聴覚|臨床|放射線|検査|診療|視覚|保健科学|医療技術|鍼灸|助産|柔道整復|救急"),
    ("獣医学", r"獣医"), ("農学", r"農|生命環境|食生命|園芸|生物資源|応用生命"),
    ("工学", r"工学|工科|理工|機械|電気|電子|建設|土木|材料|物質"),
    ("情報・AI", r"情報|データ|AI|コンピュータ|知能"),
    ("理学", r"(?<!心)理学(部|科|専攻|群|類)|数理|数学|物理|(?<!文)化学(科|類)|生物学|地球"),
    ("建築・デザイン", r"建築|デザイン"), ("芸術", r"芸術|美術|音楽|美学|マンガ|映像"),
    ("教育", r"教育|教員|教職"), ("幼児教育・保育", r"子ども|こども|幼児|保育|児童"),
    ("社会福祉", r"福祉"), ("心理", r"心理"), ("体育・スポーツ", r"体育|スポーツ|健康スポーツ"),
    ("食・栄養", r"栄養|食物|食品|フード"), ("家政・生活科学", r"生活|家政|人間生活"),
    ("法学", r"(?<!療)法学|法律|法政|法経"), ("経済・経営・商学", r"経済|経営|商学|商経|流通|会計|ビジネス|マネジメント"),
    ("社会学", r"社会|コミュニティ|政策|^コミュニケーション学科$"), ("観光", r"観光"),
    ("国際関係", r"国際(?!医療)|グローバル"), ("国際・語学", r"英語|外国語|言語(?!聴覚)|語学|英米"),
    ("文学・人文", r"文学|人文|文化|日本語|歴史|哲学|人間文化"),
    ("総合・教養", r"教養|総合学"),
]


def tags_for(*names):
    text = " ".join(names)
    out = []
    for tag, pat in TAG_RULES:
        if re.search(pat, text) and tag not in out:
            out.append(tag)
    return out


def split_addr(addr):
    m = re.match(r"^(東京都|北海道|(?:京都|大阪)府|.{2,3}県)(.*)$", addr)
    if not m:
        return "海外", ""
    pref, rest = m.group(1), m.group(2)
    if pref == "東京都":
        mm = re.match(r"^(.+?[区市町村])", rest)
    else:
        mm = re.match(r"^((?:.+?郡)?.+?[市町村])", rest)
    muni = mm.group(1) if mm else ""
    # 「玉村町」のように村・町で終わる名前の途中で切れた場合は伸ばす
    while muni and rest[len(muni):len(muni) + 1] in ("町", "村", "市"):
        muni = rest[:len(muni) + 1]
    return pref, muni


def short_muni(muni):
    return re.sub(r"^.+?郡", "", muni)


def main():
    raw = json.load(open(os.path.join(HERE, "mext_r7_north_kanto.json"), encoding="utf-8"))
    by_pref = OrderedDict((p, []) for p in ["茨城県", "栃木県", "群馬県"])
    for u in raw:
        by_pref[PREF_BY_CODE[u["code"][2:4]]].append(u)
    # 国立→公立→私立の順は文科省一覧の並び（ファイル順）に従う
    campus_index_path = os.path.join(ROOT, "campuses", "campus_index.json")
    campus_index = json.load(open(campus_index_path, encoding="utf-8"))
    summary = {}
    for pref, unis in by_pref.items():
        slug = SLUG[pref]
        out = os.path.join(ROOT, slug, "data")
        os.makedirs(os.path.join(out, "complete"), exist_ok=True)
        nid = ID_START[pref]
        fn = dn = gn = 0
        np_ = NUM_PREFIX[pref]
        core, lite, facs, deps, grads, campuses_out, completes = [], [], [], [], [], OrderedDict(), []
        for u in unis:
            uid = f"u{nid:06d}"; nid += 1
            name = u["n"]; etype, tlabel = KIND[u["t"]]
            mext_url = MEXT_URL[u["file"]]
            mext_name = f"文部科学省 令和7年度全国大学一覧（{tlabel}）"
            hq_pref, hq_muni = split_addr(u["addr"])
            muni = hq_muni if hq_pref == pref else ""
            # 本部が他県の大学（流通経済大学）は、その県のキャンパスの市町村を所在地にする
            camp_rows = []
            for cname, czip, caddr in u["camp"]:
                cp, cm = split_addr(caddr)
                camp_rows.append({"name": cname, "postal_code": czip if re.match(r"^\d{3}-\d{4}$", czip) else "", "address": caddr, "prefecture": cp, "municipality": cm})
            if not muni:
                muni = next(c["municipality"] for c in camp_rows if c["prefecture"] == pref)
            src_name = "その他"
            # 学部・学科
            fac_map = OrderedDict()
            for fac, dep, place in u["fac"]:
                fac_map.setdefault(fac, {"deps": [], "place": place})
                if dep and dep not in fac_map[fac]["deps"]:
                    fac_map[fac]["deps"].append(dep)
            academics = []
            for fac, info in fac_map.items():
                fn += 1; fid = f"f{np_}{fn:05d}"
                fp, fm = split_addr(info["place"]) if re.match(r"^.{2,3}[都道府県]", info["place"]) else (pref, info["place"])
                ftags = tags_for(fac)
                for dep in info["deps"]:
                    for t in tags_for(dep):
                        if t not in ftags: ftags.append(t)
                ftags = ftags or ["総合・教養"]
                srcs = [{"source_name": f"文部科学省 令和7年度全国大学一覧（{name}）", "source_url": mext_url, "source_date": CHECKED}]
                facs.append({"id": fid, "university_id": uid, "name": fac, "organization_type": "faculty", "academic_field_tags": ftags,
                             "campus_prefecture": fp, "campus_municipality": short_muni(fm) if fp != pref else fm, "status": "active",
                             "verification_status": "mext_verified", "verified_at": CHECKED, "sources": srcs})
                drefs = []
                for dep in info["deps"]:
                    dn += 1; did = f"d{np_}{dn:05d}"
                    dtags = tags_for(dep) or tags_for(fac) or ftags
                    dtype = "course" if dep.endswith("課程") else ("cluster" if dep.endswith(("学類", "学群")) else "department")
                    deps.append({"id": did, "university_id": uid, "faculty_id": fid, "name": dep, "department_type": dtype,
                                 "academic_field_tags": dtags, "campus_prefecture": fp, "campus_municipality": fm, "status": "active",
                                 "verification_status": "mext_verified", "verified_at": CHECKED, "sources": srcs})
                    drefs.append({"department_id": did, "name": dep, "programs": []})
                academics.append({"faculty_id": fid, "name": fac, "academic_field_tags": ftags, "campus_municipality": fm, "departments": drefs})
            gmap = OrderedDict()
            for g, prog in u["gr"]:
                gmap.setdefault(g, [])
                if prog and prog not in gmap[g]:
                    gmap[g].append(prog)
            grefs = []
            for g, progs in gmap.items():
                gn += 1; gid = f"g{np_}{gn:05d}"
                grads.append({"id": gid, "university_id": uid, "name": g, "organization_type": "graduate_school", "programs": progs,
                              "academic_field_tags": tags_for(g, *progs) or ["総合・教養"], "status": "active",
                              "verification_status": "mext_verified", "verified_at": CHECKED,
                              "sources": [{"source_name": f"文部科学省 令和7年度全国大学一覧（{name}）", "source_url": mext_url, "source_date": CHECKED}]})
                grefs.append({"graduate_school_id": gid, "name": g, "programs": progs})
            all_tags = []
            for a in academics:
                for t in a["academic_field_tags"]:
                    if t not in all_tags: all_tags.append(t)
            if not academics:
                for g in grads[-len(gmap):] if gmap else []:
                    for t in g["academic_field_tags"]:
                        if t not in all_tags: all_tags.append(t)
            facnames = list(fac_map.keys())
            unit = "学群" if facnames and all(f.endswith("学群") for f in facnames) else "学部"
            if len(facnames) <= 4:
                fpart = f"{'・'.join(facnames)}の{len(facnames)}{unit}"
            else:
                fpart = f"{'・'.join(facnames[:4])}など{len(facnames)}{unit}"
            gpart = f"と大学院{len(gmap)}研究科" if gmap else ""
            summary_text = f"{short_muni(muni)}に本部を置き、{fpart}{gpart}で学ぶ大学です。"
            if name == "流通経済大学":
                summary_text = f"{short_muni(muni)}にキャンパスを置き、{fpart}{gpart}で学ぶ大学です。"
            official = OFFICIAL[name]
            adm = ADMISSIONS.get(name, "")
            # 設置者は文科省一覧の表記を正とする。大学ポートレート（私学版）の法人名と食い違う大学は note に書く
            operator = u["op"]
            op_src = f"文部科学省 令和7年度全国大学一覧 {mext_url}"
            if etype == "private" and name in PORTRAIT_OPERATOR:
                pn = PORTRAIT_OPERATOR[name]
                if "学校法人" + pn.replace("ヶ", "ケ") != operator.replace("ヶ", "ケ"):
                    print("operator differs:", name, operator, pn)
            sources = [{"source_name": "文部科学省 令和7年度全国大学一覧", "source_url": mext_url, "verified_at": CHECKED, "role": "primary"},
                       {"source_name": f"{name} 公式サイト", "source_url": official, "verified_at": CHECKED, "role": "primary"}]
            if adm:
                sources.append({"source_name": f"{name} 公式入試情報", "source_url": adm, "verified_at": CHECKED, "role": "primary"})
            if etype == "private":
                sources.append({"source_name": PORTRAIT, "source_url": PORTRAIT_URL, "verified_at": CHECKED, "role": "secondary"})
            utype = "professional_university" if "専門職大学" in name else "university"
            rec = OrderedDict([
                ("id", uid), ("name", name), ("english_name", u.get("en", "")), ("establishment_type", etype), ("university_type", utype),
                ("prefecture", pref), ("municipality", muni),
                ("headquarters", {"postal_code": u["zip"], "prefecture": hq_pref, "municipality": hq_muni, "address": u["addr"]}),
                ("status", "active"), ("admissions_status", "active"),
                ("verification_status", "official_and_mext_verified"), ("verified_at", CHECKED), ("sources", sources),
                ("official_url", official), ("admissions_url", adm), ("academic_field_tags", all_tags),
                ("feature_summary", summary_text), ("operator", operator), ("operator_source", op_src), ("operator_verified_at", CHECKED),
            ])
            if name in NOTES:
                rec["note"] = NOTES[name]
            if u.get("former"):
                rec["former_names"] = [u["former"]]
            core.append(rec)
            lite.append({"id": uid, "name": name, "establishment_type": etype, "university_type": utype, "prefecture": pref, "municipality": muni})
            seen = set(); clist = []
            for c in camp_rows:
                key = (c["name"], c["address"])
                if key in seen: continue
                seen.add(key); clist.append(c)
            cprefs = []
            for c in clist:
                if c["prefecture"] not in cprefs and c["prefecture"] != "海外": cprefs.append(c["prefecture"])
            if pref not in cprefs: cprefs.insert(0, pref)
            campuses_out[uid] = {"name": name, "campuses": clist, "prefectures": cprefs}
            campus_index["universities"][uid] = {"name": name, "campuses": clist, "prefectures": cprefs}
            csrc = [{"source_id": "src-mext", "title": "文部科学省 令和7年度全国大学一覧", "url": mext_url, "checked_at": CHECKED},
                    {"source_id": "src-official", "title": f"{name} 公式サイト", "url": official, "checked_at": CHECKED}]
            if adm:
                csrc.append({"source_id": "src-admissions", "title": f"{name} 公式入試情報", "url": adm, "checked_at": CHECKED})
            if etype == "private":
                csrc.append({"source_id": "src-portrait", "title": PORTRAIT, "url": PORTRAIT_URL, "checked_at": CHECKED})
            vf = ["academics", "basic_info", "campuses", "headquarters", "official_url"] + (["admissions_url"] if adm else [])
            cp = OrderedDict([
                ("schema_version", "1.0"), ("university_id", uid), ("id", uid), ("name", name), ("establishment_type", etype),
                ("status", "active"), ("admissions_status", "active"), ("prefecture", pref), ("municipality", muni),
                ("operator", operator), ("feature_summary", summary_text), ("official_url", official), ("admissions_url", adm),
                ("academic_field_tags", all_tags), ("academics", academics), ("graduate_schools", grefs),
                ("campuses", [dict(c, nearest_stations=[]) for c in clist]), ("qualifications", []), ("sources", csrc),
                ("verification", {"last_verified_at": CHECKED, "verified_fields": sorted(vf)}),
            ])
            if name in NOTES:
                cp["note"] = NOTES[name]
            completes.append(cp)
        dump = lambda obj, fname: json.dump(obj, open(os.path.join(out, fname), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        dump({"records": core}, f"{slug}_core_01.json")
        dump(lite, f"universities_{slug}_all.generated.json")
        dump(facs, f"faculties_{slug}_all.generated.json")
        dump(deps, f"departments_{slug}_all.generated.json")
        dump(grads, f"graduate_schools_{slug}_all.generated.json")
        dump({"generated_at": CHECKED, "source": "文部科学省 令和7年度全国大学一覧（学部・研究科所在地）", "prefecture": pref,
              "count": len(campuses_out), "universities": campuses_out}, f"{slug}_campuses_01.json")
        for cp in completes:
            json.dump(cp, open(os.path.join(out, "complete", f"{cp['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        tc = {k: sum(1 for r in core if r["establishment_type"] == k) for k in ["national", "public", "private"]}
        items = sum(len(v["campuses"]) for v in campuses_out.values())
        man = OrderedDict([
            ("generated_at", CHECKED), ("source", "文部科学省 令和7年度全国大学一覧・大学ポートレート（私学版）・各大学公式サイト"),
            ("prefecture", pref), ("universities", len(core)), ("type_counts", tc), ("faculties", len(facs)), ("departments", len(deps)),
            ("graduate_schools", len(grads)), ("official_urls", sum(1 for r in core if r["official_url"])),
            ("admissions_urls", sum(1 for r in core if r["admissions_url"])),
            ("core_shards", [{"file": f"{slug}_core_01.json", "count": len(core), "first_id": core[0]["id"], "last_id": core[-1]["id"]}]),
            ("scope_note", f"文部科学省 令和7年度全国大学一覧で{pref}の学校コードを持つ全{len(core)}大学の基本情報・公式URL・学部・学科・研究科・キャンパス所在地を収録（第1段階）。入試URLは公式サイトで確認できた大学のみ。在学生数・最寄り駅・取れる資格・建学の精神・写真は推測で補完せず、第2段階で一次資料を確認して追加する。"),
            ("campus_records", len(campuses_out)), ("campus_items", items), ("complete_profiles", len(completes)),
        ])
        dump(man, "manifest.json")
        summary[pref] = (core, man)
    campus_index["count"] = len(campus_index["universities"])
    json.dump(campus_index, open(campus_index_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for pref, (core, man) in summary.items():
        print(pref, man["universities"], man["type_counts"], "学部", man["faculties"], "学科", man["departments"], "研究科", man["graduate_schools"], "入試URL", man["admissions_urls"], core[0]["id"], core[-1]["id"])
    print("campus_index", campus_index["count"])


if __name__ == "__main__":
    main()
