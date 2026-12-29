"""Cross-check period names against the draft and T05. No network."""
import argparse

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("NAME-01-japan-history")
FIELDS = ("组别 二稿定位 原写法 原名或原件写法 建议名或处理 适用时期 记录键 书目定位 对读来源 "
          "原件链接 原件定位 证据所及 例外与限制 读取方式 响应字节 SHA256 读取日UTC").split()
# Only the Vixen reading has no local response. PDF fragments are physical pages.
DOCS = {
    "vx": ("https://www.vixen.co.jp/corporate/history/",
        "", ""),
    "cartonjp": ("https://carton-opt.co.jp/abouts/",
        "28984", "d4940634f37da52b64aa33b63b1fe4c0fc2281c757d0dceab5468bd15e3fcbbb"),
    "carton": ("https://www.carton-opt.co.jp/english/company.html",
        "9980", "159e97ed892bceac437139f7d28cf9bf4dcad8aac0b119c516d216d824919b41"),
    "ken": ("https://www.kenko-tokina.co.jp/about/history.html",
        "39114", "f8c70ebd98d46274ffc4a63c5ba83526b416a0febafdc9e416b7d616cd9627fe"),
    "keng": ("https://www.kenko-tokina.co.jp/about/en/history.html",
        "12032", "5de19f0c152e86739169a3179105071dc94044f8b927d766447f97bb9952886a"),
    "kaf": ("https://www.kenko-tokina.co.jp/about/affiliates.html",
        "35681", "0a3ecc3f1b1dbc37c21c5b4e26646e3eb9e278cf4f34144db6297669dee4f32f"),
    "kengaf": ("https://www.kenko-tokina.co.jp/about/en/affiliates.html",
        "12857", "49db3f28cd5a742afdea1cb9ec54957496673859413e71fa782cae706c42ed7e"),
    "krec": ("https://www.kenko-tokina.co.jp/recruit/company.html",
        "26708", "25b99f39893f66e8c119f79c5fb2e3a114f475ec6514ca88ddaa6311a9c7cae7"),
    "prod": ("https://www.kenko-tokina.co.jp/catalog/optics_a_2014_light.pdf#page=2",
        "15234355", "507c4ea7adc80297121e7bba5f5575ba009dae418d0b6d2688a0ee7ffcd88139"),
    "ast": ("https://www.astro-opt.co.jp/company.html",
        "15873", "f6620f60acae77c1a0cb15b25de258d823e23e960051ea32d13b8ae2cb1e4e34"),
    "feb": ("https://www.asj.or.jp/geppou/archive_open/1958/pdf/195802.pdf#page=17",
        "9494315", "4295ab68454bc525b085c26376552bc6f36b5a6f84068f3fcb13901f62af174d"),
    "mar": ("https://www.asj.or.jp/geppou/archive_open/1958/pdf/195803.pdf#page=21",
        "19566631", "4b0f84e49f2a1468ad20d5c0447ae0e1494d3c6e1ebb0c6dfe06a2edbcab19b5"),
    "gBiz": ("https://info.gbiz.go.jp/hojin/ichiran?hojinBango=9030001041148",
        "57666", "7240799e444349b5b182414d8bba964824b8e9ad00c6f6921040f0c60241cae3"),
    "museum": ("https://web.archive.org/web/20241117002350id_/https://www.telescope-museum.com/wp-content/uploads/2017/02/6f79020b5c97b33a8bc52d3cb2d8e267.pdf#page=6",
        "4823406", "959ddb67fa19c2d0cc8ef041689073d744bef9bd180480fb5a06a0a8a6a2a270"),
}
# Keyed by group, draft page/line, cited witness and period, not CSV order.
CASES = [
    ("Vixen", 119, 7, "Vixen前身", "vx", "1957", "株式会社光友社", "光友社（Vixen 前身）"),
    ("Vixen", 119, 13, "Vixen", "vx", "1966", "株式会社光友社", "光友社"),
    ("Vixen", 20, 6, "Vixen的前身", "vx", "1969", "ビクセン光学株式会社", "工厂部门另设的公司"),
    ("Vixen", 20, 6, "Vixen的前身", "vx", "1970", "株式会社光友社 → 株式会社ビクセン", "光友社（后改名为 Vixen）"),
    ("Vixen", 119, 15, "Vixen", "vx", "1976", "株式会社ビクセン", "Vixen"),
    ("Vixen", 119, 17, "Vixen", "vx", "1984", "株式会社ビクセン", "Vixen"),
    ("Carton", 119, 12, "Carton", "cartonjp", "1964", "株式会社加藤六次郎商店 → カートン光学株式会社", "Carton（同年改称）"),
    ("Carton", 119, 19, "Carton Siam", "carton", "1988", "Carton Optical (Siam) Co., Ltd.", "Carton Optical (Siam)"),
    ("Carton", 20, 7, "Carton", "cartonjp", "1988", "CARTON（SIAM）OPTICAL / CARTON OPTICAL（SIAM）CO.,LTD.", "Carton 的泰国工厂"),
    ("Kenko", 20, 9, "Kenko", "ken", "1957-09", "株式会社ケンコー", "Kenko"),
    ("Kenko", 20, 9, "上海商贸公司", "ken", "2005-02", "上海肯高商貿有限公司", "上海肯高商贸有限公司"),
    ("Kenko", 20, 9, "上海商贸公司", "keng", "2005-02", "Shanghai KTS Co., Ltd.", "保留英文沿革的异写"),
    ("Kenko", 20, 9, "上海商贸公司", "kaf", "未署日期", "上海肯高商貿有限公司", "上海肯高商贸有限公司"),
    ("Kenko", 20, 9, "上海商贸公司", "kengaf", "未署日期", "Shanghai Kenko Trading Co., Ltd.", "只作名录异写"),
    ("Kenko", 20, 9, "上海商贸公司", "krec", "未署日期", "Shanghai Kenko Trade Co., Ltd.", "只作图注异写"),
    ("Kenko", 20, 9, "上海商贸公司", "prod", "2014-02", "上海肯高商貿有限公司", "上海肯高商贸有限公司"),
    ("Kenko", 20, 9, "Kenko", "ken", "2011-06", "株式会社ケンコー・トキナー", "合并后称 Kenko Tokina"),
    ("Astro", 20, 9, "Astro光学", "ast", "1958 年行与当前商号", "アストロ光学株式会社 / アストロ光学工業株式会社", "按沿革与商号栏分别保留"),
    ("Astro", 20, 9, "Astro光学", "feb", "1958-01-20 印刷发行", "アストロ光学株式会社", "按广告署名"),
    ("Astro", 20, 9, "Astro光学", "mar", "1958-02-20 印刷发行", "アストロ光学工業株式会社", "按广告署名"),
    ("Astro", 20, 9, "Astro光学", "gBiz", "1958-02-04 设立字段", "アストロ光学工業株式会社", "现名及资料库所载设立日"),
    ("Astro", 20, 9, "Astro光学", "museum", "2024-11-17 留存", "アストロ光学 / アストロ光学工業", "保留分列，存疑"),
]
# Bibliography line -> T05 source, evidence URL key, original source map line.
BOOK = {11: ("T05-S003", "vx", 1069), 13: ("T05-S005", "carton", 1071),
        14: ("T05-S006", "ken", 1072), 15: ("T05-S007", "ast", 1073), 16: ("T05-S008", "museum", 1074)}
INDEX = {7: "T05-E003", 12: "T05-E007", 13: "T05-E008", 15: "T05-E010", 17: "T05-E011", 19: "T05-E013"}


def name_records():
    expected = {}
    for group, page, line, old, doc, date, form, advice in CASES:
        loc = f"B2-P{page:03}-L{line:03}"
        b = {"Vixen": 11, "Carton": 13, "Kenko": 14, "Astro": 16 if doc == "museum" else 15}[group]
        ref = INDEX[line] if page == 119 else ("T05-E013" if line == 7 else "CAND-" + loc[3:])
        key = (group, loc, DOCS[doc][0], date)
        require(key not in expected, key)
        expected[key] = old, form, advice, ref, f"B2-P146-L{b:03}", doc
    return expected


def reference_urls():
    ledger = read(SOURCE)
    urls = {}
    for line, (key, doc, index) in BOOK.items():
        entry = ledger[index - 2]
        url = entry["原址"]
        require(entry["模块内键"] == key, key)
        if doc == "museum":
            # Keep the Yamamoto link. The separate Astro reading is a replay of page 6.
            original = DOCS[doc][0].split("id_/")[1]
            require(url.endswith("#page=17") and original == url.split("#")[0] + "#page=6", key)
        else:
            require(url == DOCS[doc][0], key)
        urls[f"B2-P146-L{line:03}"] = url
    return urls


def validate(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    urls = reference_urls()
    annex = {r["索引键"]: r for r in read(OUT.with_name("annex.csv"))}
    timeline = {r["ID"]: r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")}
    candidates = {r["候选号"]: r for r in read(OUT.with_name("candidate-checks.csv"))}
    expected = name_records()
    require(len(rows) == len(expected) == 22, "coverage")
    for r in rows:
        require(list(r) == FIELDS and all(v is not None for v in r.values()), "fields")
        require(all(r[f].strip() for f in FIELDS[:14]), "blank field")
        key = (r["组别"], r["二稿定位"], r["原件链接"], r["适用时期"])
        require(key in expected, key)
        old, form, advice, ref, bib, doc = expected.pop(key)
        loc = r["二稿定位"]
        require((r["原写法"], r["原名或原件写法"], r["建议名或处理"]) == (old, form, advice), key)
        require(old in source[loc]["原文合行"] and (r["记录键"], r["书目定位"]) == (ref, bib), key)
        title = BOOK[int(bib[-3:])][0]
        if ref in candidates:
            row = candidates[ref]
            require(loc == row["关联定位"] and title in row["复读键"].split("|"), ref)
        else:
            row, origin = annex[ref], timeline[ref]
            require(row["对读键"] == origin["来源键及原件位置"] == title, ref)
            if loc.startswith("B2-P119"):
                require(row["定位ID"] == loc and origin["主体"] == old and origin["事件日期"] == key[-1], ref)
            else:
                require(loc == "B2-P020-L007" and row["定位ID"] == "B2-P119-L019", loc)
        link, length, digest = DOCS[doc]
        require((r["响应字节"], r["SHA256"], r["读取日UTC"]) == (length, digest, "2026-12-29"), key)
        require(link in notes and bib in urls, key)
        if doc in ("feb", "mar", "museum", "prod"):
            require("PDF " + link.split("#page=")[1] in r["原件定位"] and "页图" in r["读取方式"], key)
    for term in ("株式会社光友社", "ビクセン光学株式会社", "株式会社ビクセン", "アストロ光学株式会社",
                 "アストロ光学工業株式会社", "上海肯高商貿有限公司", "Carton Optical (Siam)"):
        require(term in notes, term)
    return source, urls


def draft(source, urls):
    items = groups(source)
    with open_book() as book:
        for number in [20, 119, 146]:
            page = book[number - 1]
            lines = text_lines(page, items[number])
            if number == 119:
                grid = dict(tables(page, items[number], lines))
                for n in INDEX:
                    loc = f"B2-P119-L{n:03}"
                    require(len(grid[loc]) == 4 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)
            elif number == 146:
                links = page_links(page, items[number])
                for loc, url in urls.items():
                    require(links[loc]["uri"] == url, loc)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="check draft pages 20, 119 and 146")
    args = cli.parse_args()
    records = read(STEM.with_suffix(".csv"))
    result = validate(records, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(*result)
    print(f"PASS {len(records)} period-name records and {len(DOCS)} references, draft={args.pdf}.")
