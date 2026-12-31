"""Reconcile claims still open after the first conflict index. Read-only."""
import argparse
from collections import Counter

from check_supplement import (DEC, IND, SCREEN, ROOT, Review, evidence,
                              pending, preview, read, require, table, tokens)

TOPICS = ROOT / "research/topics"
SERIES = ("78afe70059f0", "e900725e4fb4", "4e1f163a48b4")
EXTRA = "B2-P094-L003"


def sample_ids():
    original = {"D100-01": "SW100EDPro.htm", "D130-01": "TMB130F9.htm",
                "D110-02": "868125-", "D92-01": "868125-"}
    for f in SERIES:
        subset = [r for r in read(TOPICS / f"F-{f}.csv") if r["记录ID/报告"] in original]
        rows = {r["记录ID/报告"]: r for r in subset}
        require(len(subset) == len(rows) == 4, f)
        for k, path in original.items():
            require(path in rows[k]["原始网址"], (f, k))
        require(rows["D110-02"]["序列号"] == "013" and not rows["D92-01"]["序列号"]
                and rows["D92-01"]["日期"] == "2023-02-20", f)
    sample = table(TOPICS / "F-8401fe55075b.csv", "ID")
    require(sample["D110-02"]["序列号"] == "013" and sample["D110-01"]["序列号"] == "027"
            and "902175-" in sample["D110-02"]["URL"], "second 110")
    return set(original)


def extra_keys():
    keys = evidence() | sample_ids()
    for row in read(DEC / "bd-scope.csv"):
        keys.update(tokens(row["原证据编号"]))
    for k, file in (("DEN", "B-extra-lock"), ("JOE25", "B-extra-lock"),
                    ("XAPQ", "D-extra-lock"), ("JAPAN3", "visual-lock")):
        anchor = "|JAPAN3|" if k == "JAPAN3" else f"[{k}](https://"
        require(anchor in (IND / (file + ".md")).read_text(encoding="utf8"), k)
        keys.add(k)
    for code in ("C020", "C023"):
        require("T07-" + code in keys, code)
        keys.add(code)
    return keys


def apply_change(x, r, columns):
    """Apply one extra proposal to a new anchor. Keep empty cells in place."""
    k = r["定位ID"]
    key = r["提案号"]
    old, new = r["原片段"], r["提议文字"]
    pending(r, key)
    require(k not in x.in_scope and key not in x.by_key and not r["替代旧建议"]
            and old and new and new != old and r["理由或反证"] and r["依据键"], key)
    text = x.lines[k]["原文合行"]
    require(text.count(old) == 1, key)
    if k in columns:
        row = columns[k]
        require(row["表头定位"] == "B2-P133-L001" and row["四"] == old, k)
        parts = [row[t] for t in "一二三四五六七"]
        require("｜".join(v for v in parts if v) == text and not any(parts[4:]), k)
        text = "｜".join(parts)
    offset = text.index(old)
    display = preview(text, [(offset, offset + len(old), new, key)], k, 5)
    if k in columns:
        updated = display.split("｜")
        require(len(updated) == 7 and updated[3] == new and updated[:3] == parts[:3]
                and updated[4:] == parts[4:], k)
        display = " │ ".join(v or "〔空〕" for v in updated)
    return display


def followup(x):
    keys = extra_keys()
    notes = table(DEC / "claims-followup.csv", "定位ID")
    require(len(notes) == 39 and notes.keys() == x.keep.keys() - x.in_scope, "claim omissions")
    require(sum(len(x.keep[k]) for k in notes) == 79, "claim count")
    require(Counter(r["建议处理"] for r in notes.values()) ==
            {"沿用": 21, "限定": 2, "改写": 14, "更正复核": 2}, "disposition totals")
    for k, r in notes.items():
        require([item.split()[0] for item in x.keep[k]] == tokens(r["原命题号"])
                and r["对读键"] in keys and bool(r["提案号"]) == (r["建议处理"] == "改写")
                and r["补核依据与限度"], k)
        require((r["编辑验收"], r["写回"], r["回归"]) == ("未决", "无", "未做"), k)
    columns = table(SCREEN / "pdf-columns.csv", "定位ID")
    edits = {}
    for file, tag, size in (("claims-science", "FS", 7), ("claims-history", "FH", 8)):
        data = read(SCREEN / (file + ".csv"))
        require(len(data) == size, file)
        for i, r in enumerate(data, 1):
            k = r["定位ID"]
            key = r["提案号"]
            require(k not in edits and key == f"{tag}-{i:03d}" and set(tokens(r["依据键"])) <= keys, key)
            if k == EXTRA:
                require(key == "FS-007" and "中间那张" in r["原片段"], key)
            else:
                note = notes[k]
                require(note["提案号"] == key and note["对读键"] in tokens(r["依据键"]), k)
            edits[k] = r, apply_change(x, r, columns)
    require(edits.keys() == {k for k in notes if notes[k]["提案号"]} | {EXTRA}, "missing proposal")
    return notes, edits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", help="S00 location, proposal or claim")
    args = parser.parse_args()
    x = Review()
    notes, edits = followup(x)
    if not args.show:
        print("PASS 79 claims at 39 locations, 15 follow-up proposals including one linked caption reference.")
        return
    choices = {r["提案号"]: k for k, (r, _) in edits.items()}
    choices.update({item: k for k in notes for item in tokens(notes[k]["原命题号"])})
    k = choices.get(args.show, args.show)
    if k not in notes and k not in edits:
        raise SystemExit("Unknown follow-up " + k)
    print(k, x.lines[k]["原文合行"])
    if k in notes:
        print(*x.keep[k], notes[k]["建议处理"], notes[k]["补核依据与限度"])
    if k in edits:
        row, merged = edits[k]
        print(row["提案号"], row["依据键"], row["理由或反证"])
        print("试读（未写回）", merged)


if __name__ == "__main__":
    main()
