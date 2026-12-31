"""Check figure dependencies against the latest trial text. Never apply the alternatives."""
import argparse
from collections import Counter, defaultdict

from check_candidates import assess
from check_claim_notes import followup
from check_paired import paired
from check_supplement import ROOT, Review, read, require, table, tokens
from trial_catalog import revise

HERE = ROOT / "review/figures"
SVG = {"94", "96", "98", "106", "107"}


def trial():
    x = Review()
    _, first = followup(x)
    _, extra = assess(x, first)
    last, live, _ = paired(x, first, extra)
    further, live = revise(x, extra, live)
    result = x.preview | {k: row[1] for k, row in (first | extra | last | further).items()}
    require(len(result) == 289 and result.keys() == live.keys(), "trial scope")
    return x.lines, result, live


def examine():
    lines, changed, live = trial()
    current = {k: changed.get(k, r["原文合行"]) for k, r in lines.items()}
    plates = table(HERE / "plates.csv", "图号")
    rights = table(HERE / "rights.csv", "figure")
    uses = table(HERE / "uses.csv", "图号")
    edits = table(HERE / "dependencies.csv", "备选号")
    require(list(plates) == list(uses) == ["封面", *rights] and len(uses) == 110, "figure order")
    notices = defaultdict(list)
    for r in read(HERE / "components.csv"):
        if "事先书面许可" in r["查验方向"]:
            notices[r["图号"]].append(r["分项"])
    require(len(notices) == 9 and sum(map(len, notices.values())) == 14, "notices")
    inner = defaultdict(list)
    for k, r in lines.items():
        if r["类型"] == "图内文字":
            inner[r["PDF页"]].append(k)
    require(len(inner) == 5 and sum(map(len, inner.values())) == 46, "SVG text")
    require({plates[f]["PDF页"] for f in SVG} == inner.keys(), "SVG pages")

    refs, proposals, suppressed = set(), set(), set()
    for f, row in uses.items():
        plate = plates[f]
        cap, credit, page = row["图注定位"], row["图源定位"], row["PDF页"]
        for field in ("批次", "图号", "PDF页", "图注定位", "文件编号"):
            require(row[field] == plate[field], (f, field))
        rr = rights["07" if f == "封面" else f]
        require(row["文件编号"] == rr["archive_file_id"] and row["图库号"] == rr["image_id"], f)
        require(lines[cap]["PDF页"] == page and cap not in suppressed, f)
        if f == "封面":
            require(not credit and lines[cap]["类型"] == "封面目录", f)
        else:
            require((cap, credit) == (rr["caption_loc"], rr["credit_loc"]), f)
            for k, tag in ((cap, "图注"), (credit, "图源")):
                require((lines[k]["图号"], lines[k]["类型"]) == (f, tag), k)
            suppressed.add(credit)
        suppressed.add(cap)
        labels = tokens(row["图内文字"])
        require(labels == (inner[page] if f in SVG else []), f)
        suppressed.update(labels)
        role = "稿内示意" if f in SVG else ("原稿重绘" if "重绘" in rr["recorded_rights"] else "图像或页面")
        require(row["类别"] == role and tokens(row["另核书面许可分项"]) == notices.get(f, []), f)
        require(row["出版状态"] == "未放行" and not rr["permission_document"], f)
        links = tokens(row["连读定位"])
        require(links and all(k in lines and lines[k]["类型"] in
                              {"正文", "辨认限制", "表行", "小节", "封面目录"} for k in links), f)
        refs.update(links)
        expected = [c for k in [cap, *labels, *links] for c in live.get(k, [])]
        require(tokens(row["关联试读号"]) == expected, f)
        proposals.update(expected)
        for field in ("撤图后保留的内容", "核对要点"):
            require(row[field].strip().endswith("。"), (f, field))
    require(Counter(r["类别"] for r in uses.values()) ==
            {"图像或页面": 79, "原稿重绘": 26, "稿内示意": 5}, "uses")
    require((len(refs), len(proposals), len(suppressed)) == (166, 83, 265), "references")
    require(suppressed & refs == {uses["封面"]["图注定位"]}, "caption in prose links")

    affected, proposals_by_figure, variant = set(), defaultdict(list), {}
    for i, (name, alt) in enumerate(edits.items(), 1):
        k, old, new = alt["定位ID"], alt["试读片段"], alt["撤图后可改作"]
        require(name == f"ALT-{i:03d}" and k not in affected and k not in suppressed, name)
        affected.add(k)
        group = tokens(alt["涉及图号"])
        require(group and all(k in tokens(uses[f]["连读定位"]) for f in group), name)
        for f in group:
            proposals_by_figure[f].append(name)
        require(alt["状态"] == "撤图备选，未采用" and tokens(alt["试读号"]) == live.get(k, []), name)
        require(old and new and old != new and current[k].count(old) == 1, name)
        variant[k] = current[k].replace(old, new, 1)
    for f, row in uses.items():
        require(tokens(row["撤图备选号"]) == proposals_by_figure.get(f, []), f)
    require((len(variant), len(proposals_by_figure), len(affected & live.keys())) == (43, 53, 11),
            "alternatives")
    # These two references belong to true text tables. The patent uses its own figure numbers.
    for k, fragment in (("B2-P007-L006", "下表"), ("B2-P107-L006", "下表")):
        require(k not in suppressed | affected and fragment in current[k], k)
    require("图2是该页图1" in variant["B2-P029-L004"], "patent")
    require(all(text not in variant["B2-P048-L009"] for text in ("图47", "图48")), "70 vs 80")
    require("800毫米" in variant["B2-P044-L006"] and "两栏" not in variant["B2-P044-L006"], "TS cell")
    return uses, edits, current, variant


def main(key):
    uses, edits, current, variant = examine()
    if key:
        f = key.zfill(2)
        if f not in uses:
            raise SystemExit("Use 封面 or 1 to 109.")
        r = uses[f]
        print(f, r["图注定位"], current[r["图注定位"]])
        print(r["撤图后保留的内容"], r["核对要点"])
        for name in tokens(r["撤图备选号"]):
            loc = edits[name]["定位ID"]
            print(name, loc, "涉及", edits[name]["涉及图号"])
            print("试读", current[loc])
            print("备选", variant[loc])
    print("PASS 110 uses, 166 linked locations, 46 SVG labels, 43 alternatives for 53 figures. No clearance.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", metavar="FIGURE", help="print conditional text for a figure")
    main(parser.parse_args().show)
