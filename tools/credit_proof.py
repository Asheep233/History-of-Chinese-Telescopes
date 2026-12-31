"""Create a separate link proof from checked credit data, never from page images."""
from io import BytesIO
import logging
from math import ceil

from check_bibliography import require


def typefaces(path, records):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont as RLFont

    # Limit the variable font to glyphs in this copy before instancing.
    tokens = str(records) + ("中国望远镜往事折射镜篇二稿图源审读校样图号封面与图单独核权"
                             "点击下划线查来源标出直接访问受限的原址仅核出处，未获出版许可"
                             "第页不含图件原稿编辑者")
    tokens += "".join(map(chr, range(32, 127)))
    logging.getLogger("fontTools.subset").setLevel(logging.ERROR)
    with TTFont(path) as font:
        require("fvar" in font and "glyf" in font and not font["OS/2"].fsType, "variable TTF")
        selector = subset.Subsetter()
        selector.populate(text=tokens)
        selector.subset(font)
        for weight, name in [(420, "SourceBody"), (670, "SourceTitle")]:
            instance = instantiateVariableFont(font, {"wght": weight})
            for code in (1, 4, 6):
                instance["name"].setName(name, code, 3, 1, 0x409)
            data = BytesIO()
            instance.save(data)
            data.seek(0)
            pdfmetrics.registerFont(RLFont(name, data))


def render(records, font_path):
    import pymupdf
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase.pdfmetrics import stringWidth, getFont
    from reportlab.pdfgen.canvas import Canvas

    typefaces(font_path, records)
    ink, muted, green, orange, line = "#152f43", "#43596b", "#00685a", "#954217", "#c9d7da"
    w, h = A4
    left, x0, right, top, bottom = 34, 104, w-34, h-113, 47
    body, bold = "SourceBody", "SourceTitle"
    file = BytesIO()
    pdf = Canvas(file, pagesize=A4, pageCompression=1, invariant=1)
    pdf.setTitle("中国望远镜往事 · 折射镜篇 / 二稿图源审读校样")
    pdf.setAuthor("")
    pdf.setCreator("credit_proof.py")

    def length(s, size, face=body):
        return stringWidth(s, face, size)

    def text(x, y, s, size, color=ink, face=body, align=False):
        require(all(ord(c) in getFont(face).face.charWidths for c in s), "missing glyph " + s)
        if align:
            x -= length(s, size, face)
        require(x >= left-.1 and x+length(s, size, face) <= right+.1, s)
        pdf.setFillColor(HexColor(color))
        pdf.setFont(face, size)
        pdf.drawString(x, y, s)

    def rule(x, x1, y, color=line, weight=.4):
        pdf.setStrokeColor(HexColor(color))
        pdf.setLineWidth(weight)
        pdf.line(x, y, x1, y)

    def layout(r):
        lines = []
        x = right
        for label, url, method in r["links"]:
            ok = method in ("HTML", "PDF")
            label += "" if ok else " *"
            width = length(label, 9)
            if x+width > right:
                lines.append([])
                x = x0
            lines[-1].append((x, label, width, url, green if ok else orange))
            x += width+16
        note = r["备注"]
        author = r["author"].replace("原稿编辑者；源数据作者见图注", "原稿编辑者").replace("；", " · ")
        title = r["图题简记"]
        require(x0+length(title, 10.3, bold)+12+length(author, 8.2) <= right, title)
        return (31+len(lines)*14+bool(note)*14, r, title, author, note, lines)

    def paginate(blocks):
        # Balance actual row heights; never split one credit across two sheets.
        cap = top-bottom
        heights = [0]
        for block in blocks:
            heights.append(heights[-1]+block[0])
        n = len(blocks)
        for sheets in range(ceil(heights[-1]/cap), n+1):
            costs = {0: (0, [])}
            mean = heights[-1]/sheets
            for _ in range(sheets):
                best = {}
                for start, (cost, cuts) in costs.items():
                    for end in range(start+1, n+1):
                        used = heights[end]-heights[start]
                        if used > cap:
                            break
                        score = cost+(used-mean)**2
                        if end not in best or score < best[end][0]:
                            best[end] = score, cuts+[(start, end)]
                costs = best
            if n in costs:
                return [blocks[a:b] for a, b in costs[n][1]]
        raise ValueError("oversize credit block")

    pages = paginate([layout(r) for r in records])
    for pos, blocks in enumerate(pages, 1):
        a, b = blocks[0][1]["图号"], blocks[-1][1]["图号"]
        heading = f"{a}  /  {b}"
        pdf.bookmarkPage("s"+str(pos))
        pdf.addOutlineEntry(heading, "s"+str(pos))
        text(left, h-31, "中国望远镜往事    /    折射镜篇", 9, green, bold)
        text(right, h-31, f"{pos:02d}  /  {len(pages):02d}", 9, muted, bold, True)
        text(left, h-64, "二稿图源审读校样", 20, ink, bold)
        text(right, h-63, "图号    "+heading, 10, ink, bold, True)
        text(left, h-88, "点击下划线查来源    /    * 标出直接访问受限的原址", 9, muted)
        text(right, h-88, "仅核出处，未获出版许可", 9, orange, body, True)
        rule(left, right, top+9, ink, 1)
        y = top
        for height, r, title, author, note, lines in blocks:
            k = r["图号"]
            text(left, y-13, k if k == "封面" else "图 "+k, 10.3, ink, bold)
            text(left, y-26, f'第 {r["page"]} 页', 8.2, muted)
            text(x0, y-13, title, 10.3, ink, bold)
            text(right, y-13, author, 8.2, muted, body, True)
            baseline = y-13
            for row in lines:
                baseline -= 14
                for x, label, width, uri, color in row:
                    text(x, baseline, label, 9, color)
                    rule(x, x+width, baseline-2, color, .35)
                    pdf.linkURL(uri, (x, baseline-3.5, x+width, baseline+9.5), relative=0, thickness=0)
            if note:
                text(x0, baseline-14, note, 8.6, muted)
            y -= height
            rule(left, right, y+5)
        require(y >= bottom, "overflow")
        text(left, 27, "2026-12-27    /    不含图件", 8.3, muted)
        text(right, 27, "封面与图 07 单独核权", 8.3, muted, body, True)
        pdf.showPage()
    pdf.save()
    data = file.getvalue()
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        require(len(doc) == len(pages) == len(doc.get_toc()), "outline")
        for page, blocks in zip(doc, pages, strict=True):
            annotations = page.get_links()
            expected = [url for _, r, *_ in blocks for _, url, _ in r["links"]]
            require([a.get("uri") for a in annotations] == expected, "target order")
            require(not page.get_images(), "pictures in credit proof")
            extracted = "".join(page.get_text().split())
            for _, r, title, author, note, lines in blocks:
                for segment in [title, author, note, *(a[1] for row in lines for a in row)]:
                    require("".join(segment.split()) in extracted, "missing text " + segment)
            for i, ann in enumerate(annotations):
                rect = ann["from"]
                require(rect in page.rect and not any(rect.intersects(a["from"]) for a in annotations[:i]),
                        "overlapping link areas")
    return data
