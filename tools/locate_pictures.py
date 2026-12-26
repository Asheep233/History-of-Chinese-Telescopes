"""Optional local search for an assignment slip in the published image set.

Requires PyMuPDF. --ocr uses Pillow, WinRT Python bindings and the local
Simplified Chinese recognizer. No network, OCR text export or verdict.
"""
import argparse
from itertools import chain
import asyncio
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unicodedata
from zipfile import ZipFile

from check_originals import SCAN, archive, require, resolve

PATTERNS = {
    "label": r"(?<![A-Z0-9])S[－\-‐—‒–―_·•:：/\\]+C(?![A-Z0-9])",
    "assignment": r"分派|派发|审校|交付[单包表]|科学复核|认领|任务书|指派|分工表|任务丙|审定|审稿|委派|领取任务",
    "rights": r"许可[书函]|授权[书函状]|版权许可|出版授权|同意[发刊使收出]|授权[使转刊]|允许[使转刊]|著作权人"
              r"|PERMISSIONTO(REPRODUCE|PRINT|USE|PUBLISH)|LICENSEDUNDER",
    "loose": r"(?<![A-Z0-9])S[^A-Z0-9\n]{0,2}C(?![A-Z0-9])",
    "other": r"S[CС][复审组交]|SCIENTIFICREVIEW|MANUSCRIPT|REVIEWTASK|AGENTTASK|DISPATCH|ASSIGNMENT",
}


def pictures(records):
    import pymupdf
    for key, row in records.items():
        path = resolve(row)
        suffix = path.suffix.lower()
        if suffix in SCAN:
            yield "bitmap", key, path.read_bytes()
        elif suffix == ".docx":
            with ZipFile(path) as z:
                for name in z.namelist():
                    if name.startswith("word/media/") and not name.endswith("/"):
                        yield "Word", key + "/" + name, z.read(name)
        elif suffix == ".pdf":
            with pymupdf.open(path) as doc:
                for page in doc:
                    if not page.get_text().strip():
                        zoom = min(2.5, 3300 / max(page.rect.width, page.rect.height))
                        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
                        yield "PDF", f"{key} p{page.number+1}", pix.tobytes("png")


def embedded(records, literature=False):
    """First occurrence per resource object in each selected PDF with text.

    A page may share a resource list. Page numbers identify that list, not
    necessarily a visible placement. XObject masks are not composited here.
    """
    import pymupdf
    for key, row in records.items():
        path = resolve(row)
        if path.suffix.lower() != ".pdf" or row["filename"].startswith("T07-C") != literature:
            continue
        with pymupdf.open(path) as doc:
            seen = set()
            for page in doc:
                if not page.get_text().strip():
                    continue
                for xref in sorted({r[0] for r in page.get_images() if r[0]} - seen):
                    seen.add(xref)
                    data = doc.extract_image(xref)["image"]
                    yield ("T07-C" if literature else "extra"), f"{key} p{page.number+1} xref{xref}", data


async def recognize(engine, data, path):
    from PIL import Image, ImageOps
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.storage import StorageFile
    with Image.open(BytesIO(data)) as raw:
        img = ImageOps.exif_transpose(raw)
    if "A" in img.getbands() or "transparency" in img.info:
        rgba = img.convert("RGBA")
        img = Image.new("RGB", rgba.size, "white")
        img.paste(rgba, mask=rgba.getchannel("A"))
    img = img.convert("RGB")
    if max(img.size) > 4000:
        img.thumbnail((4000, 4000))
    elif max(img.size) < 1100:
        img = img.resize((img.width*2, img.height*2))
    img.save(path, format="PNG", compress_level=1)
    local = await StorageFile.get_file_from_path_async(str(path))
    with (await local.open_read_async()) as stream:
        decoder = await BitmapDecoder.create_async(stream)
        with (await decoder.get_software_bitmap_async()) as bitmap:
            result = await engine.recognize_async(bitmap)
            text = "\n".join(line.text for line in result.lines)
    return re.sub("[ \t\u3000]+", "", unicodedata.normalize("NFKC", text).upper())


async def scan(ocr, extra, literature=False):
    engine = None
    if ocr:
        from winrt.windows.globalization import Language
        from winrt.windows.media.ocr import OcrEngine
        engine = OcrEngine.try_create_from_language(Language("zh-Hans-CN"))
        require(engine is not None, "zh-Hans-CN unavailable")
    counts, matches, seen, blank = Counter(), Counter(), set(), 0
    records, _, _ = archive()
    images = chain(pictures(records), embedded(records) if extra or literature else (),
                   embedded(records, True) if literature else ())
    kinds = Counter()
    empty = Counter()
    with TemporaryDirectory() as tmp:
        for group, source, data in images:
            counts[group] += 1
            digest = sha256(data).hexdigest()
            if digest in seen:
                continue
            seen.add(digest)
            kinds[group] += 1
            if not ocr:
                continue
            path = Path(tmp) / (digest + ".png")
            text = await recognize(engine, data, path)
            path.unlink()
            if not text.strip():
                blank += 1
                empty[group] += 1
            for label, pattern in PATTERNS.items():
                if re.search(pattern, text):
                    print(label, digest[:12], source)
                    matches[label] += 1
    require((counts["bitmap"], counts["Word"], counts["PDF"]) == (520, 195, 132), counts)
    print(dict(counts), len(seen), "distinct inputs", dict(kinds))
    if ocr:
        print("No text:", blank, dict(empty), "Candidates:", dict(matches))
    print("OCR hits need source review. No claim about assignment or permission.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ocr", action="store_true", help="search via local Windows OCR")
    parser.add_argument("--extra", action="store_true",
                        help="also inspect image resources on text-bearing pages of non-T07 PDFs")
    parser.add_argument("--literature", action="store_true",
                        help="include --extra and T07-C resources on pages with text, deduplicate all inputs")
    args = parser.parse_args()
    asyncio.run(scan(args.ocr, args.extra, args.literature))
