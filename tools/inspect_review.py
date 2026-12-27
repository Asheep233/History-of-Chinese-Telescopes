"""Private, read-only comparison of one review ZIP with the published S00, S-B and S-D data."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path, PurePosixPath
import re
from stat import S_IFDIR, S_IFMT, S_IFREG
import unicodedata
from zipfile import BadZipFile, ZipFile
import zlib

from check_dispatch import SERIES
from check_originals import BASE, HISTORICAL, PUBLIC, ROOT, read, require, resolve, sources
from locate_sc import hits

KINDS = ("04", "05", "06", "calculations", "dispatch", "review_log")
LIMIT = 64 * 1024 * 1024
PATTERN = re.compile(r"([a-fA-F0-9]{64}) [ *](.+)")


def inventory():
    src = sources()
    templates, known = {}, defaultdict(dict)
    for kind, (blank, *keys) in zip(KINDS, SERIES, strict=True):
        header = resolve(src["F-" + blank]).read_text(encoding="utf-8-sig").splitlines()[0]
        cols = next(csv.reader([header]))
        templates[kind] = cols
        for key in keys[:2]:  # S-D combined table, not both slices again.
            for row in read(resolve(src["F-" + key])):
                known[kind][row[cols[0]]] = tuple(row[c] for c in cols)
    templates["versions"] = ["文件", "字节", "SHA256", "用途"]
    loc = {r["定位ID"]: r for r in read(resolve(src["F-bddb7fee13b6"]))}
    outer = read(ROOT / "originals/输入清单.csv")
    records = read(ROOT / "originals/来源映射.csv")
    packs = defaultdict(Counter)
    for row in records:
        packs[row["来源号"]][row["原位置"].split("!/", 1)[-1], row["SHA256"]] += 1
    return templates, known, loc, outer, packs


def path_key(name):
    name = name.replace("\\", "/")
    parts = name.split("/")
    require(not any(part in ("", ".", "..") or ":" in part for part in parts)
            and not any(ord(c) < 32 for c in name), "unsafe path")
    return name


def files(raw):
    # Never extract, import or execute. An ordinal identifies an entry even if its name is private.
    require(0 < len(raw) <= LIMIT, "archive size")
    with ZipFile(BytesIO(raw)) as z:
        items = z.infolist()
        require(0 < len(items) <= 1024 and sum(x.file_size for x in items) <= 2 * LIMIT, "entry limits")
        names = set()
        for i, info in enumerate(items, 1):
            require(info.orig_filename == info.filename and not info.flag_bits & 1
                    and info.compress_type in (0, 8) and info.file_size <= LIMIT, "unsupported member")
            name = path_key(info.filename.removesuffix("/"))
            key = unicodedata.normalize("NFC", name).casefold()
            require(key not in names, "ambiguous member")
            names.add(key)
            mode = S_IFMT(info.external_attr >> 16)
            if info.is_dir():
                require(mode in (0, S_IFDIR) and not info.file_size, "directory")
                continue
            require(mode in (0, S_IFREG), "special file")
            data = z.read(info)
            require(len(data) == info.file_size, "length")
            yield i, name, data


def table(body, templates):
    # Only recognize the complete S00 column set. Reordered columns are matched by name.
    header = body.partition("\n")[0]
    if len(header) > 4096 or "," not in header:
        return None
    cols = next(csv.reader([header]))
    for kind, fields in templates.items():
        if kind == "versions" and set(cols) != set(fields):
            continue
        if len(set(cols) & set(fields)) * 2 < len(fields):
            continue
        if len(cols) != len(fields) or set(cols) != set(fields):
            return "partial_" + kind
        return kind
    return None


def collect(body, kind, ordinal, templates, seen, flags):
    fields = templates[kind]
    reader = csv.DictReader(StringIO(body, newline=""), strict=True)
    require(set(reader.fieldnames or ()) == set(fields) and len(reader.fieldnames) == len(fields), "header")
    local = set()
    for number, row in enumerate(reader, 2):
        require(number <= 25001 and None not in row and None not in row.values(), "malformed row")
        key = row[fields[0]]
        require(bool(key.strip()), "missing ID")
        values = tuple(row[c] for c in fields)
        if key in local:
            flags["repeated_id_in_table"].append((ordinal, number))
        local.add(key)
        bucket = seen[kind]
        if key not in bucket:
            bucket[key] = (values, row, (ordinal, number))
        elif values != bucket[key][0]:
            flags["conflicting_rows"].append((bucket[key][2], (ordinal, number)))
        else:
            flags["repeated_rows"].append((ordinal, number))
    return len(local)


def compare(seen, known, loc, flags, members):
    # Keep only the first occurrence for downstream counts. A conflicting repeat stays flagged.
    summary = {}
    digests = set(members.values())
    for kind in KINDS:
        counts = Counter()
        for key, (value, r, position) in seen[kind].items():
            old = known[kind].get(key)
            status = "unseen" if old is None else "same" if value == old else "changed"
            counts[status] += 1
            if status == "changed":
                flags["changed_known_id"].append(position)
            if kind in ("04", "05", "dispatch"):
                orig = loc.get(r["定位ID"])
                if not orig or (orig["PDF页"], orig["原文合行"]) != (r["PDF页"], r["原文"]):
                    flags["location_or_text"].append(position)
                elif "上下文ID" in r and r["上下文ID"] != "|".join(filter(None, (orig["前项"], orig["后项"]))):
                    flags["different_context"].append(position)
            if kind == "dispatch" and r["基线SHA256"] != BASE:
                flags["other_baseline"].append(position)
            if kind == "calculations":
                script = re.fullmatch(r"(.+) ([a-fA-F0-9]{64})", r["脚本路径及SHA256"])
                if not script:
                    flags["script_not_parsed"].append(position)
                elif script[2].lower() not in digests:
                    flags["script_not_found"].append(position)
                elif members.get(script[1].replace("\\", "/")) != script[2].lower():
                    flags["script_other_path"].append(position)
            if kind == "05" and r["命题ID"] in seen["04"]:
                parent = seen["04"][r["命题ID"]][1]
                if any(r[f] != parent[f] for f in ("主责", "定位ID", "原文", "PDF页")) or r["等级"] != parent["判定等级"]:
                    flags["issue_claim_difference"].append(position)
            for field, target in (("命题ID", "04"), ("前提命题ID", "04"), ("揭盲后命题ID", "04"),
                                  ("证据来源ID及位置", "06"), ("证据ID", "06"), ("计算ID", "calculations"),
                                  ("派发ID", "dispatch"), ("复核记录ID", "review_log")):
                if r.get(field) and any(x not in seen[target] for x in r[field].split("|")):
                    flags["outside_" + target].append(position)
        if counts:
            summary[kind] = dict(counts)
    return summary


def inspect(raw, reference):
    templates, known, loc, outer, packs = reference
    package = sha256(raw).hexdigest()
    registered = {digest for pack in packs.values() for _, digest in pack}
    input_digests = {r["SHA256"] for r in outer}
    totals, manifests = Counter(), []
    seen, flags = defaultdict(dict), defaultdict(list)
    members, tables, markers, unregistered = {}, [], [], []
    for ordinal, name, data in files(raw):
        digest = sha256(data).hexdigest()
        members[name] = digest
        totals["registered" if digest in registered else "redacted_copy" if digest == PUBLIC else "unmatched"] += 1
        if digest not in registered and digest != PUBLIC:
            unregistered.append(ordinal)
        if digest == HISTORICAL:
            flags["restricted_historical_copy"].append(ordinal)
        if digest == BASE:
            totals["s00_pdf"] += 1
        if hits(name):
            markers.append([ordinal, "name"])
        if data.startswith(b"PK\x03\x04"):
            flags["nested_package"].append(ordinal)
        try:
            body = data.decode("utf-8-sig")
        except UnicodeError:
            totals["not_utf8"] += 1
            continue
        if hits(body):
            markers.append([ordinal, "text"])
        kind = table(body, templates)
        if kind in KINDS:
            tables.append([ordinal, kind, collect(body, kind, ordinal, templates, seen, flags)])
        elif kind == "versions":
            for n, row in enumerate(csv.DictReader(StringIO(body, newline=""), strict=True), 2):
                require(None not in row and None not in row.values(), "malformed versions")
                if row["用途"] == "唯一审校底本":
                    if (row["SHA256"], row["字节"]) == (BASE, "12313115"):
                        totals["s00_reference"] += 1
                    else:
                        flags["other_baseline"].append((ordinal, n))
        elif kind:
            flags[kind].append(ordinal)
        elif PurePosixPath(name).name.lower() in ("sha256.txt", "sha256sums.txt"):
            for n, line in enumerate(body.splitlines(), 1):
                if not line:
                    continue
                m = PATTERN.fullmatch(line)
                if m:
                    target = PurePosixPath(name).parent / path_key(m[2].removeprefix("./"))
                    manifests.append((ordinal, n, str(target), m[1].lower()))
                else:
                    flags["unparsed_manifest"].append((ordinal, n))

    require(bool(members), "no files")
    entries = Counter(members.items())
    hashes = Counter(members.values())
    for ordinal, line, target, digest in manifests:
        if target in members:
            if digest != members[target]:
                flags["wrong_digest_at_path"].append((ordinal, line))
            else:
                totals["manifest_matches"] += 1
        elif digest in hashes:
            flags["manifest_other_path"].append((ordinal, line))
        elif digest in registered:
            flags["manifest_registered_elsewhere"].append((ordinal, line))
        elif digest in input_digests:
            flags["manifest_registered_input"].append((ordinal, line))
        else:
            flags["manifest_external_or_missing"].append((ordinal, line))
    same = [r["来源号"] for r in outer if r["SHA256"] == package]
    exact = [no for no, p in packs.items() if entries == p]
    archived = {no: Counter(d for _, d in p.elements()) for no, p in packs.items()}
    renamed = [no for no, p in archived.items() if hashes == p]
    overlap = {no: sum((hashes & archived[no]).values()) for no in ("3", "5", "6", "7")}
    return {"zip_sha256": package, "zip_bytes": len(raw), "files": len(entries), "same_zip": same,
            "same_paths_and_bytes": exact, "same_bytes_with_multiplicity": renamed,
            "shared_files_by_source": overlap,
            "counts": dict(totals), "unregistered": unregistered, "marker_candidates": markers, "tables": tables,
            "distinct_ids": compare(seen, known, loc, flags, members), "inspect_locally": dict(flags),
            "note": "Local comparison only. No assignment, authorship, clearance or approval inferred."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path, help="one local ZIP (kept outside the repository)")
    args = parser.parse_args()
    try:
        require(args.zip.is_file(), "file")
        with args.zip.open("rb") as stream:
            raw = stream.read(LIMIT+1)
        report = inspect(raw, inventory())
    except (OSError, ValueError, RuntimeError, BadZipFile, csv.Error, zlib.error, EOFError):
        # Keep filenames, original text and potentially private identifiers out of the report.
        raise SystemExit("No comparison. Check the ZIP, limits, paths and UTF-8 table structure.") from None
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
