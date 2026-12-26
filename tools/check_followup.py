"""Reconcile the second round with the locked CSVs, preserving first-round gaps."""
from hashlib import sha256
import re

from check_bibliography import ROOT, S00, read, require

FOLDER = ROOT / "review/independent"
BASIS = {r["定位ID"] for r in read(S00)}


def fingerprint(path):
    return sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def locked(name):
    note = (FOLDER / (name + "-lock.md")).read_text(encoding="utf-8")
    csv_path = FOLDER / (name + ("-first.csv" if name == "seven" else "-input.csv"))
    for path in (csv_path, S00):
        require(fingerprint(path) in note, path.name)
    if name != "seven":
        code = ROOT / "tools" / ("verify_" + name + ".py")
        require(fingerprint(code) in note, code.name)
    rows = read(csv_path)
    require(all(None not in r and None not in r.values() for r in rows), name)
    return note, rows


def seven():
    _, rows = locked("seven")
    claims = read(ROOT / "review/decisions/claims.csv")
    old = {r["定位ID"]: r["命题ID"] for r in claims if r["锁定判断"] == "未覆盖"}
    require(len(old) == 7 and set(old) == {r["定位ID"] for r in rows}, "gap locations")
    require(len(rows) == len({r["分项键"] for r in rows}) == 49, "gap readings")
    evidence = {}
    for r in rows:
        keys, urls = (r[f].split("|") for f in ("证据键", "公开链接"))
        for k, u in zip(keys, urls, strict=True):
            url = u.strip()
            require(k.strip() and url.startswith(("https://", "http://")) and
                    evidence.setdefault(k.strip(), url) == url, r["分项键"])
    require(len(evidence) == 43, "gap sources")
    result = (FOLDER / "seven-comparison.md").read_text(encoding="utf-8")
    require(all(c in result for c in old.values()), "gap crosswalk")
    require(sum(r["定位ID"] in old for r in claims) == 17, "claims at seven locations")


def other(name):
    note, rows = locked(name)
    if name == "visual":
        anchors = set(re.findall(r"^\|([^|]+)\|[^|]*\|[^|]*\|[^\n]*https?://", note, re.M))
        anchors |= {"DER"} | {f"C{i}" for i in range(1, 13)}
        prefix, size, columns, counts = "VIS-", 204, ["定位ID"], [190]
    else:
        anchors = set(re.findall(r"\[([^\]\n]+)\]\(http", note)) | {"S00"}
        prefix, size, columns, counts = "K", 161, ["正文定位", "附录定位"], [68, 106]
    require({r["复核编号"] for r in rows} == {f"{prefix}{i:03}" for i in range(1, size + 1)}
            and len(rows) == size, name)
    for r in rows:
        require(set(r["证据键"].split("|")) <= anchors, r["复核编号"])
    for col, count in zip(columns, counts, strict=True):
        locs = {k for r in rows for k in r[col].split("|") if k}
        require(locs <= BASIS and len(locs) == count, (name, col))


def main():
    seven()
    other("visual")
    other("catalog")
    require(fingerprint(FOLDER / "prices-first.md") ==
            "beebb4997c9639cf342b73121045964c0bb75bcc8622197d80ec3e341dd338a7", "prices")
    print("PASS 49 gap, 204 visual and 161 catalog records, price reading and locked checksums.")


if __name__ == "__main__":
    main()
