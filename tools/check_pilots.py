"""Compare fixed forum selections. No credentials, downloads, or account lookups."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess

from check_bibliography import ROOT, S00, read, require
from check_originals import resolve, sources

F = ROOT / "research/cases"
PR9 = "fb27a6fe0cf1e85ba4ccb8d3c8ecb5329c05c8e0"
# Explicit references and unambiguous alias/time matches in PR 9 lines 21-30.
NINE = {
    292901: [1], 293276: [1], 294397: [1, 35, 41, 42], 295249: [1, 2, 3, 14, 21, 31],
    296790: [1, 2, 7, 8, 10], 296802: [1, 5], 302451: [1, 6, 7],
    376691: [1, 2, 15, 17, 21, 25, 30], 382222: [1, 2, 11, 14, 15, 35], 408416: [1, 5, 7, 11],
}


def earlier():
    raw = subprocess.check_output(["git", "show", PR9 + ":research/cases/L07-70sa-2014-2016.md"], cwd=ROOT)
    require(sha256(raw).hexdigest() == "d55310bf9c4005cf347c5b57fabcd477cf769775998b0de42b65cc50f09c81b1",
            "PR 9 version")
    for i, tid in enumerate(NINE, 20):
        require(f"L07-MUFU-{tid}" in raw.decode().splitlines()[i], tid)


def cn():
    notes = {int(r["post"]): r for r in read(F / "L02-posts.csv")}
    for n, alias in [(1, "JohnMcF"), (6, "Jon Isaacs"), (11, "Spacetravelerx")]:
        r = notes[n]
        require(r["source_id"] == "L02-CN514014" and r["alias"] == alias and
                r["posted"] == ("2015-10-01" if n == 1 else "2015-10-02"), n)
    amounts = {(r["brand"], r["aperture_mm"]): int(r["listed_dollar"])
               for r in read(F / "L02-prices.csv") if r["post"] == "1"}
    require([amounts[b, "115"] for b in ["Astro-Tech", "Orion", "Meade", "Stellarvue"]]
            == [1299, 1799, 1999, 2895] and amounts["Astro-Tech", "130"] == 1799, "quoted prices")
    require("80 mm" in notes[11]["limit"] and "6 楼" in notes[17]["observation"], "scope")


def merged_nine(before, now, files):
    # Keep the original 39-post comparison reproducible. Only two posts
    # moved from the #10-only set to the intersection in the merged table.
    timeline = (F / "L07-70sa-2014-2016.md").read_text(encoding="utf8")
    selection = [s for s in timeline.splitlines() if s.startswith("| `L07-MUFU-")]
    require(len(selection) == len(NINE), "merged table")
    for tid, line in zip(NINE, selection, strict=True):
        require(f"L07-MUFU-{tid}" in line, tid)
    require("11:49、11:53" in selection[5] and "7 楼（11:53）" in timeline and
            "30、32楼" in selection[7] and "11:16、17:36" in selection[7], "added posts")
    added = {(296802, 7): "3593025", (376691, 32): "4143825"}
    for key, pid in added.items():
        require(key not in before and now[key]["pid"] == pid, key)
    current = before | set(added)
    both = set(now) | current
    require((len(current), len(set(now) & current), len(current - set(now)),
             len(set(now) - current), len(both)) == (41, 34, 7, 25, 66), "merged counts")

    six = (F / "L07-302451-followup.md").read_text(encoding="utf8")
    entries = read(F / "L07-replies.csv")
    by_no = {int(r["楼层"]): r for r in entries}
    require(len(by_no) == len(entries) == 11, "302451")
    thread = {(302451, n) for n in by_no}
    links = {6: 3, 7: 5, 8: 6, 9: 7, 11: 10, 12: 11, 13: 12}
    extra = {(302451, n) for n in (5, 9, 10, 11, 12, 13)}
    for n, r in by_no.items():
        pid = r["pid"]
        require(r["原帖"] == "https://bbs.imufu.cn/thread-302451-1-1.html#pid" + pid, n)
        target = by_no[links[n]]["pid"] if n in links else ""
        require(r["引用目标pid"] == target, ("quote", n))
        if (302451, n) in both:
            require(r["来源范围"] == "两表已有" and (302451, n) in current, n)
            pair = now[302451, n]
            require([pid, r["署名"], r["论坛显示"]] ==
                    [pair["pid"], pair["alias"], pair["posted"]], n)
        elif (302451, n) in extra:
            lines = [s for s in six.splitlines() if s.startswith(f"|[{n}](")]
            require(len(lines) == 1 and r["来源范围"] == "#14 补录" and r["原帖"] in lines[0]
                    and r["署名"] in lines[0] and r["论坛显示"][5:] in lines[0], n)
        else:
            require(n in (3, 8) and r["来源范围"] == "引文上下文", n)
    require(by_no[9]["编辑"] == "2014-12-02 00:04" and
            by_no[12]["署名"] == by_no[9]["署名"], "9th post")
    require(len(extra | both) == 72 and len(thread | both) == 74, "302451 counts")

    guides = read(F / "L07-guides.csv")
    require(len(guides) == len({r["SHA256"] for r in guides}) == 8, "guide figures")
    for i, entry in enumerate(guides):
        page, order = 778 - i // 4, i % 4 + 1
        key = f"HQ{page}-{order}"
        require(entry["来源键"] == key and entry["正文图序"] == str(order)
                and entry["所属页"] == f"http://www.sky-rover.com/shownew.asp?hqId={page}", key)
        date = ("20150806" if page == 778 else "20150715") if order == 1 else "20140613"
        require(f"/{date}/{date}" in entry["图址"], key)
        if files:
            from PIL import Image
            path = files / f"hq{page}-{order}.jpg"
            require(sha256(path.read_bytes()).hexdigest() == entry["SHA256"]
                    and path.stat().st_size == int(entry["字节"]), key)
            with Image.open(path) as im:
                require(f"{im.width}×{im.height}" == entry["像素"], key)
                fields = im.getexif()
                require(fields.get(306) == entry["EXIF DateTime"] and
                        fields.get_ifd(34665).get(36867, "未读到") == entry["EXIF DateTimeOriginal"], key)
    print("PASS merged #9 shares 34 of 41 posts, 72 with #14, 74 with quote context, 8 guide figures.")


def mufu(poster, guides):
    before = {(t, n) for t in NINE for n in NINE[t]}
    now = {(int(r["source_id"][-6:]), int(r["post"])): r for r in read(F / "L07-events.csv")}
    merged_nine(before, now, guides)
    delta = read(F / "L07-delta.csv")
    keys = {(int(r["主题号"]), int(r["楼层"])) for r in delta}
    require(len(keys) == len(delta) == 34 and keys == before ^ now.keys(), "selection difference")
    require(len(before) == 39 and len(before & now.keys()) == 32 and len(now) == 59, "overlap")
    require(Counter(r["差异"] for r in delta) == {"仅PR9": 7, "PR10新主题": 12, "PR10另取楼层": 15},
            "categories")
    pids = {key: v["pid"] for key, v in now.items()}
    for r in delta:
        tid, post = key = int(r["主题号"]), int(r["楼层"])
        if key in before:
            require(r["差异"] == "仅PR9" and r["原帖"].endswith("#pid" + r["pid"]), key)
            require(f"thread-{tid}-{(post-1)//20+1}-1.html" in r["原帖"], key)
            pids[key] = r["pid"]
        else:
            require(r["差异"] == ("PR10另取楼层" if tid in NINE else "PR10新主题"), key)
            for a, b in zip("pid 署名 发帖时间 可补内容 不支持或限制 原帖".split(),
                            "pid alias posted observation limit url".split(), strict=True):
                require(r[a] == now[key][b], (key, a))
    require(len(set(pids.values())) == 66 and pids[408416, 5] == "4174142"
            and pids[296802, 5] == "3593020", "unique posts")
    # The three replies in the second-generation thread were indexed in
    # the source list of PR 9, separately from the sale-announcement row.
    exclusive = {
        (294397, 42): ("3570158", "08:41"), (376691, 1): ("4059872", "18:55"),
        (382222, 11): ("4143711", "13:36"), (382222, 14): ("4143790", "16:15"),
        (382222, 15): ("4143794", "16:34"), (408416, 1): ("4174083", "10:19"),
        (408416, 5): ("4174142", "11:42"),
    }
    require(set(exclusive) == before - now.keys(), "PR 9 only")
    review = (F / "L07-review.md").read_text(encoding="utf-8").splitlines()
    for i, r in enumerate(delta, 2):
        if r["差异"] == "仅PR9":
            pid, stamp = exclusive[int(r["主题号"]), int(r["楼层"])]
            line, = [s for s in review if f"(L07-delta.csv#L{i})" in s]
            require(r["pid"] == pid and r["发帖时间"].endswith(stamp)
                    and stamp in line and r["原帖"] in line, pid)
    offers = read(F / "L07-offers.csv")
    require([int(r["标价CNY"]) for r in offers] == [4480, 4680, 4980, 4780], "offers")
    for j, offer in enumerate(offers):
        tid = 294397 if j < 2 else 382222
        item = now[tid, 1]
        require(not offer["实付CNY"] and not offer["付款凭证"] and offer["pid"] == item["pid"]
                and offer["来源键"] == item["source_id"] and offer["发帖时间"] == item["posted"]
                and offer["原帖"] == item["url"] and offer["标价CNY"] in item["ask_CNY"], tid)
        require(offer["附件号"] == ("671995" if j < 2 else "807711"), tid)
        if j < 2:
            require(not offer["归档文件"], tid)
            path = poster
        else:
            path = resolve(sources()[offer["归档文件"]])
        if path:
            require(path.stat().st_size == int(offer["取回字节"]) and
                    sha256(path.read_bytes()).hexdigest() == offer["SHA256"], tid)
    loc = next(r for r in read(S00) if r["定位ID"] == "B2-P139-L003")
    require(loc["原文合行"].count("。") == 6 and "增加初步焦面校准" in loc["原文合行"], "page 139")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr9", action="store_true", help="also check the local PR 9 Git object")
    parser.add_argument("--poster", type=Path, help="optional original 671995 attachment, not a thumbnail")
    parser.add_argument("--guides", type=Path, help="optional folder with hq777-1.jpg etc. (Pillow)")
    args = parser.parse_args()
    if args.pr9:
        earlier()
    cn()
    mufu(args.poster, args.guides)
    print("PASS CN 1/6/11, original #9 shares 32 posts, 34 differences, 66 IDs, four listed offers, no receipts.")
