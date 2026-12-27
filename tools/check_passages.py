"""Join the 178 board locations to the frozen reviews. No manuscript edits."""
import argparse
from collections import Counter
from hashlib import sha256
import html
import re
from pathlib import Path

from check_bibliography import ROOT, S00, read, require

BOARD = ROOT / "tasks/BOARD.md"
DEC = ROOT / "review/decisions"
IND = ROOT / "review/independent"
OUT = DEC / "second-pass.md"
KEY = r"S\d\d-B2-P\d{3}-L\d{3}-\d{3}|REV-\d{4}|(?:SC|HI|MW|AP)-\d{3}"
ROW = re.compile(r"^- \[([x ])\] (B2-P\d{3}-L\d{3})　.*?　｜ (.+)$")
LOCKS = {
    "pass1-first.csv": "c718d3cbe0c51da8899f64f5ec36115e1f1c6e5700c1f4889c85a77cafec96fc",
    "pass2-first.csv": "04cd691d56cda53e85fa11d39e9c47ea7fda977e4f9330c883b4faa86db2c53a",
    "base02-first.md": "9ec363bc1846f857c495f228d772e280920dd08f49a8b432d8076c2baf4af7a3",
    "seven-first.csv": "a336770baf4d9422da3e5354ac8a7b1e730c338ed597374f0d37bac4f98c5182",
}
SOURCES = {
    "pass1": (61, "光机、玻璃与图表", "pass1.md"),
    "pass2": (87, "产品、论坛及其余段落", "pass2.md"),
    "base02": (23, "合同、附录与样镜", "base02.md"),
    "seven": (7, "先行重拆", "seven-comparison.md"),
}


def board_items(check=False):
    items = {}
    for line in BOARD.read_text(encoding="utf-8").splitlines():
        match = ROW.match(line)
        if not match:
            continue
        mark, loc, suffix = match.groups()
        if check:
            require(mark == "x" and suffix.endswith(f"second-pass.md#{loc.lower()})"), loc)
        require(loc not in items, loc)
        items[loc] = re.findall(KEY, suffix)
    require(len(items) == 178, "board locations")
    return items


def check_keys(items):
    assigned = [(key, loc) for loc, ids in items.items() for key in ids]
    require(len(assigned) == 357 == len(dict(assigned)), "distinct review keys")
    registered = {}
    for path, code, location, size in (
        (DEC / "queue.csv", "统一编号", "定位ID", 149),
        (DEC / "science-changes.csv", "建议号", "拟改定位ID", 135),
        (DEC / "history-changes.csv", "建议号", "拟改定位ID", 42),
        (ROOT / "review/screening/history-extra.csv", "提案号", "定位ID", 24),
    ):
        entries = read(path)
        require(len(entries) == size, path)
        for row in entries:
            require(row[code] not in registered, row[code])
            registered[row[code]] = row[location]
    comparison = (IND / "seven-comparison.md").read_text(encoding="utf-8")
    for key, loc in assigned:
        if key.startswith("S0"):
            require(loc in key and f"|{key}，" in comparison, key)
            registered[key] = loc
    require(registered == dict(assigned), "cross-reference or version mismatch")


def opinions(group, record, ids):
    # pass1 reports a location-level disposition. Multi-item rows name
    # their individual judgments in the evidence column.
    status = record["复核处置"]
    if group == "base02" or (group == "pass1" and len(ids) == 1):
        result = {k: status for k in ids}
    else:
        data = record["依据与边界"] if group == "pass1" else status
        result = {}
        for key in ids:
            choices = re.findall(re.escape(key) + r"\s*(同意|保留|退回)", data)
            require(len(choices) == 1, (key, choices))
            result[key] = choices[0]
    require(set(result.values()) <= {"同意", "保留", "退回"}, record["定位ID"])
    return result


def reviews(check=False):
    items = board_items(check)
    check_keys(items)
    sources = {r["定位ID"]: r for r in read(S00)}
    for name, digest in LOCKS.items():
        require(sha256((IND / name).read_bytes()).hexdigest() == digest, name)
    records = {}
    for group, (n, label, report) in SOURCES.items():
        path = (DEC if group == "seven" else IND) / (group + "-rows.csv")
        data = read(path)
        require(len(data) == n, path)
        if group != "base02":
            first = read(IND / (group + "-first.csv"))
            require(len(first) == (49 if group == "seven" else n), group)
            require({x["定位ID"] for x in first} == {x["定位ID"] for x in data}, group)
        for r in data:
            loc = r["定位ID"]
            require(all(r.values()) and loc not in records and loc in items, loc)
            require(r["PDF页"] == sources[loc]["PDF页"] == str(int(loc[4:7])), loc)
            ids = re.split("[|｜]", r["对照编号"])
            require(ids == items[loc], (loc, ids, items[loc]))
            records[loc] = (group, sources[loc]["原文合行"], r, opinions(group, r, ids))
    require(records.keys() == items.keys(), "passage coverage")
    return {loc: records[loc] for loc in items}


def quote(value):
    value = html.escape(value, quote=False)
    return re.sub(r"([\\*_\x60\[\]])", r"\\\1", value.replace("\n", " "))


def render(records):
    blocks = [
        "# 二稿逐段复核　178 处",
        "按[总表](../../tasks/BOARD.md#逐段复核)的顺序，先列优先六段。"
        "原文取自 [S00](../../research/science/F-bddb7fee13b6.csv) 的“原文合行”，保留抽取断词和栏界。"
        "印本以各段 PDF 为准。证据键在各组的初判及说明中解读。"
        "输入为 9c7c15d 的 149 条问题、201 条建议和 7 条重拆。勾选只登记意见已交，尚无编辑裁定。",
        "各组由未起草对应提案的同模型会话分别复读。先前接触同题、锁定时点及补读范围见各组说明。"
        "本表是对读结果的索引，不增加独立复核轮次。保留、退回针对具体编号。"
        "REV 问题成立可以与同段改句退回并存。新增修订另候复核。",
        "七处重拆由提交者按[逐项对照](../independent/seven-comparison.md)摘编为[七行索引](seven-rows.csv)。"
        "其中 REV 取[问题表](queue.csv)的问题意见，重拆号取核心判断并保留适用条件。"
        "P080-L004 两个 REV 保留而命题本身同意。两条错位原命题仍退回，不拿原段的另核替补。",
    ]
    for loc, (source, original, r, notes) in records.items():
        label, report = SOURCES[source][1:]
        table = ("" if source == "seven" else "../independent/") + source + "-rows.csv"
        outcome = " · ".join(f"{k} {v}" for k, v in notes.items())
        blocks += [
            f"### {loc}",
            f"[PDF 第 {r['PDF页']} 页](../../originals/draft-2.pdf#page={r['PDF页']}) · "
            f"[{label}](../independent/{report}) · [对读记录]({table})",
            "> " + quote(original),
            "**" + outcome + "**",
            quote(r["独立判断"]) + " " + quote(r["依据与边界"]),
            "**仍需留意**　" + quote(r["遗留问题"]),
        ]
        if loc == "B2-P048-L009":
            blocks.append("**2026-12-27 补查**　[TS 另存的侧视图](../figures/ts70.md)已找到。"
                          "305 mm 是 TS 70/420 遮光罩收回时的标称长度，拉出为 390 mm。"
                          "图 47、48 仍为另两张天虎照片。旧判保留，[TSD-001](../screening/TS-70.csv#L2) 待另审。")
        if loc == "B2-P081-L003":
            blocks.append("**2026-12-27 补查**　[两张调焦图](../calculations/Borg.md)已取回。"
                          "第二图红点可见温跨不足 30°C，原帖写超过 30°C。"
                          "旧判保留，[BFT-001](../calculations/Borg-trial.csv#L2) 待另审。")
        if loc == "B2-P080-L010":
            blocks.append("**S01-T-01**　[独立核算](../independent/T-review.md)及"
                          "[S7-F3 至 F5](../independent/seven-first.csv)。"
                          "以物镜端为参考，沿光路向探测器为正，设初始合焦。均温、自由伸缩的铝管长度变化为 "
                          "700 mm × 23 × 10⁻⁶ K⁻¹ × (−10 K) = −0.161 mm = −161 μm。"
                          "这是后端相对前端的位移。新增轴向离焦按 Δz焦点 − Δz感光面 取差，"
                          "二者用同一参考端、正向和时间区间。未给镜组温度和机械链时，不能指定整机调焦量。"
                          "另一算例升温 20 K，用不同玻璃，勿套用其结果。")
    return "\n\n".join(blocks) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", action="store_true", help="print the Markdown record to stdout")
    args = parser.parse_args()
    records = reviews(check=not args.emit)
    draft = render(records)
    if args.emit:
        print(draft, end="")
    else:
        require(OUT.read_text(encoding="utf-8") == draft, OUT)
        for group in ("REV", "SC", "HI", "MW", "AP", "S0"):
            counts = Counter(v for *_, notes in records.values()
                             for k, v in notes.items() if k.startswith(group))
            print(group, dict(counts))
        print("PASS 178 locations, 149 questions, 201 proposals, seven re-reads; editorial review pending.")
