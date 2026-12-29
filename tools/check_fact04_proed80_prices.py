"""Check the ProED 80 price ledger. No network. Optional local HTML and draft PDF."""
import argparse
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, tables, text_lines

STEM = OUT.with_name("FACT-04-proed80-prices")
LOC = "B2-P068-L011"
TOPICS = ROOT / "research/topics"
FIELDS = ("原文定位 原文主张 关联记录 核对项 日期及性质 来源 原址 核读定位 存档时刻UTC 留存字节 留存SHA256 "
          "80毫米标价USD 80毫米特价USD 原件位置 证据所及 反证或限制 可信程度及理由 修改建议 复查日UTC").split()
ITEM = "proed-80mm-doublet-apo-refractor.html"
CAT = "ed-apo-refractors/proed-doublet-apo-refractors"
JAN = "http://skywatcherusa.com/"
FEB = "http://skywatcherusa.com:80/"
JUL = "http://www.skywatcherusa.com:80/sizzlingsummersavings"
CN = "http://www.cloudynights.com:80/topic/525651-choosing-the-right-equipment-on-a-budget/"
# Timestamp and original URL are paired exactly as returned by the archive.
COPIES = {
    "1月目录": ("20160124035726", JAN + CAT + ".html", 35683,
        "d8a7137856f10ccb462588f04df2d115778361cd4a993c8e7b663de236780c91"),
    "2月目录": ("20160224144938", FEB + CAT + ".html", 35683,
        "34d6b20f337079743183ea7845660c40a38a391e692474f445e09b04a15bd58b"),
    "选购清单": ("20160206153930", CN, 181547,
        "badff8d3aa00e11dc7884362ed28ffdb720328616f49af35167862521c40c8cf"),
    "夏季促销页": ("20150706002946", JUL + ".html", 42732,
        "afab64f7111cb81cb2ccd71128f191897b990fa2dac0c50b30257439e871bb10"),
    "夏季商品页": ("20150707003929", JUL + "/" + ITEM, 57202,
        "b060e236a43e5d6d3ab585c74ea619ebe5ad9cb659eba6aff3a463345c5fd4ae"),
    "冬季商品页": ("20151228234424", FEB + CAT + "/" + ITEM, 50893,
        "4eba936988c2053b5174ab901fa2aefc198bf9d1517c682786139397de22c327"),
    "次年商品页": ("20160315181938", JAN + CAT + "/" + ITEM, 50292,
        "9f8e86cb4d1b479463b391f9bb8d51fb8e61cad5ae7b214f29c817d6f93e1493"),
}
SINGLE_PRICE = {"1月目录", "2月目录", "选购清单", "次年商品页"}
ADS = {
    "夏季广告": "https://wkbpic.com/wkbx/SA/SKY%20and%20TeleScope%20%202015/Issues/Sky%20%26%20Telescope_August2015.pdf#page=10",
    "冬季广告": "https://wkbpic.com/wkbx/SA/SKY%20and%20TeleScope%20%202015/Issues/Sky%20%26%20Telescope_December2015.pdf#page=13",
}


def price_base(source):
    income = read(TOPICS / "F-5cfdb8f6ae98.csv")[3]
    require(income["实际统计年份"] == "2016", "income year")
    wage = Decimal(income["美国SSA年工资指数USD"])
    personal = Decimal(income["美国BEA人均可支配收入USD"])
    require((wage, personal) == (Decimal("48642.15"), 42910), "denominators")
    ledger = read(TOPICS / "F-2f8279f15a39.csv")[29:31]
    require(ledger == read(TOPICS / "F-e9262d8d87dd.csv")[29:31], "ledger versions")
    require(len(ledger) == 2, "price pair")
    for r, price in zip(ledger, ("649", "579")):
        require((r["任务"], r["型号"], r["报价日期"], r["币种"], r["金额"], r["出处"]) ==
                ("C15", "Sky-Watcher ProED 80", "2016-01/02", "USD", price, "C-N47 C-N48"), price)
        annual = 12 * Decimal(price)
        require(r["工资月数"] == f"{annual / wage:.3f}" and
                r["人均可支配收入月数"] == f"{annual / personal:.3f}", price)
    passage = source[LOC]["原文合行"]
    require(passage.split("｜")[2:4] == ["649", ledger[0]["工资月数"]], LOC)
    change, = [r for r in read(OUT.with_name("price-changes.csv")) if r["提案号"] == "PRC-014"]
    require(change["定位ID"] == LOC and change["依据键"] == "Q37", "PRC-014")
    return passage.partition("｜")[2]


def validate(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    claim = price_base(source)
    raw = read(SOURCE)
    q37, = [r for r in read(OUT.with_name("price-sources.csv")) if r["键"] == "Q37"]
    n47, n48 = raw[279:281]
    require(n47["模块内键"] == "C/C-N47" and "525651-" in n47["原址"], "N47")
    require(n48["模块内键"] == q37["关联旧键"] == "C/C-N48" and n48["原址"] == q37["网址"], "Q37")
    entries = {r["核对项"]: r for r in rows}
    require(len(rows) == 10 and set(entries) == set(COPIES) | set(ADS) | {"行情回帖"}, "coverage")
    for key, r in entries.items():
        require(list(r) == FIELDS and all(v is not None for v in r.values()), key)
        require(all(r[k].strip() for k in FIELDS[:8] + FIELDS[13:]), key)
        require((r["原文定位"], r["原文主张"], r["关联记录"], r["复查日UTC"]) ==
                (LOC, claim, "C15|PRC-014", "2026-12-29"), key)
        prices = ("649", "" if key in SINGLE_PRICE else "579")
        require((r["80毫米标价USD"], r["80毫米特价USD"]) == prices, (key, "prices"))
        if key in COPIES:
            ts, url, size, digest = COPIES[key]
            dt = datetime.strptime(ts, "%Y%m%d%H%M%S")
            meta = (dt.strftime("%Y-%m-%dT%H:%M:%SZ"), str(size), digest)
            link = f"https://web.archive.org/web/{ts}id_/{url}"
            if url == CN:
                url, link = n47["原址"], link + "#entry7020370"
                require(r["来源"] == "C/C-N47" and "Exos-2GT" in r["反证或限制"], key)
                require(r["日期及性质"] == "2016-01-26 发帖", key)
            else:
                require(r["日期及性质"] == dt.strftime("%Y-%m-%d 留存"), key)
        else:
            meta = ("", "", "")
            expected = {"夏季广告": "2015-08 刊期", "冬季广告": "2015-12 刊期", "行情回帖": "2016-02-12 发帖"}
            require(r["日期及性质"] == expected[key], key)
            link = ADS.get(key, q37["网址"] + "#findComment-7051508")
            url = link.split("#")[0]
        require((r["存档时刻UTC"], r["留存字节"], r["留存SHA256"]) == meta, (key, "version"))
        require((r["原址"], r["核读定位"]) == (url, link) and link in notes, (key, "links"))
    require(entries["行情回帖"]["来源"] == "C/C-N48|Q37", "forum price")
    for key in ("冬季商品页", "次年商品页"):
        require("冲突" in entries[key]["反证或限制"] or "No" in entries[key]["反证或限制"], key)
    return source


def draft(source):
    with open_book() as book:
        page, items = book[67], groups(source)[68]
        grid = dict(tables(page, items, text_lines(page, items)))
        for loc in ("B2-P068-L008", LOC):
            require(len(grid[loc]) == 5 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)


def words(block):
    return " ".join(unescape(re.sub("<[^>]*>", " ", block)).split())


def table_rows(block):
    return [words(row) for row in re.findall(r"<tr>(.*?)</tr>", block, re.S)]


def local_copy(root, key):
    # Parse only the pinned HTML versions. Comments can contain a second table.
    ts, url, size, digest = COPIES[key]
    path = root / f"pro80-{ts}.txt"
    require(path.is_file() and path.stat().st_size == size, (key, "length"))
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, (key, "file"))
    page = data.decode("utf-8")
    html = re.sub("<!--.*?-->", "", page, flags=re.S)
    if url == CN:
        first = html.split("id='post_id_7020370'")[1].split("id='post_id_7020387'")[0]
        require("2016-01-26T16:55:09+00:00" in first and "Seheren" in first, key)
        body = words(first.split('itemprop="commentText"')[1].split("</div>")[0])
        scopes, mounts = body.split("Mounts.", 1)
        require("Sky Watcher ProED 80mm - $649" in scopes and "$579" not in scopes, key)
        require("Bresser Exos-2GT Go-To - $579" in mounts, key)
        return
    if url.endswith(ITEM):
        item = html.split('<div class="product-shop">')[1]
        product, info = item.split('<div class="short-description">', 1)
        require("S11100" in product and "20 mm and 5 mm" in words(info.split("</div>")[0]), key)
        specs = info.split('id="product-attribute-specs-table"')[1].split("</table>")[0]
        rows = table_rows(specs)
        if key == "夏季商品页":
            require(len(rows) == 17 and not any(r.startswith(("Diagonal", "Tube Rings")) for r in rows), key)
            hidden = page.split('id="product-attribute-specs-table"')[1].split("</table>")[0]
            rows = table_rows(" ".join(re.findall("<!--(.*?)-->", hidden, re.S)))
        require(len(rows) == 30 and "Diagonal No" in rows and "Tube Rings No" in rows, key)
        require(sum(r.endswith(" No") for r in rows) == 13, key)
    else:
        rows = None
        listing = html.split('<ul class="products-grid">')[1]
        product = listing.split('<li class="item first">')[1].split("</li>")[0]
        other = listing.split('<li class="item last">')[1].split("</li>")[0]
        expected = "/sizzlingsummersavings/" if url.startswith(JUL) else "/" + CAT + "/"
        require(expected + ITEM in product and "AllView Mount" in other, key)
        require('id="product-price-237"' in other and "$999.00" in other, key)
    require("ProED 80mm Doublet APO Refractor" in product and 'id="product-price-11"' in product, key)
    amounts = re.findall(r"\$[\d,]+\.\d\d", words(product))
    require(amounts == (["$649.00"] if key in SINGLE_PRICE else ["$649.00", "$579.00"]), key)
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="verify the original table on draft page 68")
    cli.add_argument("--copies", type=Path, help="directory with seven unmodified pro80-TIMESTAMP.txt files")
    args = cli.parse_args()
    items = read(STEM.with_suffix(".csv"))
    result = validate(items, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(result)
    if args.copies:
        compared = {name: local_copy(args.copies, name) for name in COPIES}
        require(compared["夏季商品页"] == compared["冬季商品页"] == compared["次年商品页"],
                "three versions of the 30-row table")
    print(f"PASS {len(items)} price records, draft={args.pdf}, local HTML={bool(args.copies)}.")
