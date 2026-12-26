"""Join the original reviews with suggested revisions without writing to the book.

--show accepts an S00 location, an issue ID or an old/new proposal. --emit
prints the reproducible conflict index (UTF-8 CSV) instead of comparing it.
"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from io import StringIO
import re
import sys

from check_annex import shape
from check_bibliography import ROOT, S00, read, require
from check_changes import preview
from check_passages import DEC, IND, reviews

SCREEN = ROOT / "review/screening"
CASES = ROOT / "research/cases"
INDEX = DEC / "conflicts.csv"
SPECIAL = "B2-P133-L003"
MATERIAL = "B2-P131-L009"
FIELDS = ("定位ID", "章序", "类型", "逐段来源", "问题及逐段意见", "提案及逐段意见",
          "依序试读", "替代", "撤回", "同段关系", "分栏检查", "B与D保留或退回", "证据限制",
          "候选号", "跨组", "编辑验收", "写回", "回归")
BASE = ((DEC / "science-changes.csv", 135), (DEC / "history-changes.csv", 42),
        (SCREEN / "history-extra.csv", 24), (SCREEN / "price-changes.csv", 34))
LATER = ((SCREEN / "history-updates.csv", 49), (SCREEN / "science-extra.csv", 36))


def table(path, field):
    data = read(path)
    keyed = {r[field]: r for r in data}
    require(len(data) == len(keyed), path)
    return keyed


def tokens(s):
    if not s:
        return []
    fields = s.split("|")
    require(all(f and f == f.strip() for f in fields) and len(set(fields)) == len(fields), s)
    return fields


def evidence():
    # These are source keys, not independent votes. Several aliases may lead
    # to the same page. Keep their namespaces, dates and limitations intact.
    catalog = set()
    for path, field in (
            (SCREEN / "price-sources.csv", "键"),
            (CASES / "M01-395.csv", "证据键"), (CASES / "APM-sources.csv", "证据键"),
            (CASES / "H01-ed80.csv", "source_id"), (CASES / "H02-editions.csv", "来源键"),
            (CASES / "L07-guides.csv", "来源键"), (IND / "D-claims.csv", "唯一编号"),
            (IND / "seven-first.csv", "分项键"), (IND / "visual-input.csv", "复核编号"),
            (IND / "catalog-input.csv", "复核编号"), (DEC / "queue.csv", "统一编号"),
            (ROOT / "research/editorial/F-9975883fea32.csv", "模块内键"),
            (ROOT / "research/editorial/F-101426e4f440.csv", "ID"),
            (ROOT / "research/images/F-27bb419bbcd6.csv", "文献号")):
        catalog.update(r[field] for r in read(path))
    for r in read(ROOT / "review/figures/plates.csv"):
        catalog.add("图" + r["图号"].lstrip("0"))
    for r in read(IND / "pass2-first.csv"):
        for key, url in zip(r["证据键"].split("｜"), r["对应来源"].split("｜"), strict=True):
            require(key and url, "pass2-first")
            catalog.add(key)
    for name in ("pass1.md", "pass2.md", "catalog-result.md", "catalog-lock.md"):
        text = (IND / name).read_text(encoding="utf8")
        catalog.update(re.findall(r"\[([A-Za-z0-9-]+)(?: [^\]]*)?\]\(https?://", text))
        if name == "pass1.md":
            catalog.update(re.findall(r"\| ((?:ED|P1)-[\w-]+) \|$", text, re.M))
    for path, keys in ((IND / "base02-first.md", ("D152", "A18")),
                       (CASES / "H01-issues.md", ("H01-JAN",)),
                       (SCREEN / "batches.md", ("CN711071",))):
        text = path.read_text(encoding="utf8")
        for key in keys:
            require(key in text, key)
            catalog.add(key)
    return catalog


@dataclass(frozen=True)
class Change:
    key: str
    loc: str
    old: str
    new: str
    supersedes: tuple
    evidence: str
    reason: str
    path: str


def proposals(lines):
    first, later = {}, {}
    sources = evidence()
    for parts, result in ((BASE, first), (LATER, later)):
        for path, count in parts:
            data = read(path)
            require(len(data) == count, path)
            for r in data:
                if "建议号" in r:
                    c = Change(r["建议号"], r["拟改定位ID"], r["原文片段"], r["建议片段"],
                               (), r["补充证据"], r["理由"], path.name)
                    require((r["编辑验收"], r["本次写回"], r["正文回归"]) == ("未决", "无", "未做"), c.key)
                else:
                    c = Change(r["提案号"], r["定位ID"], r["原片段"], r["提议文字"],
                               tuple(tokens(r["替代旧建议"])), r["依据键"], r["理由或反证"], path.name)
                    pending(r, c.key)
                require(c.key not in first and c.key not in later, c.key)
                require(c.old and c.new.strip() and c.new != c.old and c.evidence and c.reason
                        and lines[c.loc]["原文合行"].count(c.old) == 1, c.key)
                if parts is LATER:
                    missing = set(tokens(c.evidence)) - sources
                    require(not missing, (c.key, missing))
                else:
                    require(not c.supersedes, c.key)
                result[c.key] = c
    successor = {}
    for c in later.values():
        for key in c.supersedes:
            prev = first[key]
            require(prev.loc == c.loc and prev.old in c.old and key not in successor, (key, c.key))
            successor[key] = c.key
    require(len(successor) == 47, "replacement count")
    retired = table(SCREEN / "withdrawn.csv", "旧建议号")
    annex = table(SCREEN / "annex.csv", "定位ID")
    for key, r in retired.items():
        c = first[key]
        require(key not in successor and r["定位ID"] == c.loc
                and annex[c.loc]["对读键"] == r["核对依据"] and c.old == "NorthAmerica"
                and "North↵America" in lines[c.loc]["原始行序"], key)
    require(set(retired) == {"MW-011", "MW-012", "MW-013"}, "withdrawals")
    return first | later, successor, retired


def pending(r, key):
    require((r["编辑"], r["写回"], r["回归"]) == ("待编辑裁定", "未写回", "未回归"), key)



def proofread(lines, edits, inserts):
    """Rebuild row shapes from headers, retaining printed blanks and literal bars."""
    exceptions = table(SCREEN / "pdf-columns.csv", "定位ID")
    headers, display, notes = {}, {}, {}
    seen = set()
    cells = output = 0
    for loc, r in lines.items():
        raw = r["原文合行"]
        ops = edits.get(loc, [])
        if r["类型"] != "表行":
            require(loc not in inserts, loc)
            if ops:
                display[loc] = preview(raw, ops, loc, 5)
            continue
        header = headers.setdefault(r["表块"], loc)
        size = len(lines[header]["原文合行"].split("｜"))
        cells += size
        old = None
        if loc in exceptions:
            ex = exceptions[loc]
            require(header == ex["表头定位"], loc)
            old = [ex[c] for c in "一二三四五六七"[:size]]
            seen.add(loc)
        if loc == SPECIAL:
            # S00 omits all four blank cells. Anchor against the compact row
            # first, then use the actual seven columns for the layout check.
            require(old and "｜".join(x for x in old if x) == raw and len(ops) == 1, loc)
            a, b, replacement, key = ops[0]
            require((a, b, key) == (0, len(raw), "LAB-006"), loc)
            actual = "｜".join(old)
            merged = preview(actual, [(0, len(actual), replacement, key)], loc, 5)
        else:
            merged = preview(raw, ops, loc, 5) if ops else raw
        rows = []
        if loc in inserts:
            rows.append(inserts[loc]["提议新增行"].split("｜"))
        for line in merged.splitlines():
            if old is not None and not ops:
                parts = old
            elif old is not None and ex["栏界或空位"] == "保留栏内分隔符":
                # The literal bar terminates neither the table cell nor the row.
                date, entity, region, event, source = line.split("｜")
                parts = [date, entity, region + "｜" + event, source]
                require("｜".join(parts) == line and parts[2].startswith(region + "｜"), loc)
            else:
                parts = shape(loc, line).split("｜")
            if loc == MATERIAL:
                require(old and old[-1] == "" and old[:-1] == parts[:-1] and parts[-1], loc)
            rows.append(parts)
        require(all(len(v) == size for v in rows), ("table width", loc))
        output += sum(len(v) for v in rows)
        if ops or loc in inserts:
            display[loc] = "\n".join(" │ ".join(x or "〔空〕" for x in v) for v in rows)
            notes[loc] = f"{len(rows)}行×{size}栏" + ("，" + ex["栏界或空位"] if old else "")
    require(len(headers) == 43 and seen == exceptions.keys() and cells == 2705, "table coverage")
    # One split into two, three numeric rows under C020, two catalog insertions.
    require(output == cells + 3 + 3 * 7 + 3 + 6, ("new cell count", output))
    return display, notes


class Review:
    def __init__(self):
        self.lines = table(S00, "定位ID")
        self.all, self.next, self.retired = proposals(self.lines)
        self.by_key = {k: c.loc for k, c in self.all.items()}
        self.old = reviews()
        self.edits = defaultdict(list)
        self.keep = defaultdict(list)
        self.limits = defaultdict(list)
        self.candidates = defaultdict(list)
        self.cross = table(DEC / "cross-review.csv", "定位ID")
        self.discuss = table(DEC / "queue.csv", "统一编号")
        self.locations = table(DEC / "locations.csv", "定位ID")
        self.inserts = table(SCREEN / "insertions.csv", "定位ID")
        self.status = {}
        for loc, (_, _, _, judgments) in self.old.items():
            for key, result in judgments.items():
                require(self.by_key.setdefault(key, loc) == loc, key)
                if key in self.all:
                    self.status[key] = result
        require(len(self.status) == 201, "original proposals")
        for k, r in self.discuss.items():
            require(self.by_key[k] == r["定位ID"] and k in self.old[r["定位ID"]][-1], k)
        changed = Counter((state, k in self.next or k in self.retired) for k, state in self.status.items())
        require(changed == {("同意", False): 152, ("同意", True): 9,
                            ("保留", True): 32, ("退回", True): 8}, changed)
        for k, c in self.all.items():
            if k in self.next or k in self.retired:
                continue
            a = self.lines[c.loc]["原文合行"].index(c.old)
            self.edits[c.loc].append((a, a+len(c.old), c.new, k))
        require({loc: r["提案号"] for loc, r in self.inserts.items()} ==
                {"B2-P113-L005": "ROW-001", "B2-P137-L026": "ROW-002"}, "new row anchors")
        sources = evidence()
        for loc, r in self.inserts.items():
            key = r["提案号"]
            require(key not in self.by_key and r["相对位置"] == "之前", key)
            require(set(tokens(r["依据键"])) <= sources and r["依据键"] and r["理由或反证"]
                    and all(part.strip() for part in r["提议新增行"].split("｜")), key)
            pending(r, key)
            self.by_key[key] = loc
        for r in read(DEC / "bd-scope.csv"):
            if r["初次命题意见"] != "同意":
                self.keep[r["定位ID"]].append(r["命题ID"] + " " + r["初次命题意见"])
        for r in read(DEC / "evidence-gaps.csv"):
            for loc in tokens(r["定位ID"]):
                self.limits[loc].append(r["原证据编号"])
        for r in read(SCREEN / "candidates.csv"):
            for loc in tokens(r["关联定位"]):
                self.candidates[loc].append(r["候选号"])
        self.preview, self.shapes = proofread(self.lines, self.edits, self.inserts)
        self.withdrawn = {r["定位ID"]: k for k, r in self.retired.items()}
        self.in_scope = set(self.old) | self.preview.keys()
        require(self.old.keys() - self.preview.keys() == self.withdrawn.keys(), "unaccounted location")
        require({r["定位ID"] for r in self.discuss.values()} <= self.preview.keys(), "issue omitted")

    def active(self, loc):
        before = [self.inserts[loc]["提案号"]] if loc in self.inserts else []
        return before + [op[3] for op in sorted(self.edits.get(loc, []))]


    def disposition(self, loc):
        if loc in self.withdrawn:
            return "只撤回，原文不动"
        if loc not in self.preview:
            return "未列改句，查限制或原证据"
        if loc in self.inserts:
            return "另插一行，原行另改" if loc in self.edits else "另插一行，保留原行"
        if len(self.active(loc)) > 1:
            return "多条不重叠，按联读表复核"
        return "单条试读"

    def index(self):
        result = StringIO()
        out = csv.writer(result, lineterminator="\n")
        out.writerow(FIELDS)
        linked = table(DEC / "linked-edits.csv", "定位ID")
        require(len(linked) == 29 and set(linked) == {loc for loc in self.in_scope if len(self.active(loc)) > 1},
                "missing combined reading")
        scope = self.in_scope | self.keep.keys() | self.limits.keys() | self.candidates.keys() | self.cross.keys()
        require(len(scope) == 515 and self.locations.keys() == self.lines.keys(), "joined scope")
        for loc in sorted(scope):
            r = self.locations[loc]
            group, _, _, opinions = self.old.get(loc, ("", "", {}, {}))
            active = self.active(loc)
            if loc in linked:
                require(tokens(linked[loc]["顺序"]) == active and linked[loc]["联读要点"], loc)
            issues = [k + " " + val for k, val in opinions.items() if k not in self.all]
            proposals = [k + " " + val for k, val in opinions.items() if k in self.all]
            changes = [k + "→" + self.next[k] for k in self.next if self.by_key[k] == loc]
            item = [loc, r["章序"], r["类型"], group, "|".join(issues), "|".join(proposals),
                    "|".join(active), "|".join(changes), self.withdrawn.get(loc, ""),
                    self.disposition(loc), self.shapes.get(loc, ""), "|".join(self.keep.get(loc, [])),
                    "|".join(self.limits.get(loc, [])), "|".join(self.candidates.get(loc, [])),
                    self.cross.get(loc, {}).get("组", ""), "未决", "无", "未做"]
            require(len(item) == len(FIELDS), loc)
            out.writerow(item)
        return result.getvalue()

    def show(self, selection):
        loc = self.by_key.get(selection, selection)
        if loc not in self.lines:
            raise SystemExit("Unknown ID " + selection)
        print(loc, "·", self.disposition(loc))
        print("S00", self.lines[loc]["原文合行"])
        if loc in self.old:
            print("逐段", "，".join(k+" "+v for k, v in self.old[loc][-1].items()))
        for k, new in self.next.items():
            if self.by_key[k] == loc:
                print(k, "→", new)
        for k in self.active(loc):
            if k in self.all:
                c = self.all[k]
                print(k, c.evidence, c.reason)
            else:
                row = self.inserts[loc]
                print(k, row["依据键"], row["理由或反证"])
        if loc in self.withdrawn:
            print("撤回", self.retired[self.withdrawn[loc]]["撤回理由"])
        if loc in self.preview:
            print("试读（未写回）\n" + self.preview[loc])
        if loc in self.keep:
            print("另查命题", *self.keep[loc])
        if loc in self.limits:
            print("证据限制", *self.limits[loc])
        if loc in self.candidates:
            print("另查候选", *self.candidates[loc])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--show", metavar="ID")
    options.add_argument("--emit", action="store_true", help="print conflicts.csv as UTF-8")
    args = parser.parse_args()
    review = Review()
    data = review.index()
    if args.emit:
        sys.stdout.buffer.write(data.encode("utf8"))
        return
    require(INDEX.read_text(encoding="utf-8-sig") == data, "stale conflicts.csv")
    if args.show:
        review.show(args.show)
        return
    total = sum(map(len, review.edits.values()))
    require(total + len(review.next) + len(review.retired) == len(review.all), "proposal balance")
    require((total, len(review.inserts), len(review.preview)) == (270, 2, 235), "scope")
    print(f"PASS {len(review.all)} proposals, {len(review.next)} replacements, "
          f"{len(review.retired)} withdrawals, {total} active edits + {len(review.inserts)} insertions; "
          "43 table blocks, 515 tracked locations. No manuscript writes.")


if __name__ == "__main__":
    main()
