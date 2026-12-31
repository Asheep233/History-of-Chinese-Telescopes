"""Match reproduction evidence to each use, without inferring publication clearance."""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import re
from urllib.parse import urlsplit

import astrobackyard
from check_components import DOCS, F, INDEX, correlation, down, local
from check_panels import PHOTOS
from check_supplement import read, require, table, tokens

# The site's role comes from the paper or the caption's source key, not the CDN hostname.
PAGES = {
    "VNE": (5, 9, 10, 16, 20, 22, 82, 115), "C07": (19,), "SKR": (27, 106, 112),
    "JOC": (33,), "BRS": (32,), "ATH": (64, 72, 73), "ESS": (68,),
    "ABY": (49, 107, 108, 62), "ALT": (77, 78), "APM": (88,),
    "SWG": (14,), "SWU": (23, 97, 98, 100), "WOP": (109,),
}
DOMAINS = {
    "www.scopeviews.co.uk": "VNE", "bbs.imufu.cn": "MUF", "astronomics.com": "ATH",
    "explorescientific.com": "ESS", "skyroveroptics.com": "SKR",
    "www.apm-telescopes.net": "APM", "www.skywatcherusa.com": "SWU",
    "www.binomania.it": "BIN", "www.teleskop-spezialisten.de": "TKS",
    "skyandtelescope.org": "SNT", "patentimages.storage.googleapis.com": "PAT",
}
MANUALS = {"T07-C007": "SWM", "T07-C017": "OHA", "T07-C024": "MEA"}


def allocation(uses):
    # Each value also gives the origin and piece locator for --show.
    pieces = {}

    def include(f, side, group, sheet, ref):
        label = f + side
        require(label not in pieces and uses[f]["类别"] == "图像或页面", label)
        pieces[label] = (group, f, side, sheet, ref)

    for r in read(F / "components.csv"):
        f, side, src = r["图号"], r["分项"], r["来源"]
        if side == "数据" or src == "J09":  # The charts and the report have their own rows.
            continue
        require(src in {"T07-C014", "T07-C015", "T07-C018"}, src)
        group = "M33" if (f, side) == ("13", "右") else ("BAA" if src == "T07-C015" else "CNR")
        include(f, side, group, "components", src + " p." + r["原件PDF页"])
    for r in read(F / "manuals.csv"):
        src = r["文献"]
        include(r["图号"], r["分幅"], MANUALS[src], "manuals", src + " p." + r["原件PDF页"])
    sites = {f"E/{n}": group for group, ns in PAGES.items() for n in ns}
    sites["P/RC71"] = "ABY"
    for r in read(F / "panels.csv"):
        group = "ASK" if r["另件号"] == "J09" else sites[r["来源键"]]
        include(r["图号"], r["分幅"], group, "panels", r["分幅号"] + " " + r["来源键"])
    rights = table(F / "rights.csv", "figure")
    require(all(not r["permission_document"] and r["publication_status"] == "待核，未放行"
                for r in rights.values()), "recheck clearance status")
    for f, r in rights.items():
        if f in {"19", "78", "108"} or 41 <= int(f) <= 68:
            group = "B09" if f == "108" else DOMAINS[urlsplit(r["source"]).hostname]
            include(f, "整幅", group, "rights", r["image_id"])

    require(Counter(v[3] for v in pieces.values()) ==
            {"components": 16, "manuals": 7, "panels": 81, "rights": 31}, "part counts")
    figs = {p[1] for p in pieces.values()}
    charts = {r["图号"] for r in read(F / "charts.csv")}
    require(len(figs) == 79 and len(charts) == 31 and not figs & charts and
            figs | charts == set(uses) and all(r["出版状态"] == "未放行" for r in uses.values()), "uses")
    return pieces


def evidence():
    uses = table(F / "uses.csv", "图号")
    groups = table(F / "permissions.csv", "分组")
    sources = table(F / "permission-sources.csv", "依据号")
    pieces = allocation(uses)
    seen, assigned = [], []
    for k, r in groups.items():
        labels, refs = tokens(r["版位与分项"]), tokens(r["依据号"])
        seen.extend(labels)
        assigned.extend(refs)
        require(len(labels) == int(r["项数"]) and all(pieces[label][0] == k for label in labels), k)
        require(refs and all(sources[n]["分组"] == k for n in refs), k)
        require(r["出版状态"] == "未放行" and r["核到的文字或图面"].endswith("。") and
                r["尚待落实"].endswith("。") and r["依据类别"], k)
    require(len(groups) == 26 and sorted(seen) == sorted(pieces) and assigned == list(sources), "partition")
    require(len({pieces[k][1] for g in ("CNR", "M33")
                 for k in tokens(groups[g]["版位与分项"])}) == 9, "publisher notice")

    docs, photos = table(DOCS, "文献号"), table(PHOTOS, "图片编号")
    types = Counter()
    for k, r in sources.items():
        version, url, digest = r["查验版本"], r["入口"], r["SHA256"]
        require(r["查阅日"] == "2026-12-27", k)
        if version.startswith("T07-C"):
            doc = docs[version]
            require((url, digest) == (doc["原址"], doc["SHA256"]), k)
            types["archive"] += 1
        elif version == "T07-F0083":
            require(not url and digest == photos[version]["SHA256"], k)
            types["archive"] += 1
        else:
            types[version] += 1
            host = urlsplit(url)
            require(host.hostname and not host.username and not host.password and
                    host.scheme == ("http" if k == "B09-2" else "https"), k)
            require(version in ("网页快照", "配图快照") and re.fullmatch("[a-f0-9]{64}", digest), k)
    require(types == {"archive": 9, "网页快照": 37, "配图快照": 8}, types)
    verify_versions(sources)
    astrobackyard.check_uses(sources, groups)
    return groups, pieces, uses, sources


def verify_versions(sources):
    def addr(k):
        return sources[k]["入口"]

    def digest(k):
        return sources[k]["SHA256"]

    prefix = "https://web.archive.org/web/"
    old = "http://www.skyandtelescope.com"
    event = "/astronomy-news/celestron-sold-again/"
    fsq = table(F / "credit-sources.csv", "顺序")["77"]
    require((addr("VNE-2"), digest("VNE-2")) == (fsq["网址"], fsq["SHA256"]) and
            addr("VNE-3") == prefix+"20231206171130id_/http://scopeviews.co.uk/TakFSQ-85.htm" and
            digest("VNE-2") != digest("VNE-3"), "FSQ-85 two versions")
    credit = table(F / "credit-sources.csv", "顺序")["59"]
    require(addr("C07-2") == prefix+"20260306050136id_/"+addr("C07-1").replace("https:", "http:")
            and digest("C07-2") == digest("C07-1"), "terms capture")
    require((addr("SNT-1"), digest("SNT-1")) == (credit["网址"], credit["SHA256"])
            and addr("SNT-1").endswith(event)
            and addr("SNT-2") == prefix+"20261002225625id_/https://skyandtelescope.org/using-sky-telescope-content-faq/"
            and addr("SNT-3") == prefix+"20150912043650id_/"+old+event
            and addr("SNT-4") == prefix+"20240615023026id_/"+addr("SNT-1"), "three articles, one FAQ")
    for i, ext, stamp in ((5, "m", "20150910081418"), (7, "l", "20151015154730")):
        filename = f"/wp-content/uploads/celestron_bldg_{ext}.jpg"
        live, archive = "SNT-"+str(i), "SNT-"+str(i+1)
        require(addr(live) == "https://skyandtelescope.org"+filename and
                addr(archive) == prefix+stamp+"id_/"+old+filename and digest(live) == digest(archive), live)
    plate = table(F / "plates.csv", "图号")["78"]
    item, = [r for r in read(F / "fetch.csv") if r["图号"] == "78"]
    require(plate["提取字节SHA256"] == digest("SNT-7") == item["二次同一SHA256"] != digest("SNT-5")
            and item["原图或原文献网址"] == addr("SNT-7") and plate["PDF页"] == "62"
            and plate["版面规格"] == "640×480" and plate["嵌入比对"] == "字节一致", "figure 78")


def check_photo_link(blob, key):
    # The earlier page wraps the image with a link. The later pages
    # store the large image in an extra attribute of the same image tag.
    small = b'/wp-content/uploads/celestron_bldg_m.jpg'
    large = b'/wp-content/uploads/celestron_bldg_l.jpg'
    tag, = [s for s in re.findall(rb"<img\b[^>]+>", blob) if b'src="'+small+b'"' in s]
    require(b'alt="Celestron Headquarters"' in tag, key)
    if key == "SNT-3":
        link = rb'<a href="' + re.escape(large) + rb'"[^>]*>\s*' + re.escape(tag) + rb'\s*</a>'
        require(re.search(link, blob), key)
    else:
        require(b'url_large="'+large+b'"' in tag and b'id="fw_attachment_1719312"' in blob, key)


def check_crops(photos):
    from PIL import Image, ImageChops, ImageStat
    small, large = (Image.open(BytesIO(photos[k])).convert("L") for k in ("SNT-5", "SNT-7"))
    require((small.size, large.size) == ((225, 175), (640, 480)), "photo dimensions")

    def score(box):
        q = large.resize(small.size, Image.Resampling.LANCZOS, box=box)
        return correlation(q.tobytes(), small.tobytes()), ImageStat.Stat(ImageChops.difference(q, small)).mean[0]

    bounds = (176, 93, 600, 423)
    crop, whole = score(bounds), score((0, 0, 640, 480))
    nearby = [score(tuple(x+v if i == j else x for i, x in enumerate(bounds)))
              for v in (-1, 1) for j in range(4)]
    require(abs(crop[0]-.99235) < .0002 and abs(crop[1]-4.81) < .05 and
            abs(whole[0]-.14721) < .0002 and abs(whole[1]-46.05) < .05 and
            all(s < .985 and d > 5.7 for s, d in nearby), "small version is a crop")
    print(f"Figure 78 preview: estimated crop {crop[0]:.5f}, full sheet {whole[0]:.5f}.")


class Visible(HTMLParser):
    """Read the supplied HTML without loading scripts, styles, images or linked sites."""

    def __init__(self):
        super().__init__()
        self.skip = False
        self.words = []
        self.pictures = {}

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = True
        if tag == "img":
            fields = dict(attrs)
            if fields.get("aid"):
                self.pictures[fields["aid"]] = fields.get("alt")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.words.append(data)


def check_web(sources, directory, panels=None):
    checks = {
        "VNE-1": ["Roger Vine", "All rights reserved"], "SKR-1": ["SECTION 2", "General Conditions"],
        "JOC-1": ["关于我们", "晶华"], "BRS-1": ["Impressum", "Bresser GmbH"],
        "ATH-1": ["non-commercial educational use", "prior written permission", "certain illustrations"],
        "ESS-1": ["not to reproduce", "written permission"], "ABY-1": ["Contact", "AstroBackyard"],
        "ALT-1": ["1.3", "prior written consent"], "MUF-1": ["70ED f-6", "80ED f-7", "部分产品图片"],
        "APM-1": ["Urheber-", "ausdrückliche Zustimmung"], "SWU-1": ["Copyright", "Sky-Watcher"],
        "SWU-2": ["Terms of service"], "BIN-1": ["Diritti d'autore", "Docter"],
        "BIN-2": ["Diritti d'autore", "fotografici"], "TKS-1": ["Impressum"],
        "SWG-1": ["personal, non-commercial", "Copyrights"],
        "WOP-1": ["not to reproduce", "express written permission"], "WOP-2": ["William Optics", "WIFD"],
        "B09-2": ["天虎光学微信公众号", "SKYROVER天虎"],
    }
    checks.update(astrobackyard.phrases())
    for k in ("VNE-2", "VNE-3"):
        checks[k] = ["Richard Lynch", "some of the images", "FS-60Q without its extender"]
    c7 = ["in whole", "non-profit organization", "in advance", "prior written permission"]
    article = ["Dennis Di Cicco", "April 7, 2005", "Torrance, California", "S&T photo by Rick Fienberg"]
    checks.update({"C07-1": c7, "C07-2": c7, "SNT-1": article, "SNT-3": article, "SNT-4": article,
                   "SNT-2": ["Check the credit", "provide permission", "distribution:", "market:"]})
    require(set(checks) == {k for k, r in sources.items() if r["查验版本"] == "网页快照"}, "web list")
    for k, phrases in checks.items():
        blob = (directory / (k + ".html")).read_bytes()
        require(sha256(blob).hexdigest() == sources[k]["SHA256"], ("response changed", k))
        encoding = {"B09-2": "gb18030", "ALT-1": "latin1", "VNE-3": "cp1252"}.get(k, "utf-8")
        parser = Visible()
        parser.feed(blob.decode(encoding, errors="replace"))
        parser.close()
        text = " ".join(" ".join(parser.words).split()).casefold()
        for phrase in phrases:
            require(phrase.casefold() in text, (k, phrase))
        astrobackyard.check_links(k, blob, sources)
        if k in ("VNE-2", "VNE-3"):
            require(text.index("richard lynch") < text.index("some of the images") <
                    text.index("fs-60q without its extender") and all(
                        f"TakFSQ-85_files/image{i}.jpg".encode() in blob for i in ("006", "016")), k)
        if k == "MUF-1":
            require(parser.pictures.get("243626") == "70ED碳纤.gif" and
                    parser.pictures.get("243627") == "80白珠光.gif" and b"postmessage_1544708" in blob, k)
        if k in ("SNT-1", "SNT-3", "SNT-4"):
            check_photo_link(blob, k)
            require(text.index("dennis di cicco") < text.index("torrance, california")
                    < text.index("s&t photo by rick fienberg"), k)
        elif k == "SNT-2":
            require(all(b'id="'+key+b'"' in blob for key in (b"images", b"request")), k)
    data = {}
    for k, r in sources.items():
        if r["查验版本"] == "配图快照":
            data[k] = (directory / (k + ".jpg")).read_bytes()
            require(sha256(data[k]).hexdigest() == r["SHA256"], k)
    check_crops(data)
    if panels:
        astrobackyard.compare(data, panels)
    print("Checked 37 local HTML files and eight JPEGs against the listed captures.")


def check_archive(sources):
    import pymupdf
    from PIL import Image

    index, photos = table(INDEX, "file_id"), table(PHOTOS, "图片编号")
    for r in sources.values():
        if r["查验版本"].startswith("T07-"):
            local(index, "F-" + r["SHA256"][:12])
    for k in ("T07-F0083", "T07-F0093", "T07-F0094"):
        data = local(index, "F-" + photos[k]["SHA256"][:12])
        with Image.open(BytesIO(data)) as img:
            expected = ("WEBP", (768, 1851)) if k == "T07-F0083" else ("GIF", (400, 270))
            require((img.format, img.size) == expected and img.n_frames == 1, k)
    pic = local(index, "F-" + photos["T07-F0084"]["SHA256"][:12])
    with Image.open(BytesIO(pic)) as im:
        target = down(im)
    with pymupdf.open(stream=local(index, "F-" + sources["PAT-1"]["SHA256"][:12]), filetype="pdf") as doc:
        scores = []
        for page in doc:
            px = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
            sample = down(Image.frombytes("RGB", (px.width, px.height), px.samples))
            scores.append(correlation(target, sample))
        require(len(scores) == 7 and abs(scores[-1] - 0.99884) < 0.001 and
                abs(max(scores[:-1]) - 0.17567) < 0.002, scores)
    # Rendering catches a clipped full-size object. Check the four strips
    # missing from the web preview in addition to the whole frame.
    picture = local(index, "F-" + sources["SNT-7"]["SHA256"][:12])
    with pymupdf.open(F.parents[1] / "originals/draft-2.pdf") as pdf:
        page = pdf[61]
        obj, = page.get_image_info(xrefs=True)
        require(pdf.extract_image(obj["xref"])["image"] == picture, "embedded original")
        matrix = ~pymupdf.Matrix(*obj["transform"]) * pymupdf.Matrix(640, 480)
        pix = page.get_pixmap(matrix=matrix, clip=pymupdf.Rect(obj["bbox"]), colorspace=pymupdf.csRGB, annots=False)
        require(pix.irect == pymupdf.IRect(0, 0, 640, 480), "photo frame")
        shown = Image.frombytes("RGB", (640, 480), pix.samples).convert("L")
        full = Image.open(BytesIO(picture)).convert("L")
        for rect in [(0, 0, 640, 480), (0, 0, 126, 480), (610, 0, 640, 480),
                     (0, 0, 640, 70), (0, 430, 640, 480)]:
            require(correlation(shown.crop(rect).tobytes(), full.crop(rect).tobytes()) > .999, rect)
    print("Checked archive evidence, seven patent pages and four outer strips of figure 78.")


def show(e, key):
    groups, pieces, uses, sources = e
    r = groups[key]
    print(key, r["查证对象"], r["出版状态"])
    print(r["页内位置"], r["核到的文字或图面"])
    for code in tokens(r["依据号"]):
        a = sources[code]
        print(code, a["查验版本"], a["入口"])
    for label in tokens(r["版位与分项"]):
        _, f, side, sheet, ref = pieces[label]
        u = uses[f]
        print(f"p.{u['PDF页']} {f} {side}  {sheet}.csv {ref}  {u['文件编号']}  {u['图注定位']}")
    print(r["尚待落实"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", help="display a source group such as SWG or CNR")
    parser.add_argument("--archive", action="store_true", help="also use PyMuPDF and Pillow")
    parser.add_argument("--web", type=Path, help="directory with the listed HTML and JPEG captures (Pillow)")
    parser.add_argument("--panels", type=Path, help="compare 18 review photos with --web (Pillow)")
    args = parser.parse_args()
    if args.panels and not args.web:
        parser.error("--panels requires --web")
    verified = evidence()
    if args.show:
        if args.show not in verified[0]:
            parser.error("choose one of " + ", ".join(verified[0]))
        show(verified, args.show)
    if args.archive:
        check_archive(verified[-1])
    if args.web:
        check_web(verified[-1], args.web, args.panels)
    print("PASS 79 photo/document placements, 135 parts, 26 source groups. None cleared.")


if __name__ == "__main__":
    main()
