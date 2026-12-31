"""Views for BASE-03/04/05. Join existing records without rerunning optical models."""
import argparse
from collections import Counter
import csv
from io import StringIO
from collections import defaultdict
from check_bibliography import ROOT, read, require
from check_passages import IND, DEC, reviews
from review_map import BLOCKS, source, uniq

CAL = ROOT / "review/calculations"
FILES = {"a": "a-scope.csv", "bd": "bd-scope.csv", "gaps": "evidence-gaps.csv",
         "cross": "cross-review.csv"}


def scope():
    out = [["核对号", "原表", "数据行含表头", "定位ID", "对象", "字段", "复算值或系数值",
            "独立数值复核", "可用范围", "未决与禁用", "对读键"]]
    cells = read(CAL / "A-cells.csv")
    spectrum = read(CAL / "A-spectrum.csv")
    primary = {(x["object"], x["field"]): x for x in cells[18:30]}
    mapping = {x["object"]: x["draft_locs"] for x in cells[10:18]}
    require(len(cells) == 142 and len(spectrum) == 21, "source sizes")
    tests = {}
    for i, r in enumerate(spectrum, 1):
        key = r["material"], r["field"]
        require(r["within_printed_precision"] == "yes" and key not in tests, key)
        tests[key] = f"SP-{i:02d}"
    rounded = []
    for i, r in enumerate(cells, 1):
        key = r["id"]
        require(key == f"CAL-A-{i:03}", key)
        obj, field = r["object"], r["field"]
        if i <= 10:
            limit = "同温、空气、无穷远，紧贴薄片，假想负片"
            pending = "非整镜处方。区分 g−F 和绿色焦点，注明 d 线基准"
            ref = "CAL-AI-01"
        elif i <= 18:
            limit = "以目录 nd 和 Vd 反推主色散，查表内自洽"
            pending = "同一目录内反算不独立测量材料"
            ref = "CAL-AI-02"
        elif i <= 30:
            gap = r["interpretation"].startswith("先舍入")
            if gap:
                rounded.append(i)
            limit = "显示 n 转算，" + ("超原末位半单位" if gap else "在原印精度内")
            pending = ("五位转录只作近似，另对俄标、专利及定义" if obj == "OK-4"
                       else "原列值取系数途径核对，不以先舍入差值主张测量异常")
            ref = tests.get((obj, field), "CAL-AI-02")
        else:
            limit = ("几何角点像高，16 款共用同一幅面定义" if "像高" in field else
                     "名义焦距及给定幅面、像元下的几何值")
            pending = "不认定实际照度、畸变、产品版本或后工作距离"
            ref = "CAL-AI-03"
        out.append([key, "A-cells", i + 1, r["draft_locs"], obj, field, r["recomputed"],
                    "同意复现", limit, pending, ref])
    require(rounded == [19, 20, 23, 24, 25, 27], "precision cases")
    for i, r in enumerate(spectrum, 1):
        obj, field = r["material"], r["field"]
        other = primary.get((obj, field))
        out.append([tests[obj, field], "A-spectrum", i + 1, mapping[obj], obj, field,
                    r["from_coefficients"], "同意复现", r["source"] + " 色散系数，原印精度内",
                    "限所用常温色散式和波长，不确认全部温度项或实物批次",
                    other["id"] if other else "CAL-AI-02"])
    require(sum(r[-1].startswith("CAL-A-") for r in out) == 9, "linked derivatives")
    return out


def joins():
    records = reviews(check=True)
    claims = uniq(read(DEC / "claims.csv"), "命题ID")
    issues = uniq(read(DEC / "queue.csv"), "统一编号")
    detail = [["组", "命题ID", "定位ID", "初次命题意见", "原证据编号", "证据待核编号",
               "原表性质含EX", "仅摘要或未读", "问题号", "初次问题意见", "逐段问题意见",
               "首轮或补读", "原分层", "命题判据索引", "逐段核对锚点", "保留或退回要点", "问题复核组"]]
    ledger = [["组", "原证据编号", "性质", "阅读状态", "限制", "命题数", "涉及命题",
               "问题号", "定位ID", "原表适用边界"]]
    check = Counter()
    raised = {g: uniq(read(IND / f"{g}-comparison.csv"), "统一编号") for g in "BD"}
    for g, (c, e, _, _, n) in BLOCKS.items():
        original = uniq(source(c), "唯一编号")
        sources = uniq(source(e), "证据ID")
        individual = read(IND / f"{g}-claims.csv")
        require(len(individual) == len(original) == n, g)
        lines = {x["唯一编号"]: i for i, x in enumerate(individual, 2)}
        flags = set()
        for kid, row in sources.items():
            reasons = []
            if row["阅读状态"] in ("仅摘要", "未读"):
                reasons.append(row["阅读状态"])
            if row["证据性质"] == "EX":
                reasons.append("原证据EX待补")
            if row["证据性质"] == "E5":
                reasons.append("E5限定样本或陈述")
            ids = row["命题ID"].split("|")
            require(all(k in original for k in ids), kid)
            if reasons:
                flags.add(kid)
                revs = sorted({claims[k]["问题号"] for k in ids} - {""})
                locs = sorted({claims[k]["定位ID"] for k in ids})
                ledger.append([g, kid, row["证据性质"], row["阅读状态"], "、".join(reasons),
                               len(ids), "|".join(ids), "|".join(revs), "|".join(locs), row["适用边界"]])
        for r in individual:
            k = r["唯一编号"]
            rec, item = claims[k], original[k]
            loc, rev = r["定位ID"], rec["问题号"]
            require(rec["组及批次"].startswith(g) and item["定位ID"] == rec["定位ID"] == loc, k)
            require(rec["独立意见"] == r["独立意见"] and r["依据"], k)
            check["claim", g, r["独立意见"]] += 1
            evid = item["证据来源ID及位置"].split("|")
            require(all(k in sources[key]["命题ID"].split("|") for key in evid), k)
            todo = sorted(flags.intersection(evid))
            old, new, why = "", "", []
            if r["独立意见"] != "同意":
                why.append("命题 " + r["依据"])
            if rev:
                q = issues[rev]
                old = raised[q["问题复核组"]][rev]["独立意见"]
                require(old == q["问题意见"] and q["命题ID"] == k and q["定位ID"] == loc, rev)
                new = records[loc][3][rev]
                check["issue", q["问题复核组"], old] += 1
                if old != "同意":
                    why.append("问题 " + q["问题复核理由"])
            detail.append([g, k, loc, r["独立意见"], "|".join(evid), "|".join(todo),
                           "是" if "EX" in rec["原证据性质"].split("|") else "",
                           "|".join(key for key in evid if sources[key]["阅读状态"] in ("未读", "仅摘要")),
                           rev, old, new, rec["组及批次"], rec["按原表分层"], f"{g}-claims.csv#{lines[k]}",
                           loc.lower() if loc in records else "", " / ".join(why), issues[rev]["问题复核组"] if rev else ""])
    counts = []
    for level in ("claim", "issue"):
        for group in "BD":
            counts.append(tuple(check[level, group, status] for status in ("同意", "保留", "退回")))
    require(counts == [(292, 109, 2), (154, 55, 2), (24, 18, 0), (57, 43, 7)], counts)
    require(len(detail) == 615 and {r[1] for r in detail[1:]} == claims.keys(), "claims")
    require({r[8] for r in detail[1:]} - {""} == issues.keys(), "issues")
    return detail, ledger


def overlaps(a, bd, notes):
    header = ["定位ID", "组", "A复算键", "B命题及意见", "D命题及意见", "REV初次与逐段",
              "证据待核编号", "交叉复核提示", "S-C", "专业审定"]
    out = [header]
    groups = defaultdict(lambda: defaultdict(list))
    current = reviews(check=True)
    for row in a[1:]:
        for loc in row[3].split("|"):
            groups[loc]["A"].append(row)
    for row in bd[1:]:
        groups[row[2]][row[0]].append(row)
    for loc, fields in sorted(groups.items()):
        if len(fields) < 2:
            continue
        tag = "".join(sorted(fields))
        def judgments(group):
            return "|".join(r[1] + " " + r[3] for r in fields.get(group, []))
        both = fields["B"] + fields.get("D", [])
        revs = [r[8] + " " + r[9] + "→" + r[10] for r in both if r[8]]
        if revs:
            require(loc in current, loc)
        flagged = {k for r in both for k in r[5].split("|") if k}
        note = notes.get(loc)
        if tag == "AB":
            require(len(fields["A"]) == 5, loc)
            note = fields["A"][0][4] + "。四项几何视场与一项角采样同意复现，保留型号限定，" \
                   "不外推有效像圈或实测分辨率。"
        require(note and len(note) >= 18, loc)
        out.append([loc, tag, "|".join(r[0] for r in fields.get("A", [])),
                    judgments("B"), judgments("D"), "|".join(revs), "|".join(sorted(flagged)),
                    note, "分派未定位", "待审"])
    require(Counter(r[1] for r in out[1:]) == {"AB": 16, "BD": 55, "ABD": 1}, "overlap")
    return out


def encode(rows):
    buf = StringIO(newline="")
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue()


def main(view):
    a = scope()
    bd, gaps = joins()
    # Manual reading notes belong to the submitted record. Other columns
    # are projections and can be regenerated without touching the source.
    notes = {r["定位ID"]: r["交叉复核提示"] for r in read(DEC / FILES["cross"])}
    data = {"a": a, "bd": bd, "gaps": gaps, "cross": overlaps(a, bd, notes)}
    if view:
        print(encode(data[view]), end="")
        return
    for key, table in data.items():
        path = DEC / FILES[key]
        require(encode(table) == path.read_text(encoding="utf-8"), path)
    require(sum(r[9] != r[10] for r in bd[1:]) == 67, "issue dispositions")
    require(len(gaps) == 23, "original evidence flags")
    print("PASS 142 + 21 A values, 614 claims, 149 issue readings, 22 evidence flags and 72 overlaps.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", choices=FILES, help="print a single view to stdout")
    main(parser.parse_args().emit)
