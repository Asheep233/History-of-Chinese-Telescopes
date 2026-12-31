"""Check period labels for AL-106, the buyer's spelling and the later -II pages. No network."""
import argparse
from hashlib import sha256
from html import unescape
from pathlib import Path
import re
from unicodedata import normalize

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("NAME-03-sharpstar-al106")
FIELDS = ("核对项 二稿定位 原写法 核到的写法 建议名或处理 适用时期 记录键 书目定位 原件链接 原件定位 "
          "证据所及 例外与限制 读取方式 取件UTC 存档时刻UTC 响应字节 SHA256").split()
FORUM = "https://www.cloudynights.com/forums/topic/312433-at-sharpstar-106-quickie-review/"
COMPANY = "https://www.cnverify.com/company/Jiaxing-Sharpstar-Optical-Instrument-Co-Ltd"
# CDX timestamp, original URL, retrieval UTC, bytes and SHA-256 of the saved version
PAGES = {
    "apr": ("20100405223745", "http://www.kkohki.com:80/products/al106.html", "2026-12-29T13:21:13Z",
            "13832", "bff815eefadb0344f8c14f2cc63abea85c5cf5c4073ed6ecb120b071e330f2d9"),
    "may": ("20100527192855", "http://www.kkohki.com:80/", "2026-12-29T13:20:01Z",
            "14034", "6c7be023b5a3236b60662b90eba9b03a428d2776ad5af104d0abcab27d877a3d"),
    "dec": ("20101206081728", "http://kkohki.com/products/al106.html", "2026-12-29T13:21:15Z",
            "16072", "b7281ed15be7a44bb43c0f72ce1df8506f7418ebe171cd8404d6eacfb262cd52"),
    "jul": ("20110728010610", "http://kkohki.com/products/al106-2.html", "2026-12-29T13:22:40Z",
            "21554", "7d37d6f810b47e4eac0b49c0816c94895351f5197e9dd8a50961148eda0da2fd"),
    "aug": ("20110818044352", "http://kkohki.com/products/al106.html", "2026-12-29T13:22:13Z",
            "17085", "2a75eab59e389ff9d39168713812cc30a6a6ce804238be2d89bb75d3c8fdb813"),
    "sep": ("20110918054401", "http://kkohki.com/products/sharpstar.html", "2026-12-29T13:22:14Z",
            "4468", "e98397bcde8c92712e012aa284bcdf6304cb225e160ea467c13e1cd24ef45b03"),
}
# Keep the printed spelling separate from the reading of the source.
READINGS = {
    "题名": ("cn", "32.9 32.10 32.11 122.24", "Sharpstar", "AT / Sharpstar 106"),
    "正文": ("cn", "32.12 33.1 122.24", "ShapstarAL106", "Shapstar AL106"),
    "商品名": ("apr", "32.11 32.12 122.24", "Sharpstar", "SHARPSTAR AL-106"),
    "预约": ("apr", "32.12 33.1", "ShapstarAL106", "AL-106"),
    "店名": ("may", "32.12 33.1", "日本经销商", "国際光器（Kokusai Kohki）"),
    "同页异写": ("dec", "32.11 32.12 33.1", "Sharpstar", "SHARPSTAR AL-106、AL106"),
    "二代": ("jul", "32.12 122.24", "AL106", "SHARPSTAR AL-106-II"),
    "旧页转介": ("aug", "32.12 122.24", "AL106", "AL-106、AL-106-II"),
    "系列目录": ("sep", "32.12 33.1", "AL106", "SHARPSTAR AL-106-II、AL-106"),
    "登记日期": ("corp", "32.8 122.25", "嘉兴锐星", "嘉兴锐星光学仪器有限公司"),
    "买家调焦座": ("thread", "32.12 33.1", "106毫米镜筒", '2.5" r&p focuser'),
    "筒尾字样": ("thread", "32.12 33.1", "ShapstarAL106", "SHARPSTAR"),
    "压圈字样": ("thread", "32.12 33.1", "ShapstarAL106", "AL-106"),
    "光学转述": ("thread", "33.1", "AT106", "AT106"),
}
# Post number, permalink ID and original attachment name. Reading the images is manual.
POSTS = {
    "买家调焦座": (1, 3996138, "post-159574-14073306736442.jpg"),
    "筒尾字样": (2, 3996142, "post-159574-14073306736889.jpg"),
    "压圈字样": (3, 3996143, "post-159574-14073306737719.jpg"),
    "光学转述": (13, 3997734, None),
}


def location(value):
    p, line = map(int, value.split("."))
    return f"B2-P{p:03}-L{line:03}"


def baseline():
    source = {r["定位ID"]: r for r in read(S00)}
    src = read(SOURCE)
    annex = {r["索引键"]: r for r in read(OUT.with_name("annex.csv"))}
    timeline = {r["ID"]: r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")}
    bibliography = {r["首定位"]: r for r in read(OUT)}
    links = {}
    for key, loc, date, link, line, ref, url in [
            ("T04-E09", "122.24", "2011-02-14", "153.11", 1058, "T04-04", FORUM),
            ("T04-E10", "122.25", "2011-02-21", "153.10", 1057, "T04-03", COMPANY)]:
        a, t = annex[key], timeline[key]
        require(a["定位ID"] == location(loc) and a["对读键"] == t["来源键及原件位置"]
                and a["对读键"].startswith(ref) and t["事件日期"] == date, key)
        cells = [date, t["主体"], t["工序或事件"], t["可写结论"]]
        require("｜".join(cells) == source[location(loc)]["原文合行"], loc)
        b = bibliography[location(link)]
        require(b["原表行"] == str(line) and b["模块内键"] == src[line-2]["模块内键"] == "T04/" + ref, ref)
        require(b["网址"] == src[line-2]["原址"] == url, url)
        links[location(link)] = url
    require(timeline["T04-E09"]["型号"] == "AL106" and annex["T04-E09"]["查证范围或限制"] == "内文Shapstar",
            "buyer label")
    cand, = [v for v in read(OUT.with_name("candidate-checks.csv")) if v["候选号"] == "CAND-P032-L009"]
    require(cand["关联定位"].split("|") == [location(n) for n in "32.9 32.10 32.11 32.12 33.1".split()]
            and cand["原依据键"] == "T04-E09" and cand["复读键"] == "T04/T04-04", "candidate")
    return source, links


def validate(rows, notes):
    source, links = baseline()
    require(len(rows) == len(READINGS) and {q["核对项"] for q in rows} == set(READINGS), "coverage")
    for r in rows:
        key = r["核对项"]
        require(list(r) == FIELDS and None not in r.values() and all(r[x].strip() for x in FIELDS[:14]), key)
        doc, where, printed, label = READINGS[key]
        locs = [location(n) for n in where.split()]
        require(r["二稿定位"].split("|") == locs and (r["原写法"], r["核到的写法"]) == (printed, label), key)
        require(any(printed in source[x]["原文合行"] for x in locs), key)
        group = ("T04-E10", location("153.10")) if doc == "corp" else ("T04-E09", location("153.11"))
        require((r["记录键"], r["书目定位"]) == group, key)
        if doc in PAGES:
            stamp, url, read_at, size, digest = PAGES[doc]
            target = f"https://web.archive.org/web/{stamp}id_/{url}"
            period = f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]} 存档"
            method = "存档 HTML，CP932"
        elif doc == "thread":
            number, post, image = POSTS[key]
            stamp = size = digest = ""
            target = f"{links[group[1]]}#findComment-{post}"
            period = "2011-02-14 收镜帖" if image else "2011-02-15 回帖"
            method = "浏览器原楼及附图" if image else "浏览器回帖"
            read_at = "2026-12-31"
            prefix = f"第 {number} 楼"
            require(r["原件定位"].startswith(prefix) and f"[{prefix}]({target})" in notes, key)
            if image:
                require(image in r["原件定位"], key)
        else:
            stamp = size = digest = ""
            target = links[group[1]]
            period = {"题名": "2011-02-14 帖面日期", "正文": "2011-02-14 首帖自述",
                      "登记日期": "2011-02-21 汇编所列成立日"}[key]
            read_at = "2026-12-29"
            method = "登记汇编网页收录" if doc == "corp" else "首帖收录文字"
        require((r["原件链接"], r["适用时期"]) == (target, period) and f"]({target})" in notes, key)
        require([r[x] for x in FIELDS[12:]] == [method, read_at, stamp, size, digest], key)
    for phrase in ("Shapstar AL106", "SHARPSTAR AL-106", "|AL-106|AL-106-II|", "|al106|al1062|",
                   "2 英寸 Crayford 式", "2.5 英寸齿轮齿条式", "al106-2.html", "al106-II.html"):
        require(phrase in notes, phrase)
    return source, links


def draft(source, links):
    items = groups(source)
    with open_book() as doc:
        for n in (32, 33, 122, 153):
            p = doc[n - 1]
            lines = text_lines(p, items[n])
            if n in (32, 33):
                for i in (range(8, 13) if n == 32 else [1]):
                    loc = location(f"{n}.{i}")
                    raw = "".join(p.get_text(clip=rect) for rect in lines[loc])
                    require("".join(raw.split()) == "".join(source[loc]["原文合行"].split()), loc)
                    if loc == location("32.12"):
                        require(re.search(r"Shapstar\s*\n\s*AL106", raw), "line break")
            elif n == 122:
                grid = dict(tables(p, items[n], lines))
                for loc in [location("122.24"), location("122.25")]:
                    require(len(grid[loc]) == 4 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)
            else:
                refs = page_links(p, items[n])
                for loc, url in links.items():
                    require(refs[loc]["uri"] == url, loc)


def local_html(doc, data):
    _, _, _, size, digest = PAGES[doc]
    require(len(data) == int(size) and sha256(data).hexdigest() == digest, doc)
    # A damaged byte in the December reducer text is outside the readings below.
    lines = data.decode("cp932", errors="replace" if doc == "dec" else "strict").split("\n")

    def at(i, phrase):
        raw = lines[i-1]
        plain = normalize("NFKC", unescape(re.sub("<[^>]*>", "", raw)))
        require(phrase in (raw if "href=" in phrase else plain), (doc, i, phrase))

    if doc == "may":
        require("国際光器" in lines[5] or "Kokusai Kohki" in "\n".join(lines[:20]), doc)
        at(97, 'href="products/al106.html"')
    elif doc in ("apr", "dec"):
        a = doc == "apr"
        at(27 if a else 26, "SHARPSTAR AL-106")
        at(40 if a else 38, "AL106")
        at(114 if a else 117, "AL-106の初納品は4月末")
        at(232 if a else 246, "106mm / 690mm F6.5")
        at(260 if a else 274, "2インチクレ")
        at(276 if a else 290, "al106")
        if not a:
            at(28, "即納")
            at(69, "2インチクレイフォード接眼部が標準装備")
    elif doc == "jul":
        at(31, "2.5インチサイズの精密なラックピニオン接眼部が標準装備")
        at(45, "光学系をそのままに")
        at(386, "SHARPSTAR AL-106-II")
        at(395, "106mm / 690mm F6.5")
        at(431, "2.5インチ「ラックピニオン」")
        at(447, "al1062")
    elif doc == "aug":
        at(28, "即納")
        at(40, "AL-106-II")
        at(41, 'href="al106-2.html"')
        at(312, "完売")
        at(316, 'href="al106-II.html"')
    elif doc == "sep":
        at(51, 'href="al106-2.html"')
        at(51, "AL-106-II")
        at(64, 'href="al106.html"')
        at(64, "AL-106")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check draft pages 32, 33, 122, 153")
    parser.add_argument("--copies", type=Path, help="directory with the six TIMESTAMP.html responses")
    parser.add_argument("--only", nargs="+", choices=[p[0] for p in PAGES.values()], metavar="TIMESTAMP",
                        help="check only these local copies (requires --copies)")
    args = parser.parse_args()
    if args.only and not args.copies:
        parser.error("--only requires --copies")
    entries = read(STEM.with_suffix(".csv"))
    result = validate(entries, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(*result)
    checked = 0
    if args.copies:
        for doc, info in PAGES.items():
            if not args.only or info[0] in args.only:
                local_html(doc, (args.copies / (info[0] + ".html")).read_bytes())
                print("Verified", info[0], info[1])
                checked += 1
    print(f"PASS {len(entries)} AL-106 readings, PDF={args.pdf}, local HTML={checked}/{len(PAGES)}.")
