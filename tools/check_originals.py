"""Cross-check the new archive against both inventories. No original is executed."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from check_bibliography import ROOT, read, require
from locate_sc import hits

DRAFT = "F-0a02dc5d524e"
BASE = "0a02dc5d524ec6b0323140979d2ffd60be103b33691db2853aab4acf5eae19fc"
TEXT = {".md", ".csv", ".txt", ".html", ".svg", ".py", ".json", ".cjs", ".dot", ""}
SCAN = {".gif", ".jpg", ".png", ".webp"}
# Keep historical identity separate from the single public copy in #13.
REDACTED = "F-89354f6e03eb"
HISTORICAL = "89354f6e03eb1b637fc945bc32519e511c6233f2b3abcdf7c2a2ee29d5dbb1b1"
PUBLIC = "7e213dedd12c5e7113c949e337fa224e3da6777ff9e3ab520c1f35ad2f72992f"


def keyed(path, key):
    records = read(ROOT / path)
    out = {r[key]: r for r in records}
    require(len(out) == len(records), path)
    return out


def sources():
    return keyed("inventory/originals.csv", "file_id")


def resolve(row):
    path = (ROOT / row["repo_path"]).resolve()
    require(ROOT in path.parents and path.is_file(), row["file_id"])
    return path


def public_digest(key, historical):
    require(key == "F-" + historical[:12], key)
    if key == REDACTED:
        require(historical == HISTORICAL, "historical redaction record")
        return PUBLIC
    return historical


def draft():
    record = sources()[DRAFT]
    versions = read(ROOT / "research/science/F-b25e3073b1b5.csv")
    found = [r for r in versions if r["用途"] == "唯一审校底本"]
    require(len(found) == 1, "S00 versions")
    version = found[0]
    path = resolve(record)
    require(record["filename"] == version["文件"] and record["sha256"] == version["SHA256"]
            == sha256(path.read_bytes()).hexdigest() == BASE
            and path.stat().st_size == int(version["字节"]) == 12313115, "S00 draft")
    return path


def archive():
    original = sources()
    files = keyed("inventory/files.csv", "file_id")
    readings = keyed("research/catalog.csv", "file_id")
    inputs = keyed("originals/输入清单.csv", "来源号")
    require(len(inputs) == 110 and len(original) == 1479 and original.keys()
            == files.keys() == readings.keys(), "inventories")
    origins = read(ROOT / "research/origins.csv")
    members = read(ROOT / "originals/来源映射.csv")
    require(len(members) == len(origins) == 6712, "members")
    counts, packages = Counter(), defaultdict(list)
    for member, line in zip(members, origins, strict=True):
        no, key = line["source_no"], line["file_id"]
        require((no, line["member_path"], original[key]["archive_path"],
                 original[key]["sha256"], files[key]["bytes"]) ==
                tuple(member[k] for k in ("来源号", "原位置", "唯一存放路径", "SHA256", "字节数")),
                (no, key))
        counts[key] += 1
        packages[no].append(key)
    require(packages.keys() == inputs.keys(), "inputs")
    for no, keys in packages.items():
        require(len(keys) == int(inputs[no]["展开条数"])
                and len(set(keys)) == int(inputs[no]["包内唯一数"]), no)
    require({n for n, keys in packages.items() if DRAFT in keys} == {"6", "9"}, DRAFT)
    require(sorted(n for n, keys in packages.items() for k in keys if k == REDACTED)
            == ["21", "22", "33"], REDACTED)
    total, seen = 0, set()
    for key, item in original.items():
        path = resolve(item)
        digest = sha256(path.read_bytes()).hexdigest()
        size = path.stat().st_size
        require(item["sha256"] == readings[key]["sha256_original"], key)
        require(digest == public_digest(key, item["sha256"]) and digest not in seen, key)
        require(item["archive_path"] == readings[key]["stored_path"]
                and item["filename"] == files[key]["filename"] and size == int(files[key]["bytes"])
                and counts[key] == int(files[key]["occurrences"]), key)
        seen.add(digest)
        total += size
    require(total == 366912697, total)
    draft()
    print("PASS 110 inputs, 6712 members, 1479 public files (one redacted),", total, "bytes, S00 draft.")
    return original, inputs, members


def docx(path):
    # Read Word paragraph text across formatting runs, including notes if present.
    with ZipFile(path) as z:
        for name in z.namelist():
            if name.startswith("word/") and name.endswith(".xml"):
                xml = ElementTree.fromstring(z.read(name))
                for para in xml.iter():
                    if para.tag.endswith("}p"):
                        yield "".join(s.text or "" for s in para.iter() if s.tag.endswith("}t"))


def locate(original, inputs, members, pdf=False):
    matches = []
    counts = Counter()
    blank = defaultdict(list)
    for label, records in (("index", original.values()), ("input", inputs.values()), ("member", members)):
        for i, record in enumerate(records, 2):
            if hits(" ".join(record.values())):
                matches.append((label, i))
    for key, r in original.items():
        path = resolve(r)
        suffix = path.suffix.lower()
        if suffix in SCAN:
            counts["bitmap"] += 1
        elif suffix in TEXT:
            counts["text"] += 1
            if hits(path.read_text(encoding="utf-8-sig")):
                matches.append(key)
        elif suffix == ".docx":
            counts["docx"] += 1
            if hits("\n".join(docx(path))):
                matches.append(key)
        elif suffix == ".pdf":
            counts["pdf"] += 1
            if pdf:
                import pymupdf
                with pymupdf.open(path) as document:
                    for page in document:
                        text = page.get_text()
                        counts["pages"] += 1
                        if not text.strip():
                            blank[key].append(page.number + 1)
                        if hits(text):
                            matches.append((key, page.number + 1))
        else:
            raise ValueError(key)
    require([counts[k] for k in ("text", "docx", "pdf", "bitmap")] == [894, 7, 58, 520], counts)
    print("S-C label hits", matches, "formats", dict(counts))
    if pdf:
        require(counts["pages"] == 1399, "page total")
        print("PDF pages with no extracted text", sum(map(len, blank.values())), "in", len(blank), "PDFs")
        for k, pages in blank.items():
            print(k, *pages)
    else:
        print("Use --pdf with PyMuPDF to include PDF text. No OCR or licence inference.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also search the PDF text layers with PyMuPDF")
    args = parser.parse_args()
    locate(*archive(), pdf=args.pdf)
