"""Check dated price records, catalog pages, linked images and two manual copies offline."""
import argparse
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

from check_bibliography import ROOT, read, require

CASES = ROOT/"research/cases"


def words(s):
    return " ".join(unescape(re.sub(r"<[^>]*>", " ", s)).split())


def pricing(data):
    for key, date, price in (("C7-P0", "1 June 2003", None),
                             ("C7-P1", "17 August 2003", "429"),
                             ("C7-P2", "17 August 2003", "429"),
                             ("C7-P3", "5 January 2004", "499"),
                             ("C7-P4", "5 January 2004", "499")):
        src = data[key].decode("latin1")
        require("Orion Prices: "+date in words(src), key)
        if not price:
            require("9895" not in words(src), key)
            continue
        # Some tables have no explicit closing tr. Split on the next start tag.
        table, = [part for part in re.split(r"</?table\b[^>]*>", src, flags=re.I)
                  if "Mdl. 9895" in words(part)]
        item, = [r for r in re.split(r"<tr\b[^>]*>", table, flags=re.I) if "9895" in words(r)]
        require("Optical Tube Assembly (no mount)" in words(table)
                and "orion/telescopes/orion80EDf7.5.html" in item
                and re.search(r'80mm ED 3.15" f7.5 Optical Tube Assembly, Mdl\. 9895 \$'+price+r"\.00",
                              words(item)), key)


def images(data):
    for k in ("C7-80", "C7-100", "C7-80B", "C7-100B"):
        html = data[k].decode("latin1")
        pairs = [a for a in re.findall(r"<a\b[^>]*>.*?</a>", html, re.I | re.S)
                 if "Orion80EDFocuser300300.jpg" in a and "Orion80EDFocuser500476.jpg" in a]
        require(len(pairs) == 1 and 'href="../../orion/graphics/Orion80EDFocuser500476.jpg"' in pairs[0]
                and 'src="../../orion/graphics/Orion80EDFocuser300300.jpg"' in pairs[0], k)
        if "100" in k:
            require(all(f"Orion100edota{size}.jpg" in html for size in ("650146", "828187")), k)
    require("on display" in words(data["C7-80"].decode("latin1")) and
            b"../../orion/pricing.html" in data["C7-80"], "2003 display and price link")


def catalogs(data):
    index = data["KUO-0"].decode("gb18030")
    require('href="80mm_F-6_APO.html"><img' in index and
            'href="102mm_F-7_APO.html">80mm F-6' in index, "80 label and link")
    for model, focus in [("80", '2"'), ("102", '2" or 3"'), ("115", '3"'), ("130", '3"')]:
        title = model+"mm F-"+("6" if model == "80" else "7")+" APO"
        text = words(data["KUO-"+model].decode("gb18030"))
        require(title.replace(" ", "_")+".html" in index and "Model "+title in text and
                "Dual speeds "+focus+" crayford focuser" in text and
                ("carbon fibre" in text) == (model in {"80", "102"}), model)
    for key, tokens in (("SER57", ("110ED", "双分离", "2寸双速无齿")),
                        ("SER297", ("115mm", "805mm", "M63x1", "120mm", "2.5英寸双速", "像场旋转器"))):
        visible = words(data[key].decode("gb18030")).replace(" ", "")
        require(all(s in visible for s in tokens), key)


def issue(data):
    import pymupdf
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        require(len(doc) == 12 and doc.metadata["creationDate"].startswith("D:20030922"), "FAAC date")
        first, contents, review = (" ".join(doc[n].get_text().split()) for n in (0, 1, 4))
        require("Volume 12 Number 9" in first and "September 2003" in first and
                "Riders Hobby 12" in contents and "Jim Frisbie" in review and
                "late August" in review and "fall Orion catalogue" in review, "FAAC issue")
        rows = {}
        for x, y, _, _, word, *_ in doc[11].get_text("words"):
            rows.setdefault(round(y), []).append((x, word))
        lines = {k: " ".join(v for _, v in sorted(pairs)) for k, pairs in rows.items()}
        price, = [y for y, line in lines.items() if "Atlas EQ mount $799.99" in line]
        month, = [y for y, line in lines.items() if "Due in October" in line]
        ota, = [y for y, line in lines.items() if "80mm ED Refractor" in line]
        require(price < month < ota and "$" not in lines[ota], "advertisement rows")


def verify(folder):
    rows = read(CASES/"catalog-versions.csv")
    rec = {r["键"]: r for r in rows}
    require(len(rec) == len(rows) == 25, "catalog addresses")
    for key, r in rec.items():
        require(r["本地核对文件"] in {key+suffix for suffix in (".pdf", ".html", ".jpg")} and
                re.fullmatch("[A-Za-z0-9-]+", key) and len(bytes.fromhex(r["SHA256"])) == 32
                and int(r["字节"]) > 0 and r["核对位置"], key)
        if key != "MEA-UK":
            require(re.match(r"https://web\.archive\.org/web/\d{14}(?:id|if)_/https?://",
                             r["回放或原件网址"]), key)

    def match(a, b):
        return all(rec[a][k] == rec[b][k] for k in ("字节", "SHA256"))

    require(match("C7-P1", "C7-P2") and not match("C7-P3", "C7-P4"), "capture identity")
    note = (ROOT/"review/figures/company-seven.md").read_text("utf-8")
    for key, name in (("TS", "14-1"), ("TL", "14-1-large"), ("FS", "14-2"), ("FL", "14-2-large")):
        require("| "+name+".img | " + "`" + rec["C7-"+key]["SHA256"] + "`" in note, key)
    require(match("C7-FS", "C7-FS2") and match("C7-FL", "C7-FL2"), "2010 focuser images")
    manual = (ROOT/"originals/research/F-d9d648398c5b.pdf").read_bytes()
    require(match("MEA-AR", "MEA-UK") and sha256(manual).hexdigest() == rec["MEA-UK"]["SHA256"]
            and len(manual) == int(rec["MEA-AR"]["字节"]), "T07-C024")
    records = read(CASES/"H01-ed80.csv")
    for key, price in [("C7-P1", "429"), ("C7-P3", "499")]:
        r, = [r for r in records if r["source_id"] == "H01-"+key]
        require(r["amount_USD"] == price and r["origin"] == "C7" and "9895" in r["locator"] and
                r["url"] == rec[key]["回放或原件网址"].replace("id_/", "/"), key)
    if not folder:
        return
    data = {}
    for k, r in rec.items():
        content = (folder/r["本地核对文件"]).read_bytes()
        require(len(content) == int(r["字节"]) and sha256(content).hexdigest() == r["SHA256"], k)
        data[k] = content
    pricing(data)
    images(data)
    catalogs(data)
    issue(data["FAAC09"])
    print("PASS Five price pages, archived image links, six catalog models and FAAC page layout.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="local files named in catalog-versions.csv")
    verify(parser.parse_args().sources)
    print("PASS 25 catalog capture records and the archived manual identity.")
