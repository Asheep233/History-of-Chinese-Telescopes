"""Check proposed excerpts against S00. --show takes one proposal, REV or location ID.

The combined passage preview is transient. No manuscript or decision is written.
"""
import argparse
import csv
import sys
from collections import defaultdict
import re

from review_map import INPUT, OUT, ROOT, check, digest, read, split, uniq


# Additional or shifted targets, each reviewed separately. All other targets
# must match the original assignment exactly. See review/decisions/README.md.
ADJACENT = {
    "REV-0107": {"B2-P015-L007"},
    "REV-0004": {"B2-P029-L005"},
    "REV-0006": {"B2-P040-L006"},
    "REV-0056": {"B2-P096-L010", "B2-P096-L012"},
    "REV-0092": {"B2-P096-L010", "B2-P096-L012"},
    "REV-0133": {"B2-P107-L006"},
}
HISTORY = {"L02", "L07", "M01", "H01", "H02", "SR70", "SR180", "FTX"}
HIST_SIZE = 42
SCI_SIZE = 135


def preview(text, edits, loc, material_width):
    """Apply offsets from the end, checking original ranges and table shapes."""
    right = len(text)
    simulated = text
    for start, end, replacement, key in sorted(edits, reverse=True):
        check(end <= right, (loc, "overlap", key))
        simulated = simulated[:start] + replacement + simulated[end:]
        right = start
    width = text.count("｜")
    if loc == "B2-P131-L009":  # H-FK61 lacks the last field in S00
        check(width + 1 == material_width, loc)
        width = material_width
    parts = simulated.split("↵")
    extra = {"B2-P107-L009": 1, "B2-P133-L003": 3}
    check(len(parts) == 1 + extra.get(loc, 0), (loc, "row count"))
    for part in parts:
        check(part.strip() and part.count("｜") == width, (loc, "columns"))
        check(not re.search("[，。；、][，。；、]", part), (loc, "punctuation"))
    return simulated.replace("↵", "\n")


def dispatches(issues, claims):
    """Strip prior verdicts and suggestions for a new reviewer."""
    keys = {
        "gaps": {r["定位ID"] for r in claims.values() if r["锁定判断"] == "未覆盖"},
        "sample": {r["定位ID"] for r in claims.values() if r["按原表分层"] == "一般样本"},
        "p1": {r["定位ID"] for r in issues.values() if r["原等级"] == "P1"},
    }
    check({k: len(v) for k, v in keys.items()} == {"gaps": 7, "sample": 32, "p1": 6}, "packets")
    return keys


def verify(show=None, packet=None):
    lines = {r["定位ID"]: r["原文合行"] for r in read(INPUT)}
    issues = uniq(read(OUT / "queue.csv"), "统一编号")
    claims = uniq(read(OUT / "claims.csv"), "命题ID")
    manifest = uniq(read(ROOT / "research/cases/sky-sources.csv"), "source_id")
    doc = (OUT / "sources.md").read_text(encoding="utf-8")
    keys = set(re.findall(r"^\| ([A-Z0-9]+) \| ", doc, flags=re.M)) | manifest.keys()
    check(len(lines) == 2318 and len(issues) == 149 and len(claims) == 614, "input sizes")

    edits, coverage, targets = defaultdict(list), defaultdict(set), defaultdict(set)
    track = {}
    used = set()
    for name, prefix, size in [("science", "SC", SCI_SIZE), ("history", "HI", HIST_SIZE)]:
        records = read(OUT / f"{name}-changes.csv")
        check(len(records) == size, name)
        track[name] = {r["拟改定位ID"] for r in records}
        previous = ("", -1)
        for n, r in enumerate(records, 1):
            key = r["建议号"]
            loc = r["拟改定位ID"]
            check(key == f"{prefix}-{n:03d}" and loc in lines, (name, n))
            before, after = r["原文片段"], r["建议片段"]
            check(before and lines[loc].count(before) == 1, (key, "excerpt"))
            check(after.strip() and after != before and r["理由"].strip(), key)
            start = lines[loc].index(before)
            check(previous < (loc, start), (key, "order"))
            previous = (loc, start)
            edits[loc].append((start, start + len(before), after, key))
            check((r["编辑验收"], r["本次写回"], r["正文回归"]) == ("未决", "无", "未做"), key)
            evidence = split(r["补充证据"])
            check(evidence and evidence <= keys, (key, "evidence", evidence - keys))
            refs = split(r["对应任务或编号"])
            check(refs, (key, "reference"))
            originals = set()
            targets[key].add(loc)
            targets[loc].add(loc)
            for ref in refs:
                targets[ref].add(loc)
                if prefix == "HI":
                    check(ref in HISTORY and (ref if ref != "FTX" else "SLIP") in evidence, key)
                elif ref in issues:
                    original = issues[ref]["定位ID"]
                    originals.add(original)
                    if loc != original:
                        check(loc in ADJACENT.get(ref, set()), (key, ref, loc))
                    coverage[ref].add(loc)
                elif ref == "S-A":
                    check("A" in evidence and loc[4:7] in {"073", "131"}, key)
                else:
                    check(ref in claims and loc == claims[ref]["定位ID"], (key, ref))
                    check("GAP" in evidence and claims[ref]["锁定判断"] == "未覆盖", key)
                used.add(ref)
            check(originals == split(r["问题单原定位"]), (key, "original"))
    check(used >= HISTORY and coverage.keys() == issues.keys(), "coverage")
    for ref, issue in issues.items():
        required = set(ADJACENT.get(ref, set()))
        if ref != "REV-0107":  # L006 is a valid calculation. L007 states the inference.
            required.add(issue["定位ID"])
        check(coverage[ref] == required, (ref, required))
    check(sum(x["原等级"] == "P1" for x in issues.values()) == 8, "P1")
    check(len(edits) == 153 and len(track["science"] & track["history"]) == 8, "passages")
    if show:
        check(show in targets, f"unknown ID {show}")
    for loc, group in sorted(edits.items()):
        result = preview(lines[loc], group, loc, lines["B2-P131-L003"].count("｜"))
        if show and loc in targets[show]:
            print(loc, " / ".join(k for _, _, _, k in group))
            print("原段", lines[loc])
            print("同段合看，未验收", result)
    keys = dispatches(issues, claims)
    if packet:
        original = uniq(read(INPUT), "定位ID")
        sys.stdout.reconfigure(encoding="utf-8", newline="")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        fields = ("定位ID", "原文合行", "前项", "后项")
        writer.writerow(fields)
        for loc in sorted(keys[packet], key=lambda s: digest(s.encode())):
            writer.writerow([original[loc][k] for k in fields])
        return
    print(f"PASS {SCI_SIZE} science + {HIST_SIZE} history proposals, 153 S00 locations, "
          "149 REV incl. 8 P1, unique matches, no overlap, no write-back")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--show", help="e.g. REV-0129, SC-085, HI-002 or B2-P095-L002")
    group.add_argument("--packet", choices=("gaps", "sample", "p1"), help="print only S00 inputs as UTF-8 CSV")
    args = parser.parse_args()
    verify(args.show, args.packet)
