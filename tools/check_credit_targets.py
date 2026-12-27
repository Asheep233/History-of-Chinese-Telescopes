"""Separate the image XObjects from annotations in the draft-two credit list."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from check_bibliography import ROOT, S00, read, require
from check_originals import resolve, sources
from check_plates import F, PLATES, status
from pdf_layers import groups, open_book, page_links

EXTRA = {
    "封面": [2], "76": [57, 23], "80": [60, 61], "87": [69, 67, 68, 70],
    "94": [83], "98": [75], "102": [82], "107": [84, 85],
}
# For a multi-page source, jump to the first relevant page. Keep the other
# page numbers visible. These locators refer to PDF page order, not folios.
FIRST = {
    "封面": {2: 2}, "01": {1: 1}, "02": {2: 5}, "03": {2: 3}, "07": {2: 2},
    "08": {1: 1, 2: 5}, "10": {7: 2}, "11": {7: 6}, "12": {7: 5}, "13": {7: 9},
    "19": {11: 7}, "28": {7: 6}, "36": {37: 1}, "81": {61: 1},
    "85": {67: 4, 68: 4}, "87": {69: 12, 67: 14, 68: 12, 70: 17},
    "88": {69: 12, 67: 14, 68: 12, 70: 17}, "89": {2: 11}, "90": {70: 6},
    "93": {75: 3}, "97": {75: 7}, "98": {75: 9},
}


def indexed(path, key):
    rows = read(path)
    result = {r[key]: r for r in rows}
    require(len(rows) == len(result), str(path))
    return result


def split(text):
    return text.split("|") if text else []


def addresses(lookup, folder):
    """Check URI provenance separately from the observed HTTP results."""
    bibliography = read(ROOT / "review/screening/bibliography.csv")
    originals = sources()
    locations = {row["网址"]: int(n) for n, row in lookup.items()}
    require(len(locations) == 85 and list(lookup) == list(map(str, range(1, 86))), "sources")
    require(Counter(row["直接访问"] for row in lookup.values()) ==
            Counter(HTML=54, PDF=12, TLS=5, **{"403": 13, "406": 1}), "retrieval summary")
    require(sum(bool(r["归档原件"]) for r in lookup.values()) == 11, "originals")
    for n, row in lookup.items():
        uri, key, kind = row["网址"], row["书目或另查键"], row["直接访问"]
        parsed = urlsplit(uri)
        require(parsed.scheme == "https" and parsed.hostname and not parsed.username and
                uri.count("://") == 1 and "；" not in unquote(uri) and not re.search(r"\s", uri), n)
        require(row["链接文字"] and row["复查日"] == "2026-12-27", n)
        if row["末址变化"]:
            require(n == "53" and unquote(uri) == row["末址变化"], n)
        if key and n not in ("82", "84", "85"):
            require(any(key in split(b["模块内键"]) and uri in (b["网址"], b["另址"])
                        for b in bibliography), key)
        if n in ("82", "84", "85"):
            record = F/"redcat.md" if n == "82" else ROOT/"review/calculations/field-limits.md"
            require(uri in record.read_text("utf8"), key)
        size, digest, archived = row["取回字节"], row["SHA256"], row["归档原件"]
        if kind not in {"HTML", "PDF"}:
            require(not any((size, digest, archived)), n)
            continue
        require(int(size) > 0 and re.fullmatch("[0-9a-f]{64}", digest), n)
        if archived:
            require(kind == "PDF" and archived == "F-"+digest[:12] and
                    sha256(resolve(originals[archived]).read_bytes()).hexdigest() == digest, n)
        if folder:
            data = (folder/f"{int(n):02}.{kind.lower()}").read_bytes()
            require(len(data) == int(size) and sha256(data).hexdigest() == digest, "capture " + n)
            require(data.startswith(b"%PDF") == (kind == "PDF"), n)
    return locations


def review(folder=None):
    plates = indexed(PLATES, "图号")
    rights = indexed(F/"rights.csv", "figure")
    plan = indexed(F/"credit-plan.csv", "图号")
    lookup = indexed(F/"credit-sources.csv", "顺序")
    locations = addresses(lookup, folder)
    require(list(plates) == list(plan) == ["封面", *rights], "figure order")
    displayed, targets, all_links = Counter(), set(), []
    records = []
    for k, r in plan.items():
        p = plates[k]
        picture, annotation = r["图片对象"], r["链接对象"]
        numbers = list(map(int, split(r["依次查来源"])))
        prior = []
        if k != "封面":
            require(r["署名定位"] == rights[k]["credit_loc"], k)
            if p["署名链接"] in {"多址拼接", "单址"} or k in ("19", "78"):
                prior = [locations[u] for u in rights[k]["source"].split("；")]
        require(numbers == prior + EXTRA.get(k, []), "source order " + k)
        require((not numbers) == (k in {"84", "96", "106", "108"}), k)
        require(annotation == p["对象号"] and bool(picture) == bool(p["提取字节SHA256"]), k)
        if annotation:
            require(annotation not in targets, k)
            targets.add(annotation)
        if picture:
            displayed[picture] += 1
        labels = split(r["分幅或页码"]) or [""]*len(numbers)
        refs = []
        for n, label in zip(numbers, labels, strict=True):
            src = lookup[str(n)]
            field = src["链接文字"]
            if label:
                field = label+" · "+field
            uri = src["网址"]
            if n in FIRST.get(k, {}):
                require("#" not in uri and urlsplit(uri).path.endswith(".pdf"), k)
                uri += "#page=" + str(FIRST[k][n])
            refs.append((field, uri, src["直接访问"]))
        all_links.extend(numbers)
        records.append(dict(**r, page=p["PDF页"], links=refs, original=p["署名链接"],
                            author=rights["07" if k == "封面" else k]["credit_lead"]))
    require(displayed == Counter(map(str, range(1345, 1449))) + Counter({"1345": 1}) and
            plan["封面"]["图片对象"] == plan["07"]["图片对象"] == "1345", "reused picture")
    require(len(targets) == 102 and not targets.intersection(displayed), "annotation xrefs")
    require(plan["102"]["链接对象"] == "1088" and plan["102"]["图片对象"] == "1443", "RedCat 71")
    require(set(all_links) == set(locations.values()) and len(all_links) == 161, "active targets")
    for q in read(F/"panels.csv"):
        r = plan[q["图号"]]
        ids = split(r["依次查来源"])
        keys = [lookup[n]["书目或另查键"] for n in ids]
        require(q["来源键"] in keys, q["分幅号"])
        if len(ids) > 1:
            labels = split(r["分幅或页码"])
            require(q["分幅"] in labels[keys.index(q["来源键"])].split("、"), q["分幅号"])
    for q in read(F/"charts.csv"):
        if q["图录所引键"]:
            ids = split(plan[q["图号"]]["依次查来源"])
            require([lookup[n]["书目或另查键"] for n in ids] == split(q["图录所引键"]), q["图号"])
    require(sum("#page=" in url for r in records for _, url, _ in r["links"]) == 34, "page links")
    references = {b["原址"]: int(b["PDF页数"]) for b in
                  read(ROOT/"research/images/F-27bb419bbcd6.csv") if b["PDF页数"].isdigit()}
    for row in records:
        for _, url, _ in row["links"]:
            if "#page=" in url:
                path, page = url.split("#page=")
                # The 151-page OHARA combined catalogue is external to T07.
                limit = 151 if path+"#page=39" == lookup["60"]["网址"] else references[path]
                require(0 < int(page) <= limit, row["图号"])
    return records


def verify_pdf(records):
    # This edition paints named image resources directly. Never count every image
    # listed in the shared resource dictionary as a placement on each page.
    page_text = groups(indexed(S00, "定位ID"))
    images, annotations = {}, {}
    with open_book() as book:
        for page in book:
            pn = page.number + 1
            ops = re.findall(rb"/(\S+)\s+Do\b", page.read_contents())
            refs = {im[7].encode("ascii"): im[0] for im in page.get_images()} if ops else {}
            rects = [rect for kind, rect in page.get_bboxlog() if kind == "fill-image"] if ops else []
            for resource, rect in zip(ops, rects, strict=True):
                xref = refs[resource]
                require(book.xref_get_key(xref, "Subtype")[1] == "/Image", xref)
                data = book.extract_image(xref)["image"]
                key = (pn, str(xref))
                require(key not in images, key)
                images[key] = sha256(data).hexdigest(), rect
            if pn >= 162:
                annotations.update(page_links(page, page_text[pn]))
        plates = indexed(PLATES, "图号")
        rights = indexed(F/"rights.csv", "figure")
        for r in records:
            k = r["图号"]
            if r["图片对象"]:
                digest, rect = images.pop((int(r["page"]), r["图片对象"]))
                require(plates[k]["提取字节SHA256"] == digest and
                        max(abs(x-float(y)) for x, y in zip(rect, plates[k]["图框pt"].split(), strict=True)) < .03, k)
            if k == "封面":
                continue
            link = annotations.get(r["署名定位"])
            require(status(rights[k], link) == r["original"], k)
            if link:
                require(str(link["xref"]) == r["链接对象"] and
                        book.xref_get_key(link["xref"], "Subtype")[1] == "/Link", k)
        require(not images, "extra image")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check the original locally using PyMuPDF")
    parser.add_argument("--captures", type=Path, help="directory with successful captures only")
    parser.add_argument("--proof", type=Path, help="export a new offline proof PDF outside the repository")
    parser.add_argument("--font", type=Path, help="local embeddable Noto Sans SC variable TTF")
    args = parser.parse_args()
    rows = review(args.captures)
    if args.pdf:
        verify_pdf(rows)
    if args.proof or args.font:
        if not (args.proof and args.font):
            parser.error("provide --proof and --font together")
        file = args.proof.resolve()
        if ROOT in file.parents or file.exists() or file.suffix.lower() != ".pdf" or args.proof.is_symlink():
            parser.error("choose a new PDF outside this checkout")
        from credit_proof import render
        pdf = render(rows, args.font)
        with file.open("xb") as handle:
            handle.write(pdf)
    print("PASS 105 bitmap placements, 104 image objects, 102 annotations, 161 separate credit references.")


if __name__ == "__main__":
    main()
