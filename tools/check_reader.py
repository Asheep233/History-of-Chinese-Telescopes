"""Join the decision records without writing to the source tree or to the manuscript."""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from check_115 import LOCATIONS as TS, SEE_ALSO
from check_candidates import ADDITIONAL, CORPORATE, assess
from check_claim_notes import followup
from check_paired import HISTORY, OPTS, paired
from check_supplement import CASES, DEC, IND, INDEX, ROOT, SCREEN, Review, read, require, table, tokens
from trial_catalog import BORG, TS70, revise

PDF = ROOT / "originals/draft-2.pdf"
BOOK = ROOT / "research"
PICK = "B2-P080-L010"
PASSES = {"pass1": "第一批", "pass2": "第二批", "base02": "增量复核", "seven": "七项重拆"}


def grouped(rows, field):
    out = defaultdict(list)
    for row in rows:
        for key in tokens(row[field]):
            out[key].append(row)
    return out


def priority(issues):
    """Read the editorial suggestions from their owning table, not a second transcription."""
    out = {}
    for line in (DEC / "remaining.md").read_text(encoding="utf8").splitlines():
        match = re.search(r"\(second-pass.md#(b2-p\d{3}-l\d{3})\)", line)
        if not match or not line.startswith("| ["):
            continue
        loc = match[1].upper()
        anchor, suggestion, reason = [s.strip() for s in line.strip("|").split("|")]
        urgent = [r["统一编号"] for r in issues[loc] if r["原等级"] == "P1"]
        require(urgent and all(i[4:] in anchor for i in urgent) and loc not in out, loc)
        label, url = re.search(r"\[([^]]+)\]\(([^)]+)\)", reason).groups()
        if not web_address(url):
            path = (DEC / url).resolve()
            require(ROOT in path.parents and path.is_file() and path.suffix == ".md", path)
            url = path.as_uri()
        out[loc] = [suggestion, re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", reason), label, url]
    require(len(out) == 6 and set(out) == {k for k, v in issues.items()
                                         if any(r["原等级"] == "P1" for r in v)}, "P1 list")
    return out


def web_address(url):
    """Never turn a local path, unparsed list or active content into an outbound link."""
    # A dated Wayback replay wraps one ordinary source address. Validate
    # the latter under the same rules, including the ban on address lists.
    replay = re.fullmatch(r"https://web\.archive\.org/web/[0-9]{14}(?:id_|if_)?/(https?://.+)", url)
    if replay:
        url = replay[1]
    if re.search(r"[\x00-\x20\\<>\"｜|]", url) or url.count("://") != 1:
        return False
    try:
        u = urlsplit(url)
        return u.scheme in ("http", "https") and bool(u.hostname) and u.username is None
    except ValueError:
        return False


def sources():
    # Repeated keys may represent distinct records. Preserve all matched addresses and origins.
    db = defaultdict(dict)

    def add(key, url, label):
        url = url.strip()
        if key and web_address(url):
            db[key].setdefault(url, [])
            if label not in db[key][url]:
                db[key][url].append(label)

    for base, file, key, field, label in (
            (CASES, "H02-TS", "键", "原址", "位置"),
            (SCREEN, "askar-observations", "复读键", "原址", "对读位置"),
            (SCREEN, "candidate-sources", "键", "原址", "原件定位"),
            (SCREEN, "candidate-documents", "复读键", "查阅地址", "PDF页或纵向像素行"),
            (SCREEN, "price-sources", "键", "网址", "原件定位"),
            (CASES, "M01-395", "证据键", "链接", "原件定位"),
            (CASES, "APM-sources", "证据键", "网址", "原件定位"),
            (CASES, "H01-ed80", "source_id", "url", "locator"),
            (CASES, "H02-editions", "来源键", "网址", "证据位置"),
            (CASES, "L07-guides", "来源键", "图址", "图中可见"),
            (CASES, "sky-sources", "source_id", "url", "locator"),
            (BOOK / "editorial", "F-9975883fea32", "模块内键", "原址", "题名"),
            (BOOK / "images", "F-27bb419bbcd6", "文献号", "原址", "标题或主体")):
        for i, row in enumerate(read(base / (file + ".csv")), 2):
            add(row[key], row[field], f"{file} · {i} / " + row[label])
    for r in read(IND / "pass2-first.csv"):
        for key, url in zip(r["证据键"].split("｜"), r["对应来源"].split("｜"), strict=True):
            add(key, url, "pass2-first / " + r["定位ID"])
    for path in (IND / "pass1.md", IND / "pass2.md", IND / "catalog-result.md",
                 IND / "catalog-lock.md", IND / "D-extra-lock.md", IND / "B-extra-lock.md",
                 SCREEN / "batches.md", DEC / "sources.md"):
        for label, url in re.findall(r"\[([A-Za-z0-9-]+)(?: [^\]]*)?\]\((https?://[^)]+)\)",
                                     path.read_text(encoding="utf8")):
            add(label, url, path.name)
    for line in (IND / "pass1.md").read_text(encoding="utf8").splitlines():
        alias = re.search(r"\| ((?:ED|P1)-[\w-]+) \|$", line)
        if alias:
            for url in re.findall(r"\]\((https?://[^)]+)\)", line):
                add(alias[1], url, "pass1.md / " + alias[1])
    for r in read(ROOT / "review/figures/rights.csv"):
        add("图" + str(int(r["figure"])), r["source"], "rights · " + r["figure"] + " / 查阅，未放行")
    for line in (DEC / "sources.md").read_text(encoding="utf8").splitlines():
        if line.startswith("| "):
            key = line.split("|")[1].strip()
            for url in re.findall(r"\]\((https?://[^)]+)\)", line):
                add(key, url, "sources.md / " + key)
    for key, url in OPTS.items():
        add(key, url, "defocus.md / " + key)
    return db


def local_sources():
    targets = defaultdict(list)
    for line in (DEC / "sources.md").read_text(encoding="utf8").splitlines():
        if not line.startswith("| "):
            continue
        key = line.split("|")[1].strip()
        for label, path in re.findall(r"\[([^]]+)\]\(([^)]+\.md)\)", line):
            link = (DEC / path).resolve()
            require(ROOT in link.parents and link.is_file(), link)
            targets[key].append([key + " · " + label, link.as_uri()])
    archived = table(ROOT / "inventory/originals.csv", "file_id")
    for r in read(SCREEN / "candidate-documents.csv"):
        if r["同件原件ID"]:
            key = r["复读键"]
            link = (ROOT / archived[r["同件原件ID"]]["repo_path"]).resolve()
            require(ROOT in link.parents and link.is_file() and link.suffix == ".pdf", link)
            for p in r["PDF页或纵向像素行"].replace("-", ",").split(","):
                require(p.isdigit(), p)
                targets[key].append([key + " · 原件 " + p + " 页", link.as_uri() + "#page=" + p])
    return targets


def changes(original, proposed):
    if not proposed:
        return []
    ops = SequenceMatcher(None, original, proposed, autojunk=False)
    parts = [["=" if flag == "equal" else "!", original[i:j], proposed[k:l]]
             for flag, i, j, k, l in ops.get_opcodes()]
    require("".join(r[1] for r in parts) == original and "".join(r[2] for r in parts) == proposed,
            "diff reconstruction")
    return parts


def worklist():
    x = Review()
    notes, first = followup(x)
    checked, extra = assess(x, first)
    late, live, reserved = paired(x, first, extra)
    fresh = first | extra | late
    revised = {r["替代旧建议"]: r["提案号"] for r, _ in late.values() if r["替代旧建议"]}
    require(len(fresh) == 53 and revised == {"SC-041": "XOP-003"}, "paired updates")
    further, live = revise(x, extra, live)
    older = {k: fresh[k][0] for k in further if k in fresh}
    require(set(older) == {TS[0]}, "TS supersession")
    revised["SC-019"] = further[TS70][0]["提案号"]
    revised["SC-049"] = further[BORG][0]["提案号"]
    fresh.update(further)
    lookup = {code: k for k, codes in live.items() for code in codes}
    require(INDEX.read_text(encoding="utf8") == x.index(), "stale original index")
    core = set(table(INDEX, "定位ID")) | {ADDITIONAL} | set(HISTORY) | set(TS)
    issues = grouped(x.discuss.values(), "定位ID")
    urgent = priority(issues)
    items = grouped(read(DEC / "bd-scope.csv"), "定位ID")
    numbers = grouped(read(DEC / "a-scope.csv"), "定位ID")
    groups = {g: table(IND / (g + "-claims.csv"), "唯一编号") for g in "BD"}
    limits = table(DEC / "evidence-gaps.csv", "原证据编号")
    linked = table(DEC / "linked-edits.csv", "定位ID")
    local = local_sources()
    catalog = table(IND / "catalog-input.csv", "复核编号")
    plates = table(ROOT / "review/figures/plates.csv", "图号")
    original = table(SCREEN / "candidates.csv", "候选号")
    focus = core | items.keys() | numbers.keys()
    require((len(core), len(items.keys() - core), len(numbers.keys() - core), len(focus)) ==
            (520, 100, 22, 642), "worklist scope")
    require(set(x.old) <= core and set(issues) <= core, "missing passages")
    pending = defaultdict(list)
    for change in x.all.values():
        pending[change.loc].append(change)
    records = []
    used = set()
    aliases = {}
    for loc in sorted(focus):
        line = x.lines[loc]
        page = int(line["PDF页"])
        key = f"{page}.{int(loc[-3:])}"
        require(loc == f"B2-P{page:03}-L{int(loc[-3:]):03}", loc)
        head = line["小节或标题"] or line["章节"] or line["篇或附录"]
        row = dict(id=loc, key=key, page=page, chapter=x.locations[loc]["章序"],
                   title=head, kind=line["类型"], source=line["原文合行"], core=loc in core,
                   p1=urgent.get(loc), hint=linked.get(loc, {}).get("联读要点"),
                   cross=x.cross.get(loc, {}).get("交叉复核提示"), withdraw=loc in x.withdrawn,
                   shape=x.shapes.get(loc), blocks=[], links=[], neighbors=[])
        blocks = row["blocks"]
        refs = {}

        def block(group, title, *lines):
            blocks.append([group, title, *[s for s in lines if s]])

        def remember(keys):
            for ref in tokens(keys):
                refs[ref] = None

        def near(other, why):
            if other != loc and other in focus and [other, why] not in row["neighbors"]:
                row["neighbors"].append([other, why])

        # Keep the order used for the full preview. Superseded text is never spliced back.
        active = live.get(loc, [])
        proposed = x.preview.get(loc, "")
        if loc in fresh:
            r, proposed = fresh[loc]
        for code in active:
            if loc in fresh and code == fresh[loc][0]["提案号"]:
                r = fresh[loc][0]
                remember(r["依据键"])
                flag = " · 后补，待复核"
                if r["替代旧建议"]:
                    flag += " · 替代 " + r["替代旧建议"]
                block("提案", code + flag, r["理由或反证"], "依据　" + r["依据键"])
            elif code in x.all:
                c = x.all[code]
                remember(c.evidence)
                suffix = " · 替代 " + "、".join(c.supersedes) if c.supersedes else ""
                block("提案", code + suffix, c.reason, "依据　" + c.evidence)
            else:
                ins = x.inserts[loc]
                require(ins["提案号"] == code, code)
                remember(ins["依据键"])
                block("提案", code + " · 插在本行" + ins["相对位置"], ins["理由或反证"], "依据　" + ins["依据键"])
        if loc in older:
            prev = older[loc]
            aliases[prev["提案号"]] = loc
            block("历史版本", prev["提案号"] + " · 已被 " + active[0] + " 替代",
                  "旧提议　" + prev["提议文字"], prev["理由或反证"], "旧依据　" + prev["依据键"])
        for c in pending[loc]:
            if c.key not in active:
                if c.key in x.next or c.key in revised:
                    status = "已被 " + (x.next.get(c.key) or revised[c.key]) + " 替代"
                else:
                    status = "已撤回 · " + x.retired[c.key]["撤回理由"]
                block("历史版本", c.key + " · " + status, "旧提议　" + c.new, c.reason, "旧依据　" + c.evidence)
        row["active"] = active
        row["diff"] = changes(row["source"], proposed)
        row["codes"] = [r["统一编号"] for r in issues[loc]]
        require(bool(row["diff"]) == bool(active), loc)
        for alias in [key, loc, *row["codes"], *active, *[c.key for c in pending[loc]]]:
            require(aliases.setdefault(alias, loc) == loc, alias)
        if loc in x.old:
            group, _, r, decisions = x.old[loc]
            prefix = "旧版，尺寸图已找回，见 TSD-001 · " if loc == TS70 else ""
            if loc == BORG:
                prefix = "旧版，第二图温跨待核，见 BFT-001 · "
            block("逐段意见", prefix + PASSES[group] + " · " + r["独立判断"], r["依据与边界"],
                  "遗留　" + r["遗留问题"], "逐段意见　" + "　".join(k + " " + v for k, v in decisions.items()))
        for r in issues[loc]:
            block("问题", r["统一编号"] + " · " + r["原等级"] + " · " + r["协调建议"],
                  r["原问题ID"] + " · " + r["命题ID"], "初次问题意见　" + r["问题意见"] + " · " + r["问题复核理由"],
                  r["复核者建议"], "原证据　" + r["原证据ID"])
        if loc in notes:
            r = notes[loc]
            block("后补判断", r["建议处理"] + " · " + r["原命题号"], r["补核依据与限度"], "对读　" + r["对读键"])
            remember(r["对读键"])
        row["reserved"] = loc in reserved
        if loc in reserved:
            r = reserved[loc]
            block("跨组补核", r["原保留命题"], r["补核意见"], r["仍有限制"])
            for ref in tokens(r["另查提案"]):
                near(lookup[ref], ref)
        if loc in HISTORY:
            for part in HISTORY:
                near(part, "样品与测试")
        if loc in TS + SEE_ALSO:
            for part in TS + SEE_ALSO:
                near(part, "115 规格与样镜")
        row["candidate"] = ""
        for ck in x.candidates.get(loc, []):
            r = checked[ck]
            rel = tokens(r["关联定位"])
            require(loc in rel and not row["candidate"], ck)
            aliases[ck] = rel[0]
            row["candidate"] = r["建议"]
            remember(r["复读键"])
            block("候选复读", ck + " · " + r["建议"], original[ck]["原文连读"] if len(rel) > 1 else "",
                  r["补核及边界"], r["对读位置"], "复读键　" + r["复读键"],
                  "原检索入口，仅供追溯　" + r["原依据键"])
            for part in rel:
                near(part, "候选连读")
        if loc in (CORPORATE, ADDITIONAL):
            near(CORPORATE if loc == ADDITIONAL else ADDITIONAL, "终止费异文")
        row["limited"] = bool(x.limits.get(loc))
        for code in x.limits.get(loc, []):
            e = limits[code]
            block("证据限制", code + " · " + e["限制"], e["阅读状态"], e["原表适用边界"])
        for r in items[loc]:
            g = r["组"]
            code = r["命题ID"]
            claims = groups[g][code]
            require(claims["定位ID"] == loc and claims["独立意见"] == r["初次命题意见"], code)
            block("B、D 命题", g + " · " + code + " · " + claims["独立意见"], claims["依据"],
                  claims["证据或缺口"], "原证据　" + r["原证据编号"])
        for r in numbers[loc]:
            block("A 组复算", r["核对号"] + " · " + r["对象"] + " · " + r["字段"],
                  r["复算值或系数值"] + " · " + r["独立数值复核"], r["可用范围"], r["未决与禁用"])
            for part in tokens(r["定位ID"]):
                near(part, "同一复算")
        for ref in list(refs):
            if ref in ("C020", "C023"):
                remember("T07-" + ref)
            if ref in catalog:
                e = catalog[ref]
                block("目录", ref + " · " + e["对象"], e["核对结果及限度"],
                      e["证据键"] + " · " + e["证据位置"])
                remember(e["证据键"])
            if re.fullmatch(r"图\d+", ref):
                plate = plates[ref[1:].zfill(2)]
                near(plate["图注定位"], "图注")
                row["links"].append([ref + " · 二稿 " + plate["PDF页"] + " 页",
                                     PDF.as_uri() + "#page=" + plate["PDF页"]])
            if ref in x.by_key:
                near(x.by_key[ref], ref)
        if loc == "B2-P095-L002":
            near(x.by_key["SC-084"], "联动图注")
        for ref in refs:
            row["links"].extend(local.get(ref, ()))
        row["keys"] = list(refs)
        used.update(refs)
        records.append(row)
    src = sources()
    return dict(records=records, aliases=aliases, pdf=PDF.as_uri(),
                sources={k: [list(t) for t in src[k].items()] for k in sorted(used.intersection(src))})


def validate(data):
    rows = data["records"]
    keyed = {r["id"]: r for r in rows}
    aliases = data["aliases"]
    require(len(keyed) == len(rows) == 642 and PDF.is_file(), "reader inputs")
    require(all(aliases[k] == k for k in keyed) and not set(aliases.values()) - keyed.keys(), "aliases")
    require(aliases["SC-016"] == aliases["OPT-002"] == aliases["REV-0141"] == aliases["41.8"],
            "superseded term")
    require(aliases["CNH-002"] == ADDITIONAL and aliases["CNH-001"] == CORPORATE,
            "annex link")
    require(aliases["SC-041"] == aliases["XOP-003"] == aliases["80.6"] and
            aliases["XAS-003"] == aliases["97.5"], "later evidence")
    require(aliases["XH-006"] == aliases["TSP-001"] == aliases["44.6"] and
            aliases["TSP-004"] == aliases["45.4"] and "XH-006" not in keyed[TS[0]]["active"], "TS evidence")
    require(aliases["BFT-001"] == aliases["SC-049"] == aliases["REV-0028"] == aliases["81.3"] == BORG
            and keyed[BORG]["active"] == ["BFT-001", "SC-050", "SC-051"]
            and any(url.endswith("/Borg.md") for _, url in keyed[BORG]["links"]), "Borg plots")
    require(aliases["TSD-001"] == aliases["SC-019"] == aliases["REV-0008"] == aliases["48.9"] == TS70
            and keyed[TS70]["active"] == ["TSD-001"] and "TS70DIM" in keyed[TS70]["keys"]
            and any(url.endswith("/ts70.md") for _, url in keyed[TS70]["links"]), "TS 70 evidence")
    require(aliases["REV-0022"] == aliases["REV-0143"] == PICK, "joint P1")
    require(sum(len(r["codes"]) for r in rows) == 149 and
            sum(len(r["active"]) for r in rows) == 328, "proposals")
    counts = {"p1": 6, "core": 520, "active": 289, "reserved": 20, "limited": 143, "cross": 72,
              "withdraw": 3, "candidate": 187, "hint": 29}
    for k, n in counts.items():
        require(sum(bool(r[k]) for r in rows) == n, k)
    blocks = Counter(b[0] for r in rows for b in r["blocks"])
    require(blocks["B、D 命题"] == 614 and blocks["逐段意见"] == 178 and blocks["历史版本"] == 54,
            "review counts")
    require(blocks["A 组复算"] == 251 and blocks["候选复读"] == 187 and blocks["后补判断"] == 39,
            "linked references")
    require(len({b[1].split(" · ")[0] for r in rows for b in r["blocks"] if b[0] == "A 组复算"}) == 163,
            "distinct A calculations")
    require(len({b[1].split(" · ")[0] for r in rows for b in r["blocks"] if b[0] == "候选复读"}) == 173,
            "distinct candidates")
    for k, row in keyed.items():
        require(row["source"] and row["blocks"], k)
        require(all(dest in keyed and dest != k for dest, _ in row["neighbors"]), k)
        require(not row["withdraw"] or not row["diff"], k)
        require(not row["diff"] or row["core"], k)
    urls = data["sources"]
    require("JMAY" in urls and "JJUL" in urls and len(urls["A/R77.2"]) >= 2,
            "sources and variant addresses")
    require(all(web_address(url) for group in urls.values() for url, _ in group), "unsafe URL")
    require(not any(web_address(s) for s in ("file:///local", "javascript:alert(0)",
                                              "https://a/b|https://a/c", "https://a@b/")), "link filter")
    prefix = "https://web.archive.org/web/20261002225625id_/"
    require(web_address(prefix + "https://skyandtelescope.org/") and
            not any(web_address(prefix + v) for v in ("https://a@b/x", "file:///x", "https://a/|http://b/",
                                                       "http://a/https://b/")) and
            not web_address("https://example.org/" + "http://a/"), "archive source filter")


def render(data):
    from reader_view import TEMPLATE
    # Never interpret data as markup, including closing script tags in source cells.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    require(json.loads(payload) == data and TEMPLATE.count("@@DATA@@") == 1, "embedded index")
    return TEMPLATE.replace("@@DATA@@", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", type=Path, help="new local HTML file outside the repository")
    args = parser.parse_args()
    data = worklist()
    validate(data)
    html = render(data)
    if args.html:
        dest = args.html.resolve()
        if ROOT in dest.parents or dest.suffix.lower() != ".html" or not dest.parent.is_dir():
            parser.error("choose a new .html path in an existing folder outside the checkout")
        if dest.exists():
            parser.error("destination exists, choose a new filename")
        with dest.open("x", encoding="utf8", newline="\n") as file:
            file.write(html)
        require(dest.read_text(encoding="utf8") == html, "local copy")
    print("PASS 520 decision locations plus 122 context locations, 289 previews, 149 issues, "
          "614 B/D claims, six P1 passages. No manuscript change.")


if __name__ == "__main__":
    main()
