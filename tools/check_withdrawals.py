"""Rehearse removing any set of complete figure placements. Does not edit the book."""
import argparse
from itertools import combinations
import re

from check_supplement import require, table, tokens
from check_uses import HERE, examine


def alternatives(edits, current):
    """Index by the removed figure, even though the CSV is phrased as the retained figure."""
    data = table(HERE / "partial.csv", "备选号")
    pairs = [k for k, r in edits.items() if "|" in r["涉及图号"]]
    require(list(data) == pairs and len(data) == 15, "paired anchors")
    plans = {}
    for name, edit in edits.items():
        loc, old = edit["定位ID"], edit["试读片段"]
        figs = tokens(edit["涉及图号"])
        require(len(figs) in (1, 2), name)
        start, end = current[loc].split(old)
        plan = dict(figs=figs, loc=loc, before=start, after=end, old=old,
                    all=edit["撤图后可改作"], single={}, why="", active=edit["试读号"])
        if name in data:
            row = data[name]
            require([row["前图"], row["后图"]] == figs and row["定位ID"] == loc and
                    row["状态"] == "局部撤图备选，未采用" and row["依据与限制"].endswith("。"), name)
            plan["why"] = row["依据与限制"]
            plan["single"] = {figs[0]: row["只留后图"], figs[1]: row["只留前图"]}
            for removed, text in plan["single"].items():
                require(text and text != old and "B2-" not in text and
                        not re.search(r"图\s*0*" + removed + r"(?!\d)", text), (removed, text))
        plans[name] = plan
    return plans


def choose(plan, removed):
    hits = removed.intersection(plan["figs"])
    if not hits:
        return None
    if len(hits) == len(plan["figs"]):
        phrase = plan["all"]
    else:
        phrase = plan["single"][next(iter(hits))]
    return plan["before"] + phrase + plan["after"]


def simulate(uses, plans, removed):
    require(removed <= uses.keys(), "unknown figure")
    suppress, edits = set(), {}
    for f in removed:
        u = uses[f]
        suppress.update(filter(None, [u["图注定位"], u["图源定位"], *tokens(u["图内文字"])]))
    for name, plan in plans.items():
        text = choose(plan, removed)
        if text is not None:
            loc = plan["loc"]
            require(loc not in edits and loc not in suppress, name)
            edits[loc] = text
    return suppress, edits


def checked():
    uses, edits, current, variant = examine()
    plans = alternatives(edits, current)
    # Exhaust each anchor's local states. Separate anchors must refer to separate locations.
    cases = 0
    for name, p in plans.items():
        figs = p["figs"]
        loc = p["loc"]
        for n in range(len(figs) + 1):
            for removed in combinations(figs, n):
                cases += 1
                result = choose(p, set(removed))
                if not removed:
                    require(result is None, name)
                else:
                    require(result and result != current[loc] and "。。" not in result and
                            "，，" not in result and "，。" not in result, (name, result))
                    if n == len(figs):
                        require(result == variant[loc], name)
                    else:
                        require(result != variant[loc], name)
    require(cases == 116 and len({p["loc"] for p in plans.values()}) == 43, cases)
    require(simulate(uses, plans, set()) == (set(), {}), "no change")
    marked, changed = simulate(uses, plans, set(uses))
    require(len(marked) == 265 and changed == variant, "all figures")
    require(simulate(uses, plans, {"封面"}) == ({"B2-P001-L003"}, {}), "separate cover")
    for f in uses:
        marked, changed = simulate(uses, plans, {f})
        require(set(changed) == {plans[p]["loc"] for p in tokens(uses[f]["撤图备选号"])}, f)
        require(uses[f]["图注定位"] in marked and
                all(u["图注定位"] not in marked for g, u in uses.items() if g != f), f)
    for f, good, bad in (("47", "白管配双抱箍", "金色"), ("48", "短安装脚", "双抱箍")):
        _, changes = simulate(uses, plans, {f})
        phrase = changes["B2-P048-L009"]
        require(good in phrase and bad not in phrase and "305毫米" in phrase, f)
    loc = "B2-P048-L009"
    for removed in (set(), {"47"}, {"48"}, {"47", "48"}):
        _, changes = simulate(uses, plans, removed)
        trial = changes.get(loc, current[loc])
        require(plans["ALT-021"]["active"] == "TSD-001" and trial.count("TS另有") == 1
                and trial.split("TS另有")[1] == current[loc].split("TS另有")[1]
                and all(s in trial for s in ("305毫米", "遮光罩收回", "拉出后为390毫米"))
                and "另查原件" not in trial, ("TS length", removed))
    _, mixed = simulate(uses, plans, {"35", "54", "87", "95"})
    require(len(mixed) == 6 and "1799美元" in mixed["B2-P044-L003"] and
            "Altair" in mixed["B2-P050-L006"] and "表中80ED" in mixed["B2-P086-L002"] and
            "50微米" in mixed["B2-P086-L002"], "mixed and cross-page")
    return uses, plans, current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--omit", nargs="+", metavar="FIG", help="for example: 47 54 87")
    args = parser.parse_args()
    uses, plans, current = checked()
    if args.omit:
        removed = {f.zfill(2) for f in args.omit}
        if not removed <= uses.keys():
            parser.error("choose 封面 or 1 to 109")
        suppress, edits = simulate(uses, plans, removed)
        print("模拟撤图", "、".join(f for f in uses if f in removed))
        print("需复看图注、图源或图内标注", len(suppress), "处。", " ".join(sorted(suppress)))
        for name, plan in plans.items():
            k = plan["loc"]
            if k in edits:
                print(name, k, "仍留", "、".join(f for f in plan["figs"] if f not in removed) or "无")
                print("试读", current[k])
                print("备选", edits[k])
        print("尚需核对图号、交叉引用和实际排版。备选未采用。")
    print("PASS 43 anchors, 116 local cases, 110 single omissions, full and mixed scenarios.")


if __name__ == "__main__":
    main()
