"""Rebuild the first three appendix crosswalks from the v1.2 and v1.3 tables.

No external queries or manuscript writes. --csv emits the index, --show previews
the table structure before any separate content proposals.
"""
import argparse
from collections import Counter, defaultdict
import csv
import sys

from check_bibliography import ROOT, S00, read, require


def table(path):
    return read(ROOT / "research" / (path.replace("/", "/F-") + ".csv"))


DATA = {r["定位ID"]: r["原文合行"] for r in read(S00) if r["类型"] == "表行"}
EVENTS = table("editorial/101426e4f440")
T05 = table("industry/01320bc443cc")
GROUPS = table("editorial/7c871b1569af")
INDEX = ROOT / "review/screening/annex.csv"
HEAD = "定位ID 索引键 底表数据行 T05数据行 对读键 结构建议 查证范围或限制".split()
# Locator offsets are one-based throughout. File rows exclude the CSV header.
GLUED = {"B2-P120-L016": "T01-08", "B2-P121-L010": "T04-E07", "B2-P124-L017": "T02-16"}
SHIFTED = "B2-P127-L006"
NAMES = [
    ("幸達科技", [3, 4], "登记与管理联系分列，不能只凭英文简称归并"),
    ("苏州信达", [5, 6, 8, 16], "T01-08、09、11 分列法人、商标申请与品牌回顾"),
    ("Celestron", [7, 14, 15], "T01-23 收购主体与供货历史分开"),
    ("昆明裕众", [17, 19], "光学与光学科技两个近名主体不合并"),
    ("云南天虎", [18, 19], "T02-16 成立年与品牌先前使用分列"),
    ("广州晶华", [29, 30, 31, 32, 60], "T03-E14 交易标的、集团品牌与供货年份分列"),
    ("博冠", [37, 38, 39, 40, 41], "T03-E17至23 国际贸易主体、子公司与外包方分列"),
    ("嘉兴锐星", [45, 46], "T04-E10 注册线索不能作为品牌首发日期"),
    ("Meade", [53, 57, 58, 61], "MW01、03、09 分厂、分品种、分财年"),
    ("Weidy Optical", [57, 58, 59, 65], "T05-E074、075 厦门提单未证台湾企业持股"),
    ("Nihon Seiko", [52], "T05-S002 与 AP01。按市场分商标，另有分包商"),
    ("HOYA", [71], "T05-E062、063 停产公告与后续型号维修分别定位"),
]


def compact(value):
    return "".join(value.split())


def section(start, end, header, n):
    rows = [(k, v) for k, v in DATA.items() if start <= int(k[4:7]) <= end]
    headers = [int(k[4:7]) for k, v in rows if v == header]
    require(headers == list(range(start, end + 1)), header)
    items = [(k, v) for k, v in rows if v != header]
    require(len(items) == n, header)
    return items


def verify_t05():
    events = {r["ID"]: r for r in EVENTS}
    require(len(events) == len(EVENTS) == 170 and len(T05) == 81, "event IDs")
    links = defaultdict(list)
    for n, r in enumerate(T05, 1):
        direct = f"T05-E{n:03d}"
        key = direct if direct in events else r["来源"].split("｜")[0]
        if n == 33:
            require(key == "S021 Manufacturing", n)
            key = "T05-E032"
        event = events[key]
        require((r["日期"], r["企业或品牌"]) == (event["事件日期"], event["主体"]), n)
        if key == direct:
            description = r["地区"] + "｜" + r["事件"] + " · " + r["制造关系"]
            scope = r["适用范围"] + "（原评级" + r["证据等级"] + "）"
            source = r["来源"] if n == 76 else "T05-" + r["来源"].replace(" S", " T05-S")
            if n == 32:
                description += "；旧约到期，新约接续"
            require(description == event["工序或事件"] and scope == event["可写结论"] and
                    r["相关产品"] == event["型号"] and source == event["来源键及原件位置"], n)
        elif n != 33:
            require(r["事件"] == event["工序或事件"] and r["适用范围"] == "转引原增量", n)
        else:
            require(r["事件"] == event["工序或事件"].split("；")[1].replace("，", ""), n)
        links[key].append(n)
    require(len(links) == 80 and links["T05-E032"] == [32, 33], "merged event")
    return links


def chronological():
    links = verify_t05()
    source = section(119, 125, "时间｜主体｜事项｜范围", 170)
    for i, ((k, line), event) in enumerate(zip(source, EVENTS, strict=True), 1):
        key = event["ID"]
        scope = event["可写结论"].replace("（原评级", "（资料等级")
        baseline = [event["事件日期"], event["主体"], event["工序或事件"], scope]
        why = "四栏可对"
        if k in GLUED:
            require(key == GLUED[k], k)
            baseline = [baseline[0], baseline[1] + baseline[2], baseline[3]]
            why = "主体与事项拆开，三栏还原四栏"
        elif key.startswith("T05-"):
            require(baseline[2].count("｜") == 1, key)
            why = "地区纳入事项，五段还原四栏"
        require(compact("｜".join(baseline)) == compact(line), (key, k))
        link = "、".join(map(str, links.get(key, [])))
        yield [k, key, str(i), link, event["来源键及原件位置"], why, event["未决及已查路径"]]


def enterprises():
    rel = table("editorial/5a15a602fda7")
    require(len(rel) == 70, "entity register")
    items = section(126, 126, "名称｜关联名称｜辨认要点", 12)
    for n, ((loc, line), (name, indices, warning)) in enumerate(zip(items, NAMES, strict=True), 1):
        require(line.split("｜")[0] == name and len(line.split("｜")) == 3, loc)
        data = [rel[j - 2] for j in indices]
        ids = "、".join(r["模块"] + "/" + r["组号"] for r in data)
        yield [loc, f"EN{n:02d}", "、".join(str(j - 1) for j in indices), "", ids, "三栏，人工关联", warning]


def count_names(r, prefix):
    names = r[prefix + "品牌"]
    listed = [] if names == "—" else names.split("、")
    require(len(set(listed)) == len(listed) == int(r[prefix + "数"]), r["组号"])
    return set(listed)


def products():
    ref = table("topics/2fc90f83c605")
    versions = table("topics/067de73b32e0")
    labels = table("chapters/c597807e00cf")
    images = table("images/253f32c79507")
    items = section(127, 128, "组别｜国内线索｜海外版本｜年代", 18)
    counts = Counter(r["案例号"] for r in versions)
    seen, affirmed, candidates = set(), 0, 0
    for i, ((loc, line), group, a, label, pic) in enumerate(
            zip(items, GROUPS, ref, labels, images, strict=True), 1):
        key = f"K{i:02d}"
        require(all(group[s] == a[s] for s in group), key)
        require(label["组号"] == pic["组"] == key and label["案例"] == group["案例"], key)
        raw = [group[j] for j in ("案例", "国内型号与制造线索", "海外品牌及型号", "记录年代")]
        require(raw == [pic[j] for j in ("原案例", "国内线索", "海外线索", "原案年代非图龄")], key)
        if loc == SHIFTED:
            require(compact(line.replace("Sky-｜Watcher", "Sky-Watcher")
                            .replace("未锁定Orion", "未锁定｜Orion")) == compact("｜".join(raw)), loc)
            status = "移回错位栏界，复原 Sky-Watcher"
        else:
            require(compact(line) == compact("｜".join(raw)), loc)
            status = "四栏可对" if line == "｜".join(raw) else "核对词间空格"
        if key == "K11":
            require(raw[-1] == "2019 套装" and label["记录年代"] == "2009、2013、2019", key)
        else:
            require(raw[-1] == label["记录年代"], key)
        yes, maybe = count_names(label, "已证"), count_names(label, "候选")
        require(not (yes & maybe), key)
        affirmed += len(yes)
        candidates += len(maybe)
        codes = pic["C子项"].split("、")
        require(all(code.startswith(key[1:]) and counts[code] == 1 for code in codes), key)
        seen.update(codes)
        note = f"旧表已证{len(yes)}、候选{len(maybe)}。{pic['仍缺或不可替用']}"
        yield [loc, key, str(i), "", pic["C子项"], status, note]
    require((len(seen), affirmed, candidates) == (27, 15, 26), "K groups")


def shape(loc, text):
    """Apply only the proposed boundary repair, after any content substitutions."""
    if loc in GLUED:
        event = next(r for r in EVENTS if r["ID"] == GLUED[loc])
        before = event["主体"] + event["工序或事件"]
        require(text.count(before) == 1, loc)
        return text.replace(before, event["主体"] + "｜" + event["工序或事件"])
    if loc == SHIFTED:
        require(text.count("Sky-｜Watcher") == text.count("未锁定Orion") == 1, loc)
        return text.replace("Sky-｜Watcher", "Sky-Watcher").replace("未锁定Orion", "未锁定｜Orion")
    if 119 <= int(loc[4:7]) <= 125 and loc in DATA and DATA[loc].count("｜") == 4:
        date, entity, area, action, scope = text.split("｜")
        return "｜".join([date, entity, area + " · " + action, scope])
    return text


def build():
    items = list(chronological()) + list(enterprises()) + list(products())
    require(len(items) == len({r[0] for r in items}) == 200, "index length")
    changes = 0
    for loc, key, *_ in items:
        before = DATA[loc]
        after = shape(loc, before)
        require(len(after.split("｜")) == (3 if key.startswith("EN") else 4), loc)
        changes += before != after
    require(changes == 49, "structural edits")
    return items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true")
    parser.add_argument("--show", help="S00 locator, event ID, EN01–12 or K01–18")
    args = parser.parse_args()
    items = build()
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows([HEAD] + items)
        return
    require(read(INDEX) == [dict(zip(HEAD, r, strict=True)) for r in items], "stale index")
    if args.show:
        (row,) = [r for r in items if args.show in r[:2]]
        loc = row[0]
        print(dict(zip(HEAD, row, strict=True)))
        print("S00", DATA[loc])
        print("结构预览", shape(loc, DATA[loc]))
    print("PASS 170 events, 81 T05 rows, 12 names, 18 groups, 49 proposed boundary repairs.")


if __name__ == "__main__":
    main()
