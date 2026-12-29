"""Reconcile NAME-02 names, locators, source keys and, optionally, three PDFs."""
import argparse
from hashlib import sha256
from urllib.parse import urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import compact, groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("NAME-02-sky-rover-brand")
FIELDS = "定位ID 原写法 辨识项 沿用键 建议名或写法 有效时期 角色 来源键 书目定位 原件位置 所见 例外与处理 核读链接".split()
ITEMS = {
    "厂方用名": ("B2-P030-L003", "T02企1", "T02/C/C-N09", "B2-P149-L025"),
    "英文旧称": ("B2-P030-L004", "T02企1", "T02/S01", "B2-P151-L002"),
    "展位勘误": ("B2-P031-L002", "CAND-P031-L002", "T02/C/C-N70", "B2-P150-L005"),
    "项目列名": ("B2-P061-L004", "T02-22", "T02/C/C-N42", "B2-P150-L001"),
    "申请标识": ("B2-P061-L004", "CAND-P061-L004", "T02/C/C-N45", "B2-P150-L004"),
    "公司自述": ("B2-P065-L005", "T02-16", "T02/C/C-N37", "B2-P149-L028"),
    "品牌自述": ("B2-P065-L005", "CAND-P065-L005", "E/27", "B2-P143-L004"),
    "目录署名": ("B2-P065-L008", "T02-08", "E/29", "B2-P143-L006"),
    "五系列次序": ("B2-P066-L001", "T02-08", "T02/A/R45", "B2-P150-L021"),
    "发言主体": ("B2-P066-L010", "T02企1", "B/N18", "B2-P157-L008"),
    "同帖品牌": ("B2-P066-L011", "T02企2", "B/N18", "B2-P157-L008"),
    "近名分列": ("B2-P126-L007", "EN04", "T02/C/C-N12", "B2-P149-L027"),
    "展名与品牌": ("B2-P126-L008", "EN05", "T02/C/C-N70", "B2-P150-L005"),
    "展商页用名": ("B2-P126-L008", "EN05", "E/31", "B2-P143-L008"),
}
BOOK = {
    "B2-P143-L004": (379, "E/27|原/27"),
    "B2-P143-L006": (381, "E/29|原/29"),
    "B2-P143-L008": (383, "E/31|原/31"),
    "B2-P149-L025": (587, "T02/C/C-N09"),
    "B2-P149-L026": (588, "T02/C/C-N11"),
    "B2-P149-L027": (589, "T02/C/C-N12"),
    "B2-P149-L028": (590, "T02/C/C-N37"),
    "B2-P150-L001": (594, "T02/C/C-N42"),
    "B2-P150-L004": (597, "T02/C/C-N45"),
    "B2-P150-L005": (598, "T02/C/C-N70"),
    "B2-P150-L018": (611, "T02/A/N58"),
    "B2-P150-L021": (614, "T02/A/R45"),
    "B2-P151-L002": (627, "T02/S01"),
    "B2-P151-L006": (631, "T02/S05"),
    "B2-P154-L019": (734, "A/N28"),
    "B2-P155-L019": (766, "A/N58"),
    "B2-P157-L008": (815, "B/N18"),
    "B2-P157-L015": (822, "B/原稿27"),
}
NAMES = [
    ("展位勘误", "1E56", "昆明裕众光学有限公司", "KUNMING UNITED OPTICAL TECHNOLOGY CORPORATION"),
    ("展名与品牌", "3E55", "云南天虎光学科技有限公司", "SKY ROVER OPTICS CORPORATION"),
]
SERIES = ["旗云", "刀锋", "狙击手", "徒步", "红山"]


def references():
    source = read(SOURCE)
    bib = {r["首定位"]: r for r in read(OUT)}
    links = {}
    for loc, (_, keys) in BOOK.items():
        entry = bib[loc]
        origins = [source[int(i)-2] for i in entry["原表行"].split("|")]
        require(entry["模块内键"] == keys == "|".join(r["模块内键"] for r in origins), loc)
        parts = [v for v in (entry["网址"], entry["另址"]) if v]
        require(all([v.strip() for v in r["原址"].split(";")] == parts for r in origins), loc)
        links[loc] = parts[0]
    for other in ("B2-P149-L025", "B2-P154-L019", "B2-P157-L015"):
        require(links[other] == links["B2-P143-L004"], other)
    forum = links["B2-P143-L006"]
    for other in ("B2-P150-L018", "B2-P150-L021", "B2-P155-L019"):
        require(links[other] == forum, other)
    old = urlsplit(links["B2-P151-L006"])
    require(old._replace(query="").geturl() == forum and old.query, "old directory link")
    require(bib["B2-P149-L026"]["另址"] == links["B2-P143-L008"] != links["B2-P149-L026"],
            "exhibitor page is a second address")
    require(bib["B2-P150-L005"]["T07文献"] == "T07-C029", "list")
    require(bib["B2-P151-L002"]["T07文献"] == "T07-C030", "review")
    return links


def verify(rows):
    source = {r["定位ID"]: r for r in read(S00)}
    links = references()
    data = {r["辨识项"]: r for r in rows}
    require(len(rows) == len(ITEMS) and data.keys() == ITEMS.keys(), "items")
    suffix = {"展位勘误": "#page=14", "展名与品牌": "#page=20",
              "发言主体": "#findComment-13665395", "同帖品牌": "#findComment-13665395"}
    for label, (loc, cross, key, ref) in ITEMS.items():
        r = data[label]
        require(list(r) == FIELDS and all(v and v.strip() for v in r.values()), (label, "fields"))
        require(r["定位ID"] == loc and r["原写法"] in source[loc]["原文合行"], (label, loc))
        require((r["沿用键"], r["来源键"], r["书目定位"]) == (cross, key, ref), label)
        require(r["核读链接"] == links[ref] + suffix.get(label, ""), (label, ref))
    annex = {r["索引键"]: r for r in read(OUT.with_name("annex.csv"))}
    for n, a in enumerate(("EN04", "EN05"), 1):
        require(annex[a]["对读键"] == f"T02/T02企{n}、T02/T02企3", a)
        require(annex[a]["定位ID"] == f"B2-P126-L00{6+n}", a)
    firms = read(ROOT / "research/editorial/F-5a15a602fda7.csv")
    require([r["组号"] for r in firms[15:18]] == ["T02企1", "T02企2", "T02企3"], "register")
    require(firms[17]["型号对"] == "昆明裕众光学科技有限公司／昆明裕众光学有限公司", "near names")
    candidates = {r["候选号"]: r for r in read(OUT.with_name("candidate-checks.csv"))}
    pair = candidates["CAND-P031-L002"]
    require(pair["关联定位"] == ITEMS["展位勘误"][0] and "T07-C029" in pair["复读键"], "candidate")
    # Check the proposed correction without requiring the old error to persist.
    for label, booth, cn, en in NAMES:
        require(booth in data[label]["原件位置"] and data[label]["建议名或写法"] == cn + " / " + en, cn)
    require("7E52 属昆山上善" in data["展位勘误"]["所见"], "adjacent booth")
    require("3E59" in data["展商页用名"]["所见"], "dynamic page")
    mark = data["申请标识"]
    require(mark["建议名或写法"] == "裕众光学 YUZHONG OPTICS" and "93679780" in mark["所见"]
            and "昆明裕众光学有限公司" in mark["角色"], "trademark index")
    for label in ("同帖品牌", "发言主体"):
        require("2024-09-04T10:15:25Z" in data[label]["有效时期"], label)
    term = "、".join(SERIES[:-1]) + "和红山"
    require(term in source["B2-P066-L001"]["原文合行"] and
            data["五系列次序"]["建议名或写法"].split("、") == SERIES, "series order")
    require(not any(any(s in r["原文合行"] for s in SERIES)
                    for k, r in source.items() if k < "B2-P065-L005"), "check earlier mentions")
    split = "".join(source[f"B2-P066-L0{i}"]["原文合行"] for i in (10, 11))
    require("SkyRover为自有品牌" in compact(split), "sentence across locators")
    return source, links


def archived(digest):
    import pymupdf
    path = ROOT / "originals/research" / f"F-{digest[:12]}.pdf"
    require(sha256(path.read_bytes()).hexdigest() == digest, path)
    return pymupdf.open(path)


def check_column(page, printed, entries):
    # Check each whole listing together, including the adjacent booth in the same column.
    blocks = page.get_text("blocks")
    require(any(b[4].strip() == printed and b[1] < 30 for b in blocks), printed)
    prev = None
    for booth, cn, en in entries:
        full = compact("展位号/BOOTH NO.：" + booth + cn + en)
        match, = [b for b in blocks if compact(b[4]) == full]
        if prev:
            require(abs(match[0] - prev[0]) < 1 and 0 < match[1] - prev[1] < 40, booth)
        prev = match


def check_pdf(source, links):
    by_page = groups(source)
    with open_book() as book:
        for p in sorted({int(source[k]["PDF页"]) for k in [*links, *(v[0] for v in ITEMS.values())]}):
            page, items = book[p-1], by_page[p]
            lines = text_lines(page, items)
            if p == 126:
                grid = dict(tables(page, items, lines))
                for key in ("B2-P126-L007", "B2-P126-L008"):
                    require(len(grid[key]) == 3 and "｜".join(grid[key]) == source[key]["原文合行"], key)
            if p >= 143:
                actual = page_links(page, items)
                for key, url in links.items():
                    if int(source[key]["PDF页"]) == p:
                        require((actual[key]["xref"], actual[key]["uri"]) == (BOOK[key][0], url), key)
    with archived("cbb5eea44b056182ab070cf392d8c7e1954c2ddf15072fc1d29b5f9e7020feda") as doc:
        require(len(doc) == 31, "T07-C029")
        check_column(doc[13], "53", [
            ("3E62", "昆明宇隆光电技术有限公司", "OPTOLONG OPTICS CO., LTD"),
            NAMES[0][1:],
            ("7E52", "昆山上善真空科技有限公司", "KUNSHAN EXCELLENT VACUUM TECHNOLOGY CO.,LTD"),
        ])
        check_column(doc[19], "59", [
            NAMES[1][1:],
            ("3C39", "翟柯公司", "ZYGO CORPORATION"),
        ])
    with archived("12c9069e9b8b2cf5e1b1ec355e7f991bac6b6bc71f7dc4c5300778b3ecb848ca") as doc:
        first = " ".join(doc[0].get_text().split())
        require(len(doc) == 22 and "Oct. 15, 2006" in first and
                "Kunming United Optics Corporation" in first and
                "United Optics was launched in 2001" in first, "T07-C030")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="check draft, exhibitor list and 2006 report")
    args = cli.parse_args()
    result = verify(read(STEM.with_suffix(".csv")))
    if args.pdf:
        check_pdf(*result)
    print(f"PASS {len(ITEMS)} items, {len(BOOK)} bibliography entries, PDF={args.pdf}. "
          "Read live sources and assess claims separately.")
