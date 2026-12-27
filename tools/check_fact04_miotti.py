"""Check the Miotti Q08 transcription offline. No network access or OCR."""
import argparse
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

from check_bibliography import OUT, S00, SOURCE, read, require

AUDIT = OUT.with_name("FACT-04-Miotti.csv")
FIELDS = ("编号 二稿定位 原句要点 证据键 物理页 价目年月 表栏 货号 型号 口径mm 焦距mm 标称焦比 "
          "币种 含税挂牌 原件读数 可信程度及理由 反证或限制 引注建议").split()
# Physical page 33, aligned by model, aperture and focal length. Preserve leading zeroes.
MEADE = [
    (102, 920, "04046011", 4529000, "0409", 2540000),
    (127, 1140, "05096011", 5665000, "0509", 3960000),
    (152, 1370, "06097011", 9590000, "0609", 5200000),
    (178, 1600, "07097011", 11590000, "0709", 6887000),
]
VIXEN = [("VX3322", "60L"), ("VX3324", "80M"), ("VX3326", "90M"), ("VX3328", "102M")]
PASSAGES = "B2-P021-L001|B2-P129-L015"
BIB = "B2-P146-L026"
HASH = "4e30f5d1890e29d8ffa541a866fcfb81f26a79553b845a48d26deb4528d15b09"
SIZE = 5845775


def check(rows, lines, note):
    require(len(rows) == 12, "Q08 row count")
    q, = [s for s in read(OUT.with_name("price-sources.csv")) if s["键"] == "Q08"]
    ref, = [r for r in read(OUT) if r["首定位"] == BIB]
    link, copy = urlsplit(ref["网址"]), urlsplit(q["网址"])
    require(q["关联旧键"] == ref["模块内键"] == "T05-S018" and ref["原表行"] == "1084" and
            read(SOURCE)[1082]["原址"] == ref["网址"], "Miotti bibliography")
    require((link.scheme, link.fragment, copy.scheme, copy.fragment) ==
            ("https", "page=2", "http", "page=37") and
            link._replace(scheme=copy.scheme, fragment=copy.fragment) == copy, "separate URLs")
    require(q["响应字节"] == str(SIZE) and q["SHA256"] == HASH and HASH in note, "Q08 edition")
    require("PREZZI IVA INCLUSA" in note and "fornite senza corredo" in note, "scope")
    changes = {r["提案号"]: r for r in read(OUT.with_name("price-changes.csv"))}
    for loc, proposal in zip(PASSAGES.split("|"), ("PRC-007", "PRC-027")):
        r = changes[proposal]
        require(r["定位ID"] == loc and r["原片段"] in lines[loc]["原文合行"] and
                "Q08" not in r["依据键"].split("|"), "separate US suggestions")
    for i, r in enumerate(rows, 1):
        key = f"MI-{i:02d}"
        require(list(r) == FIELDS and r["编号"] == key and None not in r.values(), key)
        require((r["证据键"], r["价目年月"], r["币种"]) == ("Q08", "1992-06", "ITL"), key)
        require(all(r[f].strip() for f in FIELDS[:9] + FIELDS[12:]), key + " fields")
        price = r["含税挂牌"]
        require(price.isascii() and price.isdigit() and str(int(price)) == price and
                r["原件读数"] == format(int(price), ",").replace(",", "."), key + " lire")
    for i, (d, f, code, value, ota, bare) in enumerate(MEADE):
        for row, group, sku, amount, other in [
                (rows[i], "TELESCOPI MEADE", code, value, ota),
                (rows[i + 4], "OTTICHE INTUBATE MEADE", ota, bare, code)]:
            require(row["物理页"] == "33" and row["二稿定位"] == PASSAGES and
                    (row["表栏"], row["货号"], row["含税挂牌"]) == (group, sku, str(amount)) and
                    (row["型号"], row["口径mm"], row["焦距mm"], row["标称焦比"]) ==
                    (f"{d}ED/APO", str(d), str(f), "f/9") and
                    f"与 {other} " in row["引注建议"], sku)
        diff = int(rows[i]["含税挂牌"]) - int(rows[i + 4]["含税挂牌"])
        table = f"| {d} / {f} | {code} | {value:,} | {ota} | {bare:,} | {diff:,} |"
        require(diff > 0 and note.splitlines().count(table) == 1, code + " subtraction")
    require("452.9 万和 254 万里拉" in note and "不能把差额当作" in note, "p.21 example")
    labels, amounts = [], []
    for i, (r, (code, model)) in enumerate(zip(rows[8:], VIXEN), 1):
        loc, ident = f"B2-P129-L01{i}", f"PRC-03{i}"
        require(r["二稿定位"] == loc and r["物理页"] == "37" and r["表栏"] == "TELESCOPI VIXEN" and
                r["型号"] == "SUPER POLARIS " + model and r["货号"] == code and
                not any(r[f] for f in FIELDS[9:12]), code)
        labels.append(model)
        whole, remainder = divmod(int(r["含税挂牌"]), 10000)
        require(remainder == 0, loc + " whole ten-thousands")
        amounts.append(f"{whole} 万")
        cells = lines[loc]["原文合行"].split("｜")
        require(cells[:6] == ["1992-06", "意大利", "Vixen SP" + model, "SuperPolaris，附件待核",
                              "ITL", r["含税挂牌"]], loc)
        proposal = changes[ident]
        require(proposal["定位ID"] == loc and proposal["依据键"] == "Q08" and
                code in proposal["理由或反证"] and "含增值税" in proposal["提议文字"] and
                ident in r["引注建议"], ident)
    require("、".join(code for code, _ in VIXEN) in note and "、".join(labels) in note and
            "、".join(amounts) + "里拉" in note,
            "Vixen summary")
    return ref["网址"]


def check_pdf(lines, url):
    from pdf_layers import groups, open_book, page_links, text_lines
    pages = groups(lines)
    with open_book() as book:
        for n in (21, 129, 146):
            text_lines(book[n - 1], pages[n])
        link = page_links(book[145], pages[146])[BIB]
        require(link["uri"] == url and link["xref"] == 496, "146.26 annotation")


def check_copy(path):
    import pymupdf
    require(path.stat().st_size == SIZE, "Q08 byte count")
    data = path.read_bytes()
    require(sha256(data).hexdigest() == HASH, "Q08 SHA-256")
    with pymupdf.open(stream=data, filetype="pdf") as book:
        require(len(book) == 47, "Q08 page count")
        for n in (1, 2, 33, 37):
            page = book[n - 1]
            require(len(page.get_images()) == 1 and not page.get_pixmap().is_unicolor,
                    f"Q08 page {n}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check the draft PDF")
    parser.add_argument("--q08", type=Path, help="verify an existing local copy of Q08")
    args = parser.parse_args()
    records = {r["定位ID"]: r for r in read(S00)}
    target = check(read(AUDIT), records, AUDIT.with_suffix(".md").read_text(encoding="utf-8"))
    print("PASS 4 Meade pairs, 4 subtractions, 4 Vixen entries and 6 proposal links")
    if args.pdf:
        check_pdf(records, target)
        print("PASS draft pages 21, 129 and 146, including link 496")
    if args.q08:
        check_copy(args.q08)
        print("PASS local Q08 hash, 47 pages, 4 renders. Scan transcription needs visual review.")
