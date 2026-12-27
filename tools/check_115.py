"""Resolve the TS 115 product, cell, reducer and borrower readings across five draft passages."""
import argparse
from fractions import Fraction
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit

from check_supplement import CASES, ROOT, SCREEN, pending, preview, read, require, table, tokens

SOURCES = CASES / "H02-TS.csv"
SITES = {
    "E/76": ("TCELL", "APO115F7-O", "de", "9311"),
    "TDE": ("TDE", "Apo115f7", "de", "3041"),
    "TEN": ("TEN", "Apo115f7", "en", "3041"),
    "TSALE": ("TSALE", "2024-2705-1", "de", "17983"),
    "TRED": ("TRED", "TSRedM63-115", "en", "16529"),
    "E/77": ("GE77", "AA115EDTX-OTA-", "", "453-p"),
}
LOCATIONS = ("B2-P044-L006", "B2-P044-L005", "B2-P045-L002", "B2-P045-L004", "B2-P050-L006")
SEE_ALSO = ("B2-P076-L007", "B2-P087-L010")
PHRASES = {
    "E/76": ("Brennweite : 800 mm", "f/6,95", "132 mm (133", "74 mm", "M125x1 Innengewinde"),
    "TDE": ("Brennweite : 800 mm", "rund 640 mm", "123 mm", "160 mm", "M113x1"),
    "TEN": ("Focal length : 800 mm", "644 mm", "123 mm", "160 mm", "M113x1", "M63x1", "M68x1"),
    "TSALE": ("Brennweite 805 mm", "644 mm", "Brennweite : 800 mm", "Photoline EDT 115/800 mm"),
    "TRED": ("M63x1 external thread", "M48x0.75 external thread", "55 mm",
             "M63x1 internal thread", "71.2 mm"),
    "E/77": ("F805mm", "SFPL-53", "optical test report"),
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.canonical = None
        self.skip = False

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip = True
        if tag == "link" and dict(attrs).get("rel") == "canonical":
            self.canonical = dict(attrs).get("href")

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def verify(external=None):
    rows = table(SOURCES, "键")
    require(set(rows) == set(SITES) | {"E/63"}, "TS evidence set")
    old = {(r["模块内键"], r["原址"]) for r in read(ROOT / "research/editorial/F-9975883fea32.csv")}
    for key, r in rows.items():
        url = r["原址"]
        if key.startswith("E/"):
            require((key, url) in old, key)
        require(r["核对日"] == "2026-12-27" and r["权利"] == "查阅，转载另核"
                and r["证据边界"] and r["核到的项目"], key)
        if key == "E/63":
            require(r["读取"] == "公开收录文字" and "873207-dpac-test-of-ts-photoline" in url and
                    "朋友" in r["核到的项目"] and not r["SHA256"] and not r["字节"], key)
            continue
        stem, sku, language, tail = SITES[key]
        parsed = urlsplit(url)
        host = "www.teleskop-express.de" if language else "www.altairastro.com"
        require(parsed.scheme == "https" and parsed.netloc == host and parsed.path.endswith("-" + tail)
                and (not language or parsed.path.startswith("/" + language + "/")), key)
        require(r["商品号或讨论号"] == sku and r["读取"] == "网页正文" and int(r["字节"]) > 0
                and re.fullmatch("[0-9a-f]{64}", r["SHA256"]), key)
        if external:
            data = (external / (stem + ".html")).read_bytes()
            require(len(data) == int(r["字节"]) and sha256(data).hexdigest() == r["SHA256"], key)
            doc = Page()
            doc.feed(data.decode("utf-8", errors="replace"))
            doc.close()
            s = " ".join(" ".join(doc.parts).split())
            require(doc.canonical == url and sku in s and all(p in s for p in PHRASES[key]), key)
    require([f * Fraction(4, 5) for f in (800, 805)] == [640, 644], "reducer")
    require(800 / 115 < 7 == 805 / 115 and Fraction("71.2") - 55 == Fraction("16.2"), "reference")
    return rows


def revise(x, previous, live):
    """Return a new layer. Keep earlier decisions and excerpts searchable."""
    refs = verify()
    available = set(refs) | {"图37", "图39", "E/72", "E/75"}
    active = dict(live)
    edits = {}
    for n, (k, r) in enumerate(zip(LOCATIONS, read(SCREEN / "TS-115.csv"), strict=True), 1):
        key = f"TSP-{n:03d}"
        pending(r, key)
        require(r["定位ID"] == k and r["提案号"] == key and r["理由或反证"]
                and set(tokens(r["依据键"])) <= available, key)
        require(tokens(r["替代旧建议"]) == live.get(k, []) == (["XH-006"] if n == 1 else []), key)
        if n == 1:
            require(previous[k][0]["提案号"] == "XH-006" and "都是805" in previous[k][1], key)
        source, text = r["原片段"], r["提议文字"]
        require(x.lines[k]["原文合行"] == source and source != text, k)
        edits[k] = r, preview(source, [(0, len(source), text, key)], k, 5)
        active[k] = [key]
    for k, items in zip(LOCATIONS, (
            ("AT115EDT", "800毫米", "805毫米", "两栏"), ("APO115F7-O", "800毫米"),
            ("M125×1", "M113×1", "肩位"), ("朋友", "双程", "他想知道"), ("带座物镜与整镜", "Wave 115")
    ), strict=True):
        require(all(term in edits[k][1] for term in items), k)
    require("朋友" in x.lines[SEE_ALSO[1]]["原文合行"], "cross-reference")
    codes = [code for row in active.values() for code in row]
    require(len(active) == 289 and len(set(codes)) == len(codes) == 328 and "XH-006" not in codes, "TS scope")
    return edits, active


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--external", type=Path, help="directory of the six original HTML responses")
    verify(ap.parse_args().external)
    print("PASS TS 115 evidence. Six product pages, one discussion and two focal length readings.")
