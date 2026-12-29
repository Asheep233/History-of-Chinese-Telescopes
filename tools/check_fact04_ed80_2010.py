"""Check the 2010 US S11100 quotation separately from the forum comparison. No network. Optional local HTML and draft PDF."""
import argparse
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, tables, text_lines

STEM = OUT.with_name("FACT-04-ed80-2010")
LOC = "B2-P068-L010"
TOPICS = ROOT / "research/topics"
FIELDS = ("原文定位 原文主张 关联记录 核对项 日期及性质 来源 原址 核读定位 存档时刻UTC 留存字节 留存SHA256 "
          "货号 官网标价USD 年工资指数USD 工资月数 原件位置 证据所及 反证或限制 可信程度及理由 修改建议 复查日UTC").split()
SITE = "http://www.skywatcherusa.com:80/"
ITEM = "telescope-pro-80-ed-apo-s11100.html"
FORUM = ("https://github.com/Asheep233/History-of-Chinese-Telescopes/blob/"
         "5cc00478cb594815f5e99c956690f685279ae871/review/screening/FACT-04-forum-prices.csv#L3-L6")
COPIES = {
    "5月分类页": ("20100525105653", SITE + "products/telescopes/ed-apo-refractor-optical-tube-assemblys/",
        33198, "63894a45eb882a6967b4ee6d5ce905cd76b4159bf3fbb9f5230e906c8ca6e3b1"),
    "1月商品页": ("20100127040252", SITE + ITEM,
        48198, "25b8cc4da1346c5ba5274fd7dd26a0396a3fb34f6f3ca6dda29c4944d3b65700"),
    "活动清单": ("20100115180401", SITE + "sky-watcher-fall-rebates.html",
        40202, "30231aaa02c31fed73b8306ba494dcdcf2c8b75295f28ffe5ea6881ce3d8acf2"),
    "税费说明": ("20100522233656", SITE + "support/index.php?_m=knowledgebase&_a=viewarticle&kbarticleid=4",
        20971, "6e64f50142d9013ef94c600dfe21588aaa601fd1298fbe302880730c81c66178"),
}


def validate(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    passage = source[LOC]["原文合行"]
    change, = [r for r in read(OUT.with_name("price-changes.csv")) if r["提案号"] == "PRC-013"]
    require((change["定位ID"], change["依据键"], change["原片段"]) == (LOC, "Q36", passage), "PRC-013")
    q = {r["键"]: r for r in read(OUT.with_name("price-sources.csv"))}
    n49 = read(SOURCE)[281]
    require(n49["模块内键"] == q["Q36"]["关联旧键"] == "C/C-N49" and
            n49["原址"] == q["Q36"]["网址"] and "272220-" in n49["原址"], "Q36")
    require(q["Q21"]["关联旧键"] == "C/C-N03" and "ssa.gov/oact/cola/AWI.html" in q["Q21"]["网址"], "Q21")
    old = read(TOPICS / "F-2f8279f15a39.csv")[28]
    require(old == read(TOPICS / "F-e9262d8d87dd.csv")[28], "2010 ledger versions")
    require([old[k] for k in "任务 型号 报价日期 市场 币种 金额 出处".split()] ==
            ["C15", "新ED80（品牌未明）", "2010-05-20", "US", "USD", "499", "C-N49"], "old comparison")
    income = read(TOPICS / "F-5cfdb8f6ae98.csv")[2]
    wage = Decimal(income["美国SSA年工资指数USD"])
    personal = Decimal(income["美国BEA人均可支配收入USD"])
    require((income["实际统计年份"], wage, personal) == ("2010", Decimal("41673.83"), 36532), "denominators")
    require(passage.split("｜")[:4] == ["2010", old["型号"], old["金额"], old["工资月数"]], LOC)
    for price, months, other in [(old["金额"], old["工资月数"], old["人均可支配收入月数"]), ("695", "0.200", "0.228")]:
        annual = Decimal(price) * 12
        require((months, other) == (f"{annual / wage:.3f}", f"{annual / personal:.3f}"), price)
    require(passage in notes and "|2010|SW PRO 80 ED APO（S11100）|695|0.200|美国官网标价，5 月存档|" in notes, LOC)
    require(len(rows) == 6 and {r["核对项"] for r in rows} == set(COPIES) | {"原论坛记录", "工资口径"}, "coverage")
    for r in rows:
        key = r["核对项"]
        require(list(r) == FIELDS and all(v is not None for v in r.values()), key)
        require(all(r[k].strip() for k in FIELDS[15:]), key)
        require((r["原文定位"], r["原文主张"], r["关联记录"], r["复查日UTC"]) ==
                (LOC, passage.partition("｜")[2], "C15|PRC-013", "2026-12-29"), key)
        meta = ("", "", "")
        if key in COPIES:
            ts, url, size, digest = COPIES[key]
            dt = datetime.strptime(ts, "%Y%m%d%H%M%S")
            meta = (dt.strftime("%Y-%m-%dT%H:%M:%SZ"), str(size), digest)
            link = f"https://web.archive.org/web/{ts}id_/{url}"
            date, src = dt.strftime("%Y-%m-%d 留存"), "Sky-Watcher USA"
        elif key == "原论坛记录":
            url, link = n49["原址"], FORUM
            date, src = "2010-05-21 回帖", "Q36|C/C-N49"
            require("100ED" in r["证据所及"] and "PRC-013" in r["修改建议"], key)
        else:
            url = link = q["Q21"]["网址"]
            date, src = "2010 统计年", "Q21|C/C-N03"
        require((r["存档时刻UTC"], r["留存字节"], r["留存SHA256"]) == meta, (key, "version"))
        require((r["日期及性质"], r["来源"], r["原址"], r["核读定位"]) == (date, src, url, link), key)
        require(link in notes, (key, "notes"))
        price = ("S11100", "695") if key in {"5月分类页", "1月商品页", "工资口径"} else ("", "")
        ratio = (str(wage), "0.200") if key == "工资口径" else ("", "")
        require((r["货号"], r["官网标价USD"]) == price and (r["年工资指数USD"], r["工资月数"]) == ratio, key)
    return source


def draft(source):
    with open_book() as book:
        page, items = book[67], groups(source)[68]
        grid = dict(tables(page, items, text_lines(page, items)))
        for loc in ("B2-P068-L008", LOC):
            require(len(grid[loc]) == 5 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)


def words(block):
    return " ".join(unescape(re.sub("<[^>]*>", " ", block)).split())


def local_copy(root, key):
    # These checks apply only to the four specific archived responses.
    ts, _, size, digest = COPIES[key]
    path = root / f"sw10-{ts}.txt"
    require(path.is_file() and path.stat().st_size == size, (key, "length"))
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, (key, "file"))
    html = re.sub("<!--.*?-->", "", data.decode("cp1252", errors="replace"), flags=re.S)
    text = words(html).replace("”", '"')
    if key == "活动清单":
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", html, re.I | re.S)
        ids = [s for s in map(words, cells) if re.fullmatch(r"S\d{5}", s)]
        require(len(ids) == 60 and len(set(ids)) == 45 and "S11100" not in html, key)
        require("Through January 31, 2010" in text and "participating dealers only" in text, key)
        return
    if key == "税费说明":
        require("Article ID: 4" in text and "orders sent within the state of California" in text, key)
        return
    if key == "5月分类页":
        item = html.split('class="ProductTitle"')[1].split("<form")[0]
        require(f'href="/{ITEM}"' in html.split('class="ProductTitle"')[0][-100:], key)
        require("PRO 80 ED APO SKU: S11100" in words(item) and "Our price: $695.00" in words(item), key)
        require("foam-lined metal carrying cases" in text and "without optical accessories" in text, key)
    else:
        prices = re.findall(r'<span id="product_price"[^>]*>([^<]+)</span>', html)
        require(prices == ["$695.00", "$695.00"] and 'id="product_code">S11100</td>' in html, key)
        require("80mm Focal Length 600mm F-Ratio F/7.5" in text and "foam lined aluminum" in text, key)
    require("tube rings provided with SW ED-APO models 80ED" in text, key)
    parts = text.split("Included Components for Selected Models")[1].split("SW PRO ED-APO models")[1]
    for name in ["8x50mm viewfinder with bracket", '2" dielectric diagonal', "LE20mm and LE5mm",
                 '1.25" focuser adaptor', "tube ring attachment hardware", "EQ5PRO Mount"]:
        require(name in parts, (key, name))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="verify the original table on draft page 68")
    cli.add_argument("--copies", type=Path, help="directory with four unmodified sw10-TIMESTAMP.txt files")
    args = cli.parse_args()
    items = read(STEM.with_suffix(".csv"))
    result = validate(items, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(result)
    if args.copies:
        for name in COPIES:
            local_copy(args.copies, name)
    print(f"PASS {len(items)} price records, draft={args.pdf}, local HTML={bool(args.copies)}.")
