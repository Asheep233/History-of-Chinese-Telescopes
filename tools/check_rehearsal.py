"""Rehearse active proposals and their reversal on S00 strings in memory only."""
import argparse
import re
from collections import Counter
from dataclasses import dataclass
from itertools import permutations
from math import atan, degrees, hypot

from trial_catalog import revise
from check_candidates import assess
from check_claim_notes import followup
from check_paired import paired
from check_supplement import IND, SCREEN, Review, require, table, tokens
from check_withdrawals import alternatives, simulate
from check_uses import HERE


def location(page, index):
    return f"B2-P{page:03}-L{index:03}"


P1 = {
    location(17, 3): ("0109", ["SC-007"]),
    location(41, 8): ("0141", ["OPT-002"]),
    location(80, 10): ("0022 0143", ["SC-044"]),
    location(92, 14): ("0052 0127", ["SC-080", "SER-001"]),
    location(93, 8): ("0053", ["SC-081", "SER-005"]),
    location(95, 2): ("0129", ["SC-085"]),
}
RELATED = {location(95, 1): "SC-084", location(115, 4): "SC-117",
           location(93, 1): "SER-002", location(93, 5): "SER-003", location(93, 7): "SER-004",
           location(114, 3): "SER-006", location(137, 19): "SER-007"}


@dataclass(frozen=True)
class Span:
    code: str
    start: int
    old: str
    new: str

    @property
    def end(self):
        return self.start + len(self.old)


def layers(x):
    _, first = followup(x)
    _, second = assess(x, first)
    third, live, _ = paired(x, first, second)
    fourth, live = revise(x, second, live)
    later = first | second | third | fourth
    final = x.preview | {k: text for k, (_, text) in later.items()}
    spans = {}
    active = [code for codes in live.values() for code in codes]
    require(len(final) == 289 and final.keys() == live.keys(), "trial coverage")
    require(len(active) == len(set(active)) == 328 and
            not (set(active) & (x.next.keys() | x.retired.keys() | {"SC-041", "XH-006", "SC-019", "SC-049"})), "inactive codes")
    for k, codes in live.items():
        raw = x.lines[k]["原文合行"]
        selected = []
        for code in codes:
            if code.startswith("ROW-"):
                ins = x.inserts[k]
                require(code == ins["提案号"] and ins["相对位置"] == "之前", code)
                selected.append(Span(code, 0, "", ins["提议新增行"] + "↵"))
                continue
            if code in x.all:
                c = x.all[code]
                require(c.loc == k, code)
                old, new = c.old, c.new
            else:
                row = later[k][0]
                require((row["提案号"], row["定位ID"]) == (code, k), code)
                old, new = row["原片段"], row["提议文字"]
            require(raw.count(old) == 1 and new and old != new, code)
            selected.append(Span(code, raw.index(old), old, new))
        require(all(a.end <= b.start for a, b in zip(selected, selected[1:])), (k, "overlap"))
        spans[k] = selected
    return spans, final


def replay(raw, spans, order):
    """Shift each original offset only by already-applied changes to its left."""
    current, done = raw, []
    for pos in order:
        op = spans[pos]
        offset = op.start + sum(len(s.new) - len(s.old) for i, _, s in done if i < pos)
        require(current.startswith(op.old, offset), ("source mismatch", op.code))
        current = current[:offset] + op.new + current[offset + len(op.old):]
        done.append((pos, offset, op))
    restored = current
    for _, offset, op in reversed(done):
        require(restored.startswith(op.new, offset), ("reverse mismatch", op.code))
        restored = restored[:offset] + op.old + restored[offset + len(op.new):]
    require(restored == raw, ("not reversible", order))
    return current


def normalize(k, display, raw, sparse):
    # Reader decorations are not S00 punctuation. Keep literal full-width bars in cells.
    result = display.replace(" │ ", "｜").replace("〔空〕", "").replace("\n", "↵")
    if k in sparse:
        cells = result.split("｜")
        cols = sparse[k]
        require(len(cells) == 7 and cells[2] == "" and cells[4:] == [""] * 3 and
                cells[:2] == [cols["一"], cols["二"]] and
                raw == "｜".join([*cells[:2], cols["四"]]), k)
        result = "｜".join([*cells[:2], cells[3]])
    return result


def exhaust(x, spans, final):
    exceptions = table(SCREEN / "pdf-columns.csv", "定位ID")
    sparse = {k: exceptions[k] for k, edits in spans.items() if k in exceptions and
              any(op.code.startswith("FH-") for op in edits)}
    require(set(sparse) == {location(133, n) for n in (4, 6, 12, 15)}, "restored blank cells")
    require(Counter(len(s) for s in spans.values()) == {1: 259, 2: 23, 3: 5, 4: 2}, "group sizes")
    tries = full = states = 0
    for k, ops in spans.items():
        raw = x.lines[k]["原文合行"]
        seen = {}
        for size in range(len(ops) + 1):
            for order in permutations(range(len(ops)), size):
                result = replay(raw, ops, order)
                key = tuple(sorted(order))
                require(seen.setdefault(key, result) == result, (k, order))
                tries += 1
                if size == len(ops):
                    full += 1
                    require(result == normalize(k, final[k], raw, sparse), (k, "trial difference"))
        require(len(seen) == 2 ** len(ops), k)
        states += len(seen)
    require((states, tries, full) == (682, 843, 383), (states, tries, full))
    return states, tries, full


def number_checks():
    # Nominal focal lengths, not shared mechanical reference planes.
    require((round(900 / 3.5), 900 / 6) == (257, 150), "DS-Pro powers")
    f = (655, 770)
    require(f[1] - f[0] == 115 and [v / 10 for v in f] == [65.5, 77] and
            [round(degrees(2 * atan(13.5 / v)), 2) for v in f] == [2.36, 2.01], "110 pair")
    require(round(700 * 23e-6 * (-10) * 1000, 9) == -161, "tube only")
    angles = [degrees(1.22 * 550e-6 / d) * 3600 for d in (155, 100)]
    require([round(v, 3) for v in angles] == [0.893, 1.384], "Rayleigh")
    require(round(17.1 - 13.25, 2) == 3.85 and round(11.8 + 2.6 + .4, 1) == 14.8, "load examples")
    primary, reduced = 180 * 7, 180 * 7 * .8
    require(primary == 1260 and reduced == 1008 and reduced / 180 == 5.6 and
            hypot(44, 33) == 2 * 27.5 == 55, "180 with reducer")
    require(round(1.22 * .5461 * 5.6, 3) == 3.731, "Airy radius, conditional")
    require([round(atan(d / (2 * reduced)) / atan(d / (2 * primary)), 5)
             for d in (44, 33)] == [1.24993, 1.24996], "angular field ratios")
    # Six published fields. Do not treat each repeated row as another measurement.
    comparison = (IND / "SkyRover.md").read_text(encoding="utf8")
    rows = [line.strip("| ").split(" | ") for line in comparison.splitlines()
            if line.startswith("| ") and line.count("|") == 8 and line[2].isdigit()]
    require(len(rows) == 6, "spot diagram")
    require([float(r[2]) for r in rows] == [0, 8.3, 13.8, 19.4, 23.4, 27.5], "image heights")
    require(all(float(r[i]) == float(r[i+1]) for r in rows for i in (1, 3, 5)), "printed radius pairs")
    require(rows[-1][4] == "3.249" and rows[-1][6] == "8.131", "outer radii")


def priorities(x, spans, final):
    require({r["定位ID"] for r in x.discuss.values() if r["原等级"] == "P1"} == P1.keys(), "priority list")
    codes = {}
    for k, (ids, actions) in P1.items():
        require([op.code for op in spans[k]] == actions, k)
        for n in ids.split():
            key = "REV-" + n
            q = x.discuss[key]
            require(q["定位ID"] == k and q["原等级"] == "P1" and x.old[k][-1][key] == "同意", key)
            require((q["专业裁定"], q["编辑验收"], q["本次写回"], q["正文回归"]) ==
                    ("待派", "未决", "无", "未做"), key)
            codes[key] = q["问题意见"]
    require(Counter(codes.values()) == {"同意": 4, "保留": 4}, "first assessments")
    require(x.next["SC-016"] == "OPT-002" and x.status["SC-016"] == "退回", "superseded pairing")
    require(len(x.cross.keys() & P1.keys()) == 4, "cross-group P1")
    for k, code in RELATED.items():
        require([op.code for op in spans[k]] == [code], k)
    a, b = location(92, 14), location(93, 1)
    require(list(x.lines).index(b) == list(x.lines).index(a)+1 and final[a].endswith("Planetary。") and
            final[b].startswith("2023年3月1日") and "450毫米Losmandy" in final[a] and
            "Vixen标准鸠尾板" in final[a] and "102ED APO Planetary" in final[location(137, 19)], a)
    require("合焦时的艾里斑" in final[location(17, 3)] and
            final[location(41, 8)].index("655") < final[location(41, 8)].index("770") and
            "长度缩短 161 μm" in final[location(80, 10)] and
            "向内调焦" in final[location(93, 8)] and "视频简介" in final[location(93, 8)],
            "paragraph limits")
    require(all("27.5" in final[k] and "0.8" in final[k]
                for k in (location(95, 1), location(115, 4))), "configuration")
    return codes


def cuts(x, final):
    uses = table(HERE / "uses.csv", "图号")
    current = {k: final.get(k, row["原文合行"]) for k, row in x.lines.items()}
    plans = alternatives(table(HERE / "dependencies.csv", "备选号"), current)
    groups = {"15": ["ALT-005"], "32": ["ALT-015"], "95": ["ALT-040", "ALT-041"]}
    require({f for f, u in uses.items() if P1.keys() & set(tokens(u["连读定位"]))} ==
            groups.keys(), "P1 plates")
    for mask in range(8):
        removed = {f for i, f in enumerate(groups) if mask & (1 << i)}
        hide, edits = simulate(uses, plans, removed)
        changed = {plans[key]["loc"] for f in removed for key in groups[f]}
        require(set(edits) == changed and not hide & P1.keys(), (mask, "body coverage"))
        require((location(95, 1) in hide) == ("95" in removed), (mask, "caption 95"))
        require(set(edits) & P1.keys() == ({location(95, 2)} if "95" in removed else set()), mask)
        if "95" in removed:
            text = edits[location(95, 2)]
            require(all(s in text for s in ("0.8", "27.5", "55", "44×33", "照度")) and
                    "单凭公告里的点列图" in edits[location(95, 3)], mask)
        if "32" in removed:
            require("655" in edits[location(49, 7)] and "770" in edits[location(49, 7)], mask)
    return plans


def page_turn(x, final, plans):
    """Test the link between 41.8 and 42.1 even when figures 31 and 32 move."""
    pattern = re.compile(r"单占一页|[这上下前后跨整同本对另隔][一两几半]?页|翻页|[上下]半页|另起一页")
    original = {k: r["原文合行"] for k, r in x.lines.items() if k <= location(141, 999)}
    current = {k: final.get(k, s) for k, s in original.items()}
    require(len(original) == 1601, "pre-bibliography selection")
    before, after = ({k for k, text in layer.items() if pattern.search(text)}
                     for layer in (original, current))
    shared = {location(p, n) for p, n in ((23, 4), (25, 7), (42, 1), (121, 25), (125, 22))}
    require(before == shared | {location(46, 5), location(114, 3)}
            and after == shared | {location(92, 14)}, "page mentions")
    uses = table(HERE / "uses.csv", "图号")
    prev, curr = location(41, 8), location(42, 1)
    require(list(current).index(prev) + 1 == list(current).index(curr), "reading order")
    require(current[curr].startswith("为什么这道简单的减法值得单占一页？因为Orion名下也有110。"), curr)
    require("相差115毫米" in current[prev] and "Megrez 110" in current[prev] and "天虎110ED" in current[prev], prev)
    for removed in (set(), {"31"}, {"32"}, {"31", "32"}):
        hidden, changed = simulate(uses, plans, removed)
        require(not {prev, curr} & (hidden | changed.keys()), removed)
        require((location(41, 5) in changed) == ("31" in removed), removed)
        require((location(49, 7) in changed) == ("32" in removed), removed)
        if "31" in removed:
            require("第36帖" in changed[location(41, 5)], removed)
        if "32" in removed:
            require("差115毫米" in changed[location(49, 7)], removed)
    print("PASS 1601 locations, 8 page-reference candidates, 4 figure combinations at pp. 41-42.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", help="one S00 location or REV number, for example REV-0143")
    args = parser.parse_args()
    x = Review()
    spans, final = layers(x)
    states, tries, full = exhaust(x, spans, final)
    number_checks()
    codes = priorities(x, spans, final)
    plans = cuts(x, final)
    page_turn(x, final, plans)
    if args.show:
        key = args.show.upper()
        loc = x.discuss[key]["定位ID"] if key in x.discuss else key
        if loc not in spans:
            parser.error("choose a trial location or its REV number")
        ops = spans[loc]
        print(loc, " ".join(op.code for op in ops))
        for code, issue in x.discuss.items():
            if issue["定位ID"] == loc:
                print(code, issue["原等级"], "初次", issue["问题意见"], "逐段", x.old[loc][-1][code])
        print("原文", x.lines[loc]["原文合行"])
        for op in ops:
            print(op.code, f"[{op.start},{op.end})", "插在本行之前" if not op.old else "原文字符区间")
        print("试读", final[loc])
        for code, p in plans.items():
            if p["loc"] == loc:
                print(code, "涉及图号全部撤下时", p["before"] + p["all"] + p["after"])
        print("仅检查试读。未裁定、未写回，未做写回后回归。")
    print(f"PASS 289 locations, 328 proposals, {states} subsets, {tries} round trips, {full} full orders.")
    print(f"PASS {len(codes)} P1 issues, {len(P1)} passages, {len(RELATED)} linked locations, 8 figure choices.")


if __name__ == "__main__":
    main()
