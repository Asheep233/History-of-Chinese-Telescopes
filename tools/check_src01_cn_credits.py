"""Check SRC-01 forum links against the draft, credit plans and saved observations offline."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
from urllib.parse import parse_qs, urlsplit

from check_bibliography import OUT, ROOT, S00, read, require

AUDIT = OUT.with_name("SRC-01-CN-credits.csv")
FIG = ROOT / "review/figures"
HEADER = ("顺序 来源键 原址 原记直取 浏览器核对日UTC 浏览器末址 书目定位 题名注释xref 图号 署名定位 图注释xref "
          "署名入口 楼号 评论号 署名 发言时间UTC 所见编辑时间UTC 既有存档或核对记录 同页查找线索 影响及建议").split()
SEPARATOR = "%EF%BC%9B"
POSTS = {
    "16": ("1|2", "12649837|12649861"), "20": ("1", "5160248"), "21": ("1", "6926001"),
    "23": ("1|2|3|5", "9593971|9593989|9595191|9608029"), "27": ("1|23", "1702259|1703927"),
    "33": ("36", "2393036"), "34": ("1", "1239777"), "57": ("1", "2947970"),
    "83": ("11|13|22", "14625887|14625926|14636524"),
}


def kind(f):
    if f["图号"] == "76":
        return "本机，旁证"
    if f["图号"] == "94":
        return "无链，旁证"
    return "拼接" if "|" in f["依次查来源"] else "单址"


def check_sample(row, report, lines):
    """Compare the three manual JPEG readings to the draft, without OCR."""
    archive = {r["file_id"]: r for r in read(ROOT / "inventory/originals.csv")}
    require("SN31958612" in row["同页查找线索"] and
            "SN31958612" in lines["B2-P094-L009"]["原文合行"], "figure 94 sample")
    table = [s.split("|") for s in report.splitlines() if "../../originals/images/" in s and "94." in s]
    samples = [
        ("635959c90c33", "厂方图", "厂方（波长未列）", "0.966"),
        ("9cdf77228094", "绿光图", "fgor 532 nm", "0.980"),
        ("dd6951b6c7d1", "红光图", "fgor 632.8 nm", "0.883"),
    ]
    require(len(table) == len(samples), "figure 94 rows")
    for n, (file_id, label, source, value), cells in zip((11, 13, 15), samples, table):
        item = archive["F-" + file_id]
        path = item["repo_path"]
        require(path == f"originals/images/F-{file_id}.jpg" and
                sha256((ROOT / path).read_bytes()).hexdigest() == item["sha256"], label)
        require([s.strip() for s in cells[1:5]] ==
                [f"[{label}](../../{path})", f"94.{n}–{n+1}", source, value], label + " table")
        require([lines[f"B2-P094-L{j:03d}"]["原文合行"] for j in (n, n + 1)] ==
                [source, value], label + " draft")
        wavelength = "波长未列" if n == 11 else source.split(" ", 1)[1]
        require(f"{label} {value}（{wavelength}）" in row["影响及建议"], label + " credit note")
    require("0,883" in table[-1][5] and "0,056" in table[-1][5], "red screenshot notation")


def check(rows):
    src = {r["顺序"]: r for r in read(FIG / "credit-sources.csv")}
    limited = [k for k, s in src.items() if s["直接访问"] == "403" and
               urlsplit(s["网址"]).hostname == "www.cloudynights.com"]
    plan = read(FIG / "credit-plan.csv")
    bib = read(OUT)
    archives = {r["键"]: r for r in read(ROOT / "research/cases/forum-versions.csv")}
    require([r["顺序"] for r in rows] == limited == list(POSTS), "forum subset")
    figures, refs = {}, set()
    for r in rows:
        i = r["顺序"]
        require(list(r) == HEADER and all(x and x.strip() for x in r.values()), i + " fields")
        s, url = src[i], r["原址"]
        require(s["网址"] == url and s["书目或另查键"] == r["来源键"] and
                r["原记直取"] == s["直接访问"] and r["浏览器核对日UTC"] == "2026-12-27", i + " source")
        positions = [v["首定位"] for v in bib if v["网址"] == url]
        nums = r["题名注释xref"].split("|")
        require(positions == r["书目定位"].split("|") and len(positions) == len(nums) and
                all(x.isdecimal() for x in nums), i + " bibliography")
        refs.update(nums)
        use = [f for f in plan if i in f["依次查来源"].split("|")]
        for col, key in [("图号", "图号"), ("署名定位", "署名定位"), ("图注释xref", "链接对象")]:
            require(r[col].split("|") == [f[key] or "—" for f in use], i + " " + col)
        require(r["署名入口"].split("|") == [kind(f) for f in use], i + " type")
        figures.update({f["图号"]: f for f in use})
        require((r["楼号"], r["评论号"]) == POSTS[i], i + " post links")
        post_ids = r["评论号"].split("|")
        dates = r["发言时间UTC"].split("|")
        edits = r["所见编辑时间UTC"].split("|")
        require(all(len(r[key].split("|")) == len(post_ids) for key in HEADER[12:17]), i + " columns")
        for post, date, edit in zip(post_ids, dates, edits):
            posted = datetime.strptime(date, "%Y-%m-%d" if i == "20" else "%Y-%m-%dT%H:%M:%SZ")
            require((edit != "—") == (post in ("9593971", "14625926")), i + " edit markers")
            if edit != "—":
                require(datetime.strptime(edit, "%Y-%m-%dT%H:%M:%SZ") >= posted, i + " edit")
        if i in ("20", "23"):
            old = archives[r["既有存档或核对记录"]]
            require("/topic/" + old["主题"] + "-" in url and r["楼号"] == old["存档楼号"] and
                    r["评论号"] == old["评论号"] and "|".join(x[:10] for x in dates) == old["发言日UTC"],
                    i + " AP05/AP19")
        if i == "83":
            check_sample(r, AUDIT.with_suffix(".md").read_text(encoding="utf-8"),
                         {s["定位ID"]: s for s in read(S00)})
            q = parse_qs(urlsplit(url).query)
            require(q == {"comment": [post_ids[2]], "do": ["findComment"]} and
                    r["浏览器末址"] == url.split("?")[0] + "#comment-" + post_ids[2] and
                    r["署名"] == "amoy|Oldfracguy|Oldfracguy" and nums == ["461", "745", "916"],
                    "E/105 targets #22, distinct from original #11 and quote #13")
        else:
            require(r["浏览器末址"] == url, i + " end URL")
    require(len(refs) == 19 and Counter(map(kind, figures.values())) ==
            Counter({"单址": 5, "拼接": 5, "本机，旁证": 1, "无链，旁证": 1}), "unique counts")
    return src, figures


def check_pdf(rows, src, figures):
    import pymupdf
    lines = {r["定位ID"]: r for r in read(S00)}
    draft = next(r for r in read(ROOT / "inventory/originals.csv") if r["file_id"] == "F-0a02dc5d524e")
    data = (ROOT / draft["repo_path"]).read_bytes()
    require(sha256(data).hexdigest() == draft["sha256"], "draft hash")
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        links = {p.number + 1: p.get_links() for p in pdf}
        for n in range(9, 17):
            item = lines[f"B2-P094-L{n:03d}"]
            rect = pymupdf.Rect(*map(float, item["左上右下pt"].split()))
            text = pdf[93].get_text(clip=rect + (-0.8, -0.8, 0.8, 0.8))
            require("".join(text.split()) == "".join(item["原文合行"].split()), f"94.{n} sample text")

    def at(pos):
        s = lines[pos]
        left, top, right, bottom = map(float, s["左上右下pt"].split())
        return [x for x in links[int(s["PDF页"])] if x["from"].y0 <= (top + bottom) / 2 <= x["from"].y1
                and x["from"].x0 < right and x["from"].x1 > left]

    for r in rows:
        for pos, ref in zip(r["书目定位"].split("|"), r["题名注释xref"].split("|")):
            found = at(pos)
            require(len(found) == 1 and str(found[0]["xref"]) == ref and
                    found[0].get("uri") == r["原址"], pos + " bibliography")
    for n, f in figures.items():
        found = at(f["署名定位"])
        if n == "94":
            require(not found, "figure 94 has no draft annotation")
            continue
        require(len(found) == 1 and str(found[0]["xref"]) == f["链接对象"], n + " credit")
        x = found[0]
        if n == "76":
            require(x["kind"] == pymupdf.LINK_LAUNCH and x.get("file"), "local, not a public URI")
        else:
            require(x.get("uri", "").split(SEPARATOR) ==
                    [src[j]["网址"] for j in f["依次查来源"].split("|")], n + " ordered URI list")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check draft link boxes with PyMuPDF")
    args = parser.parse_args()
    rows = read(AUDIT)
    src, figures = check(rows)
    print("PASS 9 URLs, 16 post IDs, AP05 and AP19, 19 bibliography entries, 12 credit rows, 3 JPEGs. Offline.")
    if args.pdf:
        check_pdf(rows, src, figures)
        print("PASS 19 title boxes, 5 single and 5 combined links, one local file and one unlinked credit.")
