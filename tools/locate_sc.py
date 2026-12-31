"""Repeat the local S-C name search. The report makes no claim about private sources."""
import argparse
import csv
from pathlib import Path
import re
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
KEY = re.compile(r"(?<![A-Za-z])S[- _‐—–－]C(?![A-Za-z])", re.IGNORECASE)
ORIGINAL = [
    "aa292bd80f60aaeceb112a9bc558f4104aa011a9",
    "1e1f96c149581aef7ed72c9b5db84e76537a73e5",
    "51f13a5cc3baef673be1fbabe0fba9d7fbdeabfc",
    "fb27a6fe0cf1e85ba4ccb8d3c8ecb5329c05c8e0",
]
WIKI = "bcdde07628ae0a9a3711ee73dd0939ab1a12c493"


LATER = ["9ac9327b38ebd555bbc14b1bf4a7a2203637b105", "fdfb08ff6d777a8d35979279ba11835dc705dfb5"]
RELATED = re.compile(r"(?<![a-z])S[-_.‐—–－\s]+C(?![a-z])|科学审校|原分派|派发单|审校包|授权凭证", re.I)


def related(text):
    return bool(RELATED.search(unicodedata.normalize("NFKC", text)))


def update():
    """Look for dispatch leads added after the original search. Skip archived blobs."""
    def git(*args, data=None):
        return subprocess.check_output(["git", "-c", "core.quotepath=false", *args],
                                       cwd=ROOT, input=data).decode("utf-8")

    refs = LATER + ORIGINAL
    messages = git("log", "--format=%H %B%x00", *refs).split("\0")
    messages = [s.strip() for s in messages if s.strip()]
    names = set(git("log", "--format=", "--name-only", *refs).splitlines()) - {""}
    print("Messages", len(messages), "matches", [s[:9] for s in messages if related(s)])
    print("Distinct paths", len(names), "matches", sum(map(related, names)))
    delta = [*LATER, "--not", *ORIGINAL]
    items = git("rev-list", "--objects", *delta).splitlines()
    paths = {}
    for line in items:
        obj, _, name = line.partition(" ")
        if name and not name.startswith("originals/"):
            paths[obj] = name
    entries = git("cat-file", "--batch-check=%(objectname) %(objecttype)",
                  data=("\n".join(paths) + "\n").encode("ascii")).splitlines()
    blobs = [line.split()[0] for line in entries if line.endswith(" blob")]
    print("New commits", git("rev-list", "--count", *delta).strip(), "new non-archive blobs", len(blobs))
    found = set()
    for obj in blobs:
        text = git("cat-file", "blob", obj)
        for i, line in enumerate(text.splitlines(), 1):
            if related(line):
                found.add(obj)
                print(paths[obj], obj[:9], i)
    print("Matching blobs", len(found))


def hits(text):
    return bool(KEY.search(unicodedata.normalize("NFKC", text)))


def local():
    for file in ["inventory/files.csv", "research/catalog.csv", "research/origins.csv"]:
        with (ROOT / file).open(encoding="utf-8-sig", newline="") as f:
            records = list(csv.DictReader(f))
        matches = [r["file_id"] for r in records if hits(" ".join(r.values()))]
        print(file, "rows", len(records), "keys", len({r["file_id"] for r in records}), "matches", matches)
        if file == "research/catalog.csv":
            public = {r["public_path"] for r in records if r["public_path"]}
    for name, paths in [("catalog texts", [ROOT / p for p in public]),
                        ("handover", list((ROOT / "research/handover").glob("record-*.txt")))]:
        found = []
        for p in sorted(paths):
            for num, line in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
                if hits(line):
                    found.append(f"{p.name}:{num}")
        print(name, len(paths), "matching lines", len(found), found)


def history(prefix, refs):
    """Read reachable objects only. Missing commits are reported by git, never fetched here."""
    listing = subprocess.check_output(prefix + ["rev-list", "--objects", *refs], cwd=ROOT)
    items = listing.decode("utf8").splitlines()
    commits = blobs = mentions = 0
    names = set()
    with subprocess.Popen(prefix + ["cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, cwd=ROOT) as proc:
        for line in items:
            key, _, name = line.partition(" ")
            proc.stdin.write(key.encode("ascii") + b"\n")
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if len(header) != 3:
                raise RuntimeError(f"Unreadable object {key}")
            size = int(header[2])
            raw = proc.stdout.read(size)
            if len(raw) != size or proc.stdout.read(1) != b"\n":
                raise RuntimeError(f"Incomplete object {key}")
            if header[1] == b"commit":
                commits += 1
            if header[1] != b"blob":
                continue
            blobs += 1
            if hits(raw.decode("utf-8-sig", "replace")):
                mentions += 1
                names.add(name)
        proc.stdin.close()
    if proc.returncode:
        raise RuntimeError("git cat-file failed")
    print("commits", commits, "blobs", blobs, "matching blobs", mentions, "paths", sorted(names))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", action="store_true", help="requires the original main and PR 7–9 heads")
    parser.add_argument("--wiki", type=Path, help="path to a local bare clone of the public project Wiki")
    parser.add_argument("--update", action="store_true", help="check later upstream messages and records up to 9ac9327")
    args = parser.parse_args()
    local()
    if args.update:
        update()
    if args.history:
        history(["git"], ORIGINAL)
    if args.wiki:
        history(["git", "--git-dir=" + str(args.wiki.resolve())], [WIKI])
