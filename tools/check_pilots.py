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


def mufu(poster):
    before = {(t, n) for t in NINE for n in NINE[t]}
    now = {(int(r["source_id"][-6:]), int(r["post"])): r for r in read(F / "L07-events.csv")}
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
    args = parser.parse_args()
    if args.pr9:
        earlier()
    cn()
    mufu(args.poster)
    print("PASS CN 1/6/11, 32 shared posts, 34 differences, 66 IDs, four listed offers, no receipts.")
