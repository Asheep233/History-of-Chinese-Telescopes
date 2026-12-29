"""Check the two Pentax 150 mm price comparisons. No network. Optional local copies."""
import argparse
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("FACT-04-pentax-150")
FIELDS = ("原文定位 原文主张 联读定位 核对项 来源键 原件日期 原始证据 原件定位 核读UTC 响应字节 SHA256 "
          "型号 税前镜筒JPY 税前赤道仪JPY 电源口径 BW10数量 税前组合JPY 含税组合JPY 证据所及 反证 可信程度及理由 修改建议").split()
SITE = "https://www.ricoh-imaging.co.jp/japan/"
NORMAL = SITE + "products/telescope/normal/"
# URL, version, retrieval UTC, length, digest. HTML dates are deliberately not inferred from the catalogues.
FILES = {
    "dec": (SITE + "support/catalog/pdf/telescope200812.pdf", "2008-12", "2026-12-29T11:48:09Z",
        9889301, "b22561a9c80e0df991d4cca956644051979c9204d53ad9a52c4165a429b51219"),
    "jun": (SITE + "products/catalog/pdf/telescope.pdf", "2008-06", "2026-12-29T11:51:30Z",
        8677104, "686a9deb858c9817e86bf8c8e6d19c8051d0808e4d667c719fec13643f02f739"),
    "s058": (SITE + "news/announce/20081205.html", "2008-12-05", "2026-12-29T11:50:52Z",
        16574, "46994afb432ec25dcff0e323f1fc835b5810243711def6eebde933a17b6fdcd8"),
    "s059": (NORMAL + "index.html", "未署日期", "2026-12-29T11:50:52Z",
        18183, "8f25b358a363aec6322963aa3033635c5cb1bc700592834ff77b33527f228fc3"),
    "groups": (NORMAL + "others.html", "未署日期", "2026-12-29T11:50:53Z",
        22102, "f05e16364103cfa54ad43559bb0eb196d8731726016daaea5b4b11d435a0791c"),
    "sd": (NORMAL + "150sd/spec.html", "未署报价日", "2026-12-29T11:50:54Z",
        27141, "f343135033aad603a6c41f395074afb7e4d400a4cb0a8233d8a9b33642716ab3"),
    "sdp": (NORMAL + "150sdp/spec.html", "未署报价日", "2026-12-29T11:50:54Z",
        28336, "ebcf83904067cac422868e0c3fbc3f48fb4d037c18bd98a7e37d85328597586e"),
}
# Model, two draft positions, tube, number of weights, web set, catalogue set, printed tax-inclusive total.
PAIR = [
    ("150SDP", "B2-P024-L009", "B2-P130-L015", 2480000, 3, 4678800, 4866800, 5110140),
    ("150SD", "B2-P024-L010", "B2-P130-L016", 2680000, 4, 4910800, 5098800, 5353740),
]


def checks():
    for model, loc, app, tube, qty, web, book, gross in PAIR:
        remainder = tube + 28000 + qty * 32000 + 90000 + 4800
        require(web == remainder + 1980000 and book == remainder + 2168000, model)
        require(book - web == 188000 and gross * 100 == book * 105, model)
        for month, key in [("12", "dec"), ("6", "jun")]:
            # The blue SD panel gives the total and four weights, not an itemized invoice.
            power = "含交流电源" + ("（按价复原）" if model == "150SD" else "")
            ref = "T05-S070|Q13" if key == "dec" else "150SDP规格页所链目录"
            yield month + "月目录" + model, key, loc, app + "|B2-P122-L010", ref, (
                model, tube, 2168000, power, qty, book, gross)
        yield "官网规格" + model, model[3:].lower(), app, loc + "|B2-P024-L011", "T05-S059 下级规格 / " + model, (
            model, tube, 1980000, "另购", qty, web, "")
    empty = ("",) * 7
    yield "停产清单", "s058", "B2-P024-L011", "B2-P023-L013|B2-P122-L011", "T05-S058|Q15", empty
    yield "官网分组", "groups", "B2-P024-L011", "B2-P023-L013|B2-P122-L015", "T05-S059 下级页", empty
    yield "日本销售", "s059", "B2-P122-L015", "B2-P023-L013|B2-P024-L011|B2-P122-L011", "T05-S059", empty


def validate(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    prices = read(ROOT / "research/industry/F-b433ae7dbdd0.csv")
    specs = read(ROOT / "research/industry/F-1bc43ceeae6e.csv")
    for n, (model, loc, app, tube, *_) in enumerate(PAIR):
        body = source[loc]["原文合行"].replace(",", "").split("｜")
        record = source[app]["原文合行"].split("｜")
        price, spec = prices[26 + n], specs[34 + n]
        require(body[0] == spec["型号"].split()[-1] == model and
                body[1].replace("／", "/") == price["规格"] == spec["规格"], model)
        require(record[2].replace(" ", "") == price["品牌型号"].replace(" ", "") == "宾得" + model, model)
        require(body[-1] == record[5] == price["金额"] == str(tube), model)
        require((price["年度"], price["币种"], price["性质"], price["来源"]) ==
                ("2008-12", "JPY", "税前单筒建议价", "S070"), model)
    ledger = read(SOURCE)
    for line, key, label in [(1124, "s058", "T05-S058"), (1125, "s059", "T05-S059"), (1136, "dec", "T05-S070")]:
        src = ledger[line - 2]
        require((src["模块内键"], src["原址"]) == (label, FILES[key][0]), label)
    ref = {r["键"]: r for r in read(OUT.with_name("price-sources.csv"))}
    for q, key in [("Q13", "dec"), ("Q15", "s058")]:
        url, _, _, size, digest = FILES[key]
        require((ref[q]["网址"], ref[q]["响应字节"], ref[q]["SHA256"]) == (url, str(size), digest), q)
    data = {r["核对项"]: r for r in rows}
    require(len(data) == len(rows) == 9 and set(data) == {x[0] for x in checks()}, "coverage")
    for name, key, loc, related, label, values in checks():
        r = data[name]
        url, date, at, size, digest = FILES[key]
        require(list(r) == FIELDS and all(t is not None for t in r.values()), name)
        require(all(r[f].strip() for f in FIELDS[:11] + FIELDS[18:]), name)
        require((r["原文定位"], r["原文主张"], r["联读定位"]) == (loc, source[loc]["原文合行"], related), name)
        require(all(k in source for k in related.split("|")), name)
        require((r["来源键"], r["原件日期"], r["原始证据"]) == (label, date, url) and url in notes, name)
        require((r["核读UTC"], r["响应字节"], r["SHA256"]) == (at, str(size), digest), name)
        require([r[f] for f in FIELDS[11:18]] == list(map(str, values)), name)
    for model, _, _, tube, qty, web, book, _ in PAIR:
        require(f"|{model}|{tube:,}|{qty}|{web:,}|{book:,}|{book-web:,}|" in notes, model)
    return source


def draft(source):
    items = groups(source)
    with open_book() as book:
        for n in [23, 24, 122, 130, 148]:
            page = book[n - 1]
            cells = dict(tables(page, items[n], text_lines(page, items[n])))
            for loc, row in items[n]:
                if row["类型"] == "表行":
                    require("｜".join(cells[loc]) == row["原文合行"], loc)
            if n == 148:
                links = page_links(page, items[n])
                for line, key in [(7, "s058"), (8, "s059"), (19, "dec")]:
                    require(links[f"B2-P148-L{line:03}"]["uri"] == FILES[key][0], key)


def local_copy(root, key):
    url, _, _, size, digest = FILES[key]
    path = root / (key + Path(url).suffix)
    require(path.is_file() and path.stat().st_size == size, (key, "length"))
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, (key, "version"))
    if path.suffix == ".pdf":
        return  # Image pages require visual inspection.
    raw = re.sub("<!--.*?-->", "", data.decode("utf-8"), flags=re.S)
    text = "".join(unescape(re.sub("<[^>]+>", " ", raw)).split())
    if key == "groups":
        first = raw.split("<h5>天体望遠鏡システム</h5>")[1].split("<h5>大型天体望遠鏡システム</h5>")[0]
        require('href="150sdp/"' in first and 'href="150sd/"' in first, key)
    elif key == "s058":
        require(re.findall(r"PENTAX150SDP?", text) == ["PENTAX150SDP"] and "受注生産品の大型鏡筒" in text, key)
    elif key == "s059":
        require("2009年1月" in text and "国内での販売を終了" in text and "others.html" in raw, key)
    else:
        model, _, _, tube, qty, web, *_ = PAIR[0 if key == "sdp" else 1]
        require(text.count(model + "鏡筒本体（※受注生産）") == 2, key)
        require(("/japan/products/catalog/pdf/telescope.pdf" in raw) == (key == "sdp"), key)
        for term in [f"{web:,}円", "電源,アイピースは別売", f"{tube:,}円", "1,980,000円", "28,000円",
                     f"{qty}個{qty * 32000:,}円", "BH-180", "90,000円", "4,800円", "AD－3", "188,000円"]:
            require(term in text, (key, term))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="verify the original draft text, tables and links")
    cli.add_argument("--copies", type=Path, help="directory with the seven files named in the report")
    args = cli.parse_args()
    records = read(STEM.with_suffix(".csv"))
    result = validate(records, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(result)
    if args.copies:
        for name in FILES:
            local_copy(args.copies, name)
    print(f"PASS {len(records)} Pentax records, draft={args.pdf}, copies={bool(args.copies)}.")
