"""Locate the printed manual and glass data sheets. Add --pdf to compare rendered pixels."""
import argparse
from io import BytesIO
from math import hypot

from check_components import DOCS, F, INDEX, correlation, down, local
from check_supplement import S00, read, require, table

# Figure, panel, document, physical page (cover counts), printed number when needed.
ORDER = [("36", "左", "024", 1), ("81", "全", "017", 1), ("93", "左", "007", 3),
         ("93", "右", "007", 4), ("97", "左", "007", 7), ("97", "中", "007", 10),
         ("97", "右", "007", 11)]
READINGS = {
    "024": {1: ["SERIES 6000 APO", "115mm", "130mm"]},
    "017": {1: ["S-FPL53", "OHARA 25-04", "439950", "440946", "94.93", "94.49"]},
    "007": {
        1: ["SL131119", "ESPRIT 150 ED"],
        3: ["Introduction"], 4: ["Parts description"], 7: ["Inserting the eyepiece"],
        8: ["44 mm imaging plane"],
        9: ["100mm", "M62x1", "lenses mount edge", "exactly 98mm"],
        10: ["Installing the field flattener", "continued"],
        11: ["0.77x reducer / flattener", "34 mm imaging plane"],
        12: ["90mm", "start of the M78x1 male thread"],
        15: ["44mm diameter unvignetted", "98mm", "810mm", "36mm diameter unvignetted",
             "90mm", "M62x1 (outside)", "M78x1 (outside)"],
        16: ["flat surface at the exit", "M62x1 F.", "M78x1 F."],
    },
}


def render(index, rows, plates):
    import pymupdf
    from PIL import Image

    for k, probes in READINGS.items():
        targets = [r for r in rows if r["文献"] == "T07-C" + k]
        images = {}
        with pymupdf.open(stream=local(index, targets[0]["文件编号"]), filetype="pdf") as doc:
            for num, page in enumerate(doc, 1):
                text = " ".join(page.get_text().split())
                for phrase in probes.get(num, []):
                    require(phrase in text, (k, num, phrase))
                px = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
                page_image = Image.frombytes("RGB", (px.width, px.height), px.samples)
                if k == "017":
                    page_image = page_image.crop((0, 0, px.width, 364))
                sample = down(page_image)
                # A blank page has zero variance. Pearson's r is undefined there.
                if min(sample) != max(sample):
                    images[num] = sample

        for r in targets:
            f, page = r["图号"], int(r["原件PDF页"])
            box = tuple(map(int, r["左上右下px"].split()))
            with Image.open(BytesIO(local(index, plates[f]["文件编号"]))) as picture:
                x, y, right, bottom = box
                require(0 <= x < right <= picture.width and 0 <= y < bottom <= picture.height, box)
                part = down(picture.convert("RGB").crop(box))
            scores = {i: correlation(part, im) for i, im in images.items()}
            score = scores.pop(page)
            require(abs(score - float(r["灰度相关"])) < 0.001, (f, page, score))
            if scores:
                runner = max(scores.values())
                require(abs(runner - float(r["其他页最高"])) < 0.002 and score > runner, (f, runner))


def check(pdf):
    rows = read(F / "manuals.csv")
    docs, index = table(DOCS, "文献号"), table(INDEX, "file_id")
    uses = table(F / "uses.csv", "图号")
    rights = table(F / "rights.csv", "figure")
    plates = table(F / "plates.csv", "图号")
    for r, (f, panel, k, n) in zip(rows, ORDER, strict=True):
        code = "T07-C" + k
        d, u, p = docs[code], uses[f], plates[f]
        require((r["图号"], r["分幅"], r["文献"], r["原件PDF页"]) ==
                (f, panel, code, str(n)), r)
        require(r["印刷页"] == (str(n - 1) if k == "007" else "") and
                r["原页范围"] == ("页顶182pt" if k == "017" else "整页"), r)
        require(n <= int(d["PDF页数"]) and d["原址"] in rights[f]["source"].split("；"), r)
        require(index[r["文件编号"]]["sha256"] == d["SHA256"] and
                r["图库号"] == u["图库号"] and r["图注定位"] == p["图注定位"] and
                p["嵌入比对"] == "字节一致" and r["出版状态"] == u["出版状态"] == "未放行", f)
        require(0.98 < float(r["灰度相关"]) <= 1 and r["内容"].endswith("。"), r)
        require((not r["其他页最高"]) if k == "017" else float(r["其他页最高"]) < 0.70, r)
    loc = table(S00, "定位ID")
    for line, values in (("004", ["1050", "44", "98"]), ("005", ["810", "36", "90"])):
        fields = loc["B2-P141-L" + line]["原文合行"].split("｜")
        require(fields[1:] == [s + " mm" for s in values], fields)
    require(34 < 36 < hypot(36, 24) < 44, "compare diameters, not areas")
    if pdf:
        render(index, rows, plates)
    print("PASS 7 panels, 3 documents, 4 figures, 2 Esprit specification rows" +
          (" + page text and pixel comparisons" if pdf else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="requires PyMuPDF and Pillow")
    check(parser.parse_args().pdf)
