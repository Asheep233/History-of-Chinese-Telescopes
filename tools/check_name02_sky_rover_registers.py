"""Verify the draft and ledger for the SKY ROVER registration history. Never queries a registry."""
import argparse
from hashlib import sha256
from pathlib import Path

from check_annex import INDEX, compact, table
from check_bibliography import OUT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("NAME-02-sky-rover-registers")
FIELDS = ("事项 二稿定位 原写法 依据键 地区与编号 主体 建议名或处理 日期 日期所指 原件定位 "
          "证据所及 例外与限制 读取方式 原件链接 字节 SHA256").split()
CN = "昆明裕众光学有限公司"
HK = "昆明裕眾光學有限公司"
OLD = "Kunming United Optics Corporation"
NEXT = "Yunnan Tianhu Optical Technology Co., Ltd."
US = "Sky Rover Optics Corporation"
CNFAIR = "昆明裕众光学有限公司 / KUNMING UNITED OPTICS CO., LTD."
YNFAIR = "云南天虎光学科技有限公司 / SKY ROVER OPTICS CORPORATION"
CHANGE = OLD + " → " + NEXT
DOCS = {
    "cn": ("https://www.tmdn.org/tmview/#/tmview/detail/CN500000583496509",
           "TMview 中国条目", "", ""),
    "en": ("https://www.tmdn.org/tmview/#/tmview/detail/CN500000759854309",
           "TMview 中国条目", "", ""),
    "ga": ("https://www.wipo.int/edocs/madgdocs/en/2010/madrid_g_2010_7.pdf#page=395",
           "WIPO 公报", "16343856", "d81d929ceb6d1fbf580b9846b6780f7d65d3115ec86d7ad9439b6754dfd5e1f8"),
    "wo": ("https://www.wipo.int/madrid/monitor/en/showData.jsp?ID=ROM.1029400",
           "WIPO Madrid Monitor", "", ""),
    "hk": ("https://www.ipd.gov.hk/hkipjournal/03052019/PUBLICATION_TYPE_ACCEPTANCE_FOR_REGISTRATION_FULL_VERSION_6-10.pdf#page=346",
           "香港知识产权公报全文", "4683437", "4b2830128458fcb41e609aa32db9669cb5b29265911bd1a1193f7891dc1fd87f"),
    "ha": ("https://www.ipd.gov.hk/hkipjournal/03052019/PUBLICATION_TYPE_ACCEPTANCE_FOR_REGISTRATION_SUMMARY.pdf#page=188",
           "香港知识产权公报摘要", "6225038", "8fbdfc11f51d4e0828e510117803f8e4b5d8cf6be66503cd0d193aff0e61ae9a"),
    "us1": ("https://tsdr.uspto.gov/#caseNumber=79079124&caseType=SERIAL_NO&searchType=statusSearch",
           "USPTO TSDR", "", ""),
    "us2": ("https://tsdr.uspto.gov/#caseNumber=88519410&caseType=SERIAL_NO&searchType=statusSearch",
           "USPTO TSDR", "", ""),
    "us3": ("https://tsdr.uspto.gov/#caseNumber=98720203&caseType=SERIAL_NO&searchType=statusSearch",
           "USPTO TSDR", "", ""),
    "jud": ("https://ttabvue.uspto.gov/ttabvue/ttabvue-91254458-OPP-5.pdf",
           "USPTO TTAB 裁决", "53956", "30f6a537d43d41aeb01b442ecf35d8d1d08c3779c36ba4fc64372260c55d88b9"),
    "ku": ("https://www.cioe.cn/cioe/2026/Materials-ch/canguanzhinan.pdf#page=56",
           "第 27 届光博会参观指南", "66382973", "50b1f10530f5680cd648a405b4baa8275d7d41e15256c7b827d1c3757655f583"),
    "yu": ("https://www.cioe.cn/cioe/2026/Materials-ch/canguanzhinan.pdf#page=61",
           "第 27 届光博会参观指南", "66382973", "50b1f10530f5680cd648a405b4baa8275d7d41e15256c7b827d1c3757655f583"),
}
SCOPE = {
    "a": ("中国 5834965", CN, "CAND-P061-L004|CAND-P065-L005|EN04", "61.4 65.5 126.7"),
    "b": ("中国 7598543", CN, "T02-16|EN04", "65.5 126.7"),
    "orig": ("国际 1029400", OLD, "T02企1|T02企2|CAND-P061-L004|EN04", "30.3 61.4 65.5 126.7"),
    "ren": ("国际 1029400", OLD, "CAND-P061-L004|EN04", "61.4 126.7"),
    "change": ("国际 1029400", CHANGE, "CAND-P061-L004|CAND-P065-L005|EN04|EN05", "61.4 65.5 126.7 126.8"),
    "h": ("香港 304851072", HK, "CAND-P061-L004|EN04", "61.4 126.7"),
    "m": ("美国 79079124", OLD, "CAND-P061-L004|EN04", "61.4 126.7"),
    "r": ("美国 88519410", OLD, "CAND-P061-L004|EN04", "61.4 126.7"),
    "s": ("美国 98720203", US, "CAND-P065-L005|T02企2|EN05", "65.5 66.10 66.11 126.8"),
    "k": ("2026 光博会 1E25", CNFAIR, "T02企1|CAND-P031-L002|EN04", "30.3 31.2 126.7"),
    "y": ("2026 光博会 3E56", YNFAIR, "T02企2|EN05", "65.5 126.8"),
}
EVENT = {
    "基础申请": ("a", "cn", "2007-01-08", "中国申请", "商标申请索引", "天虎"),
    "基础注册": ("a", "cn", "2009-10-21", "中国注册及公告", "SKY ROVER／天虎", "1188"),
    "英文申请": ("b", "en", "2009-08-06", "中国申请", "SKY ROVER／天虎", "7598543"),
    "英文注册": ("b", "en", "2011-02-21", "中国注册及公告", "昆明裕众｜United Optics、KUO", "1252"),
    "国际初登": ("orig", "ga", "2010-02-02", "国际注册", "厂名用Kunming United Optics", "5834965"),
    "德国续展": ("ren", "wo", "2020-02-04", "续展登记", "商标转移原档", "1310457501"),
    "变更登记": ("change", "wo", "2026-07-02", "持有人变更登记", "商标转移原档", "2101659901"),
    "变更通知": ("change", "wo", "2026-07-16", "变更通知", "两家企业的登记沿革和资产归属", "2026/27"),
    "香港提交": ("h", "hk", "2019-03-08", "香港提交", "裕众名义商标申请索引", "304851180"),
    "香港公布": ("h", "ha", "2019-05-03", "公布接纳申请", "昆明裕众｜United Optics、KUO", "304851072"),
    "美国指定": ("m", "us1", "2020-02-03", "美国卷宗终止", "商标转移原档", "1029400"),
    "美国异议申请": ("r", "us2", "2019-07-17", "另一件美国申请", "商标申请索引", "88519410"),
    "美国异议裁决": ("r", "jud", "2020-06-03", "异议缺席裁决", "昆明裕众｜United Optics、KUO", "91254458"),
    "美国新注册": ("s", "us3", "2026-03-17", "美国注册", "Rover为自有品牌", "8180374"),
    "裕众展名": ("k", "ku", "2026-09-09 至 2026-09-11", "封面会期", "KUNMING UNITED OPTICAL TECHNOLOGY CORPORATION", "1E25"),
    "天虎展名": ("y", "yu", "2026-09-09 至 2026-09-11", "封面会期", "云南天虎｜Sky Rover", "3E56"),
}
BOOK = {
    "143.8": ("511|750", "E/31|原/31", "https://exhibitors.cioe.cn/jtycn/zs71451.html"),
    "150.4": ("965", "T02/C/C-N45", "https://tm.aliyun.com/detail/5885_93679780_9"),
    "150.5": ("966", "T02/C/C-N70", "https://cdn.cioe.cn/images/zsml.pdf"),
}


def loc(pair):
    page, line = map(int, pair.split("."))
    return f"B2-P{page:03d}-L{line:03d}"


def baseline():
    source = {r["定位ID"]: r for r in read(S00)}
    annex = {r["索引键"]: r for r in read(INDEX)}
    rows = table("editorial/5a15a602fda7")[15:18]
    require([r["组号"] for r in rows] == ["T02企1", "T02企2", "T02企3"], "company groups")
    require(OLD in rows[0]["型号对"] and "天虎 SKY ROVER" in rows[1]["型号对"], "names")
    for i, key in enumerate(("EN04", "EN05")):
        ref = "、".join(r["模块"] + "/" + r["组号"] for r in [rows[i], rows[2]])
        require(annex[key]["对读键"] == ref and annex[key]["定位ID"] == loc(f"126.{7+i}"), key)
    candidates = {r["候选号"]: r for r in read(OUT.with_name("candidate-checks.csv"))}
    for pos in ("31.2", "61.4", "65.5"):
        mark = loc(pos)
        require(candidates["CAND-" + mark[3:]]["关联定位"] == mark, mark)
    bib = {r["首定位"]: r for r in read(OUT)}
    src, links = read(SOURCE), {}
    for pos, (lines, keys, url) in BOOK.items():
        entry = bib[loc(pos)]
        require((entry["原表行"], entry["模块内键"], entry["网址"]) == (lines, keys, url), pos)
        originals = [src[int(i) - 2] for i in lines.split("|")]
        require(keys == "|".join(r["模块内键"] for r in originals), pos)
        require(all(r["原址"] == url for r in originals), pos)
        links[loc(pos)] = url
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
    for term in (OLD, NEXT, US, "2101659901", "770", "732", "2026 年 7 月 2 日", "7 月 16 日",
                 "2026/27", "原持有人 " + OLD, "新持有人 " + NEXT, "只含德国", "四期公告原页",
                 "1188", "1252", "未明列望远镜", "8180374", "1E25", "3E56", "3E59", "3E55"):
        require(term in notes, term)
    return source, links


def check_pdf(source, links):
    items = groups(source)
    with open_book() as doc:
        for n, marks in [(30, [3]), (31, [2]), (61, [4]), (65, [5]), (66, [10, 11]), (126, [7, 8])]:
            page = doc[n - 1]
            lines = text_lines(page, items[n])
            cells = dict(tables(page, items[n], lines)) if n == 126 else {}
            for j in marks:
                mark = loc(f"{n}.{j}")
                if n == 126:
                    require(len(cells[mark]) == 3, mark)
                    actual = "｜".join(cells[mark])
                else:
                    actual = "".join(page.get_text(clip=rect) for rect in lines[mark])
                require(compact(actual) == compact(source[mark]["原文合行"]), mark)
        for n in (143, 150):
            refs = page_links(doc[n - 1], items[n])
            for mark, url in links.items():
                if int(mark[4:7]) == n:
                    require(refs[mark]["uri"] == url, mark)


def excerpt(text, start, stop):
    left, found, tail = text.partition(compact(start))
    require(found and compact(stop) in tail, (start, stop))
    return tail.partition(compact(stop))[0]


def check_document(code, data):
    import pymupdf
    url, _, size, digest = DOCS[code]
    require(len(data) == int(size) and sha256(data).hexdigest() == digest, url)
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        def page(n):
            return compact(pdf[n - 1].get_text())

        if code == "ga":
            require(compact("March 11, 2010") in page(1), "publication")
            part = excerpt(page(395), "(151) 02.02.2010 1 029 400", "1 029 401")
            checks = ["(732)" + OLD, "(561) Tian hu.", "(566) / Sky rover.", "instruments for astronomy",
                      "telescopes", "(821) CN, 08.01.2007, 5834965", "(832) US", "(834) DE"]
        elif code in ("hk", "ha"):
            pages = (page(346) + page(347)) if code == "hk" else page(188)
            require("03-05-2019" in pages and "接納註冊" in pages, code)
            part = excerpt(pages, "304851072", "304851180")
            checks = [HK, "9"]
            if code == "hk":
                checks.extend(["眼鏡", "隱形眼鏡", "攝影用閃光燈", "[220]", "08-03-2019"])
                require("望遠鏡" not in part, code)
            else:
                checks.append("SKY ROVER")
        elif code == "jud":
            part = page(1)
            checks = [OLD, "June 3, 2020", "91254458", "judgment by default", "registration to Applicant is refused"]
        else:
            require(code == "ku", code)
            for n, first, following, label in [(56, "1E25", "7B60", CNFAIR), (61, "3E56", "3C39", YNFAIR)]:
                part = excerpt(page(n), first, following)
                require(part.startswith(compact(label.replace(" / ", ""))), first)
            return
        for term in checks:
            require(compact(term) in part, term)


FILES = {"gazette": "ga", "hk": "hk", "summary": "ha", "decision": "jud", "guide": "ku"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="Check manuscript and bibliography links")
    for name in FILES:
        parser.add_argument("--" + name, type=Path, help="Local PDF of " + DOCS[FILES[name]][1])
    args = parser.parse_args()
    result = validate(read(STEM.with_suffix(".csv")), STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        check_pdf(*result)
    for name, code in FILES.items():
        path = getattr(args, name)
        if path:
            check_document(code, path.read_bytes())
            print("Verified", name)
    print(f"PASS {len(EVENT)} SKY ROVER records. Draft={args.pdf}.")
