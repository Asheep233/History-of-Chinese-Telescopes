"""Check caption choices against the plate, the unchanged text and the proposed cut."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import re

from check_components import F
from check_permissions import evidence
from check_supplement import ROOT, require, table
from check_uses import trial

PARTIAL = {"08": "左", "13": "左", "27": "右", "89": "右", "102": "左"}
FIXES = set("10 14 16 27 29 39 40 45 47 69 70 71 75 93 97 102".split())
PROOF = {"panels.md", "charts.md", "components.md", "redcat.md", "manuals.md",
         "permissions.md", "scopeviews.md", "astrobackyard.md", "company-seven.md", "readings.md", "../../research/cases/H02-TS.md"}


def captions(uses, pieces, original, active):
    rows = table(F / "retained.csv", "备选号")
    images = table(F / "plates.csv", "图号")
    panels = table(F / "panels.csv", "分幅号")
    grouped = defaultdict(list)
    require(len(rows) == 57 and Counter(r["复核项"] for r in rows.values()) ==
            {"纠正": 16, "出处": 13, "图像": 13, "图表": 10, "分幅": 5}, "choices")
    require({r["图号"] for r in rows.values() if r["复核项"] == "纠正"} == FIXES, "first review")
    require({r["出处笔记"] for r in rows.values()} == PROOF, "notes")
    for key, row in rows.items():
        f, scope = row["图号"], row["保留范围"]
        u = uses[f]
        cap, credit = u["图注定位"], u["图源定位"]
        require(row["图注定位"] == cap == images[f]["图注定位"] and row["图源定位"] == credit and
                row["文件编号"] == u["文件编号"] == images[f]["文件编号"] and
                u["出版状态"] == "未放行" and row["状态"] == "备选，未采用", key)
        before, source = (original[k]["原文合行"] for k in (cap, credit))
        require(sha256((before + "\n" + source).encode()).hexdigest() == row["二稿图注和图源SHA256"], key)
        # A second proposal for an existing trial reading needs a new editorial decision.
        require(cap not in active and credit not in active and original[cap]["类型"] == "图注", key)
        choice, note = row["备选图注"], row["联动核对"]
        require(choice.startswith("图 " + f + "　") and choice.endswith("。") and choice != before and
                note.endswith("。") and row["依据位置"] and "。。" not in choice and
                not re.search(r"(?:B2-|T07-|CAP-|待查|待核|未放行|以此图为主)", choice), key)
        path = (F / row["出处笔记"]).resolve()
        require(ROOT in path.parents and path.is_file(), key)
        parts = [p for p in pieces.values() if p[1] == f]
        partial = row["复核项"] == "分幅"
        if partial:
            retained = PARTIAL[f]
            require(scope == "只留" + retained + "幅" and {p[2] for p in parts} == {"左", "右"}, key)
            require(len(grouped[f]) == 1 and not re.search("[左右](?:图|幅|为|边)", choice), key)
            parts = [p for p in parts if p[2] == retained]
        else:
            require(scope == "整幅" and not grouped[f], key)
        suffix = {"只留左幅": "-L", "只留右幅": "-R", "整幅": ""}[scope]
        require(key == "CAP-" + f.zfill(3) + suffix, key)
        for ref in re.findall(r"(?<!\d)\d{2,3}-[123](?!\d)", row["依据位置"]):
            evidence_part = panels[ref]
            if evidence_part["图号"] != f:
                require(f == "45" and ref == "17-1" and evidence_part["另件号"] == u["图库号"], key)
            if partial:
                require(evidence_part["分幅"] == PARTIAL[f], key)
        grouped[f].append(dict(id=key, scope=scope, issue=row["复核项"], text=choice, note=note,
                               basis=row["依据位置"], proof=path.as_uri(),
                               sources=[p[2] + " · " + p[4] for p in parts]))
    require(len(grouped) == 52 and {f for f, v in grouped.items() if len(v) == 2} == PARTIAL.keys(),
            "one main option per plate")
    require(all(len(v) <= 2 for v in grouped.values()), "extra options")
    for f, fragments in {
            "10": ("调焦轮", "轴", "支架"), "13": ("Canon D60", "Joe Bruessow", "ST-8"),
            "14": ("80ED", "100ED", "共用的调焦座配图"), "16": ("M1", "75 秒", "M42", "0.85", "45 秒"),
            "27": ("Sidara", "ED102 CF"), "29": ("TV-76",), "45": ("Equinox 120ED",),
            "69": ("FC-100DZ", "130/1200"), "70": ("115/805", "130/1200"),
            "75": ("预告", "低于 3,000"), "93": ("印刷页 2、3",),
            "97": ("7、10、11", "9、12"), "102": ("SQA130", "RedCat 71")}.items():
        require(all(s in grouped[f][0]["text"] for s in fragments), f)
    for f, forbidden in {"08": "Trusock", "13": "M33", "27": "Sidara", "89": "Ronchi", "102": "RedCat"}.items():
        require(forbidden not in grouped[f][1]["text"] and len(grouped[f][1]["sources"]) == 1, f)
    for f in ("04", "18", "29", "45", "70", "99"):
        cap = grouped[f][0]["text"]
        require("摄影 Roger" not in cap and "Vine 拍摄" not in cap and "Vine 用" not in cap, f)
    item = grouped["99"][0]
    require(all(s in item["text"] for s in ("Scope Views", "FSQ-106ED", "FSQ-85ED", "FS-60Q")) and
            "Richard Lynch" in item["note"] and "摄影者" in item["note"], "99 credit")
    return grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", type=int, help="show both the original and the choices for a figure")
    args = parser.parse_args()
    _, pieces, uses, _ = evidence()
    original, active, _ = trial()
    choices = captions(uses, pieces, original, active)
    if args.show is not None:
        f = str(args.show).zfill(2)
        if f not in uses:
            parser.error("use a figure number from 1 to 109")
        for k in ("图注定位", "图源定位"):
            loc = uses[f][k]
            print(loc, original[loc]["原文合行"])
            if loc in active:
                print("已有试读", active[loc])
        if f not in choices:
            print("未另列留图备选。")
        for row in choices.get(f, []):
            print(row["id"], row["scope"], row["text"])
            print("核对", row["note"], row["basis"])
            print("所留分项", "、".join(row["sources"]) or "对读图表底稿")
    print("PASS 52 figures, 57 caption choices, 5 partial cuts. No adoption or writeback.")


if __name__ == "__main__":
    main()
