"""Trace public dispatches by contents, including renamed files. No assignment inferred."""
import csv
import re
import unicodedata
from collections import Counter, defaultdict
from hashlib import sha256

from check_originals import BASE, ROOT, TEXT, docx, public_digest, read, require, resolve, sources

# S00 header, S-B, combined S-D, then the two S-D specialist slices.
SERIES = (
    ("30b6f17a73b1", "49ffedfd07ae", "8c003bf338dc", "fc7157a38421", "55a223979d8e"),
    ("6a690bc86317", "79daca813faa", "cb964b100584", "d7f2c87d2f04", "77534c9e745d"),
    ("848ed3bf5db3", "ad793676b02d", "96c12cf17614", "150f4dedbabd", "99e46c8b6614"),
    ("141098b4b648", "b6c5c7ed4bbd", "24cda2b3acad", "39885540398a", "d016e4b7a72f"),
    ("56c6dfd550cc", "184a76487afa", "97395a2560d4"),
    ("9ed1d6830488",),
)
SIZES = ((403, 211, 64, 147), (44, 105, 29, 76), (403, 48, 19, 29),
         (202, 103, 33, 70), (231, 65), ())
P1 = {
    "B2-P017-L003": ("B0013", ""), "B2-P041-L008": ("B0021", ""),
    "B2-P080-L010": ("B0053", "SD6"), "B2-P092-L014": ("B0094", "SD16"),
    "B2-P093-L008": ("B0095", "SD30"), "B2-P095-L002": ("B0105", ""),
}


def inventories(paths, members):
    by_no = defaultdict(list)
    packages = defaultdict(set)
    for row in members:
        key, no = row["SHA256"][:12], row["来源号"]
        packages[key].add(no)
        by_no[no].append((row["原位置"].split("!/", 1)[-1], row["字节数"], row["SHA256"]))

    def listed(key):
        return [line.split("  ", 1) for line in
                paths[key].read_text(encoding="utf-8-sig").splitlines() if line]

    for no, key, count in (("5", "15ea910c214d", 22), ("3", "6f7445db7edf", 30)):
        rows = listed(key)
        expected = [(h, n) for n, _, h in by_no[no] if h[:12] != key]
        require(packages[key] == {no} and len(rows) == count
                and Counter(map(tuple, rows)) == Counter(expected), key)
        for digest, name in rows:
            require(sha256(paths[digest[:12]].read_bytes()).hexdigest() == digest, name)

    inputs = read(ROOT / "originals/输入清单.csv")
    hashes = {r["SHA256"] for r in members}
    upstream = listed("3402d780a6a9")
    outer = [(h, n) for h, n in upstream if h not in hashes]
    require(len(upstream) == 11 and len(outer) == 1 and outer ==
            [(r["SHA256"], r["文件名"]) for r in inputs if r["来源号"] == "21"]
            and sum(any(h == row[2] for row in by_no["7"]) for h, _ in upstream) == 4,
            "S-A inputs")
    for h, _ in upstream:
        if h in hashes:
            require(sha256(paths[h[:12]].read_bytes()).hexdigest() == h, h[:12])

    # Compare historical manifests only to historical metadata. The redacted
    # public copy is verified against its separate digest in check_originals.
    for no, key, count, distinct in (("0", "d68805beed0d", 2272, 1063),
                                      ("33", "fa9578aeff33", 571, 571)):
        table = read(paths[key])
        expected = [(n.split("/", 1)[1], size, h) for n, size, h in by_no[no] if h[:12] != key]
        recorded = [(r["相对路径"], r["字节"], r["SHA256"]) for r in table]
        require(no in packages[key] and len(table) == count and len({h for _, _, h in recorded})
                == distinct and Counter(recorded) == Counter(expected), key)
    return packages


def schemas(paths, packages):
    headers = {}
    for key, path in paths.items():
        if path.suffix.lower() == ".csv":
            with path.open(encoding="utf-8-sig", newline="") as stream:
                headers[key] = next(csv.reader(stream), [])
    require(len(headers) == 328, "CSV inventory")
    tables = []
    for series, sizes in zip(SERIES, SIZES, strict=True):
        template, *data = series
        cols = headers[template]
        nearby = {k for k, fields in headers.items() if 2 * len(set(cols) & set(fields)) >= len(cols)}
        require("6" in packages[template] and not read(paths[template]) and nearby == set(series)
                and all(headers[k] == cols for k in nearby), (template, nearby ^ set(series)))
        group = []
        for i, (key, size) in enumerate(zip(data, sizes, strict=True)):
            rows = read(paths[key])
            indexed = {r[cols[0]]: r for r in rows}
            require(len(rows) == len(indexed) == size and packages[key] == ({"3"} if i else {"5"}), key)
            group.append(indexed)
        if len(group) == 4:
            _, combined, left, right = group
            require(not left.keys() & right.keys() and combined == left | right, template)
        tables.append(group)
    return tables


def identifiers(paths, packages, claims):
    pattern = re.compile(r"(?<![A-Z0-9])S\d{2}-B2-P\d{3}-L\d{3}-\d{3}(?!\d)", re.I)
    counts, seen, files = Counter(), set(), []
    for key, path in paths.items():
        if path.suffix.lower() in TEXT:
            counts["text"] += 1
            body = path.read_text(encoding="utf-8-sig")
        elif path.suffix.lower() == ".docx":
            counts["word"] += 1
            body = "\n".join(docx(path))
        else:
            continue
        found = set(pattern.findall(unicodedata.normalize("NFKC", body).upper()))
        if found:
            files.append(key)
            require(packages[key] <= {"3", "5", "6", "7"} and found <= claims, (key, found - claims))
            seen.update(found)
    require(seen == claims and counts == {"text": 894, "word": 7}, "claim IDs")
    print("PASS", len(files), "public files with formatted claim IDs, all in the 614 known IDs.")


def roles_and_issues(paths, tables, index, incoming, outgoing):
    """Compare both directions of the handovers. A local alias names its proposer."""
    matrix = {r["编号"] for r in read(paths["de0fbefae484"])}
    require(matrix == {f"S{n:02}" for n in range(1, 17)}, "S00 responsibility matrix")
    queue = {r["命题ID"]: r for r in read(ROOT / "review/decisions/queue.csv")}
    require(len(queue) == 149, "review queue")
    different = Counter()
    priority, blank = {}, set()
    for i, script in enumerate(("e00c35e8b30a", "8864c6cbbdad")):
        claims, issues, evidence, calcs = (group[i] for group in tables[:4])
        aliases = {r["命题ID"]: k for k, r in issues.items()}
        require(len(aliases) == len(issues) and aliases.keys() ==
                {k for k, r in claims.items() if r["判定等级"] != "P4"}, "04/05 coverage")
        for key, row in claims.items():
            loc, proposed, lead, other = row["定位ID"], key[:3], row["主责"], row["跨专项关联"]
            orig = index[loc]
            around = "|".join(filter(None, (orig["前项"], orig["后项"])))
            require(re.fullmatch(r"S\d{2}-" + re.escape(loc) + r"-\d{3}", key)
                    and {proposed, lead, other} <= matrix and lead != other
                    and (row["章节"], row["小节"], row["上下文ID"]) ==
                    (orig["章节"], orig["小节或标题"], around), key)
            if proposed != lead:
                require(not i and proposed == other, key)
                different[lead, row["判定等级"]] += 1
                if row["判定等级"] == "P1":
                    priority[queue[key]["统一编号"]] = lead
            if key not in aliases:
                require(key not in queue, key)
                continue
            issue, q = issues[aliases[key]], queue[key]
            require(all(issue[col] == row[col] for col in ("定位ID", "PDF页", "原文", "主责"))
                    and issue["等级"] == row["判定等级"] and issue["错误原因"] == row["错误原因或成立理由"]
                    and issue["证据ID"] == row["证据来源ID及位置"]
                    and all(k in evidence for k in issue["证据ID"].split("|"))
                    and (q["原问题ID"], q["定位ID"], q["原等级"], q["主责"]) ==
                    (issue["问题ID"], loc, issue["等级"], lead), key)
            if issue["可替换文字"]:
                require(issue["可替换文字"] == row["修改建议"], key)
            else:
                require(issue["等级"] == "PX" and issue["修改建议"] == row["修改建议"], key)
                blank.add(aliases[key])
        # Same filename in two archives. Never execute the supplied scripts.
        expected = "check.py " + sha256(paths[script].read_bytes()).hexdigest()
        require(all(c["脚本路径及SHA256"] == expected and not c["独立复算人"]
                    for c in calcs.values()), script)
        if not i:
            for entry in incoming:
                k = entry["初审别名"]
                r = claims[k]
                require(entry["提出方"] == k[:3] and entry["主责"] == r["主责"]
                        and {entry["提出方"], entry["协作方"]} == {r["主责"], r["跨专项关联"]}
                        and entry["输入条件"] == r["适用条件"]
                        and entry["关联问题"] == aliases.get(k, ""), k)
        else:
            for entry in outgoing:
                r = claims[entry["命题"]]
                require((entry["提供"], entry["接收"]) == (r["主责"], r["跨专项关联"]), entry["命题"])
    require(different == {("S10", "P4"): 112, ("S14", "P4"): 64, ("S11", "P4"): 22,
                          ("S15", "P4"): 16, ("S01", "P1"): 1, ("S06", "P1"): 1,
                          ("S07", "P1"): 1}
            and priority == {"REV-0141": "S01", "REV-0143": "S06", "REV-0127": "S07"}
            and blank == {"IS03-0025", "IS04-0033"}, "specialist routing")
    print("PASS 217 proposer/lead differences, 149 issue joins, 305 in-package script references.")


def dispatch(paths, tables):
    b, d = tables[0][:2]
    bi, di = tables[1][:2]
    require(not b.keys() & d.keys() and all(r["复核状态"] == "待独立复核" and not r["复核记录ID"]
            for r in (*b.values(), *d.values())) and all(r["复核状态"] == "待独立复核"
            for r in (*bi.values(), *di.values())), "original review state")
    index = {r["定位ID"]: r for r in read(paths["bddb7fee13b6"])}
    require(len(index) == 2318, "S00")
    batches = []
    for i, (batch, person) in enumerate(zip(tables[4], ("待主编指定", "主编另派"), strict=True)):
        expected = {f"SD{n+1}" if i else f"B{n:04d}" for n in range(len(batch))}
        lookup = {row["定位ID"]: k for k, row in batch.items()}
        require(batch.keys() == expected and len(lookup) == len(batch), person)
        for loc, key in lookup.items():
            item, orig = batch[key], index[loc]
            context = "|".join(filter(None, (orig["前项"], orig["后项"])))
            require((item["基线SHA256"], item["PDF页"], item["原文"], item["上下文ID"], item["复核人"])
                    == (BASE, orig["PDF页"], orig["原文合行"], context, person), key)
        batches.append(lookup)
    left, right = batches
    dl = {r["定位ID"] for r in d.values()}
    require(left.keys() == {r["定位ID"] for r in b.values()} and len(dl) == 145
            and right.keys() < dl and sum(r["定位ID"] in right for r in d.values()) == 125
            and len(left.keys() & right.keys()) == 18, "candidate coverage")
    require({loc: (left[loc], right.get(loc, "")) for loc in P1} == P1, "P1 crosswalk")
    incoming, outgoing = (read(paths[k]) for k in ("5ec4ed53bddb", "d76c47f9f904"))
    role = re.compile(r"S(?:0[1-9]|1[0-6])")
    require(Counter(r["初审别名"] for r in incoming) == Counter(b.keys()) and
            all(r["状态"] == "待独立核对" and role.fullmatch(r["协作方"]) for r in incoming), "B transfers")
    require(Counter((r["命题"], r["定位"]) for r in outgoing) ==
            Counter((r["命题ID"], r["定位ID"]) for r in di.values()) and
            all(r["期限"] == "合稿前" and role.fullmatch(r["接收"]) for r in outgoing), "D transfers")
    roles_and_issues(paths, tables, index, incoming, outgoing)
    return b.keys() | d.keys()


def main():
    src = sources()
    paths = {k[2:]: resolve(r) for k, r in src.items()}
    for key, path in paths.items():
        k = "F-" + key
        if path.suffix.lower() in TEXT | {".docx"}:
            require(sha256(path.read_bytes()).hexdigest() == public_digest(k, src[k]["sha256"]), k)
    packages = inventories(paths, read(ROOT / "originals/来源映射.csv"))
    tables = schemas(paths, packages)
    identifiers(paths, packages, dispatch(paths, tables))
    print("PASS 5 manifests, 328 CSV headers, 296 dispatch rows at 278 locations, 508 transfers.",
          "S-C remains unverified.")


if __name__ == "__main__":
    main()
