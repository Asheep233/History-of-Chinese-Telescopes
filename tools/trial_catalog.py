"""Apply product evidence after the paired reviews without changing those reviews."""
from check_115 import revise as revise_115
from check_supplement import ROOT, SCREEN, pending, preview, read, require, tokens

TS70 = "B2-P048-L009"


def revise(x, previous, live):
    updates, active = revise_115(x, previous, live)
    row, = read(SCREEN / "TS-70.csv")
    key = row["提案号"]
    pending(row, key)
    old = tokens(row["替代旧建议"])
    require(row["定位ID"] == TS70 and key == "TSD-001" and TS70 not in updates
            and old == active[TS70] == ["SC-019"] and x.status[old[0]] == "同意", key)
    require(tokens(row["依据键"]) == ["图47", "图48", "TS70DIM"] and row["理由或反证"], key)
    source, text = row["原片段"], row["提议文字"]
    require(source == x.lines[TS70]["原文合行"] and "另查原件" in x.preview[TS70]
            and "另查原件" not in text and text.startswith(x.preview[TS70].split("。")[0] + "。"), key)
    require(all(term in text for term in ("TS另有", "305毫米", "遮光罩收回", "拉出后为390毫米",
                                          "天虎70ED的长度要另查")), key)
    note = (ROOT / "review/figures/ts70.md").read_text(encoding="utf8")
    require(all(t in note for t in (key, old[0], "T07-F0296", "T07-F0295", "调焦行程")), key)
    updates[TS70] = row, preview(source, [(0, len(source), text, key)], TS70, 5)
    require(all(key not in ids for ids in active.values()), key)
    active[TS70] = [key]
    return updates, active
