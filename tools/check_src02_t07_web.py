"""Resolve the T07 web index through the package inventory. Read only, offline."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import re
from urllib.parse import urljoin

from check_annex import table
from check_bibliography import OUT, ROOT, S00, read, require
from check_originals import REDACTED, public_digest, resolve

REPORT = OUT.with_name("SRC-02-t07-web.csv")
FIELDS = "原响应文本 离线摘录 离线HTML渲染截图".split()
NOTES = "正文抽查 原响应行标 支持范围 缺失影响与建议".split()
HEAD = ("网页键 原址 检查日 状态 原响应 摘录 预览 首帖时间 本次页次 帖框 正文框 摘录序号 数字图标记 "
        "同址书目 同址图注与署名 同址图件 附件书目").split() + NOTES
GUEST = {
    "T07-F0091": ("AN35", "1027560", "tz.jpg"),
    "T07-F0092": ("EE-S19", "977107", "REX.jpg"),
    "T07-F0093": ("R29", "243626", "70ED碳纤.gif"),
    "T07-F0094": ("R29", "243627", "80白珠光.gif"),
}
# Selected lines missing from the excerpts, identified by the enclosing post ID.
OMITTED = {
    "R7": [(1859705, 441, "850元"), (1859705, 445, "3100元"), (1859705, 449, "3300元")],
    "EE-S15": [(4608283, 539, "2004年")],
    "TE_E-S21": [(3403762, 1056, "留下自用了")],
    "AN26": [(223837, 748, "没任何配件"), (224234, 1043, "已预售")],
    "EE-S19": [(4976736, 1489, "焦平面都做了校准")],
    "TT02_S06": [(3876044, 1459, "差异吗")],
    "EE-S18": [(3592794, 406, "垂直度"), (3592972, 824, "补焦面法兰"), (3592974, 900, "正在测试")],
}


class Links(HTMLParser):
    """Collect literal attributes only. No fetching or executing archived material."""

    def __init__(self):
        super().__init__()
        self.refs = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("content", "href", "src") and value and value.startswith(("https://", "/")):
                self.refs.add(value)
            if key == "srcset" and value:
                self.refs.update(p.split()[0] for p in value.split(",") if p.strip())


def archive():
    by_path = defaultdict(list)
    for r in read(ROOT / "inventory/originals.csv"):
        name = r["archive_path"].replace("\\", "/").partition("T07_历史图像资料库/")[2]
        if name:
            by_path[name].append(r)
    package = table("images/fa9578aeff33")
    manifest = {r["相对路径"]: r for r in package}
    require(len(manifest) == len(package), "duplicate package path")

    def locate(name, digest=None):
        original, = by_path[name]
        entry = manifest[name]
        path = resolve(original)
        data = path.read_bytes()
        actual = sha256(data).hexdigest()
        require(original["sha256"] == entry["SHA256"], name)
        require(digest is None or digest == original["sha256"], name)
        require(actual == public_digest(original["file_id"], original["sha256"]), name)
        require(len(data) == int(entry["字节"]), name)
        return original["repo_path"], data

    return locate


def forum(row, body, excerpt):
    key = row["网页键"]
    pages = set(re.findall(r'title="共 (\d+) 页"', body))
    if key == "TA_N50":
        require(pages == {"22"} and "<strong>2</strong>" in body, key)
        return ["", "版面2/22", "", "", "", ""]
    if not excerpt:
        require('id="postmessage_' not in body, key)
        return [""] * 6
    title = re.search(r'id="thread_subject">(.*?)</', body)[1]
    require(" ".join(unescape(title).split()) == row["题名"], key)
    require(all(row["网址"] in unescape(t) for t in (body, excerpt)), key)
    posts = re.findall(r'id="post_(\d+)"', body)
    text = re.findall(r'id="postmessage_(\d+)"', body)
    require(len(set(posts)) == len(posts) and len(set(text)) == len(text) and set(text) <= set(posts), key)
    require(set(posts) - set(text) == ({"1859731"} if key == "R7" else set()), key)
    dates = dict(re.findall(r'id="authorposton(\d+)">发表于 ([^<]+)', body))
    require(dates[posts[0]] == row["首帖日期"], key)
    saved = re.findall(r"<b>#(\d+)　([^<]+)</b>", excerpt)
    order = [n for n, date in saved if date == dates[posts[int(n)-1]]]
    require(order == (["1", "6"] if key == "R29" else ["1"]) and len(order) == len(saved), key)
    require("<img" not in excerpt.lower(), key)
    lines = body.splitlines()
    for pid, n, word in OMITTED.get(key, ()):
        before = "\n".join(lines[:n])
        require(re.findall(r'id="postmessage_(\d+)"', before)[-1] == str(pid), (key, n))
        require(word in lines[n-1] and word not in excerpt, (key, n))
    page = "主题未见分页"
    if pages:
        total, = pages
        require("<strong>1</strong>" in body, key)
        page = "主题1/" + total
    numbers = set(re.findall(r'id="aimg_(\d+)"', body))
    return [dates[posts[0]], page, str(len(posts)), str(len(text)), "+".join(order), str(len(numbers))]


def image_kind(key, url, body, refs, img, data):
    ident, src = img["图片编号"], img["原图地址"]
    if not src:
        return "无直址"
    if src in refs:
        return "全址"
    if any(urljoin(url, link) == src for link in refs):
        return "相对址"
    expected, aid, name = GUEST[ident]
    tag, = re.findall(fr'<img [^>]*id="aimg_{aid}"[^>]*>', body)
    require(expected == key and "guestviewthumb" in tag and name in tag and src not in body, ident)
    if name.endswith(".jpg"):
        visible = re.sub(r"<[^>]+>", "", body)
        require(f"{name} ({len(data)/1024:.2f} KB" in visible, ident)
    else:
        require(name in img["原始文件名"], ident)
    return "帖内名"


def short(loc):
    return f"{int(loc[4:7])}.{int(loc[-3:])}"


def generate(locators, targets, stats):
    locate = archive()
    bib = defaultdict(list)
    for r in read(OUT):
        for url in (r["网址"], r["另址"]):
            if url:
                bib[url].append((r["模块内键"], r["首定位"]))
    figures = read(ROOT / "review/figures/rights.csv")
    images = table("images/e58566967f92")

    def references(url):
        for name, loc in bib[url]:
            targets[loc].add(url)
            yield f"{name}@{short(loc)}"

    for r in table("images/7cbcc9916736"):
        key, url = r["网页键"], r["网址"]
        files = [locate(r[f], r["SHA256"] if i == 0 else None) if r[f] else ("", b"")
                 for i, f in enumerate(FIELDS)]
        body, excerpt = [data.decode("utf-8-sig") for _, data in files[:2]]
        names = [p for p, data in files]
        stats.update(f for f, p in zip(FIELDS, names) if p)
        parts = forum(r, body, excerpt)
        credits, matches, attachments = [], [], []
        links = Links()
        related = [x for x in images if url in x["来源网页"].split("；")]
        if related:
            links.feed(body)
            links.close()
        for x in related:
            path, data = locate(x["本地保存路径"], x["SHA256"])
            kind = image_kind(key, url, body, links.refs, x, data)
            matches.append(f'{x["图片编号"]}={path.split("/")[-1]}({kind})')
            stats[kind] += 1
            if x["原图地址"]:
                attachments.extend(references(x["原图地址"]))
        for f in figures:
            if url in f["source"].split("；"):
                cap, credit = f["caption_loc"], f["credit_loc"]
                require(f["image_id"] in [x["图片编号"] for x in related], (key, cap))
                targets[credit].add(url)
                locators.add(cap)
                credits.append(f'{f["figure"]}@{short(cap)}+{short(credit)}')
        state = "已核脱敏副本" if REDACTED in names[0] else "已核离线副本"
        values = [key, url, "2026-12-29", state + "，未测站点", *names, *parts,
                  *["；".join(group) for group in (references(url), credits, matches, attachments)]]
        yield values, body.splitlines()


def pdf_check(pages, locators, targets):
    from pdf_layers import open_book, page_links, tables, text_lines
    with open_book() as book:
        for n in sorted({int(k[4:7]) for k in locators}):
            page, items = book[n-1], pages[n]
            tables(page, items, text_lines(page, items))
            found = page_links(page, items)
            for key, _ in items:
                if key in targets:
                    uri = found[key]["uri"].replace("%EF%BC%9B", "；")
                    require(targets[key] <= set(uri.split("；")), key)


def check(pdf):
    records = {r["定位ID"]: r for r in read(S00)}
    stats, targets, locators = Counter(), defaultdict(set), set()
    samples = set()
    report = read(REPORT)
    require(len(report) == 38 and list(report[0]) == HEAD, "rows/header")
    for field in ("网页键", "原址", "原响应"):
        require(len({r[field] for r in report}) == 38, field)
    for row, (values, lines) in zip(report, generate(locators, targets, stats), strict=True):
        key = row["网页键"]
        require(len(row) == len(HEAD) and list(row.values())[:-len(NOTES)] == values, key)
        require(all(row[x] for x in NOTES[1:]), key)
        for tag in row["原响应行标"].split("；"):
            line, token = tag.split("=", 1)
            require(int(line) > 0 and token and token in lines[int(line)-1], (key, tag))
        for tag in filter(None, row["正文抽查"].split("；")):
            point, token = tag.split("=", 1)
            p, n = map(int, point.split("."))
            loc = f"B2-P{p:03d}-L{n:03d}"
            require(token and token in records[loc]["原文合行"], (key, tag))
            require((key, loc) not in samples, (key, loc))
            samples.add((key, loc))
    points = {loc for _, loc in samples}
    require(len(samples) == 67 and len(points) == 57, "sample links and distinct passages")
    locators.update(points)
    locators.update(targets)
    require(len(locators) == 57 + 13 + 68 and locators <= records.keys(), "draft locators")
    require(stats == dict(zip(FIELDS, (38, 19, 7)), 全址=27, 相对址=11, 帖内名=4, 无直址=9), stats)
    require(len({s.split("=")[0] for r in report for s in r["同址图件"].split("；") if s}) == 48, "images")
    require(len(targets) == 53 + 2 + 13, "bibliography, attachment and credit links")
    if pdf:
        from pdf_layers import groups
        pdf_check(groups(records), locators, targets)
    print(f"T07: 38 pages, 19 excerpts, 7 previews, 51 image references, {len(targets)} links, PDF={pdf}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also check the draft via PyMuPDF")
    check(parser.parse_args().pdf)
