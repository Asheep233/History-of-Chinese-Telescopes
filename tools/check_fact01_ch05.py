"""Validate FACT-01 ch. 5 against draft locators, appendix dates and the existing C010."""
import argparse
from datetime import date
from decimal import Decimal
from hashlib import sha256
import re

from check_bibliography import ROOT, S00, SOURCE, read, require

HERE = ROOT / "review/screening"
AUDIT = HERE / "FACT-01-ch05.csv"
HEADER = ("编号 原文定位 原文主张 年表定位 既有记录 日期 事件 依据键 原址 原件位置 "
          "原始证据 反证 可信程度及理由 修改建议").split()
# Preserve the source precision. Do not invent a date for a name change.
EVENTS = """1958 1958-09 1958-12-11 1959-05-07 1960-05-01 1991-10-20 2001-04-21
2001-11 2013-01 2000-07-17 2001-12-29 2001-12-29 2001-12-29 2001-12-29 日未定
2007-06-06 2007-06-05 2009-11-24 2010-05-06 2012-09-26 2013-09-30 2013-10-16
2013-10-22 2013-10-22 2013-10-28 2013-10-31 2013-11-01 2013-11-04 2013 不足十二年""".split()
ANNEX = {2: "119.9", 3: "119.10", 5: "119.11", 6: "120.3", 7: "121.9", 8: "121.10",
         9: "123.14", 10: "121.3", 11: "121.11", 12: "121.11", 13: "121.11", 14: "121.11",
         16: "121.29", 18: "122.19", 19: "122.20", 20: "123.12", 24: "124.2",
         25: "124.4", 28: "124.5", 29: "124.5", 30: "124.5"}
ROLES = "第二笔收购决定 第二笔签约 第二笔支付 第二笔获批 合并报表起算 工商变更办妥记述 工商备案 收购后的持股结果".split()


def locator(s):
    p, n = map(int, s.split("."))
    return f"B2-P{p:03d}-L{n:03d}"


def check(rows, lines):
    require(len(rows) == len(EVENTS) == 30 and list(rows[0]) == HEADER, "rows and header")
    sources = {r["模块内键"]: r["原址"] for r in read(SOURCE)}
    inst, firm = "T04/T04-01", "T04/T04-02"
    both = inst + "|" + firm
    keys = [both, firm, inst, inst, both, both, inst, firm, firm] + ["T03/T03-07"] * 21
    used = set()
    for n, r in enumerate(rows, 1):
        ident = f"F01-{n:02d}"
        require(set(r) == set(HEADER) and r["编号"] == ident and
                all(r[k] and r[k].strip() for k in HEADER if k != "年表定位"), ident)
        loc = r["原文定位"]
        require(loc in lines and lines[loc].count(r["原文主张"]) == 1, ident + " draft")
        used.add(loc)
        annex = locator(ANNEX[n]) if n in ANNEX else ""
        require(r["年表定位"] == annex and r["日期"] == EVENTS[n - 1], ident + " date and annex")
        if annex:
            used.add(annex)
            target = "2013-11-04" if n in (29, 30) else r["日期"]
            require(lines[annex].split("｜")[0] == target, ident + " appendix date")
        require(r["依据键"] == keys[n - 1] and
                r["原址"] == "|".join(sources[key] for key in r["依据键"].split("|")), ident + " source")
    require(len(used) == 24 and len(set(ANNEX.values())) == 16, "draft coverage")
    require([r["事件"] for r in rows[21:29]] == ROLES, "do not conflate corporate events")
    start = date.fromisoformat(rows[10]["日期"])
    anniversary = start.replace(year=start.year + 12)
    days = [(anniversary - date.fromisoformat(x["日期"])).days for x in rows[23:28]]
    require(days == [68, 62, 59, 58, 55] and "55天" in rows[29]["原始证据"], "calendar distances")

    def amount(text, unit):
        return Decimal(re.search(r"(\d+(?:\.\d+)?)" + unit, text).group(1))

    usd = amount(rows[23]["原始证据"], "万美元") / amount(rows[11]["原始证据"], "万美元")
    cny = amount(rows[23]["原始证据"], "万元") / amount(rows[11]["反证"], "万元")
    require(usd == cny == Decimal("0.75"), "check contributions separately in each currency")
    return used


def compact(text):
    return re.sub(r"[\s｜]", "", text)


def pdf_check(rows, lines, used):
    import pymupdf
    registry = {r["file_id"]: r for r in read(ROOT / "inventory/originals.csv")}

    def document(key):
        info = registry[key]
        data = (ROOT / info["repo_path"]).read_bytes()
        require(sha256(data).hexdigest() == info["sha256"], key)
        return pymupdf.open(stream=data, filetype="pdf")

    with document("F-0a02dc5d524e") as draft:
        for k in sorted(used):
            require(compact(lines[k]) in compact(draft[int(k[4:7]) - 1].get_text()), k)
    source = next(r for r in read(HERE / "price-sources.csv") if r["键"] == "Q19")
    key = "F-1b1eeade522d"
    require(source["SHA256"] == registry[key]["sha256"] and source["网址"] == rows[9]["原址"], "Q19")
    with document(key) as pdf:
        require(len(pdf) == 195, key)
        pages = {p.number + 1: compact(p.get_text()) for p in pdf}
    require([p for p, text in pages.items() if "南京新博" in text] == [26], "indexed original name")
    title = "广州博冠光电科技股份有限公司公开转让说明书"
    for p in (7, 13, 19, 22, 23, 24, 25, 26, 27, 108, 111, 112, 117, 118, 154, 177, 180):
        prefix = title + str(p - 1)
        require(pages[p].startswith(prefix), f"PDF page {p}")
        pages[p] = pages[p][len(prefix):]
    for n, r in enumerate(rows[9:], 10):
        loc = r["原件位置"]
        require(re.fullmatch(r"PDF \d+(?:[、–]\d+)*", loc), loc)
        nums = [int(x) for x in re.findall(r"\d+", loc)]
        if n == 11:
            require({26, 112} <= set(nums), "F01-11 address and production base")
        text = "".join(pages[i] for i in nums)
        if n in (15, 29, 30):
            term = {15: "原名“南京新博光电仪器有限公司”", 29: "全资子公司", 30: "2013年11月4日"}[n]
        else:
            day = date.fromisoformat(r["日期"])
            term = f"{day.year}年{day.month}月{day.day}日"
        require(term in text, (r["编号"], loc, term))
    probes = {
        7: ["博冠有限指广州博冠企业有限公司", "博冠技术指广州博冠光电技术有限公司"],
        26: ["注册地址：南京市栖霞区南京经济技术开发区兴联路6号",
             "124.1505万元", "均为15万美元", "75%股权", "25%股权及相应债权", "08053", "-632.28万元"],
        108: ["企业名称变更证书", "BVI公司"],
        112: ["研发生产高端天文望远镜的基地", "2013年10月16日", "07052", "20万元", "2013年11月4日"],
        118: ["93.112875万元", "11.25万美元", "2013年11月1日南京博冠光电仪器有限公司已办妥工商变更手续",
              "自2013年10月31日起将其纳入合并财务报表范围"],
        180: ["2013年10月22日，香港博冠与博冠股份签订", "支付了收购款1美元", "2013年11月4日"],
    }
    for p, terms in probes.items():
        require(all(term in pages[p] for term in terms), f"PDF page {p} evidence")
    require("于2013年10月22日签订" in pages[117] + pages[118], "page break 117–118")
    require(all("2013年11月4日" in pages[n] and "备案" in pages[n] for n in (27, 112, 180)), "filing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also verify the two local PDFs with PyMuPDF")
    args = parser.parse_args()
    rows = read(AUDIT)
    lines = {r["定位ID"]: r["原文合行"] for r in read(S00)}
    anchors = check(rows, lines)
    print("PASS 30 claims, 24 distinct locators, 16 appendix rows, 5 calendar intervals")
    if args.pdf:
        pdf_check(rows, lines, anchors)
        print("PASS draft and C010 hashes, PDF passages and 2013 event distinctions")
