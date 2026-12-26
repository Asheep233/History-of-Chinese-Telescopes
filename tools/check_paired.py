"""Join the 20 cross-group reservations to six proposed edits and their earlier versions."""
import argparse
from collections import Counter, defaultdict

from check_candidates import assess
from check_claim_notes import followup
from check_defocus import check as check_defocus
from check_supplement import DEC, ROOT, SCREEN, Review, pending, preview, read, require, table, tokens

SCIENCE = ("B2-P045-L005", "B2-P080-L004", "B2-P080-L006")
HISTORY = ("B2-P097-L003", "B2-P097-L004", "B2-P097-L005")
OPTS = {
    "DEF8": "https://www.telescope-optics.net/defocus1.htm",
    "CENTRE": "https://www.trioptics.com/applications/alignment-and-testing-of-optical-components/centration-measurement",
    "TEC140": "https://www.baader-planetarium.com/en/telescopes/tec/tec-apo-140-fluorit-apochromat.html",
}
SIGNATURES = {
    "908975": "askar-185mm-f7-first-impression-including-dpac-results",
    "954640": "askar-185mm-apo-refractor-5-startests-and-ronchi-test",
    "995563": "askar-203-f7-vs-askar-185-f7-vs-ap-178-f9",
}


def observations():
    rows = table(SCREEN / "askar-observations.csv", "复读键")
    old = {(r["模块内键"], r["原址"]) for r in read(ROOT / "research/editorial/F-9975883fea32.csv")}
    trace = defaultdict(list)
    for key, r in rows.items():
        k = r["定位ID"]
        trace[k].append(key)
        url = r["原址"]
        if key == "SAL":
            require(url == "https://www.binomania.it/recensione-askar-185/" and r["读取层级"] == "网页正文", key)
        else:
            tid, p = r["页面"].split("/")
            expected = f"https://www.cloudynights.com/forums/topic/{tid}-{SIGNATURES[tid]}/"
            if p != "1":
                expected += f"page/{p}/"
            require(url == expected and r["读取层级"] == "公开收录文字", key)
        if "/" in key:
            require((key, url) in old, key)
        require(k in HISTORY and all(r.values()) and r["核对日"] == "2026-12-27", key)
    require(len(rows) == 14 and len({r["原址"] for r in rows.values()}) == 10, "source count")
    require(rows["D/D52"]["原址"] == rows["A/N23"]["原址"] == rows["DEN"]["原址"], "same report")
    require(rows["DEN"]["页面"] == "954640/1" and rows["AS35"]["页面"] == "954640/2" and
            rows["ASQ7"]["页面"] == "995563/9" and rows["A/N25"]["页面"] == "995563/10",
            "thread pages")
    for key, phrases in (("DEN", ["23", "200 倍", "转引"]), ("AS35", ["35", "单程", "举例"]),
                         ("A/N18", ["621", "954640"]), ("D/D28", ["622", "安排"]),
                         ("A/N22", ["246", "AP155"]), ("ASQ7", ["略软"]), ("A/N25", ["同源"])):
        require(all(s in " ".join(rows[key].values()) for s in phrases), key)
    return trace


def paired(x, prior, extra):
    """Return late edits, ordered active IDs by location, and the 20 review notes."""
    traces = observations()
    note = (ROOT / "review/calculations/defocus.md").read_text(encoding="utf8")
    require(all(url in note for url in OPTS.values()), "science references")
    changes = {}
    active = {k: x.active(k) for k in x.preview}
    for group in (prior, extra):
        for k, (r, _) in group.items():
            require(k not in active, k)
            active[k] = [r["提案号"]]
    for file, prefix, keys in (("science", "XOP", SCIENCE), ("history", "XAS", HISTORY)):
        rows = read(SCREEN / ("paired-" + file + ".csv"))
        for i, (r, k) in enumerate(zip(rows, keys, strict=True), 1):
            code = f"{prefix}-{i:03}"
            expected = "SC-041" if code == "XOP-003" else ""
            pending(r, code)
            require((r["定位ID"], r["提案号"], r["替代旧建议"]) == (k, code, expected)
                    and r["理由或反证"] and k not in prior and k not in extra and k not in x.inserts, code)
            refs = tokens(r["依据键"])
            if k in HISTORY:
                require(refs == traces[k] and k not in x.in_scope, code)
            else:
                required = ("DEF8", "TEC140", "CENTRE")[i - 1]
                require(refs == ["B", "D", required] and x.active(k), code)
            source = x.lines[k]["原文合行"]
            old, new = r["原片段"], r["提议文字"]
            require(source.count(old) == 1 and new and new != old, code)
            offset = source.index(old)
            pieces = [item for item in x.edits.get(k, []) if item[3] != expected]
            if expected:
                require(x.active(k) == [expected] and old.startswith(x.all[expected].old) and not pieces, code)
            pieces.append((offset, offset + len(old), new, code))
            active[k] = [z[3] for z in sorted(pieces)]
            changes[k] = (r, preview(source, pieces, k, 5))
    flattened = [key for keys in active.values() for key in keys]
    require(len(active) == 285 and len(set(flattened)) == len(flattened) == 324 and
            "SC-041" not in flattened and len(active.keys() & x.cross.keys()) == 41, "preview")
    require(active[SCIENCE[0]] == ["SC-017", "XOP-001"] and
            active[SCIENCE[1]] == ["XOP-002", "SC-039", "SC-040"], "joined reading")
    for k, words in zip(SCIENCE + HISTORY, (
            ("试装", "波长数", "焦比"), ("楔角", "倾角", "空气层", "单边"),
            ("垂线", "重合", "斜"), ("2025年1月16日", "安排", "AP155"),
            ("621", "23楼", "自准直", "35楼", "单程", "200倍", "Salimbeni"),
            ("借出", "首夜", "视宁度尚好", "Questar", "稍软")), strict=True):
        require(all(w in changes[k][1] for w in words), k)
    require("denis0007dl" not in changes[HISTORY[2]][1] and
            changes[HISTORY[1]][1].count("五份") == 1, "duplicate report")

    notes = table(DEC / "cross-notes.csv", "定位ID")
    require(len(notes) == 20 and notes.keys() == x.cross.keys() & x.keep.keys(), "held locations")
    require(Counter(k.split(" ")[1] for loc in notes for k in x.keep[loc]) == {"保留": 27}, "reservations")
    for k, r in notes.items():
        require(tokens(r["原保留命题"]) == [s.split(" ")[0] for s in x.keep[k]], k)
        require(tokens(r["合读提案"]) == active.get(k, []), k)
        require(set(tokens(r["另查提案"])) <= set(flattened) - set(active.get(k, [])), k)
        require(r["补核意见"] and r["仍有限制"] and
                (r["S-C"], r["专业审定"], r["编辑验收"], r["写回"], r["回归"]) ==
                ("分派未定位", "待审", "未决", "无", "未做"), k)
    return changes, active, notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", help="S00 location, existing proposal or new proposal")
    args = parser.parse_args()
    check_defocus()
    x = Review()
    _, prior = followup(x)
    _, extra = assess(x, prior)
    changes, active, notes = paired(x, prior, extra)
    if not args.show:
        print("PASS 27 reservations in 20 passages, 14 source notes, Airy and defocus, "
              "285 previews. No editorial approval.")
        return
    refs = {code: k for k, keys in active.items() for code in keys}
    k = refs.get(args.show, x.by_key.get(args.show, args.show))
    if k not in changes and k not in notes:
        parser.error("no cross-note or related change for this selection")
    print(k, x.lines[k]["原文合行"])
    if k in notes:
        print(notes[k]["补核意见"], notes[k]["仍有限制"])
    words = {**x.preview, **{p: v for p, (_, v) in (prior | extra | changes).items()}}
    if k in active:
        print("试读（未写回）", *active[k], words[k])


if __name__ == "__main__":
    main()
