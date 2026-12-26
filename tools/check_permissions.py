"""Match reproduction evidence to each use, without inferring publication clearance."""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import re
from urllib.parse import urlsplit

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
            if version == "网页快照":
                require(re.fullmatch("[a-f0-9]{64}", digest), k)
            else:
                require(not digest and k in ("C07-1", "SNT-1", "SNT-2"), k)
    require(types == {"archive": 9, "网页快照": 20, "网页正文": 2, "检索收录": 1}, types)
    return groups, pieces, uses, sources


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


def check_web(sources, directory):
    checks = {
        "VNE-1": ["Roger Vine", "All rights reserved"], "SKR-1": ["SECTION 2", "General Conditions"],
        "JOC-1": ["关于我们", "晶华"], "BRS-1": ["Impressum", "Bresser GmbH"],
        "ATH-1": ["non-commercial educational use", "prior written permission", "certain illustrations"],
        "ESS-1": ["not to reproduce", "written permission"], "ABY-1": ["Contact", "AstroBackyard"],
        "ALT-1": ["1.3", "prior written consent"], "MUF-1": ["70ED f-6", "80ED f-7", "部分产品图片"],
        "APM-1": ["Urheber-", "ausdrückliche Zustimmung"], "SWU-1": ["Copyright", "Sky-Watcher"],
        "SWU-2": ["Terms of service"], "BIN-1": ["Diritti d'autore", "Docter"],
        "BIN-2": ["Diritti d'autore", "fotografici"], "TKS-1": ["Impressum"],
        "SWG-1": ["personal, non-commercial", "Copyrights"], "ASK-1": ["sample Zygo test report"],
        "WOP-1": ["not to reproduce", "express written permission"], "WOP-2": ["William Optics", "WIFD"],
        "B09-2": ["天虎光学微信公众号", "SKYROVER天虎"],
    }
    require(set(checks) == {k for k, r in sources.items() if r["查验版本"] == "网页快照"}, "web list")
    for k, phrases in checks.items():
        blob = (directory / (k + ".html")).read_bytes()
        require(sha256(blob).hexdigest() == sources[k]["SHA256"], ("response changed", k))
        encoding = {"B09-2": "gb18030", "ALT-1": "latin1"}.get(k, "utf-8")
        parser = Visible()
        parser.feed(blob.decode(encoding, errors="replace"))
        parser.close()
        text = " ".join(" ".join(parser.words).split()).casefold()
        for phrase in phrases:
            require(phrase.casefold() in text, (k, phrase))
        if k == "MUF-1":
            require(parser.pictures.get("243626") == "70ED碳纤.gif" and
                    parser.pictures.get("243627") == "80白珠光.gif" and b"postmessage_1544708" in blob, k)
    print("Checked 20 local HTML files against hash and text anchors.")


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
    print("Checked archive evidence and patent plate against seven PDF pages.")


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
    parser.add_argument("--web", type=Path, help="directory of original HTML responses")
    args = parser.parse_args()
    verified = evidence()
    if args.show:
        if args.show not in verified[0]:
            parser.error("choose one of " + ", ".join(verified[0]))
        show(verified, args.show)
    if args.archive:
        check_archive(verified[-1])
    if args.web:
        check_web(verified[-1], args.web)
    print("PASS 79 photo/document placements, 135 parts, 26 source groups. None cleared.")


if __name__ == "__main__":
    main()
