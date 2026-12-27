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


def wo_110(data):
    """Compare the two catalog transcriptions before interpreting the market table."""
    import pymupdf
    texts = {k: words(v.decode("latin1")) for k, v in data.items()
             if k.startswith("WO-110-") and k != "WO-110-DE"}
    menu = texts["WO-110-MENU"]
    require("FLT 110 Triplet APO F/7.0 Megrez 110 Doublet ED APO F/5.95" in menu, "WO menu")
    end = "Case Weight 5.3kg"
    tables = []
    for key in ("WO-110-08", "WO-110-12"):
        raw = texts[key]
        start = raw.index("Aperture 110mm")
        table = raw[start:raw.index(end, start)+len(end)]
        require(all(token in table for token in (
            "F/5.95 Focal Length 655mm Objective Type 2 elements",
            'Focuser 2.5"', "1:10 dual speed", '21.5" (546.1mm) Fully Retracted',
            "Tube Weight 9.9lbs. (4.5kg)")), key)
        tables.append(table)
    require(tables[0] == tables[1], "WO specification table")
    alt = texts["WO-110-ALT"]
    require("F/7 Focal Length 770mm Objective Type 3 elements" in alt and
            'Focuser 4"' in alt and "14.5lbs. (6.55kg)" in alt, "FLT 110")
    for key, prefix in (("WO-110-ACC", "TMB "), ("WO-110-ACC12", "")):
        require("Accessories Photos "+prefix+"Field Flattener for FLT" in texts[key] and
                "Promotional packages vary" in texts[key], key)

    with pymupdf.open(stream=data["WO-110-DE"], filetype="pdf") as doc:
        header = " ".join(doc[35].get_text().split())
        require("THEMA • 1/2008" in header and "Gewicht (kg), Preisklasse" in header and
                "Stand September 2008" in header, "German catalog edition and columns")
        # Stay in the right column, excluding the vertical imprint at x=567.
        lines = {}
        for x, y, _, _, word, *_ in doc[39].get_text("words"):
            if 330 <= x < 554 and 500 < y < 524:
                lines.setdefault(round(y), []).append((x, word))
        require([" ".join(w for _, w in sorted(lines[y])) for y in sorted(lines)] ==
                ["Megrez 110 110 655 2-ED nur Optik 5,3 4",
                 "FLT-110 110 770 3-FL nur Optik 6,6 5"], "THEMA page 40")


def compare_110(data):
    """Check the options within one model and inconsistencies within one listing."""
    src = {k: v.decode("gb18030", errors="replace") for k, v in data.items()
           if k.startswith("UO-") and k != "UO-110-GIF"}
    for k in ("UO-110-09", "UO-110-12"):
        text = words(src[k])
        require(all(phrase in text for phrase in (
            "110mm F-7 ED", "Doublet air spaced design", "Two speed 2'' highest quality crayford",
            "Aluminum case is optional", "design the exclusive styles")), k)
    file2 = "110ED f-7/43-7-110ED-2'.gif"
    file3 = "110ED f-7/43-8-110ED 3.gif"
    require('src="110.jpg"' in src["UO-ED-09"] and 'src="P5233403r1.jpg"' in src["UO-110-09"]
            and "110ED f-7 with" not in src["UO-110-09"], "early listing")
    link = '<a href="110mm_F-7_ED.html"><img src="'+file3+'" width="246" height="170"'
    require(link in src["UO-ED-12"], "catalog thumbnail")
    detail = unescape(src["UO-110-12"])
    for file, height, caption in ((file2, 148, '2" focuser'), (file3, 129, '3" focuser')):
        pick = f'src="{file}" width="200" height="{height}"'
        remainder = detail.split(pick, 1)[1].split("<img ", 1)[0]
        require("110ED f-7 with "+caption in words(remainder), caption)
    gif = data["UO-110-GIF"]
    require(gif[:6] in {b"GIF87a", b"GIF89a"} and int.from_bytes(gif[6:8], "little") == 400 and
            int.from_bytes(gif[8:10], "little") == 271, "GIF logical screen")
    require([round((w*271/(h*400)-1)*100, 2) for w, h in ((246, 170), (200, 129))] ==
            [-1.96, 5.04], "thumbnail aspect ratios")
    for k, fields in (
        ("WO-110-SUP", ("Aug 21, 2025", "Focal Length 655 mm", '2.5" Crayford Focuser',
                        "OTA Weight 4.5 kg", "Tube Length 546 mm")),
        ("OPT-EON-110", ("OR-10031", "air-spaced doublet", "Focal Length 660 mm",
                         "Optical Design Triplet Refractor", "Tube Diameter 135.2mm",
                         "Tube Length 546mm Tube Weight 11.5 lbs"))):
        raw = data[k].decode("utf-8")
        text = words(re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", raw, flags=re.S | re.I))
        require(all(s in text for s in fields), k)
    for key in ("LEV-15", "LEV-22"):
        raw = data[key].decode("utf-8")
        text = words(raw)
        require("50901" in text and "FPL 53" in text and "Focal length, mm 770" in text, key)
        for i, date, question, answer in (
            (5, "2013-11-15", "glass types", "glass type is FPL-53"),
            (4, "2014-01-11", "Kunming United Optics", "made in the PRC under Levenhuk control"),
            (3, "2014-01-14", "Kunming United Optics", "manufactured by Levenhuk"),
            (2, "2014-01-15", "Kunming City", "several manufacturing facilities in China")):
            require(raw.count("qa_"+str(i)) == 1, (key, i))
            qa = words(raw.split("qa_"+str(i), 1)[1].split("qa_"+str(i+1), 1)[0])
            q, a = qa.split("Levenhuk Customer Service:")
            require(date in q and question in q and answer in a and "Kunming" not in a, (key, i))


TS70_BASE = "http://www.teleskop-express.de/shop/"
TS70_DIR = "Bilder/shop/tsoptics/Refraktor/Individual_ED_70/"
TS70_PHOTOS = (("P", "T07-F0295", "InED70c.jpg", 600, 459),
               ("S", "T07-F0296", "InED70c_seite.jpg", 400, 179))


def check_70(rec):
    """The two supplementary photos in K04 are not either of the printed figures."""
    photos = {r["图片编号"]: r for r in read(ROOT / "research/images/F-e58566967f92.csv")}
    k04, = [r for r in read(ROOT / "research/editorial/F-ab240cdec928.csv") if r["组"] == "K04"]
    keys = [s for s in k04["已有资料"].split() if s.startswith("T07-F")]
    require(keys == ["T07-F0025", "T07-F0093", "T07-F0094", "T07-F0295", "T07-F0296"], "K04")
    used = {r["figure"]: r["image_id"] for r in read(ROOT / "review/figures/rights.csv")}
    require([used["47"], used["48"]] == keys[1:3] and not set(keys[3:]) & set(used.values()), "47/48")
    for side, photo, name, w, h in TS70_PHOTOS:
        r = photos[photo]
        record, proxy = rec["TS70-" + side], rec["TS70-F" + side]
        digest = r["SHA256"]
        image = (ROOT / "originals/images" / ("F-" + digest[:12] + ".jpg")).read_bytes()
        require(digest == sha256(image).hexdigest() == record["SHA256"] == proxy["SHA256"]
                and str(len(image)) == record["字节"] == proxy["字节"], photo)
        require(r["品牌"] == "TS" and r["关联组"] == "K04" and "未取得出版许可" in r["版权或授权状态"]
                and (r["图像宽度"], r["图像高度"]) == (str(w), str(h)), photo)
        require(record["回放或原件网址"].endswith("id_/" + TS70_BASE + TS70_DIR + name)
                and proxy["回放或原件网址"] == r["原图地址"]
                and rec["TS70-FR"]["回放或原件网址"] == r["来源网页"]
                and r["网页发布日期或文献日"] == "2011-04-12", photo)


def ts_70(data, rec):
    cases = {"DE": ("20110319093935", "eingeschobene Taukappe: 305mm",
                    "ausgezogene Taukappe: 390mm", "Verstellweg des Okularauszuges: 85mm"),
             "EN": ("20131123162832", "(retracted dewcap): 305mm",
                    "(extended dewcap): 390mm", "Focuser travel: 85mm")}
    for lang, (stamp, *spec) in cases.items():
        key = "TS70-" + lang
        html = data[key].decode("iso8859-15")
        url = rec[key]["回放或原件网址"]
        require("/web/" + stamp + "id_/" in url and "/p1151_TS-Individual-ED-APO-70-420mm-" in url
                and '<base href="' + TS70_BASE + '"' in html, key)
        text = words(html)
        require(all(text.count(v) == 1 for v in spec), key)
        for _, _, name, w, h in TS70_PHOTOS:
            tag = f'src="{TS70_DIR}{name}" width="{w}" height="{h}"'
            require(html.count(tag) == 1, (key, name))
    page = data["TS70-FR"].decode("utf8")
    post = page.split('id="elComment_1087897"', 1)[-1].split("</article>", 1)[0]
    en = rec["TS70-EN"]["回放或原件网址"].split("id_/")[1].replace(".de:80/", ".de/")
    require('id="elComment_1087897"' in page and "2011-04-12T13:13:03Z" in post
            and 'href="' + en + '"' in post and "31 cm" in words(post), "Webastro first post")
    for side, _, name, _, _ in TS70_PHOTOS:
        key = "TS70-F" + side
        require('src="' + rec[key]["回放或原件网址"] + '" alt="' + name + '"' in post
                and data[key] == data["TS70-" + side], key)


def verify(folder):
    rows = read(CASES/"catalog-versions.csv")
    rec = {r["键"]: r for r in rows}
    require(len(rec) == len(rows) == 52, "catalog addresses")
    for key, r in rec.items():
        require(r["本地核对文件"] in {key+suffix for suffix in (".pdf", ".html", ".jpg", ".gif")} and
                re.fullmatch("[A-Za-z0-9-]+", key) and len(bytes.fromhex(r["SHA256"])) == 32
                and int(r["字节"]) > 0 and r["核对位置"], key)
        if key == "WO-110-DE":
            require(r["回放或原件网址"] ==
                    "https://www.interstellarum.de/wp-content/uploads/2020/01/isthema2008-1.pdf", key)
        elif key in ("TS70-FR", "TS70-FS", "TS70-FP"):
            require(r["回放或原件网址"].startswith("https://www.webastro.net/"), key)
        elif key != "MEA-UK":
            require(re.match(r"https://web\.archive\.org/web/\d{14}(?:id|if)_/https?://",
                             r["回放或原件网址"]), key)

    def match(a, b):
        return all(rec[a][k] == rec[b][k] for k in ("字节", "SHA256"))

    require(match("C7-P1", "C7-P2") and not match("C7-P3", "C7-P4"), "capture identity")
    for a, b, leaf in [("WO-110-08", "WO-110-12", "spec"), ("WO-110-ACC", "WO-110-ACC12", "accessories")]:
        require(not match(a, b) and all(rec[k]["回放或原件网址"].endswith(
            "/telescopes/megrez110_"+leaf+".php") for k in (a, b)), leaf)
    require(rec["WO-110-ALT"]["回放或原件网址"].endswith("/telescopes/flt110_spec.php") and
            rec["WO-110-MENU"]["回放或原件网址"].endswith("/telescopes/telescopes_110.php"), "WO names")
    for prefix, leaf in (("UO-ED-", "ED_Telescope.html"), ("UO-110-", "110mm_F-7_ED.html")):
        require(not match(prefix+"09", prefix+"12") and match(prefix+"12", prefix+"13") and
                match(prefix+"12", prefix+"16"), prefix)
        for yr in ("09", "12", "13", "16"):
            url = rec[prefix+yr]["回放或原件网址"]
            require("/web/20"+yr in url and url.endswith("/ED_Telescope/"+leaf), url)
    require(rec["UO-110-GIF"]["回放或原件网址"].endswith("/110ED%20f-7/43-8-110ED%203.gif"),
            "UO-110-GIF")
    require(not match("LEV-15", "LEV-22") and all(rec[key]["回放或原件网址"].endswith(
        "/catalogue/telescopes/levenhuk-ra-r110-ed-doublet-ota/") for key in ("LEV-15", "LEV-22")),
        "Levenhuk product Q&A snapshots")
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
    check_70(rec)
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
    wo_110(data)
    compare_110(data)
    ts_70(data, rec)
    print("PASS Prices, catalogs, TS, WO and UO versions, EON listing, images and periodicals.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="local files named in catalog-versions.csv")
    verify(parser.parse_args().sources)
    print("PASS 52 catalog capture records and the archived manual identity.")
