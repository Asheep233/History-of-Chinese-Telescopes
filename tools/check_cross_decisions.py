"""Prepare a local cross-group reading copy. No network or status changes."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
from html import escape
import json
from math import atan, degrees, hypot, isclose, radians, tan
from pathlib import Path

from check_bibliography import ROOT, read, require
from check_rehearsal import P1, Review, layers, location
from check_supplement import table

DEC = ROOT / "review/decisions"
IND = ROOT / "review/independent"
KEY = "定位ID"
ENTRY = ["审读组与范围", "审读人", "日期", "结论及理由", "所据记录或版本", "尚存分歧或去向", "S-C处置依据"]
HEADER = [KEY, "组", "审读内容SHA256"] + ENTRY + ["试读提案", "逐段保留", "命题保留", "原证据含EX",
                                              "联读定位", "可核对的差别", "复核条件"]


def edt(pixels=False, catalogs=None):
    """Read the published table, with optional checks against local manufacturer scans."""
    lines = (ROOT/"review/calculations/edt.md").read_text("utf-8").splitlines()
    rows = [s.strip("|").split("|") for s in lines if s.startswith("|") and s[1].isdigit()]
    points = [r for r in rows if len(r) == 4]
    require([int(r[0]) for r in points] == [700, 650, 600, 550, 500, 430, 410], "EDT wavelengths")
    for nm, x, y, percent in points:
        column = round(Fraction(467, 2) + Fraction((700-int(nm))*617, 300))
        require(column == int(x) and 495 <= int(y) <= 546 and
                f"{(548.5-int(y))*.05/254:.4f}" == percent, "EDT scale " + nm)
    require([round(1016*f/100, 1) for f in (.01, .05)] == [.1, .5] and
            Fraction(1620*1000, 10000) == 162 and round(2.44*.546*9, 2) == 11.99 and
            [round(i*2.54) for i in (68, 64)] == [173, 163] and 60*25.4 == 1524, "EDT units")
    single = "F-3c6de3bbaf88.pdf"
    files = [s.strip("|").split("|") for s in lines if ".pdf|" in s]
    require([r[0] for r in files] == ["911023.pdf", "920801.pdf", "960731.pdf", single], "EDT files")
    for name, size, digest in files:
        if name != single and not catalogs:
            continue
        data = ((ROOT/"originals/research" if name == single else catalogs)/name).read_bytes()
        require(len(data) == int(size) and sha256(data).hexdigest() == digest.strip("`"), name)
    if not pixels:
        return
    import pymupdf
    with pymupdf.open(ROOT/"originals/research"/single) as doc:
        page = doc[1]
        (image,) = page.get_images()
        ((_, m),) = page.get_image_rects(image[0], transform=True)
        pix = pymupdf.Pixmap(doc, image[0])
        require(m.a < 0 and m.d < 0 and m.b == m.c == 0 and
                (pix.width, pix.height, pix.stride, pix.n) == (1075, 1532, 1075, 1), "EDT orientation")
        grey = pix.samples[::-1]  # 180 degrees

    def dark(x, y):
        return sum(grey[y*1075+x-1:y*1075+x+2])

    # Check the full scale outside the plotted lines. Allow one pixel for JPEG decoders.
    for a, b, ticks, step, trace in (
        (210, 876, [233.5, 336.5, 439.5, 542, 644.5, 746.5, 850.5], 10,
         lambda x: sum(grey[y*1075+x] for y in range(552, 562))),
        (281, 557, [294.5, 345.5, 395.5, 446.5, 497.5, 548.5], 12,
         lambda y: sum(grey[y*1075+169:y*1075+181]))):
        marks = [j for j in range(a, b) if trace(j) < 205*step]
        require(all(any(abs(i-j) <= 1 for j in marks) for i in ticks) and
                all(any(abs(i-j) <= 1 for i in ticks) for j in marks), "EDT ticks")
    for nm, col, row, _ in points:
        x = int(col)
        best = min(range(495, 547), key=lambda y: dark(x, y))
        require(abs(best-int(row)) <= 1 and dark(x, best) < 180*3, "EDT trace " + nm)
    print("PASS 13 axis marks and 7 selected points from T07-C003 p. 2.")


def ohara_sheets(paths):
    """Check the transcribed sheet rows and the diameter example before any optional PDF work."""
    calc = ROOT / "review/calculations"
    sources = table(calc/"material-sources.csv", "source_id")
    thermal = table(calc/"T-values.csv", "id")
    lines = (calc/"S01-T.md").read_text("utf-8").splitlines()
    rows = [s.strip("|").split("|") for s in lines
            if s.startswith(("|2023-05|", "|24-01|", "|25-04|"))]
    expected = {
        "A-O23": ("2023-05", "S-FPL53"),
        "A-O24-51": ("24-01", "S-FPL51"), "A-O24": ("24-01", "S-FPL53"),
        "A-O51": ("25-04", "S-FPL51"), "A-O53": ("25-04", "S-FPL53"),
        "A-O55": ("25-04", "S-FPL55"),
    }
    require([tuple(r[:2]) for r in rows] == list(expected.values()), "OHARA rows")
    # The pocket catalog and the archived sheet agree on expansion, not hardness.
    by_key = dict(zip(expected, rows, strict=True))
    require(by_key["A-O23"][3] == by_key["A-O24"][3], "S-FPL53 older coefficients")
    for key, (edition, name, theta, alpha, ppm, hardness, abrasion) in by_key.items():
        require(edition in sources[key]["edition"] and Fraction(alpha) / 10 == Fraction(ppm),
                key + " edition and units")
        if key in ("A-O23", "A-O53"):
            # 150 mm in micrometres. Cooling by 20 K. Old and new coefficient rows.
            glass = -150000*20*Fraction(int(alpha), 10**7)
            bore = -150000*20*Fraction(23, 10**6)
            start = 6 if key == "A-O23" else 10
            for i, v in enumerate((glass, bore, bore-glass, (bore-glass)/2), start):
                item = thermal[f"CAL-T-{i:03d}"]
                require(item["source"] == key + "|铝环假设", item["id"] + " source")
                require(item["delta_T_K"] == "-20" and Fraction(item["first_order_um"]) == v,
                        item["id"] + " vs " + edition)
    if not paths:
        return
    import pymupdf

    external = dict(zip(("A-O24", "A-O24-51", "A-O51"), paths))
    for key, (edition, name, theta, alpha, ppm, hardness, abrasion) in by_key.items():
        src = sources[key]
        path = external.get(key, ROOT/"originals/research"/(src["catalog_exact_match"]+".pdf"))
        data = path.read_bytes()
        require(len(data) == int(src["bytes"]) and sha256(data).hexdigest() == src["sha256"], key)
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            if key == "A-O23":
                require(len(doc) == 118, key)
                facing = doc[25].get_text("words")
                words = doc[26].get_text("words")
            else:
                require(len(doc) == 1, key)
                words = doc[0].get_text("words")

        # Group by the start of each word, allowing for the spacing in 25-04 decimals.
        def cell(left, top, right, page=words):
            return "".join(w[4] for w in sorted(page) if left <= w[0] < right and abs(w[1]-top) < 3)

        if key == "A-O23":
            # Printed pp. 24–25 repeat the glass name at opposing edges of the spread.
            require([cell(45, 71, 78, facing), cell(183, 71, 205, facing)] == [name, theta],
                    "A-O23 glass and dispersion")
            require([cell(210, 33, 245), cell(203, 43, 227), cell(203, 51, 227)] ==
                    ["α[10–7/K]", "–30°~", "+70°C"], "A-O23 expansion heading")
            got = [cell(355, 71, 410), cell(205, 71, 226), cell(230, 71, 253),
                   cell(254, 71, 276), cell(280, 71, 300), cell(302, 71, 320)]
            require(got == [name, alpha, "169", hardness + "/3", abrasion, "330"], (key, got))
            continue
        if edition == "24-01":
            got = [cell(470, 713, 485), cell(266, 27, 300), cell(315, 337, 355),
                   cell(295, 580, 360), cell(231, 591, 256), cell(152, 581, 170), cell(165, 591, 185)]
            interval = "(-30~+70℃)"
        else:
            got = [cell(495, 779, 510), cell(270, 16, 300), cell(220, 316, 250),
                   cell(475, 159, 540), cell(428, 170, 454), cell(118, 564, 140), cell(128, 575, 147)]
            interval = "(-30℃~70℃)"
        require(got == [edition, name, theta, interval + alpha, "(10-7K-1)", hardness, abrasion],
                (key, got))

    jpeg = (ROOT/"originals/images/F-cdb2992a163f.jpg").read_bytes()
    with pymupdf.open(ROOT/"originals/draft-2.pdf") as doc:
        require(len(doc[78].get_image_rects(1430)) == 1 and doc.xref_stream_raw(1430) == jpeg,
                "p. 79, Fig. 86")
    print("PASS OHARA 2023-05 catalog, five sheets and Fig. 86 JPEG. Figure readings are manual.")


def validate_examples():
    # Numerical examples use the units explicitly stated in cross-tests.csv.
    for a, z, expected in ((15, 250, Fraction(20, 3)), (20, 250, 20), (15, 125, 20)):
        # 100 mm clear entrance pupil at 1000 mm focal length.
        edge = Fraction(2*a*1000 - 100*z, 1000-z)
        require(edge == expected and edge/2*(1000-z) + 50*z == 1000*a, "full field")
    star = degrees(2*atan(25e-6/(252*.3048)))*3600
    ratio = star/(degrees(1.22*.00055/185)*3600)
    require(round(star, 3) == .134 and (round(100*ratio), round(50*ratio)) == (18, 9),
            "bare source and first dark ring")
    require([round((f-32)*5/9) for f in (66, 52, 55)] == [19, 11, 13], "air temperature")
    for got, want, digits in (
        (900/3.5, 257, 0), (900/6, 150, 0), (50/5/(2.44*.55*5), 1.49, 2),
        (50/9/(2.44*.55*9), .46, 2), (0.96**2, .9216, 4), (.995**2, .990025, 6),
        (150*20*(23-14.5)/1000, 25.5, 1), (150*20*(23-14.3)/1000, 26.1, 1),
        (.980-.883, .097, 3), (180/252, .714, 3),
        (degrees(1.22*.00055/185)*3600, .748, 3), (degrees(1.22*.00055/203)*3600, .682, 3),
        (1800/1421, 1.267, 3), (degrees(2*atan(18/624)), 3.30461, 5),
        (36e3*tan(radians(.05)), 31.416, 3), (36e3*tan(radians(.05))/5/3.76, 1.67, 2)):
        require(round(got, digits) == want, str(want))
    half = hypot(18, 12)
    require([round(d/2-half, 2) for d in (40, 43, 44, 48)] == [-1.63, -.13, .37, 2.37], "radii")
    require((17-15)*60+58-31 == 147 and Fraction(2, 3)*15 - 10 == 0, "time, diagonal")
    for p in (Fraction(7, 10), Fraction(9, 10)):
        # Three disjoint failures, independent trials, three coincident failures.
        lo, mid, hi = 1-3*(1-p), p**3, p
        require((lo, mid, hi) == ((Fraction(1, 10), Fraction(343, 1000), p) if p < .8 else
                                  (Fraction(7, 10), Fraction(729, 1000), p)), "joint probabilities")
    # OHARA 25-04, linear expansion by 10 K intervals. Use first-order strains.
    for coefficients, expected in (((143, 143), (4290, 1305)),
                                   ((140, 142), (4230, 1335)),
                                   ((144, 146), (4350, 1275))):
        shrink = 150 * sum(coefficients) * 10 * Fraction(1, 10**7) * 1000
        require((100*shrink, 50*(69-shrink)) == expected, "temperature interval")
    # For a uniform segment of length L, integrate x^2/L over [-L/2,L/2].
    for length in (2, 4):
        variance = ((length/2)**3 - (-length/2)**3) / (3*length)
        require(isclose(variance, length**2/12), "uniform streak")


def parts(text):
    return text.split("|") if text else []


def build():
    source = Review()
    spans, active = layers(source)
    tests = table(DEC / "cross-tests.csv", KEY)
    old = table(DEC / "bd-scope.csv", "命题ID")
    notes = table(DEC / "cross-notes.csv", KEY)
    initial = {g: read(IND / f"{g}-claims.csv") for g in "BD"}
    cells = table(ROOT / "review/calculations/A-cells.csv", "id")
    require(list(tests) == list(source.cross) and len(tests) == 72, "locations")
    seen, decisions, readings, touched, counts = set(), set(), [], set(), Counter()
    for k, task in tests.items():
        row = source.cross[k]
        related = task["联读定位"]
        require(related in source.lines and task["复核条件"] and task["可核对的差别"], k)
        require(row["专业审定"] == "待审" and row["S-C"] == "分派未定位", "refresh status " + k)
        original = source.lines[k]["原文合行"]
        linked = active.get(related, source.lines[related]["原文合行"])
        codes = [s.code for s in spans.get(k, [])]
        counts["edits"] += len(codes)
        counts["changed"] += bool(codes)
        counts["p1"] += k in P1
        counts[row["组"]] += 1
        detail, reserved, ex, unresolved = [], [], [], []
        for g in "BD":
            for item in parts(row[g+"命题及意见"]):
                cid, result = item.split()
                claim = old[cid]
                ref = claim["命题判据索引"]
                file, number = ref.split("#")
                entry = initial[g][int(number)-2]
                require(file == g+"-claims.csv" and cid not in seen and
                        (entry["唯一编号"], entry[KEY], entry["独立意见"]) == (cid, k, result)
                        and (claim["组"], claim[KEY], claim["初次命题意见"]) == (g, k, result), cid)
                seen.add(cid)
                counts[g] += 1
                if result == "保留":
                    reserved.append(cid)
                if claim["原表性质含EX"]:
                    ex.append(cid)
                detail.append([ref, cid, result, entry["依据"], entry["证据或缺口"]])
        require(set(reserved) == set(parts(notes[k]["原保留命题"]) if k in notes else []), k)
        counts["reservations"] += len(reserved)
        counts["EX"] += len(ex)
        counts["EX-sites"] += bool(ex)
        calculations = []
        for code in parts(row["A复算键"]):
            a = cells[code]
            require(k in parts(a["draft_locs"]) and code not in touched, code)
            touched.add(code)
            calculations.append([code, a["object"], a["field"], a["body_2dp"], a["unit"]])
        for item in parts(row["REV初次与逐段"]):
            rev, pair = item.split()
            require(source.discuss[rev][KEY] == k and rev not in decisions, rev)
            decisions.add(rev)
            counts[pair] += 1
            if pair.endswith("→保留"):
                unresolved.append(rev)
        counts["open"] += bool(unresolved)
        # Freeze the content that the reader actually sees, independent of sorting and HTML layout.
        record = dict(key=k, group=row["组"], original=original, trial=active.get(k, ""),
                      proposals=codes, related=related, context=linked, context_trial=related in active,
                      comparison=task["可核对的差别"], condition=task["复核条件"], claims=detail,
                      rev=row["REV初次与逐段"], evidence=row["证据待核编号"], cells=calculations,
                      pending=unresolved, reserved=reserved, exceptional=ex,
                      prior=notes[k]["仍有限制"] if k in notes else "", priority=k in P1)
        frozen = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        digest = sha256(frozen.encode("utf8")).hexdigest()
        immutable = [k, row["组"], digest] + [""]*len(ENTRY) + [
            "|".join(values) for values in (codes, unresolved, reserved, ex)] + [
                related, record["comparison"], record["condition"]]
        require(not any(s.lstrip().startswith(("=", "+", "-", "@")) for s in immutable), k)
        readings.append((immutable, record))
    require(counts == Counter({"B": 161, "D": 87, "AB": 16, "BD": 55, "ABD": 1, "p1": 4,
                               "edits": 59, "changed": 41, "EX": 6, "EX-sites": 4,
                               "open": 4, "reservations": 27, "同意→同意": 28, "保留→同意": 20,
                               "保留→保留": 6, "同意→保留": 2, "退回→同意": 2}), str(counts))
    require(len(touched) == 112 and len(decisions) == 58 and
            decisions == {n for n, v in source.discuss.items() if v[KEY] in tests}, "A and REV")
    require({rec["key"] for _, rec in readings if rec["pending"]} ==
            {location(80, 4), location(81, 1), location(82, 3), location(99, 2)}, "open locations")
    return readings


def html(readings):
    def ref(k):
        return str(int(k[4:7]))+"."+str(int(k[9:]))

    def jump(k):
        return f'<a href="#{k}">{ref(k)}</a>'

    def para(heading, content):
        return f'<p><strong>{heading}</strong>　{escape(content)}</p>' if content else ""

    styles = """
    body {margin:auto;max-width:56rem;padding:1rem 4vw;background:#f5f5f1;color:#163444;
          font:17px/1.8 "Microsoft YaHei",sans-serif;overflow-wrap:anywhere}
    a {color:#006461;text-underline-offset:.23em}
    h1 {font-size:clamp(1.45rem,4vw,2rem);line-height:1.35}
    h2 {margin:0;font-size:1.32rem}
    nav a {margin-right:1em;white-space:nowrap;display:inline-block}
    nav {margin:.6em 0}
    article {background:white;border-top:3px solid #163444;margin:1.8rem 0;padding:clamp(.8rem,3vw,2rem)}
    article:target {border-color:#a14422}
    small,footer {color:#465865;font-size:.9rem}
    strong,summary {color:#075c5d}
    summary {cursor:pointer;font-weight:600}
    section {border-left:4px solid #006461;background:#eef6f5;padding:.25em 1em}
    details {border-top:1px solid #cedcd9;padding:.5em 0}
    li {margin-bottom:.6em}
    footer {margin-top:.8em}
    @media print {body {font-size:10pt;padding:0;background:white}
                  article {break-before:page;padding:1em 0} details {display:block} footer a {display:none}}
    """
    out = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>折射镜篇 · 跨组审读</title>', f'<style>{styles}</style><body id="top">',
           '<small>中国望远镜往事　/　折射镜篇　二稿　·　BASE-06</small>',
           '<h1>72 处交集，逐条看哪里还有分歧</h1>',
           '<p>定位按“页.项”。下列文字仅供对读，专业审定与 S-C 仍待处理。'
           '原文保留抽取时的断行和异体。查证据请展开各条下方的原意见。</p>',
           '<p><a href="review.csv">本地审读表</a>　按定位号和摘要对回本页，'
           '在副本中记审读人、所据版本与理由。引用时一并保留段首标识。</p>']
    for name, test in (("问题逐段仍保留", lambda r: r["pending"]),
                       ("交集中的 P1", lambda r: r["priority"]),
                       ("命题初次保留", lambda r: r["reserved"]),
                       ("原证据含 EX", lambda r: r["exceptional"]),
                       ("沿用原文供审", lambda r: not r["proposals"]),
                       ("全部定位", lambda r: True)):
        items = [jump(r["key"]) for _, r in readings if test(r)]
        out.append(f'<nav><strong>{name} · {len(items)}</strong>　{"".join(items)}</nav>')
    out.append("<main>")
    for fields, r in readings:
        k = r["key"]
        label = "　P1" if r["priority"] else ""
        codes = "、".join(r["proposals"]) or "未另拟改句"
        out.extend([f'<article id="{k}"><h2>{ref(k)}　{r["group"]}{label}</h2>',
                    f'<small>{k}　{escape(codes)}</small>',
                    para("问题逐段仍保留", "、".join(r["pending"])),
                    para("原证据含 EX", "、".join(r["exceptional"])),
                    para("二稿", r["original"]), para("试读", r["trial"])])
        if k != r["related"]:
            kind = "试读" if r["context_trial"] else "二稿"
            out.append(para("联读 "+ref(r["related"])+" · "+kind, r["context"]))
        out.extend(["<section>", para("可核对的差别", r["comparison"]),
                    para("再查什么", r["condition"]), "</section>",
                    para("此前仍有限制", r["prior"]),
                    '<details><summary>查命题、问题和复算项</summary>',
                    para("问题初次与逐段", r["rev"]), para("原表待核证据", r["evidence"]), "<ol>"])
        for claim, cid, result, basis, gap in r["claims"]:
            out.append(f'<li><b>{escape(cid)}　{result}</b>　<small>{escape(claim)}</small><br>'
                       f'{escape(basis)}　{escape(gap)}</li>')
        for item in r["cells"]:
            out.append("<li>"+escape("　".join(item))+"</li>")
        out.append('</ol></details><footer><a href="#top">返回索引</a>　'
                   f'审读内容 SHA-256　{fields[2]}</footer></article>')
    out.append("</main></body></html>")
    return "\n".join(out)+"\n"


def compare(rows, readings):
    """Read only. Report filled lines, never interpret or print a reviewer's words."""
    baseline = {row[0]: row for row, _ in readings}
    require(rows and rows[0] == HEADER, "header")
    touched = 0
    end = 3+len(ENTRY)
    for row in rows[1:]:
        require(len(row) == len(HEADER) and row[0] in baseline, "extra, truncated or duplicate row")
        old = baseline.pop(row[0])
        require(old[:3] == row[:3] and old[end:] == row[end:], "reading changed at " + old[0])
        touched += any(s.strip() for s in row[3:end])
    require(not baseline, "missing rows")
    return touched


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--out", type=Path, help="create a new directory outside the checkout")
    group.add_argument("--check-copy", type=Path, help="compare an exported UTF-8 CSV with this checkout")
    parser.add_argument("--ohara", type=Path, help="verify the optional 2026 OHARA PDF by digest")
    parser.add_argument("--ohara-sheets", type=Path, nargs=3, metavar=("OLD53", "OLD51", "NEW51"),
                        help="check the 2023-05 catalog, two 24-01 and three 25-04 sheets and Fig. 86")
    parser.add_argument("--edt-pixels", action="store_true", help="read the T07-C003 plot with PyMuPDF")
    parser.add_argument("--edt-catalogs", type=Path, help="verify three local brochure PDFs named in edt.md")
    args = parser.parse_args()
    edt(args.edt_pixels, args.edt_catalogs)
    ohara_sheets(args.ohara_sheets)
    if args.ohara:
        digest = sha256(args.ohara.read_bytes()).hexdigest()
        require(digest == "5a2eb0ab029ce46399cfb577e66b541100356cda60c802dad6c5eb09dde8c213",
                "OHARA eall_20260529.pdf")
    validate_examples()
    readings = build()
    page = html(readings)
    require(page.count("<article ") == 72 and all(page.count(f'id="{row[0]}"') == 1 and
            page.count(row[2]) == 1 for row, _ in readings), "local references")
    rows = [HEADER] + [fields for fields, _ in readings]
    require(compare(rows, readings) == 0, "initially blank")
    if args.check_copy:
        with args.check_copy.open("r", encoding="utf-8-sig", newline="") as handle:
            n = compare(list(csv.reader(handle, strict=True)), readings)
        print(f"Unchanged reading fields. {n} rows with input. No approval inferred.")
    if args.out:
        target = args.out.resolve()
        if target == ROOT or ROOT in target.parents or target.exists() or args.out.is_symlink():
            parser.error("choose a new directory outside the checkout")
        target.mkdir(parents=True, exist_ok=False)
        with (target/"review.csv").open("x", encoding="utf-8-sig", newline="") as handle:
            csv.writer(handle).writerows(rows)
        with (target/"index.html").open("x", encoding="utf8", newline="\n") as handle:
            handle.write(page)
    print("PASS 72 cross locations, 112 A cells, 248 B/D claims, 58 REV items, 59 trial edits.")


if __name__ == "__main__":
    main()
