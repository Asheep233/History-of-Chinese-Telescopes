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


def outside_quotes(html):
    """Remove whole quotation trees from the pinned IP.Board posts, retaining links."""
    # These captures use paired blockquote tags. An inner closing tag does not
    # mark the start of the current author's contribution.
    depth = start = 0
    chunks = []
    for tag in re.finditer(r"<(/?)blockquote\b[^>]*>", html, re.I):
        if tag[1]:
            require(depth > 0, "orphan closing quotation")
            depth -= 1
            if not depth:
                start = tag.end()
        else:
            if not depth:
                chunks.append(html[start:tag.start()])
            depth += 1
    require(depth == 0, "unclosed quotation")
    return " ".join(chunks + [html[start:]])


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
    return outside_quotes(part)


def test_quotes():
    keep = '<a href="/test">own</a>'
    nested = '<blockquote><blockquote><blockquote>x</blockquote>y</blockquote>z</blockquote>'
    sample = 'A'+nested+keep+'<BLOCKQUOTE class="ipsBlockquote">b</BLOCKQUOTE>C'
    require(outside_quotes(sample) == "A "+keep+" C", "reply and two quoted sources")
    for broken in ("a</blockquote>b", "<blockquote>a<blockquote>b</blockquote>c"):
        try:
            outside_quotes(broken)
        except ValueError:
            continue
        raise ValueError("unbalanced quotation accepted")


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
    test_quotes()
    pages = read(CASES/"forum-versions.csv")
    sources = {r["证据键"]: r for r in read(CASES/"APM-sources.csv")}
    require({k for k, r in sources.items() if r["读取层级"] == "存档原页"} == APM, "AP versions")
    require(len({r["键"] for r in pages}) == len(pages) == 23, "forum pages")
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

    require(len(ids) == 71 and marked["AP12", "6"][0] == "6820846" and
            marked["AP12", "10"][0] == "6825096" and "comment=6820846&" in sources["AP12"]["网址"],
            "AP12 reader summary")
    require({n: uid for (key, n), (uid, _) in marked.items() if key == "K06-E45"} == {
        "4": "1519742", "7": "1519893", "8": "1519921", "15": "1520191",
        "16": "1521133", "17": "1521826", "19": "1522441", "21": "1522764"
    }, "K06 numbered replies and later corrections")
    require(marked["K06-SWAP", "8"][0] == "6516200" and marked["K06-SWAP", "10"][0] == "6523714"
            and marked["K06-LEV", "28"][0] == "6979912", "owner accounts")
    if not folder:
        return
    for key, n, token in (
        ("AP05", "1", "FK61"), ("AP26", "32", "180 mm"), ("AP09", "1", "150 mm"),
        ("AP10", "16", "50 pc"), ("AP12", "6", "Gerd Düring"), ("AP27", "33", "Ohara"),
        ("AT-15", "359", "five"), ("AT-15", "360", "on the fence"),
        ("AT-01", "8", "I agree."), ("K06-E45", "4", "$1095 and the AT102ED $995 IIRC"),
        ("K06-E45", "7", "too much false color"), ("K06-E45", "8", "expensive mechanicals"),
        ("K06-E45", "15", "under $150"), ("K06-E45", "16", "NOT the Megrez 110 doublet"),
        ("K06-E45", "16", "FLT 110"), ("K06-E45", "16", "f/5.59"),
        ("K06-E45", "17", "missunderstand you"), ("K06-E45", "19", "as described by your friend"),
        ("K06-E45", "21", "f/5.95"),
        ("K06-SWAP", "8", "Orion Premium 110ED"), ("K06-SWAP", "8", "low speed pinion"),
        ("K06-SWAP", "8", "pulled from a WO refractor"), ("K06-SWAP", "10", "I think"),
        ("K06-LEV", "28", "my Orion Premium 110ED"), ("K06-LEV", "28", "Someone else"),
        ("AT-24", "598", "AT130ED"), ("AT-26", "650", "FK61"),
        ("SW1", "3", "3-4mm"), ("SW1", "8", "3-4mm"), ("SW2", "1", "coma"),
        ("CFF185", "3", "133 LPI"), ("CFF185", "20", "252 feet")):
        require(token in visible(marked[key, n][1]), (key, n))
    require("/products/Telescope/Apochromatic_Telescope/Apochromatic.html" in
            marked["AT-01", "7"][1], "AT-01 catalog link")
    for key, n, quoted in (
        ("AT-01", "7", "I got the email"), ("AT-01", "8", "united-optics.com"),
        ("K06-SWAP", "10", "low speed pinion"),
        ("AT-15", "360", "Why did you preorder"), ("K06-E45", "8", "too much false color"),
        ("K06-E45", "19", "expensive mechanicals"), ("K06-E45", "19", "too much false color")):
        require(quoted not in marked[key, n][1], ("quotation residue", key, n))
    require("https://www.levenhuk.com/catalogue/telescopes/levenhuk-ra-r110-ed-doublet-ota/"
            in marked["K06-LEV", "28"][1], "claimed product source")
    detail = unescape(marked["H01-2461", "5"][1])
    require("detailmain.jsp?itemID=6306&itemType=PRODUCT&iMainCat=4&iSubCat=13&iProductID=6306"
            in detail, "H01 2461 product URL")
    target = "/topic/511705-first-light-image-at-130-edt/#entry" + marked["AT-TEST", "1"][0]
    for source in [("AT-LINK", "21"), ("AT-17", "415")]:
        require(target in marked[source][1], source)
    offers(marked["AP19", "1"][1])
    print("PASS 71 posts by id, number and UTC date. Nested quotes excluded. Ten offers checked.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="optional directory of raw pages named KEY.html")
    verify(parser.parse_args().sources)
    print("PASS 23 forum capture records, 71 post anchors. No approvals inferred.")
