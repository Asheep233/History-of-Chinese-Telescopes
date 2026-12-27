"""Prepare offline S00 reading copies without exposing the coordinator's key."""
import argparse
import csv
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from blind_form import render
from check_dispatch import P1, SERIES
from check_originals import BASE, ROOT, draft, keyed, read, require, resolve, sources

DEC = ROOT / "review/decisions"
FIELDS = ("split", "conclusion", "basis", "calc")
HEADER = "任务 入口 位置 原命题号 原层次".split()


def digest(s):
    return sha256(s.encode("utf-8")).hexdigest()


def compact(data):
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def sample(groups):
    for ids in groups.values():
        yield from sorted(ids, key=lambda k: digest(BASE + k))[:(len(ids) + 9) // 10]


def build():
    src = sources()
    claims = {}
    important, levels = set(), defaultdict(list)
    for key in SERIES[0][1:3]:
        for r in read(resolve(src["F-" + key])):
            k = r["唯一编号"]
            require(k not in claims, k)
            claims[k] = r["定位ID"]
            if r["重大标记"] == "是":
                important.add(k)
            else:
                require(r["重大标记"] == "否", k)
                levels[r["主责"], r["判定等级"]].append(k)
    chosen = set(sample(levels))
    previous = keyed(DEC / "claims.csv", "命题ID")
    require(len(claims) == 614 and len(important) == 350 and len(chosen) == 32 and len(levels) == 11
            and claims == {k: r["定位ID"] for k, r in previous.items()}, "original claim pool")
    require(important == {k for k, r in previous.items() if r["按原表分层"] == "重大"}
            and chosen == {k for k, r in previous.items() if r["按原表分层"] == "一般样本"}, "S00 strata")
    targets = {claims[k] for k in important | chosen}
    require(len(targets) == 181 and P1.keys() <= targets and
            sum(v in targets for v in claims.values()) == 447, "passage coverage")
    index = keyed(resolve(src["F-bddb7fee13b6"]), "定位ID")
    require(len(index) == 2318, "S00 index")
    passages = []
    for loc in sorted(targets):
        item = index[loc]
        passages.append(dict(id=loc, page=int(item["PDF页"]), text=item["原文合行"],
                             before=index[item["前项"]]["原文合行"], after=index[item["后项"]]["原文合行"]))
    require(len({r["page"] for r in passages}) == 62 and all(all(r.values()) for r in passages),
            "S00 contexts")

    # A later provisional screen. Never conflate its exclusions with S-B/D decisions.
    locations = keyed(DEC / "locations.csv", "定位ID")
    screen = keyed("review/screening/index.csv", "定位ID")
    excluded = defaultdict(list)
    for k, r in screen.items():
        if r["处置"] == "无独立命题":
            excluded[locations[k]["章序"]].append(k)
    subset = sorted(sample(excluded))
    require(len(excluded) == 33 and sum(map(len, excluded.values())) == 404 and len(subset) == 55
            and not targets.intersection(subset), "chapter selection")

    def page(k):
        return int(index[k]["PDF页"])

    pages = [dict(id=f"p{p:03}", page=p) for p in sorted(set(map(page, subset)))]
    require(len(pages) == 46, "pages")
    require(len({x["page"] for x in pages} & {x["page"] for x in passages}) == 17, "shared pages")
    left, right = ({v for k, v in claims.items() if k in important | chosen and
                    previous[k]["组及批次"].startswith(g)} for g in "BD")
    require((len(left - right), len(right - left), len(left & right)) == (116, 58, 7), "selection")
    key = [["passages", claims[k], claims[k], k, previous[k]["按原表分层"]]
           for k in sorted(important | chosen, key=lambda k: (claims[k], k))]
    key += [["pages", f"p{page(k):03}", k, "", "暂列无独立命题"] for k in subset]
    return {"passages": passages, "pages": pages}, key


def assignment(mode, items):
    spec = dict(mode=mode, base=BASE, items=items)
    spec["batch"] = digest(compact(spec))
    return spec


def unique(pairs):
    data = dict(pairs)
    require(len(pairs) == len(data), "duplicate key")
    return data


def inspect_return(raw, batches):
    """Verify saved bytes and structure only. Never print the answers or operator."""
    envelope = json.loads(raw, object_pairs_hook=unique)
    require(type(envelope) is dict and set(envelope) == {"record", "sha256"}, "envelope")
    r = envelope["record"]
    require(type(r) is dict and set(r) == {"batch", "base", "code", "saved", "locked", "entries"}
            and digest(compact(r)) == envelope["sha256"], "record checksum")
    require(type(r["batch"]) is str and r["batch"] in batches and r["base"] == BASE, "unknown batch")
    require(type(r["locked"]) is bool and type(r["code"]) is str and type(r["saved"]) is str, "fields")
    datetime.strptime(r["saved"], "%Y-%m-%dT%H:%M:%S.%fZ")
    require(type(r["entries"]) is dict, "entries")
    known = {x["id"] for x in batches[r["batch"]]["items"]}
    require(r["entries"].keys() <= known, "unassigned ID")
    for entry in r["entries"].values():
        require(type(entry) is dict and set(entry) == set(FIELDS) and
                all(type(v) is str for v in entry.values()), "answer fields")
        if r["locked"]:
            require(all(entry[f].strip() for f in FIELDS[:3]), "incomplete answer")
    if r["locked"]:
        require(r["code"].strip() and r["entries"], "missing operator or record")
    return r, envelope["sha256"]


def export(folder, specs, lookup, pdf):
    out = folder.resolve()
    require(out != ROOT and ROOT not in out.parents and not folder.is_symlink()
            and not out.exists(), "choose a new directory outside this repository")
    out.mkdir(parents=True, exist_ok=False)
    with (out / "key.csv").open("x", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([HEADER] + lookup)
    for spec in specs:
        mode = spec["mode"]
        with ZipFile(out / (mode + ".zip"), "x", compression=ZIP_DEFLATED) as z:
            z.writestr("index.html", render(spec).encode("utf-8"))
            z.writestr("draft-2.pdf", pdf)


def check_format(batches):
    """In-memory fixture for the reader format. Never issued to a reviewer."""
    batch, spec = next(iter(batches.items()))
    case = spec["items"][0]["id"]
    entry = dict(split="α", conclusion="test", basis="test", calc="")
    sample = dict(batch=batch, base=BASE, code="test", saved="2000-01-01T00:00:00.000Z",
                  locked=True, entries={case: entry})
    for change in ({}, {"batch": "different"}, {"base": "another"}, {"code": ""},
                   {"entries": {"extra": entry}}, {"entries": {case: dict(entry, basis="")}}):
        record = sample | change
        raw = compact(dict(record=record, sha256=digest(compact(record))))
        if not change:
            require(inspect_return(raw, batches)[0] == record, "reader record")
            raw = raw.replace("α", "β")
        try:
            inspect_return(raw, batches)
        except ValueError:
            continue
        raise ValueError("accepted an inconsistent record")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--out", type=Path, help="new local directory for two ZIPs and a separate key")
    action.add_argument("--check-return", type=Path, help="a local JSON export, never sent anywhere")
    args = parser.parse_args()
    sets, key = build()
    specs = [assignment(mode, items) for mode, items in sets.items()]
    batches = {spec["batch"]: spec for spec in specs}
    check_format(batches)
    pdf = draft().read_bytes()
    for spec in specs:
        html = render(spec)
        block = html.split('id="dataset">', 1)[1].split("</script>", 1)[0]
        require(json.loads(block) == spec and all(r["id"] in html for r in spec["items"]), "data block")
        require(all(t not in html for t in ("REV-", "SC-0", "原等级", "重大标记", "一般样本",
                                             "key.csv", "初审别名", "待主编指定")),
                "unexpected reference to administration data")
        if spec["mode"] == "pages":
            require(all(set(x) == {"id", "page"} for x in spec["items"]) and "B2-P" not in html,
                    "page selection leaked positions")
    if args.out:
        export(args.out, specs, key, pdf)
    if args.check_return:
        report, h = inspect_return(args.check_return.read_text("utf-8-sig"), batches)
        spec = batches[report["batch"]]
        print(spec["mode"], "locked" if report["locked"] else "draft", report["saved"],
              len(report["entries"]), "/", len(spec["items"]), "record SHA256", h)
    print("PASS 382 selected claims at 181 passages. Separate page sample, 55 locations on 46 pages.",
          "No independent decision inferred.")


if __name__ == "__main__":
    main()
