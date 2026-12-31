"""Verify the draft and ledger for three regional ASKAR records. Never queries a registry."""
import argparse
from hashlib import sha256
from pathlib import Path

from check_annex import EVENTS, INDEX, compact, table
from check_bibliography import OUT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("NAME-02-askar-holders")
FIELDS = ("事项 二稿定位 原写法 依据键 地区与编号 主体 建议名或处理 日期 日期所指 原件定位 "
          "证据所及 例外与限制 读取方式 原件链接 字节 SHA256").split()
CN = "嘉兴锐星光学仪器有限公司"
AU = "Testar Australia Pty Ltd"
CA = "Jiaxing Rui Xing Optical Instrument Co.,Ltd"
DOCS = {
    "cn": ("https://www.tmdn.org/tmview/#/tmview/detail/CN500003701326109",
            "TMview 详情与图样", "", ""),
    "about": ("https://www.sharpstar-optics.com/about.html",
               "厂方网页收录", "", ""),
    "dealer": ("https://gb.sharpstar-optics.com/Contact_1.html",
                "厂方网页收录", "", ""),
    "f": ("https://search.ipaustralia.gov.au/trademarks/search/view-publication?markId=2159442&historyId=000000000000000000000047427388",
           "IP Australia 公告", "3097", "8d2e94c919f3aabc788e7e9f4a4ecc5a75dd512dd11ccdbce1eacc956db4482b"),
    "a": ("https://search.ipaustralia.gov.au/trademarks/search/view-publication?markId=2159442&historyId=000000000000000000000053877832",
           "IP Australia 公告", "3102", "138c1e230b9f4fd63a11c90c4b04ca5ea6def80b8482f445365ac779a17feb13"),
    "r": ("https://search.ipaustralia.gov.au/trademarks/search/view-publication?markId=2159442&historyId=000000000000000000000056323681",
           "IP Australia 公告", "3104", "28cd73688e6adf311ce2a260ba4e6b06cca3eaa20a50dfb0ec0c4198d9ad484b"),
    "owner": ("https://search.ipaustralia.gov.au/trademarks/search/view/2159442",
               "IP Australia 登记页", "28932", "4e61a750a97c868f2f818823a0e55599c33bde8e010d70ba84ea4ed437deb2f3"),
    "ca": ("https://ised-isde.canada.ca/cipo/trademark-search/pdf/2224910?lang=eng#page=1",
            "加拿大登记卡", "16432", "f309ba3d70b9ab0dbf2bc036a1852e3d8e9f785c99ba49ba72ad8d62617645ba"),
    "gaz": ("https://publications.gc.ca/collections/collection_2024/opic-cipo/RG42-2-71-3630-eng.pdf#page=1310",
             "加拿大商标公报", "10243483", "14c30c624c0d0a9b1fc74385591411a86c9ab58a28f060c34129b55014a01d86"),
}
# Preserve the distinction between current names and parties on historical notices.
SCOPE = {
    "cn": ("中国 37013261", CN, "DAT-001|EN08", "61.5 66.8 126.11"),
    "au": ("澳大利亚 2159442", AU, "EN08|T04/T04-R05", "61.5 126.11"),
    "co": ("公司自述", CN, "EN08|T04/C/C-N35", "66.7 126.11"),
    "net": ("澳大利亚经销", AU, "EN08|T04/C/C-N35", "66.7 126.11"),
    "file": ("加拿大 2224910", CA, "T04-E18|T04/T04-07", "66.8 125.5"),
    "ad": ("加拿大 2224910", CA, "T04-E18|T04/T04-07", "61.5 66.8 125.5"),
    "reg": ("加拿大 2224910", CA, "T04-E26|T04/T04-07", "66.8 125.15"),
}
EVENT = {
    "中申请": ("cn", "cn", "2019-03-22", "申请日", "Askar品牌时间线", "天体照相机镜头"),
    "中初审": ("cn", "cn", "2019-10-20", "初审公告", "首次商标登记", "1668"),
    "中注册": ("cn", "cn", "2020-01-21", "注册及注册公告", "首次商标登记", "1680"),
    "澳申请": ("au", "f", "2021-02-28", "申请及申请公布", "Sharpstar、Askar", "Filed Published"),
    "澳公告": ("au", "a", "2021-07-29", "审查接受公告", "Sharpstar、Askar", "Acceptance Published"),
    "澳入册": ("au", "r", "2021-10-07", "入册及注册公告", "Sharpstar、Askar", "Registration Published"),
    "澳名称": ("au", "owner", "2023-12-18", "权利人名称资料更新", "Sharpstar、Askar", "Previous details"),
    "厂方称谓": ("co", "about", "未署期", "公司自述", "Sharpstar、Askar", "C-N35"),
    "澳经销": ("net", "dealer", "未署期", "经销商名录", "Sharpstar、Askar", "Australia"),
    "加申请": ("file", "ca", "2022-11-30", "申请日", "加拿大申请", "Filed"),
    "加公报": ("ad", "gaz", "2024-05-22", "申请公告", "Askar", "1310"),
    "加注册": ("reg", "ca", "2024-08-09", "注册日", "加拿大注册", "TMA1250149"),
}


def loc(pair):
    page, line = map(int, pair.split("."))
    return f"B2-P{page:03d}-L{line:03d}"


def baseline():
    source = {r["定位ID"]: r for r in read(S00)}
    annex = {r["索引键"]: r for r in read(INDEX)}
    timeline = {r["ID"]: r for r in EVENTS}
    for ref, key, mark, num in [("T04-E18", "加申请", "125.5", "2224910"),
                                ("T04-E26", "加注册", "125.15", "TMA1250149")]:
        t, a = timeline[ref], annex[ref]
        require(a["定位ID"] == loc(mark) and a["对读键"] == t["来源键及原件位置"], ref)
        require(a["对读键"].startswith("T04-07 ") and t["型号"] == "Askar Logo", ref)
        require((t["事件日期"], t["工序或事件"], t["可写结论"]) == (EVENT[key][2], EVENT[key][4], num), ref)
        cells = [t["事件日期"], t["主体"], t["工序或事件"], num]
        require("｜".join(cells) == source[loc(mark)]["原文合行"], mark)
    first, second = table("editorial/5a15a602fda7")[43:45]
    refs = "、".join(r["模块"] + "/" + r["组号"] for r in [first, second])
    require(refs == annex["EN08"]["对读键"] == "T04/T04-R05、T04/T04-R06", refs)
    require(first["型号对"] == "嘉兴锐星／Sharpstar、Askar" and second["关系判断"] == "CN112731644A", refs)
    require(annex["EN08"]["定位ID"] == loc("126.11"), refs)
    prior, = [r for r in read(OUT.with_name("history-updates.csv")) if r["提案号"] == "DAT-001"]
    require(prior["定位ID"] == loc("61.5") and prior["原片段"] == source[loc("61.5")]["原文合行"], "DAT-001")
    src = read(SOURCE)
    bib = {r["首定位"]: r for r in read(OUT)}
    links = {}
    for mark, line, name in [("153.1", 1048, "C/C-N35"), ("153.13", 1060, "T04-06"), ("153.14", 1061, "T04-07")]:
        b, r = bib[loc(mark)], src[line - 2]
        require(b["模块内键"] == r["模块内键"] == "T04/" + name and b["原表行"] == str(line), name)
        address = [b["网址"]] + ([b["另址"]] if b["另址"] else [])
        require(address == r["原址"].split(" ; "), name)
        links[loc(mark)] = address[0]
    require(bib[loc("153.1")]["另址"] == DOCS["about"][0] and links[loc("153.14")] == DOCS["ca"][0], "urls")
    return source, links


def validate(rows, notes):
    source, links = baseline()
    require(len(rows) == len(EVENT) and {r["事项"] for r in rows} == set(EVENT), "coverage")
    for r in rows:
        key = r["事项"]
        require(list(r) == FIELDS and all(r[f] and r[f].strip() for f in FIELDS[:-2]), key)
        group, doc, day, kind, original, anchor = EVENT[key]
        region, party, refs, marks = SCOPE[group]
        places = list(map(loc, marks.split()))
        require((r["地区与编号"], r["主体"], r["依据键"]) == (region, party, refs), key)
        require((r["日期"], r["日期所指"], r["原写法"]) == (day, kind, original), key)
        require(places == r["二稿定位"].split("|") and any(original in source[p]["原文合行"] for p in places), key)
        require(anchor in (r["原件定位"] + r["证据所及"]), key)
        require((r["原件链接"], r["读取方式"], r["字节"], r["SHA256"]) == DOCS[doc], key)
    for url in [*links.values(), *(q[0] for q in DOCS.values())]:
        require(f"]({url})" in notes, url)
    for key in (CN, AU, CA, "2019 年 3 月 22 日", "10 月 20 日初审公告（1668）", "注册并公告（1680）",
                "2020 年 1 月 21 日", "类型栏为“未定义”", "Entered on Register", "Registered from",
                "TMA1250149", "权利", "未取得上述两期公告原页", "没有授权合同", "第 1310 页"):
        require(key in notes, key)
    return source, links


def check_pdf(source, links):
    items = groups(source)
    with open_book() as doc:
        for n, marks in [(61, [5]), (66, [7, 8]), (125, [5, 15]), (126, [11])]:
            page = doc[n - 1]
            lines = text_lines(page, items[n])
            cells = dict(tables(page, items[n], lines)) if n >= 125 else {}
            for j in marks:
                mark = loc(f"{n}.{j}")
                if n >= 125:
                    require(len(cells[mark]) == (3 if n == 126 else 4), mark)
                    actual = "｜".join(cells[mark])
                else:
                    actual = "".join(page.get_text(clip=rect) for rect in lines[mark])
                require(compact(actual) == compact(source[mark]["原文合行"]), mark)
        refs = page_links(doc[152], items[153])
        for mark, url in links.items():
            require(refs[mark]["uri"] == url, mark)


def canadian_pdf(data, journal):
    import pymupdf
    if journal:
        require(sha256(data).hexdigest() == DOCS["gaz"][3], "journal version")
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        if journal:
            require(len(pdf) == 1567, "journal length")
            fields = [(1310, ["2024-05-22", "No. 3630 page 1310", "Application Number 2,224,910",
                              "Filing Date 2022-11-30", CA, "Design", "Class 09", "telescopes"])]
        else:
            # The two-page CIPO printout is generated on demand. Compare field text.
            require(len(pdf) == 2, "card length")
            fields = [(1, ["Askar Logo", "2224910", "TMA1250149", "Type(s) Design",
                           "Filed 2022-11-30", "Registered 2024-08-09", "Registered Owner " + CA]),
                      (2, ["Advertised 2024-05-22", "Vol.71 Issue 3630", "Registered 2024-08-09"])]
        for number, phrases in fields:
            text = compact(pdf[number - 1].get_text())
            for phrase in phrases:
                require(compact(phrase) in text, (number, phrase))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="Check draft pages 61, 66, 125, 126, 153")
    parser.add_argument("--journal", type=Path, help="English Trademarks Journal, issue 3630 (PDF)")
    parser.add_argument("--card", type=Path, help="CIPO 2224910 English printout (PDF)")
    args = parser.parse_args()
    result = validate(read(STEM.with_suffix(".csv")), STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        check_pdf(*result)
    if args.journal:
        canadian_pdf(args.journal.read_bytes(), True)
    if args.card:
        canadian_pdf(args.card.read_bytes(), False)
    print(f"PASS {len(EVENT)} ASKAR entries. Draft={args.pdf}, journal={bool(args.journal)}, card={bool(args.card)}.")
