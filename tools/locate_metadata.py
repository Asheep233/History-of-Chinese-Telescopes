"""Optional PyMuPDF search of PDF and Word fields for dispatch and licence leads."""
from collections import Counter
import re
import unicodedata
from xml.etree import ElementTree
from zipfile import ZipFile
from check_originals import archive, resolve, require
from locate_pictures import PATTERNS


def probe():
    """Inspect names and fields only. Never write out or run an attachment."""
    import pymupdf
    counts, matches = Counter(), Counter()

    def check(key, group, text):
        if not text:
            return
        counts[group] += 1
        value = re.sub("[ \t\u3000]+", "", unicodedata.normalize("NFKC", str(text)).upper())
        for tag in ("label", "assignment", "rights", "other"):
            if re.search(PATTERNS[tag], value):
                matches[group, tag, key] += 1

    records, _, _ = archive()
    for key, row in records.items():
        path = resolve(row)
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            counts["PDF"] += 1
            with pymupdf.open(path) as doc:
                check(key, "metadata", "\n".join(s for s in doc.metadata.values() if s))
                raw = doc.get_xml_metadata()
                check(key, "xml", raw)
                if raw:
                    xmp = "{http://ns.adobe.com/xap/1.0/rights/}"
                    for node in ElementTree.fromstring(raw).iter():
                        if node.tag.startswith(xmp):
                            print(key, node.tag[len(xmp):], node.text if node.tag == xmp + "Marked" else "present")
                        for attr in node.attrib:
                            if attr.startswith(xmp):
                                print(key, attr[len(xmp):], node.get(attr) if attr == xmp + "Marked" else "present")
                for n, name in enumerate(doc.embfile_names()):
                    check(key, "attachments", name)
                    if name == "Content Credentials":
                        data = doc.embfile_get(n)
                        if data[4:8] == b"jumb" and b"c2pa.assertions" in data and b"c2pa.actions" in data:
                            counts["credential markers"] += 1
                        for label in (b"permission", b"license", b"copyright", b"creative commons"):
                            if label in data.lower():
                                matches["literal", label.decode(), key] += 1
                for _, title, _ in doc.get_toc():
                    check(key, "bookmarks", title)
                for page in doc:
                    counts["pages"] += 1
                    for annot in page.annots():
                        counts["annotation"] += 1
                        check(key, "annotation text", "\n".join(str(s) for s in annot.info.values() if s))
                        counts["annot attachment"] += int(annot.type[0] == pymupdf.PDF_ANNOT_FILE_ATTACHMENT)
                    for link in page.get_links():
                        check(key, "URI", link.get("uri"))
                    for widget in page.widgets():
                        counts["form"] += 1
                        check(key, "field", str(widget.field_name) + "\n" + str(widget.field_value))
        elif suffix == ".docx":
            counts["Word"] += 1
            with ZipFile(path) as doc:
                for name in doc.namelist():
                    if name.startswith("word/embeddings/") and not name.endswith("/"):
                        check(key, "embeddings", name)
                    if not name.endswith((".xml", ".rels")):
                        continue
                    root = ElementTree.fromstring(doc.read(name))
                    if name.startswith("docProps/"):
                        check(key, "properties", "\n".join(root.itertext()))
                    for e in root.iter():
                        if e.tag.endswith(("}delText", "}instrText")):
                            check(key, "deletions or fields", e.text)
                        if e.get("TargetMode") == "External":
                            check(key, "external target", e.get("Target"))
                        if e.tag.endswith("}docPr"):
                            check(key, "shape", "\n".join(e.attrib.values()))
    require((counts["PDF"], counts["pages"], counts["Word"]) == (58, 1399, 7), counts)
    print(dict(counts))
    print("candidate counts", dict(matches))
    print("These checks cannot establish assignment, authorship or permission.")


def ohara(compilation, single):
    """Check 25-04 with two local files not held in the public archive."""
    from hashlib import sha256
    import csv
    from pathlib import Path
    import pymupdf

    base = Path(__file__).resolve().parents[1]
    with (base / "review/calculations/material-sources.csv").open(encoding="utf-8-sig", newline="") as f:
        src = {r["source_id"]: r for r in csv.DictReader(f)}
    records, _, _ = archive()

    def verified(code, path=None):
        row = src[code]
        if path is None:
            path = resolve(records[row["catalog_exact_match"]])
        data = Path(path).read_bytes()
        require(len(data) == int(row["bytes"]) and sha256(data).hexdigest() == row["sha256"], code)
        return pymupdf.open(stream=data, filetype="pdf")

    with verified("A-O23") as old:
        require("<xmpRights:Marked>False</xmpRights:Marked>" in old.get_xml_metadata(), "2023 XMP")
    with verified("A-O25", compilation) as book:
        require(len(book) == 151 and "xmpRights:Marked" not in book.get_xml_metadata(), "25-04")
        for i, tag in enumerate(("51", "53", "55"), 39):
            with verified("A-O" + tag, single if i == 39 else None) as sheet:
                require(len(sheet) == 1 and "xmpRights:Marked" not in sheet.get_xml_metadata(), tag)
                a, b = book[i-1], sheet[0]
                text = a.get_text()
                require(a.rect == b.rect and text == b.get_text() and "S-FPL" + tag in text, tag)
                require("All Rights Reserved" in " ".join(text.split()), tag)
                for dpi in (72, 144):
                    x, y = [page.get_pixmap(dpi=dpi, annots=False, alpha=False) for page in (a, b)]
                    require((x.width, x.height) == (y.width, y.height) and x.samples == y.samples, tag)
                    print(i, tag, dpi, x.width, x.height, sha256(x.samples).hexdigest()[:16])
    with (base / "review/figures/rights.csv").open(encoding="utf-8-sig", newline="") as f:
        refs = {}
        for row in csv.reader(f):
            if len(row) > 9 and "oharacorp.com/" in row[9]:
                refs[row[0]] = [u for u in row[9].split("；") if "oharacorp.com/" in u]
    urls = [src["A-O25"]["url"] + "#page=39", src["A-O53"]["url"], src["A-O55"]["url"]]
    require(refs == {"79": urls, "81": [urls[1]], "82": urls, "86": urls}, refs)
    print("PASS Three 25-04 pages matched, four figure references checked. No clearance inferred.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ohara", nargs=2, metavar=("BOOK", "SHEET51"),
                        help="compare the OHARA 25-04 compilation and S-FPL51 sheet to the archive")
    args = parser.parse_args()
    if args.ohara:
        ohara(*args.ohara)
    else:
        probe()
