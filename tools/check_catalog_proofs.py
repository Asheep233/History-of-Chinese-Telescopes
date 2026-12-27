"""Check the camera sampling notes, the catalog additions and a figure 107 proof."""
import argparse
from hashlib import sha256
from html import escape
from math import hypot, pi
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

from check_addenda import DIR, ROOT, proposals, require, rows

IND = ROOT / "review/independent"


def gallery_check(folder):
    """Check the four web JPEGs if supplied; these are not camera originals."""
    lock = (IND / "catalog-lock.md").read_text(encoding="utf-8")
    jpegs = re.findall(r"^\| \[(J[1-4])\]\(https?://[^)]+\) \| (\d+) \| (\d+×\d+) \| ([a-f0-9]{64}) \|",
                       lock, re.M)
    require([j[0] for j in jpegs] == ["J1", "J2", "J3", "J4"] and
            [j[2] for j in jpegs] == ["5472×3648", "2026×1344", "2026×1344", "1013×672"], "gallery")
    if not folder:
        return
    from PIL import Image
    for key, size, pixels, digest in jpegs:
        path = folder / (key + ".jpg")
        require(path.stat().st_size == int(size) and sha256(path.read_bytes()).hexdigest() == digest, key)
        with Image.open(path) as im:
            require(f"{im.width}×{im.height}" == pixels, key)
            if key == "J1":
                camera = im.getexif().get_ifd(34665)
                require((camera[36867], float(camera[33434]), camera[34855]) ==
                        ("2014:07:26 04:18:15", 301, 400), key)


def camera(patches):
    for pitch, value in ((6.55, "3.86"), (7.8, "4.60")):
        arcsec = 180 * 3600 / pi * pitch / 1000 / 350
        require(f"{arcsec:.2f}" == value and value + "角秒" in patches["CAM-002"], pitch)
    width, height = (n * .0078 for n in (3032, 2016))
    for v, expected in zip((width, height, hypot(width, height)/2, hypot(36, 24)/2),
                           ("23.65", "15.72", "14.20", "21.63"), strict=True):
        require(f"{v:.2f}" == expected and expected in patches["CAM-003"], expected)
    require("301秒" in patches["CAM-003"] and "5472×3648" in patches["CAM-003"], "J1")


def catalog(patches, original):
    entries = {r["复核编号"]: r for r in rows(IND / "catalog-input.csv")}
    require(len(entries) == 161, "catalog")
    for n in range(143, 147):
        row = entries[f"K{n}"]
        require(int(row["口径mm"]) * int(row["焦比数"]) == int(row["焦距mm"])
                and row["焦距mm"] in patches["GRP-003"], n)
    require("前3后4" in entries["K138"]["结构与配置"] and
            "前3后4" in entries["K135"]["核对结果及限度"], "two designs")
    for key in ("GRP-001", "GRP-002", "GRP-004", "GRP-008"):
        require("前3片、后4片" in patches[key] or "前群3片、后群4片" in patches[key], key)
    require([patches[k] for k in ("GRP-005", "GRP-006")] == ["前群（3片）", "后群（4片）"], "group labels")
    require("90SAP" in patches["GRP-004"] and "五片" in patches["GRP-004"], "five elements")
    require("五片五组" in original["B2-P113-L015"], "90SAP")
    additions = rows(DIR / "insertions.csv")
    require(len(additions) == 2, "insertions")
    for r, source, anchor, count in zip(additions, ("K136", "K058"), ("B2-P113-L005", "B2-P137-L026"),
                                        (3, 6), strict=True):
        parts = r["提议新增行"].split("｜")
        require(r["定位ID"] == anchor and r["相对位置"] == "之前" and r["依据键"] == source
                and len(parts) == count == len(original[anchor].split("｜"))
                and entries[source]["对象"] in parts, source)
    require(entries["K058"]["价格元"] == "4980" and "4980" in additions[1]["提议新增行"], "70SA V4")
    require(entries["K136"]["焦距mm"] == "300" and "60/300" in additions[0]["提议新增行"], "60SA")
    listed = {k for k, v in original.items() if v.startswith("2022｜中国内销｜报价断面｜")}
    referenced = {entries[f"K{n:03}"]["附录定位"] for n in range(59, 70)}
    require(listed == referenced and len(listed) == 11 and not entries["K058"]["附录定位"], "price gap")
    norm = lambda name: name.upper().replace(" ", "")
    for n in range(59, 70):
        r = entries[f"K{n:03}"]
        require(norm(r["对象"]) == norm(original[r["附录定位"]].split("｜")[3]), n)


def figure(patches):
    # Equal marks count elements. No drawing of inferred lens surfaces or spacing.
    bits = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 550" width="1160" height="550"'
            ' role="img" aria-labelledby="title description" xml:lang="zh-CN">',
            '<title id="title">图 107 读数校样</title>',
            f'<desc id="description">{escape(patches["GRP-004"])}</desc>',
            '<rect width="1160" height="550" fill="#fff"/>',
            '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">']
    ink, muted, teal, blue = "#142e42", "#415d6a", "#00745e", "#235cbe"

    def label(x, y, text, size=18, color=ink, bold=False, anchor="start"):
        bits.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}"'
                    f' font-weight="{650 if bold else 400}">{escape(text)}</text>')

    def marks(left, y, n, shade):
        for i in range(n):
            bits.append(f'<circle cx="{left + 58*i}" cy="{y}" r="18" fill="{shade}"/>')
            label(left + 58*i, y+6, str(i+1), 16, "#fff", True, "middle")

    label(40, 40, "折射镜篇    /    读数校样     02", 16, teal, True)
    label(1120, 40, "审读用   ·   未写入书稿", 16, muted, anchor="end")
    label(40, 90, "图 107    从镜片总数到前后两群", 26, bold=True)
    label(40, 128, "一个圆点代表一片镜片。点的位置和大小只为计数。", 17, muted)
    for y in (158, 295, 463):
        bits.append(f'<path d="M40 {y}h1080" stroke="#d7e3e8" stroke-width="1.5"/>')
    label(40, 215, "90SAP", 25, bold=True)
    label(40, 250, "五片五组", 18, muted)
    marks(335, 223, 5, muted)
    label(738, 215, "只标总片数", 19, bold=True)
    label(738, 250, "不据此划分前后两群", 18, muted)
    label(40, 368, "110SAW", 25, bold=True)
    label(40, 403, "七片七组   ·   两个功能群", 18, muted)
    label(315, 339, patches["GRP-005"], 19, teal, True)
    marks(335, 377, 3, teal)
    label(315, 432, "有待补偿的像差", 17, muted)
    label(615, 381, "联合优化", 17, muted, True, "middle")
    label(738, 339, patches["GRP-006"], 19, blue, True)
    marks(758, 377, 4, blue)
    label(738, 432, "厂方要求整套使用", 17, muted)
    label(40, 508, patches["GRP-007"], 17, muted)
    bits.append("</g></svg>")
    output = "\n".join(bits)
    xml = ET.fromstring(output)
    marks_drawn = xml.findall(".//{http://www.w3.org/2000/svg}circle")
    require([sum(m.get("fill") == c for m in marks_drawn) for c in (muted, teal, blue)] == [5, 3, 4],
            "marks")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", action="store_true", help="print figure 107 SVG only")
    parser.add_argument("--gallery", type=Path, help="check local J1.jpg through J4.jpg (Pillow)")
    args = parser.parse_args()
    patches, original = proposals()
    gallery_check(args.gallery)
    camera(patches)
    catalog(patches, original)
    drawing = figure(patches)
    if args.proof:
        sys.stdout.buffer.write((drawing + "\n").encode("utf8"))
    else:
        print("PASS gallery ledger, two sampling estimates, figure 107, two proposed rows and 11 old entries.")


if __name__ == "__main__":
    main()
