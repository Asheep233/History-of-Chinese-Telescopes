"""Offline handoff audit for the 309 entries in the refractor board.

Use --base with the upstream git history to verify the delta from 9ac9327.
External targets are counted, not fetched. The check grants no approval.
"""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "tasks/BOARD.md"
BASE = "9ac9327b38ebd555bbc14b1bf4a7a2203637b105"
GITHUB = "https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/"
REFERENCES = {
    "CI-01": "actions/runs/51970274641",
    "L02-01": "issues/4#issuecomment-7695969025",
    "L07-01": "issues/5#issuecomment-7723520479",
    "M01-01": "issues/6#issuecomment-7772339188",
}
# Only the status phrases changed. Keep the rest of the two original tasks
# (including the three PR-10 checks and the #11 alternative) under comparison.
STATUS_UPDATES = {
    "BASE-01": (
        "80 对重复文件已在本分支去重，主分支待合并；另有备选方案",
        f"主分支已随 [#12]({GITHUB}pull/12) 去重 80 对文件，无需叠加备选方案",
    ),
    "PR-10": ("等待 BASE-02、PR-09 和最新工作流。", "已合并，待核验收记录。"),
}


def require(ok, context):
    if not ok:
        raise ValueError(context)


def parse(text):
    rows = {}
    for line in text.splitlines():
        if not line.startswith(("- [ ]", "- [x]", "- [X]")):
            continue
        match = re.fullmatch(r"- \[([ xX])\] (\S+)　(.+)", line)
        require(match, line)
        mark, key, details = match.groups()
        require(key not in rows, f"duplicate {key}")
        rows[key] = mark != " ", details
    return rows


@lru_cache(None)
def headings(path):
    # Only the simple ATX headings targeted by task rows, not a Markdown parser.
    return Counter(re.sub(r"[，]", "", h).lower().replace(" ", "-") for h in
                   re.findall(r"^#{1,6} (.+)$", path.read_text("utf-8"), re.M))


@lru_cache(None)
def lines_by_batch(path):
    # csv.reader.line_num counts physical lines even for quoted newlines.
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        require(next(reader)[0] == "批次", path)
        for row in reader:
            start, end = result.get(row[0], (reader.line_num, reader.line_num - 1))
            require(end + 1 == reader.line_num, row[0])
            result[row[0]] = start, reader.line_num
    return result


def check_row(key, details):
    targets = re.findall(r"\]\(([^)]+)\)", details)
    require(targets, f"{key} no record")
    if key in REFERENCES:
        require(GITHUB + REFERENCES[key] in targets, f"{key} delivery")
    local = 0
    anchored = False
    for url in targets:
        if url.startswith(GITHUB):
            continue
        name, _, anchor = url.partition("#")
        path = (BOARD.parent / name).resolve()
        require(path.is_relative_to(ROOT) and path.is_file() and path.stat().st_size,
                (key, url))
        local += 1
        if not anchor:
            continue
        if path.suffix == ".md":
            require(headings(path)[anchor] == 1, (key, anchor))
            if key.startswith("B2-"):
                require(path.name == "second-pass.md" and anchor == key.lower(), key)
            anchored = True
        else:
            expected = "plates.csv" if key.startswith("FIG-") else "batches.csv"
            require(path.name == expected, (key, path))
            first, last = lines_by_batch(path)[key]
            want = f"L{first}" if first == last else f"L{first}-L{last}"
            require(anchor == want, (key, anchor, want))
            anchored = True
    require(local or key in REFERENCES, key)
    if key.startswith(("B2-", "CHECK-", "FIG-")):
        require(anchored, key)
    return local, len(targets) - local


def compare_rows(old, rows):
    require(old.keys() == rows.keys(), old.keys() ^ rows.keys())
    for key, (marked, text) in old.items():
        current, description = rows[key]
        require(not marked or current, f"reopened {key}")
        if key in STATUS_UPDATES:
            previous, updated = STATUS_UPDATES[key]
            require(text.count(previous) == 1, f"unexpected baseline for {key}")
            text = text.replace(previous, updated, 1)
        require(description.startswith(text), f"changed task {key}")


def compare(rows):
    old = parse(subprocess.check_output(["git", "show", f"{BASE}:tasks/BOARD.md"],
                                        cwd=ROOT).decode("utf-8"))
    compare_rows(old, rows)
    before = sum(flag for flag, _ in old.values())
    after = sum(flag for flag, _ in rows.values())
    print(f"PASS {BASE[:7]} retained {before} checked, added {after-before}, total {after}.")


def main(base=False):
    rows = parse(BOARD.read_text("utf-8"))
    require(len(rows) == 309, len(rows))
    paths = external = 0
    remaining = []
    for key, (checked, text) in rows.items():
        local, web = check_row(key, text)
        paths += local
        external += web
        if not checked:
            remaining.append(key)
    if base:
        compare(rows)
    print("Open:", ", ".join(remaining) or "none")
    print(f"PASS {len(rows)} tasks, {len(rows)-len(remaining)} checked, {paths} local links,"
          f" {external} external references (offline).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", action="store_true", help="compare with the pinned upstream board")
    main(parser.parse_args().base)
