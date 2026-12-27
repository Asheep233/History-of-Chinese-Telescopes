"""Reconcile the four forum price readings with draft 2. No network requests."""
import argparse
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from check_bibliography import ROOT, S00, SOURCE, read, require
from check_prices import BASE, RAW, US
from pdf_layers import inspect

HERE = ROOT / "review/screening"
FILE = HERE / "FACT-04-forum-prices.csv"
FIELDS = ("原键 交叉键 定位ID 二稿主张或待核片段 楼层 回复编号 页面时间UTC 页面署名 对象 "
          "金额原序 金额性质 读到的内容 可信度与限制 建议 原楼 读取日UTC").split()
# Manual control points: original posts, corrections and later quotations are different.
POINTS = {
    "P04": (4, 7, [(28, 134839, "429|499")]),
    "Q36": (68, 10, [(1, 3462914, ""), (3, 3463934, "499.00"),
                     (8, 3464655, "499"), (9, 3464811, "599.00|499.00")]),
    "Q37": (68, 11, [(6, 7048947, "750"), (8, 7050957, "386"),
                     (11, 7051508, "649|579"), (12, 7052359, "")]),
    "Q09": (129, 16, [(9, 10582731, "近500"), (10, 10583876, "")]),
}


def sources():
    q = {r["键"]: (r["关联旧键"], r["网址"]) for r in read(HERE / "price-sources.csv")}
    people = {r["人物"]: r for r in read(ROOT / "research/topics/F-60c394745254.csv")}
    history = {r["source_id"]: r for r in read(ROOT / "research/cases/H01-ed80.csv")}
    c = {r["编号"]: r["原始URL"] for r in read(ROOT / "research/topics/F-0726bd9a1944.csv")}
    q["P04"] = ("H01-CN11320", people["P04"]["原始网址"])
    require(q["P04"][1] == history["H01-CN11320"]["url"], "P04")
    require(q["Q36"] == ("C/C-N49", c["C-N49"]) and q["Q37"] == ("C/C-N48", c["C-N48"]), "C")
    t05 = [r["原址"] for r in read(SOURCE) if r["模块内键"] == "T05-S039"]
    require(t05 == [q["Q09"][1]] and q["Q09"][0] == "T05-S039", "T05")
    return {k: q[k] for k in POINTS}


def money(byid, records):
    before, later = map(int, byid[134839]["金额原序"].split("|"))
    require(later - before == 70, "difference only")
    regular, sale = map(int, byid[7051508]["金额原序"].split("|"))
    returned = int(byid[7050957]["金额原序"])
    require(regular - returned > 260 > sale - returned, "two comparisons")
    for year, price, col in [("2010", "499", 10), ("2016", str(regular), 11),
                             ("2016", str(sale), None)]:
        raw = [r for r in RAW if r["报价日期"].startswith(year) and
               r["金额"] == price and r["币种"] == "USD" and
               ("C-N49" if year == "2010" else "C-N48") in r["出处"].split()]
        require(len(raw) == 1 and BASE[year]["实际统计年份"] == year, year)
        months = (Decimal(price) * 12 / Decimal(BASE[year][US])).quantize(
            Decimal(".001"), rounding=ROUND_HALF_UP)
        require(raw[0]["工资月数"] == str(months), price)
        if col is not None:
            fields = records[f"B2-P068-L{col:03}"]["原文合行"].split("｜")
            require(fields[0] == year and fields[2:4] == [price, str(months)], price)
    require(records["B2-P129-L016"]["原文合行"].split("｜")[2:7] ==
            ["Meade 390", "经纬架", "USD", "近500", "回忆"], "Q09")


def verify(rows, records, pdf=None):
    root = sources()
    ids = {int(r["回复编号"]): r for r in rows}
    require(len(rows) == len(ids) == sum(len(v[2]) for v in POINTS.values()), "posts")
    when = {}
    for key, (page, line, posts) in POINTS.items():
        loc = f"B2-P{page:03}-L{line:03}"
        old, url = root[key]
        prev = None
        for rank, num, amounts in posts:
            require(num in ids, num)
            r = ids[num]
            require(list(r) == FIELDS and all(r[f] and r[f].strip() for f in FIELDS if f != "金额原序"),
                    num)
            require((r["原键"], r["交叉键"], r["定位ID"]) == (key, old, loc), num)
            require(r["二稿主张或待核片段"] in records[loc]["原文合行"], loc)
            require(r["楼层"] == str(rank) and r["原楼"] == url + "#findComment-" + str(num), num)
            require(r["金额原序"] == amounts and r["读取日UTC"] == "2026-12-27", num)
            t = datetime.strptime(r["页面时间UTC"], "%Y-%m-%dT%H:%M:%SZ")
            require(prev is None or prev < t, num)
            when[num] = prev = t
    require(when[134839].date().isoformat() == "2004-08-10" and
            ids[134839]["页面署名"] == "Guest", "P04")
    require([when[i].day for i in (3462914, 3463934, 3464655, 3464811)] == [20, 20, 21, 21]
            and when[3462914].strftime("%Y-%m") == when[3464811].strftime("%Y-%m") == "2010-05",
            "Q36 UTC dates")
    require({ids[i]["对象"] for i in (3462914, 3463934, 3464811)} == {"SW 100 ED Pro"} and
            ids[3464655]["金额性质"] == "粗比", "Q36 subject")
    require({ids[i]["页面署名"] for i in [3462914, 3463934, 3464811]} == {"Gregk"}, "Q36 author")
    require(ids[3464655]["页面署名"] == "Drew35" and
            when[3464811] - when[3464655] == timedelta(hours=1, minutes=47, seconds=52), "Q36")
    require(ids[7050957]["页面署名"] == ids[7051508]["页面署名"] == "Greyhaven", "Q37 author")
    require(ids[7050957]["金额性质"] == "退货品" and ids[7051508]["金额性质"] == "常规与促销"
            and when[7050957].date() == when[7051508].date(), "Q37 roles")
    require(ids[10582731]["页面署名"] == "skygazer66WA" and
            ids[10582731]["对象"] == "Meade 390 经纬架", "Q09 author and model")
    for n, quote, label in [(7051508, 7052359, "2016-02-13 03:35"),
                            (10582731, 10583876, "2020-10-15 05:34")]:
        require(ids[quote]["金额性质"] == "引文复用" and str(n) in ids[quote]["读到的内容"], quote)
        require((when[n] + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M") == label, n)
    money(ids, records)
    if pdf is not None:
        links, cells = pdf
        for k in ("B2-P068-L010", "B2-P068-L011", "B2-P129-L016"):
            require("｜".join(cells[k]) == records[k]["原文合行"], k)
        for key, expected in {"P04": [351, 794, 819], "Q09": [519], "Q36": [], "Q37": []}.items():
            hits = [v["xref"] for v in links.values() if v.get("uri") == root[key][1]]
            require(sorted(hits) == expected, (key, hits))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="require PyMuPDF and the verified draft")
    args = parser.parse_args()
    records = {r["定位ID"]: r for r in read(S00)}
    verify(read(FILE), records, inspect(records) if args.pdf else None)
    print("PASS 4 topics, 11 post IDs, 2 quote references, 3 price ratios. Offline checks only.")
    if args.pdf:
        print("PASS draft text, three price rows and four exact topic URI annotations.")
