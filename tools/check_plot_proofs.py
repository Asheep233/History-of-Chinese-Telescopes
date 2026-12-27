"""Verify diagram geometry offline. Optionally export an offline reading copy."""
import argparse
from html import escape
from math import cos, isclose, pi, sin
from pathlib import Path
from xml.etree import ElementTree as ET

from check_bibliography import ROOT, read, require
from plot_proofs import FIG, pages


# Book locations, distinct from the optional supplemental diagrams.
INDEX = {
    "30": ("40", "四支短管的标称焦距", "E/40–43 · OPT-001",
           "补齐原图注缺项。若采用横条图，将图注中的“表中”改为“图中”。"),
    "32": ("41", "口径相同，倍率和视场怎样变", "E/46、E/43 · P1-WO110",
           "采用明列焦距。两道算题分开做，未指定一支同时满足两个条件的目镜。"),
    "37": ("44", "三支整镜与一枚带座物镜", "E/75、E/72、E/76、E/77 · TSP-001、002",
           "按二稿引证次序排。另售页在页首写 805 mm，规格栏写 800 mm，正文须保留这处分歧。"),
    "84": ("77", "几何离焦和衍射怎样比较", "第 77 页第 2 段 · defocus.md",
           "图形改作直径对比。原题“几何光锥示意”须联改，两列都不描绘亮度分布。"),
    "87-90": ("85、87", "四台镜的零点与七项报告读数", "E/58–61 · C020–023",
              "图 87 的零刻度对准网格。图 90 只有红光有到货对照，换处理模式后不能单独归因于移动焦面。"),
    "96": ("101", "角点高度与径向余量", "第 101 页第 12–19 项 · readings.md",
           "两个画幅分别与各自的圆同心。四个角点落在圆上，不能据此评定角落星点。"),
    "98": ("103", "调焦和附件间距", "第 103 页第 1–2、9–22 项 · 图 98",
           "看绿色双向箭头标出的移动部分，再看上排的规定工作距离。不同系统的移动件须据实际机构确认。"),
    "98b": ("103", "附例 · 同一份说明书的两个起点", "E/102 · SL131119 第 9、12 页",
            "专指 Esprit 150 ED 的两套外接附件。横线按距离成比例，淡色方块只标识附件所在的一侧。"),
    "106": ("108", "哪一侧的焦面更远", "SC-111、113、114 · CALS03-0199",
            "中心两侧保留正负方向。场曲系数为举例假设，三条线是三个独立算例。"),
    "106b": ("108", "附例 · 九区拟合结果", "focus-map.md · 0° 机位",
             "换用独立的二维模拟，采样点横跨 30 mm。每个焦位从同一帧读齐九区，勿沿用上图的 36 mm。"),
    "107": ("113", "片数与前后群", "B/N50、B/N51 · GRP-004–007",
            "90SAP 只给总数。110SAW 两框改字时同步检查正文、图注和脚注。"),
}


def document(drawings):
    style = """
    :root {color:#142e42;background:#f3f5f3;font:17px/1.7 "Microsoft YaHei",sans-serif}
    body {max-width:1160px;margin:auto;padding:3vh 3vw 5vh}
    h1 {font-size:clamp(1.6rem,4vw,2.6rem);margin:.2em 0 .35em}
    h2 {font-size:1.22rem;margin:0}
    small,b {color:#075f57} a {color:#065a74;text-underline-offset:.2em}
    nav,footer {display:flex;flex-wrap:wrap;gap:.4em 1em}
    article {background:white;margin:2em 0;border-top:4px solid #142e42}
    header,footer {padding:1em 2.4em}
    footer {border-top:1px solid #cbd9de;justify-content:space-between}
    p {margin:.5em 0 1em} article p {margin:.3em 0 0}
    img {display:block;width:100%;height:auto;min-width:760px}
    .scroll {overflow:auto}
    @media(max-width:720px) {header,footer {padding:1em}body {font-size:16px}}
    @page {size:A4 portrait;margin:12mm}
    @media print {
      :root,body {background:#fff;padding:0;font-size:11pt}
      .intro,footer a {display:none}
      article {break-inside:avoid;break-after:page;margin:0}
      article:last-of-type {break-after:auto}
      .scroll {overflow:visible} img {min-width:0}
    }
    """
    parts = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>折射镜篇 · 图表校样</title>', f'<style>{style}</style>',
             '<body id="top"><div class="intro"><b>中国望远镜往事　/　折射镜篇　·　二稿对读</b>',
             '<h1>十处图表和两张附例</h1>',
             '<p>仅供审读，未写回书稿，图件权利与编辑决定另核。'
             '小屏可横向查图，单击图下链接可打开含文字的矢量图。打印时每张独占一页。</p>',
             '<nav aria-label="跳转到图号">']
    for key in drawings:
        parts.append(f'<a href="#f{key}">图 {key.replace("-", "、").replace("b", " 附")}</a>')
    parts.append('</nav></div><main>')
    for key, data in drawings.items():
        page, title, ref, note = INDEX[key]
        alt = escape(ET.fromstring(data).findtext("{*}desc"), quote=True)
        path = f"fig-{key}.svg"
        parts.extend([f'<article id="f{key}"><header><small>二稿第 {page} 页</small>',
                      f'<h2>{title}</h2><p>{note}</p></header>',
                      f'<div class="scroll"><img src="{path}" alt="{alt}"></div>',
                      f'<footer><span>{ref}</span><a href="{path}">打开 SVG</a>',
                      '<a href="#top">返回目录</a></footer></article>'])
    parts.append("</main></body></html>")
    return "\n".join(parts) + "\n"


def check(drawings, html):
    require(tuple(drawings) == tuple(INDEX) and html.count("<article ") == 11, "gallery")
    ledger = {r["图号"]: r["图注定位"] for r in read(FIG / "charts.csv")}
    labels, xml = {}, {}
    allowed = {"svg", "g", "desc", "title", "text", "circle", "line", "path", "rect"}
    for key, data in drawings.items():
        root = xml[key] = ET.fromstring(data)
        require(root.findtext("{*}title") and root.findtext("{*}desc") and
                not any(el.tag.split("}")[-1] not in allowed or
                        any(a.startswith("on") or a.endswith("href") or "url(" in v
                            for a, v in el.attrib.items()) for el in root.iter()), "static SVG " + key)
        require(html.count(f'="fig-{key}.svg"') == 2 and f'href="#f{key}"' in html, key)
        page = "、".join(str(int(ledger[n][4:7])) for n in key.rstrip("b").split("-"))
        require(page == INDEX[key][0], "page " + key)
        labels[key] = [q.text for q in root.findall(".//{*}text")]
        for q in root.findall(".//{*}text"):
            require(0 < float(q.get("x")) < int(root.get("width")) and
                    0 < float(q.get("y")) < int(root.get("height")), "text anchor " + key)

    def coords(key, element, attrs):
        return [[float(q.get(a)) for a in attrs.split()] for q in xml[key].findall(".//{*}"+element)]

    require([w for x, w in coords("30", "rect", "x width") if x == 320] ==
            [.9*f for f in (420, 560, 714, 770)], "bar lengths")
    rings = coords("32", "circle", "r")
    require(len(rings) == 2, "fields")
    for (r,), f in zip(rings, (655, 770)):
        a = r/70*pi/180
        require(isclose(f*sin(a)/cos(a), 13.5, abs_tol=1e-6) and f"{f/10:g}×" in labels["32"], "field")
    require([s for s in labels["37"] if s.endswith(" mm")] == ["805 mm", "805 mm", "800 mm", "805 mm"]
            and labels["37"][labels["37"].index("800 mm")-1].endswith("APO115F7-O"), "part")
    require(all(isclose(r/7, d, abs_tol=1e-6) for (r,), d in zip(
            coords("84", "circle", "r"), (10, 6.71, 50/9, 12.078), strict=True)), "diameters")
    fields = coords("96", "rect", "x y width height")[1:]
    rings = [c for c in coords("96", "circle", "cx cy r") if c[2] > 100]
    require(len(fields) == len(rings) == 2, "frames")
    for (x, y, w, h), (cx, cy, r), d in zip(fields, rings, (.866692, 0)):
        require(x+w/2 == cx and y+h/2 == cy and
                isclose((r-(w*w+h*h)**.5/2)/6, d, abs_tol=.000001), "concentric radii")
    require([x2-x1 for x1, y1, x2, y2 in coords("98b", "line", "x1 y1 x2 y2")
             if x2 == 1040 and y1 == y2] == [6*98, 6*90], "shoulders")
    lines = coords("106", "line", "x1 y1 x2 y2")
    ramp, = [l for l in lines if l[0] == 119 and l[2] == 767 and l[1] > l[3]]
    require(isclose((ramp[1]-ramp[3])/10, 31.415935, abs_tol=.0001), "ramp")
    path = xml["106"].find(".//{*}path").get("d").replace("M", "").replace("Q", "")
    a, b, c, d, e, f = map(float, path.split())
    require(a == 119 and c == 443 and e == 767 and b == f and
            isclose((b+2*d+f)/4, 334) and isclose((334-f)/10, 18**2/25), "curve")
    values = [int(q.text) for q in xml["106b"].findall(".//{*}text") if q.get("font-size") == "32"
              and q.get("text-anchor") == "middle"]
    require(values == [-7, -6, 13, -1, 0, 19, 13, 14, 33], "nine samples")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="new directory outside the checkout")
    args = parser.parse_args()
    drawings = pages()
    html = document(drawings)
    check(drawings, html)
    if args.out:
        path = args.out.resolve()
        if path == ROOT or ROOT in path.parents or path.exists() or args.out.is_symlink():
            parser.error("choose a new directory outside this checkout")
        path.mkdir(parents=True, exist_ok=False)
        files = {f"fig-{k}.svg": v+"\n" for k, v in drawings.items()}
        files["index.html"] = html
        for name, data in files.items():
            with (path/name).open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(data)
    print("PASS 10 figure positions, 2 extra examples, 11 static SVGs, local reading copy.")


if __name__ == "__main__":
    main()
