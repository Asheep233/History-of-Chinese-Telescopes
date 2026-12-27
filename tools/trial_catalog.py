"""Apply product evidence after the paired reviews without changing those reviews."""
from check_115 import revise as revise_115
from check_supplement import ROOT, SCREEN, pending, preview, read, require, tokens

TS70 = "B2-P048-L009"
BORG = "B2-P081-L003"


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

    row, = read(ROOT / "review/calculations/Borg-trial.csv")
    key = row["提案号"]
    pending(row, key)
    old, *other = active[BORG]
    require(key == "BFT-001" and row["定位ID"] == BORG and BORG not in updates
            and tokens(row["替代旧建议"]) == [old] == ["SC-049"]
            and x.status[old] == "同意" and other == ["SC-050", "SC-051"], key)
    raw = x.lines[BORG]["原文合行"]
    part, text = row["原片段"], row["提议文字"]
    require(raw.startswith(part) and part.endswith(x.all[old].old) and text.endswith(x.all[old].new)
            and "67点跨30°C以上" in part and "30°C" not in text and row["理由或反证"]
            and row["依据键"] == x.all[old].evidence, key)
    require(all(t in text for t in ("488毫米", "20组", "25.4°C", "换了调焦器", "1050毫米",
                                    "作者说，67组中有65组", "向内调焦", "遮光罩外", "第9帖")), key)
    edits = [(0, len(part), text, key)]
    for code in other:
        c = x.all[code]
        require(raw.count(c.old) == 1 and c.loc == BORG, code)
        begin = raw.index(c.old)
        edits.append((begin, begin + len(c.old), c.new, code))
    after = preview(raw, edits, BORG, 5)
    require(after == text + x.preview[BORG].split(x.all[old].new, 1)[1]
            and all(key not in ids for ids in active.values()), key)
    updates[BORG] = row, after
    active[BORG] = [key, *other]
    return updates, active
