"""Verify forum captures and topic-specific evidence. No downloads, cookies or public copies."""
import argparse
from collections import Counter
from datetime import date, datetime
from hashlib import sha256
from html import unescape
from pathlib import Path
import re

from check_bibliography import ROOT, read, require

CASES = ROOT/"research/cases"
APM = {"AP05", "AP08", "AP09", "AP10", "AP12", "AP19", "AP26", "AP27"}


def visible(s):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", s)).split())


def article(raw, number, uid, day):
    # This extraction applies only to the pinned IP.Board captures. Locate the post
    # itself, rather than the first mention of its author or a quoted link.
    prefix = "post_id_" + uid + "'>"
    require(raw.count(prefix) == 1, uid)
    body = raw.split(prefix, 1)[1].split("<!--post:", 1)[0]
    heading, rest = body.split('itemprop="commentText"', 1)
    anchor = re.search(r"data-entry-pid=['\"](\d+)['\"][^>]*>\s*#(\d+)\s", heading)
    stamp = re.search(r'itemprop="commentTime" title="([^"]+)"', heading)
    require(anchor and anchor.groups() == (uid, number) and stamp and
            stamp[1].endswith("+00:00") and datetime.fromisoformat(stamp[1]).date().isoformat() == day, uid)
    part = rest.split(">", 1)[1].split("<!-- REPUTATION", 1)[0]
    return re.sub(r"<blockquote\b.*?</blockquote>", "", part, flags=re.S | re.I)


def offers(body):
    # Count just the opening post. Preserve field order through camera connection and case.
    text = visible(body)
    require(text.count("US $") == 31, "AP19 price count")
    pattern = (r'APM-(UO|SST|LZOS) (\d) element (?:Super )?ED Apo-Astrograph '
               r'(107|140|152) mm f/([\d.]+) with ([\d.]+)" focuser and (M63|M82) package, '
               r'(no|include) case US \$ ([\d,]+)\.00')
    got = [(tag, d, n, ratio, focus, interface, "含箱" if case == "include" else "不含箱",
            money.replace(",", "")) for tag, n, d, ratio, focus, interface, case, money
           in re.findall(pattern, text)]
    expected = [tuple(r.values())[1:] for r in read(CASES/"APM-prices.csv")]
    require(len(got) == 10 and Counter(got) == Counter(expected), "AP19 selected offers")


def verify(folder=None):
    pages = read(CASES/"forum-versions.csv")
    sources = {r["证据键"]: r for r in read(CASES/"APM-sources.csv")}
    require({k for k, r in sources.items() if r["读取层级"] == "存档原页"} == APM, "AP versions")
    require(len({r["键"] for r in pages}) == len(pages) == 20, "forum pages")
    marked, ids = {}, set()
    for r in pages:
        key, url, topic = r["键"], r["回放网址"], r["主题"]
        stamp = re.fullmatch(r"https://web\.archive\.org/web/(\d{14})id_/https?://www\.cloudynights"
                             r"\.com(?::80)?/topic/(\d+)-[^/]+/(?:page-\d+)?", url)
        require(stamp and stamp[2] == topic and int(r["字节"]) > 0 and
                len(bytes.fromhex(r["SHA256"])) == 32 and r["定位说明"], key)
        capture = datetime.strptime(stamp[1], "%Y%m%d%H%M%S").date()
        if key in APM:
            src = sources[key]
            require("/topic/"+topic+"-" in src["网址"] and src["字节"] == r["字节"] and
                    src["SHA256"] == r["SHA256"], key)
        if folder:
            data = (folder/(key+".html")).read_bytes()
            require(len(data) == int(r["字节"]) and sha256(data).hexdigest() == r["SHA256"], key)
            raw = data.decode("utf-8", errors="replace")
        for n, uid, day in zip(*(r[c].split("|") for c in ("存档楼号", "评论号", "发言日UTC")), strict=True):
            require(uid.isdecimal() and uid not in ids and int(n) > 0 and (key, n) not in marked
                    and date.fromisoformat(day) <= capture <= date.fromisoformat(r["核对日"]), uid)
            ids.add(uid)
            body = article(raw, n, uid, day) if folder else None
            marked[key, n] = (uid, body)

    require(len(ids) == 60 and marked["AP12", "6"][0] == "6820846" and
            marked["AP12", "10"][0] == "6825096" and "comment=6820846&" in sources["AP12"]["网址"],
            "AP12 reader summary")
    if not folder:
        return
    for key, n, token in (
        ("AP05", "1", "FK61"), ("AP26", "32", "180 mm"), ("AP09", "1", "150 mm"),
        ("AP10", "16", "50 pc"), ("AP12", "6", "Gerd Düring"), ("AP27", "33", "Ohara"),
        ("AT-15", "359", "five"),
        ("AT-24", "598", "AT130ED"), ("AT-26", "650", "FK61"),
        ("SW1", "3", "3-4mm"), ("SW1", "8", "3-4mm"), ("SW2", "1", "coma"),
        ("CFF185", "3", "133 LPI"), ("CFF185", "20", "252 feet")):
        require(token in visible(marked[key, n][1]), (key, n))
    require("/products/Telescope/Apochromatic_Telescope/Apochromatic.html" in
            marked["AT-01", "7"][1], "AT-01 catalog link")
    detail = unescape(marked["H01-2461", "5"][1])
    require("detailmain.jsp?itemID=6306&itemType=PRODUCT&iMainCat=4&iSubCat=13&iProductID=6306"
            in detail, "H01 2461 product URL")
    target = "/topic/511705-first-light-image-at-130-edt/#entry" + marked["AT-TEST", "1"][0]
    for source in [("AT-LINK", "21"), ("AT-17", "415")]:
        require(target in marked[source][1], source)
    offers(marked["AP19", "1"][1])
    print("PASS 60 posts by id, number and UTC date. Ten selected offers match the opening post.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="optional directory of raw pages named KEY.html")
    verify(parser.parse_args().sources)
    print("PASS 20 forum capture records, 60 post anchors. No approvals inferred.")
