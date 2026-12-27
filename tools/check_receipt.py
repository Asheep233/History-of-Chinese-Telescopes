"""Exercise local receipt checks with four re-packed public sets and small in-memory controls."""
import csv
from io import BytesIO, StringIO
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from check_originals import REDACTED, require, resolve, sources
from inspect_review import KINDS, inspect, inventory


def pack(items):
    data = BytesIO()
    with ZipFile(data, "w", ZIP_DEFLATED) as z:
        for path, payload in items:
            z.writestr(path, payload)
    return data.getvalue()


def table(fields, *rows):
    data = StringIO(newline="")
    out = csv.writer(data)
    out.writerow(fields)
    out.writerows(rows)
    return data.getvalue().encode("utf-8-sig")


def originals(ref, src):
    packages = ref[-1]
    expected = {"3": [211, 105, 48, 103, 65, 0], "5": [403, 44, 403, 202, 231, 0]}
    for no, length in (("3", 31), ("5", 23), ("6", 23), ("7", 9)):
        items = [(name, resolve(src["F-" + digest[:12]]).read_bytes())
                 for name, digest in packages[no].elements()]
        result = inspect(pack(items), ref)
        require(result["files"] == length == result["counts"]["registered"] and not result["same_zip"]
                and result["same_paths_and_bytes"] == result["same_bytes_with_multiplicity"] == [no]
                and not result["marker_candidates"], no)
        flags = {k: len(v) for k, v in result["inspect_locally"].items()}
        if no in expected:
            require(result["distinct_ids"] == {kind: {"same": n} for kind, n
                    in zip(KINDS, expected[no], strict=True) if n}
                    and result["counts"]["manifest_matches"] == length - 1
                    and flags == ({"repeated_rows": 467} if no == "3" else {}), no)
        elif no == "6":
            require(result["counts"]["s00_pdf"] == result["counts"]["s00_reference"] == 1
                    and len(result["tables"]) == 6 and not result["distinct_ids"] and not flags, no)
        else:
            require(flags == {"manifest_other_path": 4, "manifest_registered_elsewhere": 6,
                              "manifest_registered_input": 1}, no)
        if no == "5":
            renamed = [(f"{i}.dat", b) for i, (_, b) in enumerate(items)]
            other = inspect(pack(renamed), ref)
            require(other["same_paths_and_bytes"] == [] and other["same_bytes_with_multiplicity"] == [no]
                    and other["distinct_ids"] == result["distinct_ids"]
                    and len(other["inspect_locally"]["script_other_path"]) == 202, "renamed")
            plus = inspect(pack(renamed + [("copy", renamed[0][1])]), ref)
            require(not plus["same_bytes_with_multiplicity"], "extra copy")


def controls(ref, src):
    templates, known = ref[:2]
    cols = templates["04"]
    base = list(next(iter(known["04"].values())))
    revised = list(base)
    revised[cols.index("原文")] = "test-private-passage"
    revised[cols.index("前提命题ID")] = "test-private-key"
    dispatch = list(next(iter(known["dispatch"].values())))
    dispatch[templates["dispatch"].index("基线SHA256")] = "0" * 64
    version = table(templates["versions"], ("test-private-version", "0", "0"*64, "唯一审校底本"))
    probe = [
        ("test-private-file", table(cols[::-1], revised[::-1], base[::-1])),
        ("test-private-note", "S－C test-private-note"),
        ("template", table(cols[:-1])),
        ("renamed", table(templates["dispatch"], dispatch)),
        ("versions", version),
        ("SHA256SUMS.txt", "0"*64 + "  renamed\n" + "1"*64 + "  unavailable\n"),
        ("redacted", resolve(src[REDACTED]).read_bytes()),
    ]
    report = inspect(pack(probe), ref)
    flags = report["inspect_locally"]
    require("test-private" not in json.dumps(report) and base[0] not in json.dumps(report)
            and report["marker_candidates"] == [[2, "text"]] and report["counts"]["redacted_copy"] == 1
            and flags["conflicting_rows"] == [((1, 2), (1, 3))]
            and flags["changed_known_id"] == [(1, 2), (4, 2)] and flags["other_baseline"] == [(5, 2), (4, 2)]
            and flags["location_or_text"] == flags["outside_04"] == flags["outside_06"] == [(1, 2)]
            and flags["partial_04"] == [3] and flags["wrong_digest_at_path"] == [(6, 1)]
            and flags["manifest_external_or_missing"] == [(6, 2)], "changed rows or private report")
    link = ZipInfo("link")
    link.external_attr = 0o120777 << 16
    for group in ([("../up", b"")], [("x", b""), ("X", b"")], [(link, b"target")],
                  [("row", table(cols, base[:-1]))]):
        try:
            inspect(pack(group), ref)
        except ValueError:
            continue
        raise ValueError("unexpected acceptance of malformed package")


def main():
    ref, src = inventory(), sources()
    originals(ref, src)
    controls(ref, src)
    print("PASS 4 public member sets re-packed in memory, changed paths, repeated IDs and negative controls.")


if __name__ == "__main__":
    main()
