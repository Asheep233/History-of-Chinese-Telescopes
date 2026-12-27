"""Join original science rows, two independent readings and decision candidates.

Standard library. Default is read-only. --write rebuilds only the four views.
No manuscript, original assessment, approval, or frozen record is rewritten.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCI = ROOT / "research/science"
REVIEW = ROOT / "review"
IND = REVIEW / "independent"
OUT = REVIEW / "decisions"
BLOCKS = {
    "B": ("49ffedfd07ae", "ad793676b02d", "b6c5c7ed4bbd", "b1f46bf27311", 403),
    "D": ("8c003bf338dc", "96c12cf17614", "24cda2b3acad", "987132147c6c", 211),
}
# Digests of the freeze notes, which in turn bind the independent data, code and packets.
LOCKS = {
    "B": ("9d833dc6ef1572ba27dcfe216a080e2140b13cbee94146413791ed3b3e86ef6d",
          "4a52c6db3609d8cb05d0b6778a30920b39c35c697d384f2c5102f4fad9c1f6f6"),
    "D": ("42fdf21299434a7d5efbef242a4a68cf0fd1efbf4a002163bf983af7bdcd85e0",
          "aff8399fc7b254d95ba3a3b5ed10fc493397e6aad4101a2da0244afbbfaa9077"),
}
SCRIPTS = {"B": ("recompute_b.py", "verify_b_extra.py"),
           "D": ("recompute_d.py", "recompute_d_extra.py")}
INPUT = SCI / "F-bddb7fee13b6.csv"
PREFIXES = {
    "A-review.md": ("<!-- A-INDEPENDENT-END -->",
                    "d8d2583b1358cdacd1c71ef90fdfbbc9c4aab6a60b32090893db56657830f010"),
    "T-review.md": ("<!-- END-OF-INDEPENDENT-CALCULATION -->",
                    "b8f2c3fae67b6988c86ac638721590b55d2e65d0608dd6edfc1344eb71d18089"),
    "SkyRover.md": ("<!-- initial-reading-end -->",
                    "9841361f58e386dc0ec3982d95e0f75a3411fd28175eca2bc2926f705cbb6427"),
}


def check(test, context):
    if not test:
        raise ValueError(context)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        result = list(csv.DictReader(f))
    check(all(None not in x and None not in x.values() for x in result), path.name)
    return result


def source(short):
    return read(SCI / f"F-{short}.csv")


def uniq(rows, field):
    result = {x[field]: x for x in rows}
    check(len(result) == len(rows) and "" not in result, f"duplicate/empty {field}")
    return result


def split(value):
    if not value:
        return set()
    ids = value.split("|")
    check(len(ids) == len(set(ids)) and "" not in ids, value)
    return set(ids)


def digest(data):
    return sha256(data).hexdigest()


def link_check(claims, records, left, right):
    refs = uniq(records, right)
    forward = {(key, r) for key, row in claims.items() for r in split(row[left])}
    reverse = {(c, key) for key, row in refs.items() for c in split(row["命题ID"])}
    check(forward == reverse, f"{left} asymmetry {sorted(forward ^ reverse)[:3]}")
    return refs


def packet(ids, loc, extra):
    buffer = StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(["定位ID", "原文", "前项", "后项"])
    for key in sorted(ids, key=(lambda s: digest(s.encode())) if extra else None):
        x = loc[key]
        writer.writerow([key, x["原文合行"], x["前项"], x["后项"]])
    return digest(buffer.getvalue().encode())


def freezes(group, loc):
    first, all_ids = set(), {}
    for n, suffix in enumerate(("blind", "extra")):
        file = IND / f"{group}-{suffix}.csv"
        note = IND / (group + ("-extra" if n else "") + "-lock.md")
        check(digest(note.read_bytes()) == LOCKS[group][n], note.name)
        record = note.read_text(encoding="utf-8")
        for path in [file, ROOT / "tools" / SCRIPTS[group][n], INPUT]:
            check(digest(path.read_bytes()) in record, f"{note.name}: {path.name}")
        rows = read(file)
        ids = uniq(rows, next(iter(rows[0])))
        places = {x["定位ID"] for x in rows}
        check(not (set(ids) & set(all_ids) or first & places), "repeated independent IDs")
        check(packet(places, loc, n) in record, f"packet {group} {n}")
        if not n:
            first = places
        all_ids.update(ids)
    return first, all_ids


def other_freezes():
    for name, (end, expected) in PREFIXES.items():
        data = (IND / name).read_bytes()
        marker = end.encode()
        check(data.count(marker) == 1, name)
        prefix = data.partition(marker)[0]
        if name == "SkyRover.md":
            prefix = prefix.rstrip()+b"\n"
        else:
            prefix += marker+b"\n"
        check(digest(prefix) == expected, f"independent portion of {name}")
    check(digest((ROOT / "tools/verify_a_independent.py").read_bytes()) in
          (IND / "A-review.md").read_text(encoding="utf-8"), "A reviewer script")


def grouped_review(group, loc, frozen):
    a, e, c, l, n = BLOCKS[group]
    claims = uniq(source(a), "唯一编号")
    check(len(claims) == n, group)
    evidence = link_check(claims, source(e), "证据来源ID及位置", "证据ID")
    link_check(claims, source(c), "计算ID", "计算ID")
    status = uniq(source(l), "定位ID")
    check(set(status) == set(loc), f"{group} S00")
    comments = uniq(read(IND / f"{group}-claims.csv"), "唯一编号")
    check(set(claims) == set(comments), f"{group} claims")
    first, ids = frozen[group]
    all_reviews = {k: v for _, records in frozen.values() for k, v in records.items()}
    by_loc = defaultdict(set)
    for k, x in claims.items():
        p, y = x["定位ID"], comments[k]
        by_loc[p].add(k)
        check(y["定位ID"] == p and x["PDF页"] == loc[p]["PDF页"]
              and x["原文"] == loc[p]["原文合行"], k)
        check(all(x[s].strip() for s in ("适用条件", "科学命题", "初审人", "判定等级",
                                      "证据性质", "错误原因或成立理由", "证据来源ID及位置")), k)
        check(y["独立意见"] in {"同意", "保留", "退回"} and y["依据"] and y["证据或缺口"], k)
        if y["复核编号"] != "未覆盖":
            links = split(y["复核编号"])
            check(links & ids.keys() and all(all_reviews[z]["定位ID"] == p for z in links), k)
        else:
            check(y["独立意见"] != "同意", k)
        y["批次"] = group + ("首轮" if p in first else "追加")
        y["证据阅读"] = "|".join(sorted({evidence[z]["阅读状态"] for z in split(x["证据来源ID及位置"])}))
    check({z["定位ID"] for z in ids.values()} == set(by_loc), f"{group} locations")
    for p, x in status.items():
        check(split(x["命题ID列表"]) == by_loc.get(p, set()), p)
        check(x["页"] == loc[p]["PDF页"] and x["类型"] == loc[p]["类型"], p)
    comp = uniq(read(IND / f"{group}-comparison.csv"), "统一编号")
    for k, x in comp.items():
        keys = split(x["试做命题ID" if group == "B" else "盲审编号"])
        check(keys and all(ids[z]["定位ID"] == x["定位ID"] for z in keys), k)
        x["组别"] = group
    return claims, comments, comp, status


def selection(claims):
    base, = [x["SHA256"] for x in source("b25e3073b1b5") if x["用途"] == "唯一审校底本"]
    check(base.startswith("0a02dc5d524e"), "baseline")
    groups = defaultdict(list)
    ranks = {}
    for key, row in claims.items():
        if row["重大标记"] == "是":
            ranks[key] = ("重大", "")
        else:
            check(row["重大标记"] == "否", key)
            groups[row["主责"], row["判定等级"]].append(key)
    for ids in groups.values():
        limit = (len(ids)+9)//10
        for rank, key in enumerate(sorted(ids, key=lambda k: digest((base+k).encode())), 1):
            ranks[key] = ("一般样本" if rank <= limit else "一般其余", f"{rank}/{len(ids)}")
    return ranks


def claim_view(claims, comments, register):
    ranks = selection(claims)
    refs = {x["命题ID"]: k for k, x in register.items()}
    check(set(refs) == {k for k, x in claims.items() if x["判定等级"] != "P4"}, "non-P4 claims")
    table = [["命题ID", "定位ID", "组及批次", "原主责", "原等级", "按原表分层", "层内次序",
              "问题号", "独立意见", "锁定判断", "原证据阅读", "原证据性质", "原计算ID", "原前提ID"]]
    for key, x in claims.items():
        check(split(x["前提命题ID"]) <= claims.keys(), key)
        r = comments[key]
        table.append([key, x["定位ID"], r["批次"], x["主责"], x["判定等级"], *ranks[key],
                      refs.get(key, ""), r["独立意见"], r["复核编号"], r["证据阅读"], x["证据性质"],
                      x["计算ID"], x["前提命题ID"]])
    return table


def proposal(i, x):
    # The proposal is separate from the grade, acceptance and actual manuscript.
    if i in {4, 17, 63, 71, 76, 78, 80, 83, 88, 94, 99, 100, 104, 124, 125, 135}:
        return "补证改写"
    if i in {10, 29, 49, 101, 128}:
        return "删去越界推论"
    if i in {2, 5, 11, 12, 51, 87, 90}:
        return "保留可证部分"
    if x["等级"] == "PX":
        return "待核"
    if i in {7, 13, 20, 22, 24, 28, 38, 41, 52, 53, 57, 66, 74, 89, 97, 109, 117,
             120, 126, 127, 129, 133, 134, 140, 141, 142, 143, 144, 147, 148}:
        return "改写"
    return "限定条件"


def issue_view(reg, claims, comments, opinions, loc):
    check(set(reg) == set(opinions) == {f"REV-{i:04}" for i in range(1, 150)}, "issue IDs")
    by_location = defaultdict(list)
    for key, x in reg.items():
        by_location[x["定位ID"]].append(key)
    table = [["统一编号", "原问题ID", "命题ID", "定位ID", "同段其他编号", "原等级", "主责",
              "问题复核组", "问题意见", "命题意见", "命题复核编号", "协调建议", "问题复核理由",
              "复核者建议", "原证据ID", "联动位置", "专业裁定", "编辑验收", "本次写回", "正文回归"]]
    for key, x in reg.items():
        k, p = x["命题ID"], x["定位ID"]
        c, m, y = claims[k], opinions[key], comments[k]
        check(x["原文"] == x["底本定位文字"] == loc[p]["原文合行"] == c["原文"], key)
        check(x["等级"] == c["判定等级"] and x["证据ID"] == c["证据来源ID及位置"], key)
        check(x["主责"] == c["主责"] and c["定位ID"] == p, key)
        for name, alt in (("定位ID", ""), ("主责", ""), ("问题ID", "原问题ID"),
                          ("命题ID", "原命题ID"), ("等级", "初审等级"),
                          ("证据ID", "初审证据ID")):
            column = ("原"+name if alt and m["组别"] == "D" else
                      alt if alt.startswith("初审") else name)
            check(x[name] == m[column], f"{key} {name}")
        check(m["独立意见"] in {"同意", "保留", "退回"} and m["依据"] and m["处置建议"], key)
        related = "|".join(z for z in by_location[p] if z != key)
        table.append([key, x["问题ID"], k, p, related, x["等级"], x["主责"], m["组别"],
                      m["独立意见"], y["独立意见"], y["复核编号"], proposal(int(key[-4:]), x),
                      m["依据"], m["处置建议"], x["证据ID"], x["联动位置"], "待派", "未决", "无", "未做"])
    return table


def location_view(loc, b, d, reg, comments):
    def count(ids):
        return len(ids.split("|")) if ids else 0

    def group_flag(row):
        return row["筛查状态"] == "已拆" and bool(row["命题ID列表"])

    issues = defaultdict(list)
    for key, row in reg.items():
        issues[row["定位ID"]].append(key)
    uncovered = {x["定位ID"] for x in comments.values() if x["复核编号"] == "未覆盖"}
    places = [["定位ID", "章序", "类型", "图号", "B原筛查", "D原筛查", "B命题数", "D命题数",
               "统一编号", "后续检查"]]
    detail = {}
    numbers = {}
    for key, x in loc.items():
        chapter = x["章节"]
        no = numbers.setdefault(chapter, f"C{len(numbers)+1:02}")
        block = detail.setdefault(chapter, Counter())
        block["定位"] += 1
        nb, nd = (count(z[key]["命题ID列表"]) for z in (b, d))
        block["B有项"] += int(nb > 0)
        block["D有项"] += int(nd > 0)
        block["并集"] += int(nb+nd > 0)
        block["两组均无项"] += int(nb+nd == 0)
        block["B已拆"] += int(group_flag(b[key]))
        block["D已拆"] += int(group_flag(d[key]))
        block["问题"] += len(issues[key])
        todo = []
        if not nb and not nd:
            todo.append("待辨范围")
        if x["类型"] == "表行":
            block["表行"] += 1
            block["无项表行"] += int(nb+nd == 0)
            if not nb and not nd:
                todo.append("逐格")
        if x["类型"] in {"图注", "图内文字", "图源"}:
            block["图相关"] += 1
            todo.append("核原页图面")
        if key in uncovered:
            todo.append("补独立判断")
        if issues[key]:
            todo.append("待审定")
        places.append([key, no, x["类型"], x["图号"], b[key]["筛查状态"], d[key]["筛查状态"],
                       nb, nd, "|".join(issues[key]), "|".join(todo) or "核同段漏项"])
    fields = ["定位", "B已拆", "D已拆", "B有项", "D有项", "并集", "两组均无项", "表行", "无项表行",
              "图相关", "问题"]
    summary = [["章序", "S00章节", *fields]]
    for title, counts in detail.items():
        summary.append([numbers[title], title, *(counts[k] for k in fields)])
    return places, summary


def build():
    other_freezes()
    loc = uniq(read(INPUT), "定位ID")
    check(len(loc) == 2318, "S00")
    reg = uniq(read(REVIEW / "issue-register/scientific-issues.csv"), "统一编号")
    claims, comments, opinions, logs = {}, {}, {}, {}
    frozen = {group: freezes(group, loc) for group in "BD"}
    for group in "BD":
        a, c, o, logs[group] = grouped_review(group, loc, frozen)
        check(not (claims.keys() & a.keys() or opinions.keys() & o.keys()), group)
        claims.update(a)
        comments.update(c)
        opinions.update(o)
    places, chapters = location_view(loc, logs["B"], logs["D"], reg, comments)
    return {"claims.csv": claim_view(claims, comments, reg),
            "queue.csv": issue_view(reg, claims, comments, opinions, loc),
            "locations.csv": places, "chapters.csv": chapters}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = build()
    if args.write:
        OUT.mkdir(exist_ok=True)
    for name, records in data.items():
        stream = StringIO(newline="")
        csv.writer(stream, lineterminator="\n").writerows(records)
        file = OUT / name
        if args.write:
            file.write_bytes(stream.getvalue().encode())
        check(file.read_text(encoding="utf-8") == stream.getvalue(), f"stale {name}")
    print("PASS 4 dispatches, 4 review locks, 3 prefix checks, 614 claims, 149 issues, 2318 locations")


if __name__ == "__main__":
    main()
