"""Match the 173 screening notes to the original passages and try the extra edits in memory."""
import argparse
from collections import Counter
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import re
from math import atan, degrees
from urllib.parse import urlparse

from check_claim_notes import apply_change, extra_keys, followup
from check_supplement import CASES, ROOT, SCREEN, Review, read, require, table, tokens

ADDITIONAL = "B2-P123-L016"
CORPORATE = "B2-P064-L005"
GROUPS = (
    ("candidate-science", (("PHY", 2),)),
    ("candidate-history", (("XH", 8), ("JH", 6), ("AM", 3), ("CNH", 5), ("CT", 8))),
)


def supplement_keys():
    extra = table(SCREEN / "candidate-sources.csv", "键")
    require(set(extra) == {"BI45", "BI90", "BIN100", "OM108", "C7-FALL",
                           "JBJE", "SVX-AUB", "JMAY", "JJUL"}, "source index")
    for k, r in extra.items():
        url = urlparse(r["原址"])
        require(url.scheme == "https" and url.hostname and not url.username and
                r["原件定位"] and r["核读范围"] and r["核对日"] == "2026-12-27"
                and r["权利"] == "查阅，转载另核", k)
    for k, tail in (("JMAY", "000119312513226285/d540411dex21.htm"),
                    ("JJUL", "000119312513291829/d568142d8k.htm")):
        require(extra[k]["原址"] == "https://www.sec.gov/Archives/edgar/data/1032067/" + tail, k)
    require((ROOT / "research/science/F-3420181568a2.csv").is_file(), "thin lens table")
    anchors = {"AP-BIN", "AP-OTA", "ED-AR", "IR-GAP", "ED-FN"}
    text = (SCREEN / "batches.md").read_text(encoding="utf-8")
    require(all(f"[{v}](https://" in text for v in anchors) and
            "130-f1200-apochromatische-linse-in-fassung" in text, "prior links")
    return set(extra) | anchors | {"AP-CELL", "F-3420181568a2"}


def proposals(x, prior):
    edits = {}
    columns = table(SCREEN / "pdf-columns.csv", "定位ID")
    for file, group in GROUPS:
        rows = read(SCREEN / (file + ".csv"))
        require([r["提案号"] for r in rows] ==
                [f"{k}-{i:03d}" for k, count in group for i in range(1, count + 1)], file)
        for r in rows:
            k = r["定位ID"]
            require(k not in edits and k not in prior, k)
            edits[k] = r, apply_change(x, r, columns)
    return edits


def assess(x, prior):
    rows = table(SCREEN / "candidate-checks.csv", "候选号")
    originals = table(SCREEN / "candidates.csv", "候选号")
    require(len(rows) == 173 and list(rows) == list(originals), "candidate order")
    require(Counter(r["建议"] for r in rows.values()) ==
            {"沿用": 84, "限定": 30, "补证": 24, "改写": 31, "前案": 4}, "suggestions")
    new_sources = supplement_keys()
    available = extra_keys() | new_sources | x.by_key.keys()
    edits = proposals(x, prior)
    selected = set()
    used = set()
    seen = set()
    for key, r in rows.items():
        orig = originals[key]
        locs = tokens(r["关联定位"])
        require(r["关联定位"] == orig["关联定位"] and r["分类"] == orig["分类"]
                and r["原依据键"] == orig["依据与追查入口"], key)
        require(all(x.candidates[k] == [key] for k in locs) and not seen.intersection(locs), key)
        seen.update(locs)
        keys = set(tokens(r["复读键"]))
        require(keys and not keys - available, (key, keys - available))
        used.update(keys)
        require(r["对读位置"] and r["补核及边界"] and
                (r["编辑验收"], r["写回"], r["回归"]) == ("未决", "无", "未做"), key)
        old = [v for k in locs for v in x.active(k)]
        additions = [k for k in locs if k in edits]
        code = r["提案号"]
        if r["建议"] == "前案":
            require(old == [code] and code in keys and not additions, key)
        elif r["建议"] == "改写":
            require(not old and len(additions) == 1, key)
            k = additions[0]
            change = edits[k][0]
            require(change["提案号"] == code and change["依据键"] == r["复读键"], key)
            selected.add(k)
        else:
            require(not old and not additions and not code, key)
    require(len(seen) == 187 and seen == x.candidates.keys(), "passage coverage")
    require(new_sources <= used, "unused sources")
    require(not (set(prior) & seen) and edits.keys() - selected == {ADDITIONAL}, "linked annex")
    require(len(x.preview.keys() | prior.keys() | edits.keys()) == 282, "preview count")
    check_links(x, rows, edits)
    return rows, edits


def check_links(x, rows, edits):
    primary, note = edits[CORPORATE]
    annex, line = edits[ADDITIONAL]
    require(primary["提案号"] == "CNH-001" and annex["提案号"] == "CNH-002"
            and primary["依据键"] == annex["依据键"]
            and {"JMAY", "JJUL", "T03/C-N16"} <= set(tokens(primary["依据键"])), "fee references")
    for s in (note, line):
        require(all(w in s for w in ("25万美元", "JOC North America LLC", "JOCNA Inc.")), "fee parties")
    require("新闻稿" in note and "正文" in note and "收款方异文" in line and
            line.split("｜")[::2] == ["2013-07-16", "终止"], "fee discussion")
    require(table(SCREEN / "annex.csv", "定位ID")[ADDITIONAL]["索引键"] == "T03-E26", ADDITIONAL)
    # Retain the original search keys, including mistakes. Do not use them as evidence.
    for suffix, old, ref in (("068-L004", "Q34", "T01/S30"), ("070-L004", "Q43", "E-S21"),
                             ("044-L006", "K07", "图37"), ("041-L004", "E/44", "E/45")):
        rec = rows["CAND-P" + suffix]
        require(old in tokens(rec["原依据键"]) and old not in tokens(rec["复读键"]) and
                ref in tokens(rec["复读键"]), suffix)
    for k, (row, text) in edits.items():
        orig = x.lines[k]["原文合行"]
        require(text == orig.replace(row["原片段"], row["提议文字"], 1)
                and text.count("｜") == orig.count("｜"), k)


def check_documents(rows, external=None):
    docs = table(SCREEN / "candidate-documents.csv", "复读键")
    source = {(v["模块内键"], v["原址"]) for v in read(ROOT / "research/editorial/F-9975883fea32.csv")}
    archived = table(ROOT / "inventory/originals.csv", "file_id")
    cited = {q for r in rows.values() for q in tokens(r["复读键"])}
    require(len(docs) == len({r["SHA256"] for r in docs.values()}) == 17
            and docs.keys() <= cited, "document index")
    hits = 0
    for key, r in docs.items():
        fmt, digest, saved = r["格式"], r["SHA256"], r["同件原件ID"]
        require(re.fullmatch("[a-f0-9]{64}", digest) and int(r["字节"]) > 0 and
                r["核对日"] == "2026-12-27" and r["权利"] == "查阅，转载另核", key)
        if fmt == "PDF":
            require((key, r["查阅地址"]) in source, key)
            pages = r["PDF页或纵向像素行"].replace("-", ",").split(",")
            require(all(0 < int(p) <= int(r["页数或像素"]) for p in pages), key)
        else:
            a, b = map(int, r["PDF页或纵向像素行"].split("–"))
            w, h = map(int, r["页数或像素"].split("×"))
            require(fmt == "JPEG" and not saved and w == 690 and 0 <= a <= b < h and
                    r["查阅地址"].startswith("http://www.sky-rover.com/kindeditor/attached/image/"), key)
        if saved:
            hits += 1
            record = archived[saved]
            require(record["sha256"] == digest, key)
            path = ROOT / record["repo_path"]
        elif external:
            path = external / (digest[:12] + (".pdf" if fmt == "PDF" else ".jpg"))
        else:
            continue
        data = path.read_bytes()
        require(len(data) == int(r["字节"]) and sha256(data).hexdigest() == digest, key)
        if external and fmt == "PDF":
            import pymupdf
            with pymupdf.open(path) as pdf:
                require(len(pdf) == int(r["页数或像素"]), key)
        elif external:
            from PIL import Image
            with Image.open(path) as image:
                require(image.size == (w, h), key)
    require(hits == 9, "matched PDF count")


def recompute(rows):
    def contains(loc, *values):
        r = rows["CAND-P" + loc]
        text = r["补核及边界"] + r["对读位置"]
        require(all(str(v) in text for v in values), (loc, values))

    def quote(brand, diameter, focuser, reducer, case):
        matches = [r for r in prices if
                   (r["套装代号"], r["口径mm"], r["调焦座英寸"], r["减焦镜规格"], r["镜箱"]) ==
                   (brand, str(diameter), str(focuser), reducer, case)]
        require(len(matches) == 1, (brand, diameter, focuser, reducer))
        return int(matches[0]["标价USD"])

    prices = read(CASES / "APM-prices.csv")
    diff = quote("SST", 107, 3, "M82", "含箱") - quote("SST", 107, 3, "M63", "含箱")
    contains("037-L005", f"={diff}")
    for size, case in ((140, "不含箱"), (152, "含箱")):
        diff = quote("UO", size, 3.7, "M63", case) - quote("UO", size, 2.5, "M63", case)
        contains("037-L005", f"={diff}")
    contains("037-L006", quote("LZOS", 152, 3.7, "M63", "含箱") - quote("UO", 152, 3.7, "M63", "含箱"))
    total = 500 + 80 + 60 + 90 + 20 + 15
    contains("040-L001", total, total - 580)
    contains("023-L011", 435000 - 348000, f"{(435000 - 348000) / 435000:.0%}")
    contains("029-L001", 1049 - 979, 725 - 650)
    contains("036-L003", 3980 - 3680, 4100 - 3980, 4100 - 3680)
    contains("089-L006", 2800 - 2250, 6400 - 2800)
    contains("031-L008", (date(2013, 12, 29) - date(2013, 11, 4)).days)
    for year in (37147, 19109.4):
        contains("069-L009", *(f"{v * 12 / year:.2f}" for v in (850, 3100, 3300)))
    contains("043-L003", *(f"{(1 - r) ** surfaces:.2%}"
                           for r in (((1.5 - 1) / (1.5 + 1)) ** 2, 0.005) for surfaces in (4, 6)))
    contains("035-L007", *(f"{2 * degrees(atan(18 / f)):.4f}" for f in (360, 432)))
    contains("055-L007", f"{(9.23 / 5) ** 2:.6f}")
    contains("097-L009", f"{1.22 * 550e-9 / 0.18 * 206265:.3f}")
    contains("098-L009", f"{1620 / 206:.3f}")
    for v, pos, neg in ((30, Fraction(3, 2), Fraction(-1, 2)), (60, Fraction(3), Fraction(-2))):
        require(pos + neg == 1 and pos / 90 + neg / v == 0, v)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", help="candidate, S00 location or new proposal")
    parser.add_argument("--external", type=Path, help="also verify eight user-supplied files locally")
    args = parser.parse_args()
    x = Review()
    _, prior = followup(x)
    rows, edits = assess(x, prior)
    recompute(rows)
    check_documents(rows, args.external)
    if not args.show:
        print("PASS 173 candidates, 187 locations, 4 prior changes, 31 new plus one annex. 282 previews.")
        return
    lookup = {q: k for k, r in rows.items() for q in
              [k, r["提案号"], *tokens(r["关联定位"])] if q}
    fee = lookup["CNH-001"]
    lookup.update({ADDITIONAL: fee, "CNH-002": fee})
    if args.show not in lookup:
        parser.error("unknown candidate " + args.show)
    key = lookup[args.show]
    r = rows[key]
    print(key, r["建议"], r["对读位置"], r["复读键"])
    print(r["补核及边界"])
    for k in tokens(r["关联定位"]) + ([ADDITIONAL] if key == fee else []):
        print(k, x.lines[k]["原文合行"])
        if k in edits:
            print(edits[k][0]["提案号"], "试读（未写回）", edits[k][1])
        elif k in x.preview:
            print(*x.active(k), "前案（未写回）", x.preview[k])


if __name__ == "__main__":
    main()
