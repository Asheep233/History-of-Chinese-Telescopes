"""Reconcile US S11100 price records with draft page 68. No network."""
import argparse
from decimal import Decimal
import gzip
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, tables, text_lines

STEM = OUT.with_name("FACT-04-evostar-2026")
TOPICS = ROOT / "research/topics"
LOC = "B2-P068-L013"
FIELDS = ("原文定位 原文主张 关联记录 核对项 日期及性质 来源 原址 核读定位 取件方式 取件UTC 存档时刻UTC "
          "响应字节 响应SHA256 解压后字节 解压后SHA256 原件位置 货号 状态 标价USD 划线价USD 工资月数 "
          "人均收入月数 证据所及 反证或限制 可信程度及理由 修改建议").split()
MAKER = "https://www.skywatcherusa.com/products/evostar-80ed"
DEALER = "https://agenaastro.com/sky-watcher-evostar-80-apo-refractor-s11100.html"
# Source, original URL, capture timestamp (empty for current pages)
PAGES = {
    "一月官网": ("Q39", MAKER, "20260106004212"),
    "二月零售": ("Agena", DEALER, "20260217034503"),
    "四月零售": ("Agena", DEALER, "20260410214710"),
    "年末官网": ("Q39", MAKER, ""),
    "年末零售": ("Astroworld", "https://astroworldtelescopes.com/products/sky-watcher-evostar-80ed-apo", ""),
    "二手另号": ("Sky-Watcher USA", "https://www.skywatcherusa.com/products/used-evostar-80ed-apo-refractor", ""),
    "工资指数": ("Q21", "https://www.ssa.gov/oact/cola/AWI.html", ""),
    "人均收入": ("C/C-N04", "https://fred.stlouisfed.org/data/A229RC0A052NBEA", ""),
}
# Page, manufacturer number or used-page SKU, status, displayed price, crossed-out price
TESTS = {
    "一月官网": ("一月官网", "S11100", "OutOfStock", "1080", ""),
    "二月零售": ("二月零售", "S11100", "NewCondition / InStock", "599.99", "1080"),
    "四月零售": ("四月零售", "S11100", "NewCondition / InStock", "599.99", "1080"),
    "焦距与附件": ("二月零售", "S11100", "说明栏", "", ""),
    "倍率异文": ("四月零售", "S11100", "说明栏", "", ""),
    "年末官网": ("年末官网", "S11100", "Discontinued / OutOfStock", "1080", ""),
    "年末零售": ("年末零售", "S11100", "NewCondition / InStock", "1080", ""),
    "二手另号": ("二手另号", "SU11100", "Used / OutOfStock", "639.97", ""),
    "工资指数": ("工资指数", "", "年度指数", "", ""),
    "人均收入": ("人均收入", "", "年度人均", "", ""),
}
# Hash of the HTML after removing gzip where applicable.
ARCHIVE = {
    "一月官网": "dab2fc46b056d1f4c214de8d2c585d1cdb4808f9763181e05345d614058a905e",
    "二月零售": "7920181af107b9f7276669b5327cd1e64fe2d53d9624eb38eb8359c6356be473",
    "四月零售": "552d0785e65a27adacaed0d2689fdff1cd38c9ea0dcb67cd521d28bc8aaeccba",
}


def baseline():
    s = {r["定位ID"]: r for r in read(S00)}
    q = {r["键"]: r for r in read(OUT.with_name("price-sources.csv"))}
    source = {r["模块内键"]: r["原址"] for r in read(SOURCE)}
    for src, page, key in (("Q21", "工资指数", "C/C-N03"), ("Q39", "年末官网", "C/C-N55")):
        require(q[src]["关联旧键"] == key and q[src]["网址"] == source[key] == PAGES[page][1], src)
    require(source["C/C-N04"] == PAGES["人均收入"][1], "FRED")
    change, = [r for r in read(OUT.with_name("price-changes.csv")) if r["提案号"] == "PRC-015"]
    original = s[LOC]["原文合行"]
    require((change["定位ID"], change["依据键"], change["原片段"], change["提议文字"]) ==
            (LOC, "Q39", original.split("｜")[1], "SW Evostar 80ED（S11100）"), "PRC-015")
    first = read(TOPICS / "F-0726bd9a1944.csv")[54]
    require(first == read(TOPICS / "F-508f301739e5.csv")[54], "C-N55 copies")
    require((first["编号"], first["原始URL"], first["核查日期"]) == ("C-N55", MAKER, "2026-12-12"), "C-N55")
    old = read(TOPICS / "F-2f8279f15a39.csv")[46]
    require(old == read(TOPICS / "F-e9262d8d87dd.csv")[46], "C15 copies")
    require([old[k] for k in "任务 型号 报价日期 市场 币种 金额 出处 分母口径".split()] ==
            ["C15", "Sky-Watcher Evostar 80ED S11100", "2026-12-12访问", "US", "USD", "1080",
             "C-N55", "2025美国SSA/BEA"], "C15")
    income = read(TOPICS / "F-5cfdb8f6ae98.csv")[5]
    awi, dpi = (Decimal(income[k]) for k in ("美国SSA年工资指数USD", "美国BEA人均可支配收入USD"))
    require((income["研究截面"], income["实际统计年份"], awi, dpi) ==
            ("2026", "2025", Decimal("72800.33"), 67221), "2025 denominators")
    months = {v: tuple(f"{Decimal(v) * 12 / y:.3f}" for y in (awi, dpi)) for v in ("599.99", "1080")}
    require(months["1080"] == (old["工资月数"], old["人均可支配收入月数"]), "original months")
    return s, months


def check_page(r, page, notes):
    source, url, ts = PAGES[page]
    link = f"https://web.archive.org/web/{ts}id_/{url}" if ts else url
    require([r[k] for k in ("来源", "原址", "存档时刻UTC", "核读定位")] == [source, url, ts, link], page)
    require(f"]({link})" in notes, page)
    if page == "工资指数":
        require((r["取件方式"], r["取件UTC"], r["响应字节"], r["响应SHA256"]) ==
                ("网页收录，直取 403", "2026-12-29", "", ""), page)
    else:
        require(re.fullmatch(r"2026-12-29T\d\d:\d\d:\d\dZ", r["取件UTC"]), page)
        require(r["响应字节"].isdigit() and re.fullmatch(r"[a-f0-9]{64}", r["响应SHA256"]), page)
    if ts:
        require(ts.startswith(r["日期及性质"][:10].replace("-", "")), page)
        require(r["解压后SHA256"] == ARCHIVE[page] and r["解压后字节"].isdigit(), page)
        if page == "四月零售":
            require(r["取件方式"] == "存档原响应" and r["响应SHA256"] == r["解压后SHA256"]
                    and r["响应字节"] == r["解压后字节"], page)
        else:
            require(r["取件方式"] == "存档原响应（gzip）" and int(r["响应字节"]) < int(r["解压后字节"]), page)
    else:
        require(not (r["解压后字节"] or r["解压后SHA256"]), page)
        if page != "工资指数":
            require(r["取件方式"] == "直读 HTML", page)


def validate(rows, notes):
    source, months = baseline()
    passage = source[LOC]["原文合行"]
    require(passage in notes and "|2026|SW Evostar 80ED（S11100）|1080|0.178|" in notes and
            "|2026|同上|599.99|0.099|" in notes, "replacement rows")
    diff = Decimal("1080") - Decimal("599.99")
    require(f"{diff} 美元" in notes and "600 ÷ 25 = 24" in notes and "600 ÷ 5 = 120" in notes, "kit")
    require(len(rows) == len(TESTS) and {r["核对项"] for r in rows} == set(TESTS), "coverage")
    by_key = {r["核对项"]: r for r in rows}
    for key, (page, sku, status, price, other) in TESTS.items():
        r = by_key[key]
        require(list(r) == FIELDS and all(v is not None for v in r.values()), key)
        require(all(r[k].strip() for k in FIELDS[-4:] + ["原件位置", "日期及性质"]), key)
        require((r["原文定位"], r["原文主张"], r["关联记录"]) == (LOC, passage, "C15|Q39|PRC-015"), key)
        check_page(r, page, notes)
        require(all(r[f] == by_key[page][f] for f in FIELDS[4:15]), key)
        require([r[k] for k in FIELDS[16:20]] == [sku, status, price, other], key)
        require((r["工资月数"], r["人均收入月数"]) == months.get(price, ("", "")), key)
    return source


def draft(source):
    with open_book() as book:
        page, items = book[67], groups(source)[68]
        grid = dict(tables(page, items, text_lines(page, items)))
        for loc in ("B2-P068-L008", LOC):
            require(len(grid[loc]) == 5 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)


def local_html(raw, row):
    """Check either the archived payload or its uncompressed HTML. Never execute scripts."""
    key = row["核对项"]
    if raw.startswith(b"\x1f\x8b"):
        require(len(raw) == int(row["响应字节"]) and sha256(raw).hexdigest() == row["响应SHA256"], key)
        raw = gzip.decompress(raw)
    require(len(raw) == int(row["解压后字节"]) and sha256(raw).hexdigest() == ARCHIVE[key], key)
    doc = raw.decode("utf-8")
    blocks = re.findall(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', doc, re.S)
    product, = [p for p in map(json.loads, blocks) if isinstance(p, dict) and p.get("@type") == "Product"]
    offer = product["offers"]
    if isinstance(offer, list):
        offer, = offer
    require(offer["priceCurrency"] == "USD" and Decimal(str(offer["price"])) == Decimal(row["标价USD"]), key)
    require(offer["availability"].split("/")[-1] == row["状态"].split()[-1], key)
    if key == "一月官网":
        # Some localized pages label the offer USD even when the storefront uses HKD.
        require('Shopify.country = "US"' in doc and 'Shopify.currency = {"active":"USD"' in doc,
                (key, "US storefront currency"))
        require(product["sku"] == "S11100" and product["name"] == "EvoStar 80ED Apo Refractor", key)
        require("5mm and 25mm" in product["description"] and "600mm focal length" in doc, key)
        return
    require(product["sku"] == "T-ZZSW-S11100" and product["name"].endswith("# S11100"), key)
    require(offer["itemCondition"].endswith("/NewCondition") and offer["url"] == DEALER, key)
    lines = doc.split("\n")
    # The repeated tab markup further down the page is not another price.
    def part(a, b):
        return " ".join(unescape(re.sub("<[^>]*>", " ", "\n".join(lines[a-1:b]))).split())

    i = 0 if key == "二月零售" else 74
    j = 0 if key == "二月零售" else 78
    require(part(6368+i, 6369+i) == "Mfg #: S11100", key)
    require(part(7189+i, 7199+i) == "$599.99 $1,080.00" and
            "line-through" in "\n".join(lines[7188+i:7199+i]), key)
    require("In Stock" in part(7563+i, 7566+i) and "closeout" in part(8085+j, 8088+j), key)
    kit = part(7905+j, 8001+j)
    for term in ("600mm focal length", "8x50", "2-inch dielectric diagonal", "foam-lined aluminum case",
                 "tube rings", "V-style dovetail", "25mm LET/5 Planetary", "30x/120x"):
        require(term in kit, (key, term))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="check draft table and header")
    cli.add_argument("--copies", type=Path, help="directory containing three archived TIMESTAMP.html files")
    args = cli.parse_args()
    entries = read(STEM.with_suffix(".csv"))
    original = validate(entries, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(original)
    if args.copies:
        for entry in entries:
            if entry["核对项"] in ARCHIVE:
                local_html((args.copies / (entry["存档时刻UTC"] + ".html")).read_bytes(), entry)
    print(f"PASS {len(entries)} records, S11100 comparison, PDF={args.pdf}, local HTML={bool(args.copies)}.")
