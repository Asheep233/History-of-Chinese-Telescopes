"""Join the 82 board batches with evidence and manual checks on draft-two locations."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
import re
from urllib.parse import urlsplit

from check_bibliography import ROOT, S00, SOURCE, read, require
from check_passages import IND, DEC, BOARD, board_items

SCR = ROOT / "review/screening"
CASES = ROOT / "research/cases"
PLATES = ROOT / "review/figures/plates.csv"
BATCH = re.compile(r"^- \[([ x])\] (CHECK-(C\d\d)-\d\d)　(B2-P\d+-L\d+) 至 (B2-P\d+-L\d+) · (\d+) 处")
LABELS = {94: "94", 101: "96", 103: "98", 113: "107"}
DOCS = {"年表", "附录三", "价格", "书目", "H01", "H02", "S00", "S-A", "S7-G",
        "L02", "CN711071", "TS102", "S7-C", "ED-AR", "AP-BIN", "AP-OTA", "IR-GAP", "ED-FN"}
# Explicit links between the two price tables on pp. 23–24 and pp. 129–130.
PRICES = {
    23: {i: "Q12" for i in range(6, 11)},
    24: {i: "Q13" for i in range(5, 11)},
    68: {9: "H01|Q21", 10: "Q36|Q21", 11: "Q37|Q21", 12: "Q38|Q21", 13: "Q39|Q21"},
    129: {5: "Q03|Q49", 6: "Q05", 7: "Q07", 8: "Q07", 9: "Q05", 10: "Q05",
          **{i: "Q08" for i in range(11, 15)}, 15: "Q04|Q05|Q06|Q47|Q48", 16: "Q09", 17: "Q10"},
    130: {2: "Q11", 3: "H01|Q21", 4: "H01|Q21", 5: "T01-26|Q24|E/7",
          **{i: "Q12" for i in range(6, 11)}, **{i: "Q13" for i in range(11, 18)}, 18: "Q14"},
}


def index(path, key="定位ID"):
    data = read(path)
    by_id = {r[key]: r for r in data}
    require(len(by_id) == len(data) and "" not in by_id, path)
    return by_id


def related():
    refs = defaultdict(list)
    for file, cols in (("visual-input", ["定位ID"]), ("catalog-input", ["正文定位", "附录定位"])):
        for r in read(IND / (file + ".csv")):
            for col in cols:
                for loc in r[col].split("|"):
                    if loc:
                        refs[loc].append(r["复核编号"])
    for r in read(SCR / "annex.csv"):
        refs[r["定位ID"]].append(r["索引键"])
    for r in read(SCR / "price-changes.csv"):
        refs[r["定位ID"]].append(r["提案号"])
    for r in read(DEC / "a-scope.csv"):
        for loc in r["定位ID"].split("|"):
            refs[loc].append(r["核对号"])
    for page, values in PRICES.items():
        for row, keys in values.items():
            refs[f"B2-P{page:03d}-L{row:03d}"].extend(keys.split("|"))
    return refs


def reference_keys(refs):
    known = DOCS.copy()
    for path, key in ((SOURCE, "模块内键"), (SCR / "price-sources.csv", "键"),
                      (CASES / "APM-sources.csv", "证据键"), (CASES / "M01-395.csv", "证据键"),
                      (DEC / "science-changes.csv", "建议号"),
                      (ROOT / "research/editorial/F-101426e4f440.csv", "ID")):
        known.update(r[key] for r in read(path))
    known.update("图" + r["图号"] for r in read(PLATES))
    known.update(k for ids in refs.values() for k in ids if not k.startswith(("Q", "E/", "T01-")))
    return known


def collect(verify):
    original = index(S00)
    positions = index(DEC / "locations.csv")
    old = board_items(check=True)
    eligible = {k: r for k, r in positions.items()
                if r["B命题数"] == r["D命题数"] == "0" and k not in old}
    require(len(positions) == len(original) == 2318 and len(eligible) == 1941, "partition")
    require(set(positions) == set(original), "different draft")
    batches = {}
    ownership = {}
    for line in BOARD.read_text(encoding="utf-8").splitlines():
        m = BATCH.match(line)
        if m:
            checked, key, chapter, start, end, n = m.groups()
            if verify:
                require(checked == "x" and "batches.csv#L" in line, key)
            ids = [k for k, r in eligible.items() if r["章序"] == chapter and start <= k <= end]
            require(key not in batches and 0 < len(ids) == int(n) <= 30, key)
            require(ids[0] == start and ids[-1] == end, key)
            require(not set(ids).intersection(ownership), key)
            batches[key] = ids
            ownership.update(dict.fromkeys(ids, key))
    require(len(batches) == 82 and ownership.keys() == eligible.keys(), "coverage")
    return original, eligible, batches


def prepare(original):
    heads = {}
    for loc, row in original.items():
        if row["类型"] == "表行":
            heads.setdefault(row["表块"], loc)
    bib = {}
    for r in read(SCR / "bibliography.csv"):
        for loc in (r["首定位"], r["续定位"]):
            if loc:
                require(loc not in bib, loc)
                bib[loc] = r["模块内键"]
    return set(heads.values()), bib


# Only these breaks are joined: endings were checked against the page flow.
# A formula on a line by itself need not be a continuation.
CONTINUED = (
    ("021-009", "022-001"), ("031-008", "032-001"),
    ("032-009", "032-010", "032-011", "032-012", "033-001"),
    ("039-002", "039-003"), ("061-010", "062-001"), ("063-007", "064-001"),
    ("066-002", "066-003"), ("066-005", "066-006"),
    ("066-010", "066-011", "067-001"), ("069-009", "069-010"),
)
LINKED = {"026-002": "026-003", "059-004": "059-005", "088-003": "088-004",
          "035-001": "034-012", "093-001": "092-014"}


def expand(short):
    return "B2-P" + short.replace("-", "-L")


def generate(verify=False):
    original, eligible, batches = collect(verify)
    headers, bib = prepare(original)
    plates = index(PLATES, "图号")
    caption = {r["图注定位"]: r["图号"] for r in plates.values()}
    prose = index(SCR / "prose.csv")
    headings = index(SCR / "headings.csv")
    params = index(SCR / "parameters.csv")
    limits = {k: f"K{i:02d}" for i, k in enumerate(
        (k for k, r in eligible.items() if r["类型"] == "辨认限制"), 1)}
    require(len(limits) == 18 and len(params) == 12 and len(headings) == 20, "supplements")
    require(prose.keys() == {k for k, r in eligible.items() if r["类型"] == "正文"}, "prose")
    require(headings.keys() <= eligible.keys() and params.keys() <= eligible.keys(), "supplement location")
    refs = related()
    known = reference_keys(refs)
    joined = {expand(t): expand(seq[0]) for seq in CONTINUED for t in seq[1:]}
    pointers = {expand(k): expand(v) for k, v in LINKED.items()}
    for seq in CONTINUED:
        for a, b in zip(seq, seq[1:]):
            require(original[expand(a)]["后项"] == expand(b), a)
    for loc, target in pointers.items():
        require(target not in eligible and target in (original[loc]["前项"], original[loc]["后项"]), loc)
    summary = [["批次", "首定位", "末定位", "总处数", "新增候选", "补充限制", "引已有专项",
                "无独立命题", "明细起行", "明细止行", "候选编号", "结果"]]
    out = [["批次", "定位ID", "类型", "原文开头", "处置", "候选号", "入口与依据", "核查重点"]]
    for batch, ids in batches.items():
        counts = Counter()
        added = []
        start = len(out) + 1
        for loc in ids:
            row = original[loc]
            kind, page = row["类型"], int(row["PDF页"])
            keys = list(refs[loc])
            action, note, candidate = "引已有专项", "", ""
            if kind == "正文":
                r = prose[loc]
                group = r["分类"]
                note = group + "。" + r["核查理由或条件"]
                if group in ("标题", "判断", "叙述"):
                    action = "引已有专项" if keys else "无独立命题"
                elif not keys:
                    action = "补充限制" if group == "方法" else "新增候选"
                if r["补查入口"]:
                    keys.extend(r["补查入口"].split("|"))
            elif kind == "图注":
                num = caption[loc]
                keys.append("图" + num)
                note = "图注对读，见逐图表及该图的署名记录"
            elif kind == "图源":
                num = row["图号"]
                require(num in plates, loc)
                keys.append("图" + num)
                note = "版权与链接查图号，公开网址不替代许可"
            elif kind == "图内文字":
                num = LABELS[page]
                require("SVG" in plates[num]["版面规格"], loc)
                keys.append("图" + num)
                note = {94: "同镜号区分波长、日期和仪器证据",
                        101: "角点像高按半对角线，同心是假定",
                        103: "分开两条摄影链的移动组与出口肩面",
                        113: "示意不作镜片数依据，分群另看 K138 与实图"}[page]
            elif kind == "文献条目":
                keys.extend(bib[loc].split("|"))
                note = "按首定位或续行查书目与实际 PDF 链接"
            elif kind == "辨认限制":
                keys.append(limits[loc])
                note = "按附录三同序组号保留辨认限制，不增同厂判断"
            elif kind == "表行":
                if loc in params:
                    r = params[loc]
                    note = r["候选命题与对照"] + r["未决与范围"]
                    action = "新增候选"
                    keys.extend([r["编号"], *r["依据"].split("|")])
                elif loc in headers:
                    keys.append(row["表块"])
                    action, note = "无独立命题", "表头或跨页重复头，保留单位与顺序"
                else:
                    require(keys, ("unmatched row", loc))
                    note = "引用表行专项，不重复立项"
            else:
                require(kind in {"标题", "小节", "封面目录"}, (loc, kind))
                if loc in headings:
                    action = "补充限制"
                    keys.extend(headings[loc]["补查入口"].split("|"))
                    note = headings[loc]["限定或联查"]
                else:
                    action, note = "无独立命题", "目录、结构标题或提问，随正文核"
                    keys.append("S00")
            keys = list(dict.fromkeys(keys))
            require(keys and all(k in known or k == row["表块"] or
                    (loc in params and k == params[loc]["编号"]) for k in keys), (loc, set(keys) - known))
            if loc in pointers:
                action = "引已有专项"
                note = "跨行连读 " + pointers[loc] + "。" + note
            if loc in joined:
                require(action == "新增候选", loc)
                action = "补充限制"
                candidate = "CAND-" + joined[loc][3:]
                note = "续行，接 " + joined[loc] + "，不另计。" + note
            if action == "新增候选":
                candidate = "CAND-" + loc[3:]
                added.append(candidate)
            counts[action] += 1
            out.append([batch, loc, kind, row["原文合行"][:52], action, candidate, "|".join(keys), note])
        require(sum(counts.values()) == len(ids), batch)
        summary.append([batch, ids[0], ids[-1], len(ids), *(counts[name] for name in summary[0][4:8]),
                        start, len(out), "|".join(added), "见逐项候选及入口" if added else "本批无新增"])
    grouped = {}
    for record in out[1:]:
        if record[5]:
            grouped.setdefault(record[5], []).append(record)
    proposals = [["候选号", "首批次", "关联定位", "分类", "原文连读", "依据与追查入口", "核查重点及条件"]]
    for candidate, group in grouped.items():
        first = group[0]
        require(first[4] == "新增候选" and all(r[4] == "补充限制" for r in group[1:]), candidate)
        tokens = dict.fromkeys(k for r in group for k in r[6].split("|"))
        require(set(tokens) - {"S00"}, candidate)
        locs = [r[1] for r in group]
        kind = prose[locs[0]]["分类"] if first[2] == "正文" else "规格表"
        proposals.append([candidate, first[0], "|".join(locs), kind,
                          " ".join(original[x]["原文合行"] for x in locs), "|".join(tokens), first[7]])
    require(len(proposals) - 1 == sum(r[4] for r in summary[1:]), "continuations")
    return summary, out, proposals


def encode(table):
    f = StringIO(newline="")
    csv.writer(f, lineterminator="\n").writerows(table)
    return f.getvalue()


class BuyerPost(HTMLParser):
    """Extract only the cited Usenet message, away from navigation and other posts."""
    def __init__(self):
        super().__init__()
        self.selected = False
        self.depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if tag == "section":
            self.selected = (info.get("data-doc-id") == "gAA_gSfQuV0J" and
                             info.get("data-author") == "RKBerta")
        if tag == "div" and self.selected and (self.depth or "ptW7te" in info.get("class", "").split()):
            self.depth += 1

    def handle_endtag(self, tag):
        if tag == "div" and self.depth:
            self.depth -= 1
        if tag == "section":
            self.selected = False

    def handle_data(self, data):
        if self.depth:
            self.parts.append(data)


def attribution(captures):
    rows = index(SCR / "attribution-sources.csv", "简号")
    notes = (SCR / "attribution.md").read_text(encoding="utf8")
    keys = {r["来源键"] for r in rows.values()}
    targets = [r for r in read(SCR / "index.csv") if r["处置"] == "无独立命题"
               and r["类型"] == "正文" and r["核查重点"].startswith("判断。")]
    require(len(targets) == 8 and len(rows) == 18 and all(
        set(r["入口与依据"].split("|")) <= keys for r in targets), "interpretive passages")
    require({k for k, r in rows.items() if not r["SHA256"]} == {"022", "AP15", "AP19", "SKP"},
            "uncaptured sources")
    sources = read(SOURCE)
    posts = []
    for key, r in rows.items():
        filename, digest = r["本地核对文件"], r["SHA256"]
        if r["存档号"]:
            archive = ROOT / "originals/research" / (r["存档号"] + ".pdf")
            require(r["存档号"] == "F-" + digest[:12] and sha256(archive.read_bytes()).hexdigest()
                    == digest and archive.name in notes, key)
        else:
            require(r["网址"] in notes, key)
        if r["来源键"] != "补入":
            url = urlsplit(r["网址"].split("/m/gAA_gSfQuV0J")[0])
            require(any((url.netloc, url.path, url.query) == urlsplit(x["原址"])[1:4]
                        for x in sources if x["模块内键"] == r["来源键"]), key)
        if not digest:
            require(not filename and not r["响应字节"], key)
            continue
        require(re.fullmatch(r"[0-9a-f]{64}", digest) and int(r["响应字节"]) > 0 and
                re.fullmatch(r"[A-Za-z0-9]+\.(pdf|html)", filename), key)
        if captures:
            raw = (captures / filename).read_bytes()
            require(len(raw) == int(r["响应字节"]) and sha256(raw).hexdigest() == digest, key)
            if key in ("RKB", "S08"):
                post = BuyerPost()
                post.feed(raw.decode("utf8"))
                post.close()
                posts.append(" ".join(" ".join(post.parts).split()))
    if captures:
        require(len(posts) == 2 and posts[0] == posts[1] and all(
            term in posts[0] for term in ("Skywatcher 150", "Synta", "Hands On Optics", "$200")),
            "buyer attribution")
        print("PASS 14 captured responses, including one buyer post reached in two ways.")


def main(view, captures=None):
    summary, entries, candidates = generate(verify=not view)
    tables = {"batches": summary, "index": entries, "candidates": candidates}
    if view:
        print(encode(tables[view]), end="")
        return
    for name, rows in tables.items():
        require((SCR / (name + ".csv")).read_text(encoding="utf-8") == encode(rows), name)
    attribution(captures)
    text = BOARD.read_text(encoding="utf-8")
    for i, row in enumerate(summary[1:], 2):
        match, = [line for line in text.splitlines() if line.startswith("- [x] " + row[0] + "　")]
        require(match.endswith(f"batches.csv#L{i})"), row[0])
    print(dict(Counter(r[4] for r in entries[1:])))
    print("PASS 82 batches, 1941 unique locations outside proposal review and the original B/D coverage.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", choices=("index", "batches", "candidates"))
    parser.add_argument("--captures", type=Path, help="optional local responses from attribution-sources.csv")
    args = parser.parse_args()
    main(args.emit, args.captures)
