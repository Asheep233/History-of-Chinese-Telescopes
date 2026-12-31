"""Reconstruct Appendix 10 from S00 and the source map. No network or PDF required."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review/screening/bibliography.csv"
SOURCE = ROOT / "research/editorial/F-9975883fea32.csv"
S00 = ROOT / "research/science/F-bddb7fee13b6.csv"
# Data row numbers include one header. The first section occurs twice, verbatim.
BLOCKS = [(481, 720), (1067,), (926,), (957,), (1006,), (1029,), (2,), (124,), (397,)]
SIZES = [120, 71, 31, 49, 23, 38, 65, 111, 84]
JOIN = {"B2-P156-L010", "B2-P156-L018", "B2-P162-L007"}
HEADER = "首定位 续定位 分节 节内序 原表行 模块内键 网址 另址 同题同域候选行 判别 同址另见 旧全书号 T07文献 关联图号".split()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(condition, why):
    if not condition:
        raise ValueError(why)


def urls(row):
    return row["原址"].split(" ; ")


def match_key(row):
    return row["题名"].strip().replace("\u00a0", " "), urlsplit(urls(row)[0]).hostname


def address(url):
    # Only collapse page anchors. Keep scheme, host, path, query and post IDs.
    return url.partition("#page=")[0]


def bundle(values):
    return "|".join(dict.fromkeys(map(str, values)))


def reverse(path, field, key):
    out = defaultdict(list)
    for row in read(ROOT / path):
        for url in row[field].split("；"):
            if url.startswith(("https://", "http://")):
                out[address(url)].append(row[key])
    return out


def entries(locations):
    sections = []
    consumed = set()
    for j, row in enumerate(locations):
        loc = row["定位ID"]
        if row["类型"] == "小节" and 142 <= int(row["PDF页"]) <= 162:
            sections.append((row["原文合行"], []))
        if row["类型"] != "文献条目" or loc in consumed:
            continue
        text, second = row["原文合行"], ""
        if loc in JOIN:
            nxt = locations[j + 1]
            second = nxt["定位ID"]
            require(nxt["类型"] == "文献条目" and second == row["后项"]
                    and nxt["前项"] == loc, loc)
            text += " " + nxt["原文合行"]
            consumed.add(second)
        title, _, host = text.rpartition(" ")
        require(title and host, loc)
        sections[-1][1].append((loc, second, (title, host)))
        consumed.add(loc)
    require(len(consumed) == 595 and len(sections) == 10 and not sections[-1][1],
            "Appendix boundary or line count changed")
    require([len(x) for _, x in sections[:-1]] == SIZES, "section counts")
    return sections[:-1]


def reconstruct():
    sources = dict(enumerate(read(SOURCE), 2))
    candidates = defaultdict(set)
    for line, source in sources.items():
        candidates[match_key(source)].add(line)
    links = [
        reverse("research/editorial/F-868cd35d8e9a.csv", "网址", "全书号"),
        reverse("research/images/F-d47d957d3b1c.csv", "原址或原包", "编号"),
        reverse("review/figures/rights.csv", "source", "figure"),
    ]
    result, repeated = [], defaultdict(list)
    for section, (name, group) in enumerate(entries(read(S00))):
        # Intersect ALL possible starts. No greedy choice between identical titles.
        starts = set.intersection(*[{n - i for n in candidates[key]}
                                    for i, (_, _, key) in enumerate(group)])
        require(tuple(sorted(starts)) == BLOCKS[section], (name, starts))
        for i, (loc, second, key) in enumerate(group):
            lines = sorted(n + i for n in starts)
            chosen = [sources[n] for n in lines]
            require(len({r["原址"] for r in chosen}) == 1, ("conflict", loc))
            dest = urls(chosen[0])
            require(1 <= len(dest) <= 2 and all(u.startswith(("https://", "http://"))
                    and " " not in u for u in dest), loc)
            options = sorted(candidates[key])
            distinct = {tuple(map(address, urls(sources[n]))) for n in options}
            mode = "顺序消歧" if len(distinct) > 1 else "单址"
            if len(dest) > 1:
                mode = "并列网址"
            elif urlsplit(dest[0]).path in ("", "/") and not urlsplit(dest[0]).query:
                mode = "网站首页"
            for url in dest:
                repeated[address(url)].append(loc)
            refs = [bundle(k for u in dest for k in d[address(u)]) for d in links]
            result.append([loc, second, name, str(i + 1), bundle(lines),
                           bundle(r["模块内键"] for r in chosen), dest[0],
                           dest[1] if len(dest) > 1 else "", bundle(options), mode, "", *refs])
    for row in result:
        row[10] = bundle(loc for u in row[6:8] if u for loc in repeated[address(u)] if loc != row[0])
    require(Counter(r[9] for r in result) ==
            {"单址": 574, "顺序消歧": 14, "并列网址": 3, "网站首页": 1}, "URL classes")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    args = parser.add_mutually_exclusive_group()
    args.add_argument("--show", help="S00 reference location or module key")
    args.add_argument("--csv", action="store_true", help="write regenerated CSV to stdout")
    options = parser.parse_args()
    rows = reconstruct()
    if options.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows([HEADER, *rows])
        return
    with OUT.open(encoding="utf-8", newline="") as f:
        require(list(csv.reader(f)) == [HEADER, *rows], "published bibliography differs")
    if options.show:
        sources = dict(enumerate(read(SOURCE), 2))
        matches = [r for r in rows if options.show in r[:2] + r[5].split("|") and options.show]
        if not matches:
            parser.error("no selected location or key")
        for row in matches:
            print(dict(zip(HEADER, row)))
            for n in row[8].split("|"):
                s = sources[int(n)]
                print("*" if n in row[4].split("|") else "-", n, s["模块内键"], s["题名"],
                      s["原址"], s["核验记录与限制"])
    count = len({address(u) for row in rows for u in row[6:8] if u})
    print(f"PASS 595 S00 rows, {len(rows)} references, {count} addresses. See check_pdf.py --pdf for annotation checks.")


if __name__ == "__main__":
    main()
