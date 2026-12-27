"""Measure draft-two line counts in memory. No manuscript output or change of status."""
import argparse
from base64 import b64encode
from collections import Counter
from hashlib import sha256
from itertools import pairwise
import re

from check_rehearsal import P1, Review, layers
from check_supplement import DEC as DIR, require, table
from pdf_layers import compact, groups, open_book, text_lines

WIDTHS = (486.15, 498.90, 511.65)
COLS = ("首定位", "整组定位", "试读号", "原行数", "复排原文", "复排试读", "另拟短版",
        "试读增行", "同一行拆分", "行末词界", "接上页", "接下页", "输入SHA256", "用途")


def word_breaks(row):
    # Only preserve boundaries actually found between the recorded lines.
    for a, b in pairwise(row["原始行序"].split("↵")):
        if re.search(r"[a-zA-Z0-9]$", a) and re.match(r"[a-zA-Z0-9]", b):
            yield re.search(r"[A-Za-z0-9.\-×–]+$", a)[0], re.match(r"[A-Za-z0-9.]+", b)[0]


def joined(group, rows, changes, spaced=True):
    parts = []
    for k in group:
        s = changes.get(k, rows[k]["原文合行"])
        if spaced:
            for a, b in word_breaks(rows[k]):
                if a+b in s:
                    require(s.count(a+b) == 1, (k, a, b))
                    s = s.replace(a+b, a+" "+b)
        parts.append(s)
    return " ".join(" ".join(parts).split())


def linked(rows):
    # A physical line may span several consecutive S00 entries. Confirm with --pdf.
    result = []
    for k, row in rows.items():
        if row["类型"] != "正文":
            continue
        last = result[-1][-1] if result else None
        if (last == row["前项"] and last and rows[last]["PDF页"] == row["PDF页"] and
                float(rows[last]["左上右下pt"].split()[3]) > float(row["左上右下pt"].split()[1])):
            result[-1].append(k)
        else:
            result.append([k])
    return result


def short_options():
    body = (DIR / "copyfit.md").read_text(encoding="utf8")
    pairs = re.findall(r"^### (B2-P\d{3}-L\d{3})[^\n]*\n\n> ([^\n]+)$", body, re.M)
    require([k for k, _ in pairs] == list(P1), "separate P1 readings")
    return dict(pairs)


def inputs():
    x = Review()
    spans, active = layers(x)
    rows = x.lines
    options = short_options()
    all_groups = linked(rows)
    targets = [group for group in all_groups if any(k in active for k in group)]
    require(sum(map(len, all_groups)) == 570 and sum(len(q)-1 for q in all_groups) == 28,
            "body coordinates")
    require(Counter(map(len, targets)) == {1: 180, 2: 11, 3: 1} and
            sum(k in active for group in targets for k in group) == 195, "body readings")
    cases = {}
    for group in targets:
        first, end = group[0], group[-1]
        for k in group:
            row = rows[k]
            require(compact(row["原文合行"]) == compact(row["原始行序"].replace("↵", "")), k)
        original = joined(group, rows, {})
        trial = joined(group, rows, active)
        short = options.get(first, "")
        unspaced = joined(group, rows, {}, False)
        lines = 1 + sum(rows[k]["原始行序"].count("↵") for k in group)
        prev = rows[first]["前项"]
        joins = (prev and rows[prev]["类型"] == "正文" and rows[prev]["PDF页"] != rows[first]["PDF页"]
                 and rows[prev]["原文合行"][-1] not in "。！？”）")
        nxt = rows[end]["后项"]
        follows = (nxt and rows[nxt]["类型"] == "正文" and rows[nxt]["PDF页"] != rows[end]["PDF页"]
                   and original[-1] not in "。！？”）")
        key = "|".join(group)
        labels = "|".join(op.code for k in group for op in spans.get(k, []))
        breaks = "|".join(a+" "+b for k in group for a, b in word_breaks(rows[k]))
        texts = (original, trial, short, unspaced)
        digest = sha256("\n".join([key, labels, *texts]).encode("utf8")).hexdigest()
        meta = [first, key, labels, str(lines), str(len(group)-1), breaks,
                prev if joins else "", nxt if follows else "", digest, "试排，未写回"]
        cases[first] = (meta, texts)
    return rows, all_groups, cases


def check_pdf(rows, all_groups):
    with open_book() as book:
        require(len(book) == 166, "draft")
        runs = {}
        for n, items in groups(rows).items():
            runs.update(text_lines(book[n-1], items))
        fonts = [book.extract_font(n)[3] for n in (1339, 1343)]
        for k in P1:
            page = book[int(rows[k]["PDF页"])-1]
            require(abs(runs[k][0].x0-48.19) < .02 and len(runs[k]) >= 2 and
                    all(abs(b.y0-a.y0-22.695) < .06 for a, b in pairwise(runs[k])), k)
            spans = [s for b in page.get_text("dict", flags=0)["blocks"] for l in b.get("lines", [])
                     for s in l["spans"] if any(abs(s["bbox"][1]-r.y0) < .1 for r in runs[k])]
            require(spans and all(abs(s["size"]-12.75) < .01 for s in spans), k)
        require(sum(len(runs[k]) for group in all_groups for k in group) == 1856, "body runs")
        count = 0
        for group in all_groups:
            for a, b in pairwise(group):
                p, q = runs[a][-1], runs[b][0]
                require(abs(p.y0-q.y0) < .08 and abs(p.y1-q.y1) < .08 and p.x1 < q.x0, (a, b))
                count += 1
        require(count == 28, count)
    return fonts


def measure(fonts, cases):
    from playwright.sync_api import sync_playwright

    # The checked PDF provides the two subset fonts. Insert all runs as text only.
    styles = "".join(
        "@font-face{font-family:" + name + ";src:url(data:font/" + ext +
        ";base64," + b64encode(blob).decode("ascii") + ")}"
        for name, ext, blob in zip(("textA", "textB"), ("otf", "ttf"), fonts, strict=True))
    values = [s for _, texts in cases.values() for s in texts]
    result = []
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(channel="msedge", headless=True,
                                          args=["--disable-background-networking", "--disable-sync"])
        try:
            page = browser.new_page(offline=True, service_workers="block")
            page.set_content('<html lang="zh-CN"><meta charset="utf-8"><style>' + styles +
                             '*{margin:0;padding:0}body{font:17px/1.78 textA,textB,"Noto Serif SC",serif}'
                             '</style><p>测试 mm 20μm ⁻⁶</p></html>')
            require(page.evaluate("async () => {await document.fonts.ready; return "
                                  "[...document.fonts].filter(f=>f.status==='loaded').length}") == 2,
                    "embedded fonts")
            for width in WIDTHS:
                result.append(page.evaluate("""([width, texts]) => {
                    const p = document.querySelector('p')
                    p.style.width = width + 'pt'
                    const step = parseFloat(getComputedStyle(p).lineHeight)
                    return texts.map(t => {
                        p.textContent = t
                        const n = p.getBoundingClientRect().height / step
                        if (Math.abs(n-Math.round(n)) > .08) throw Error('line height')
                        return Math.round(n)
                    })
                }""", [width, values]))
            print("Edge", browser.version)
        finally:
            browser.close()
    return {key: [tuple(a[4*i+j] for a in result) for j in range(4)]
            for i, key in enumerate(cases)}


def record(meta, estimates):
    a, b, c, _ = estimates

    def encode(data):
        return "/".join(map(str, data))

    return meta[:4] + [encode(a), encode(b), encode(c) if c[1] else "", str(b[1]-a[1])] + meta[4:]


def verify(cases):
    rows = table(DIR / "copyfit.csv", "首定位")
    require(list(rows) == list(cases), "copyfit order")
    shifts = Counter()
    cross, shared, boundaries, all_three = set(), 0, 0, 0
    for k, (meta, texts) in cases.items():
        row = rows[k]
        require(tuple(row) == COLS and list(row.values())[:4] + list(row.values())[8:] == meta, k)
        old, trial, short = [tuple(map(int, row[h].split("/"))) if row[h] else ()
                             for h in COLS[4:7]]
        require(len(old) == len(trial) == 3 and old[1] == int(row["原行数"]) and
                len(short) == (3 if k in P1 else 0) and
                all(a >= b >= c > 0 for a, b, c in (old, trial, short or old)), k)
        require(not short or (short[1] == old[1] and texts[2] not in (texts[0], texts[1])), k)
        change = trial[1]-old[1]
        require(change == int(row["试读增行"]), k)
        shifts[change] += 1
        shared += int(row["同一行拆分"])
        boundaries += len([s for s in row["行末词界"].split("|") if s])
        all_three += all(a > b for a, b in zip(trial, old))
        if row["接上页"]:
            cross.add((row["接上页"], k))
        if row["接下页"]:
            cross.add((row["整组定位"].split("|")[-1], row["接下页"]))
    require(shifts == {-2: 2, -1: 6, 0: 73, 1: 83, 2: 17, 3: 5, 4: 4, 5: 2}, shifts)
    require((all_three, shared, boundaries, len(cross)) == (84, 13, 14, 9), "joins and width sensitivity")
    require(sum(int(r["原行数"]) for r in rows.values()) == 760, "row total")
    measures = "\n".join("|".join(r[h] for h in COLS[4:7]) for r in rows.values())
    require(sha256(measures.encode("ascii")).hexdigest() ==
            "7aaaea4a5c133c3b755fbd6d4fad4d949759c6ee4bce2886fe83dbf3b096471c", "recheck measured rows")
    return rows


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--pdf", action="store_true", help="also check PDF text positions with PyMuPDF")
    args.add_argument("--edge", action="store_true", help="remeasure with PyMuPDF, Playwright and MS Edge")
    opts = args.parse_args()
    rows, all_groups, cases = inputs()
    reference = verify(cases)
    if opts.pdf or opts.edge:
        fonts = check_pdf(rows, all_groups)
        print("PDF: 1856 body runs, 28 joins on 25 shared lines.")
    if opts.edge:
        estimates = measure(fonts, cases)
        for k, values in estimates.items():
            require(record(cases[k][0], values) == list(reference[k].values()), ("recheck layout", k, values))
        require([k for k, v in estimates.items() if v[0][1] != v[3][1]] ==
                ["B2-P068-L014", "B2-P092-L014"], "word boundaries")
        print("Matched 192 local text groups and six shorter readings at three widths.")
    print("PASS 195 body entries, 192 groups, 9 page joins. No approved revision or repagination.")


if __name__ == "__main__":
    main()
