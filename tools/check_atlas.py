"""Build two linked, offline reading aids from the existing checks. Never change the book."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

import check_reader
from check_captions import captions
from check_components import DOCS, F, INDEX
from check_panels import PHOTOS, bibliography
from check_permissions import evidence
from check_supplement import ROOT, S00, read, require, table, tokens
from check_withdrawals import checked


def local_file(path, *suffixes):
    resolved = (ROOT / path).resolve()
    require(ROOT in resolved.parents and resolved.is_file() and resolved.suffix.lower() in suffixes, path)
    return resolved.as_uri()


def url(value):
    if value:
        require(check_reader.web_address(value), "invalid external source")
    return value


def record_map():
    archive = table(INDEX, "file_id")
    docs = table(DOCS, "文献号")
    photos = table(PHOTOS, "图片编号")
    bib = bibliography()

    def asset(key):
        item = archive[key]
        require(item["sha256"][:12] == key[2:], key)
        return local_file(item["repo_path"], ".jpg", ".jpeg", ".gif", ".webp", ".png", ".svg", ".pdf")

    def sheet(code, page):
        return asset("F-" + docs[code]["SHA256"][:12]) + "#page=" + page

    def picture(code):
        return asset("F-" + photos[code]["SHA256"][:12])

    return archive, docs, photos, bib, asset, sheet, picture


def parts_by_figure(groups, pieces, sources, mappings):
    _, docs, photos, bib, _, sheet, picture = mappings
    panels = table(F / "panels.csv", "分幅号")
    manuals = {(r["图号"], r["分幅"]): r for r in read(F / "manuals.csv")}
    other = {(r["图号"], r["分项"]): r for r in read(F / "components.csv")}
    rights = table(F / "rights.csv", "figure")
    placed, policies = defaultdict(list), {}
    for k, v in groups.items():
        links = [[src, url(sources[src]["入口"])] for src in tokens(v["依据号"]) if sources[src]["入口"]]
        policies[k] = dict(name=v["查证对象"], kind=v["依据类别"], basis=v["页内位置"],
                           terms=v["核到的文字或图面"], next=v["尚待落实"], count=int(v["项数"]),
                           links=links)
    for group, f, side, kind, label in pieces.values():
        entries = placed[f]
        part = dict(code=group, side=side, ref=label, box=[], links=[], note="", pending=False)
        links = part["links"]
        if kind == "panels":
            k = label.split()[0]
            p = panels[k]
            part["pending"] = p["比对"] == "未对图"
            part["note"] = p["识别位置"]
            links.append([p["来源键"] + " 来源页", url(bib[p["来源键"]])])
            if not part["pending"]:
                part["box"] = list(map(int, p["左上右下px"].split()))
                part["score"] = p["灰度相关"]
                part["sha"] = p["对照件SHA256"]
                if p["比对"] == "T07":
                    links.append([p["另件号"] + " 对照件", picture(p["另件号"])])
                links.append(["网页图址", url(p["原图址"])])
        elif kind in ("manuals", "components"):
            manual = kind == "manuals"
            row = (manuals if manual else other)[f, side]
            doc, page = row["文献" if manual else "来源"], row["原件PDF页"]
            part["note"] = row["内容" if manual else "核到的内容"]
            part["box"] = list(map(int, row["左上右下px" if manual else "档案图像素框"].split()))
            part["score"] = row["灰度相关"]
            links.extend([[doc + " 原件第 " + page + " 页", sheet(doc, page)],
                          ["文献出处", url(docs[doc]["原址"])]])
        else:
            obj = photos[label]
            part["note"] = obj["图片内容"]
            if f == "19":
                links.append(["专利附图第 7 页", sheet("T07-C012", "7")])
            if f != "108":
                links.append(["来源页", url(rights[f]["source"])])
                if f != "19":
                    links.append(["网页图址", url(obj["原图地址"])])
            else:
                part["note"] += "。只核到海报下缘服务号，仍缺同版首发记录。"
        entries.append(part)
    for lst in placed.values():
        lst.sort(key=lambda x: "左中右".find(x["side"]))
    return placed, policies


def build(reader, dest):
    uses, plans, current = checked()
    groups, pieces, use_list, evidence_rows = evidence()
    require(use_list == uses, "matching placement lists")
    mappings = record_map()
    archive, _, _, bib, asset, _, _ = mappings
    parts, policies = parts_by_figure(groups, pieces, evidence_rows, mappings)
    rights = table(F / "rights.csv", "figure")
    plates = table(F / "plates.csv", "图号")
    charts = table(F / "charts.csv", "图号")
    jpeg = table(F / "jpeg-versions.csv", "图号")
    raw = table(S00, "定位ID")
    active = {k for k in current if raw[k]["原文合行"] != current[k]}
    choices = captions(uses, pieces, raw, active)
    urls = defaultdict(list)
    credits = defaultdict(list)
    for item in read(F / "credit-links.csv"):
        k, entry = item["图号"], item["原表可用地址或文件编号"]
        if item["建议"] not in credits[k]:
            credits[k].append(item["建议"])
        if not entry.startswith("F-"):
            urls[k].append(url(entry))
    for plan in plans.values():
        if not plan["why"]:
            plan["why"] = uses[plan["figs"][0]]["核对要点"]
    records = {r["id"]: r for r in reader["records"]}
    alt_locs = {r["loc"]: code for code, r in plans.items()}
    references, rows = {}, []
    for f, u in uses.items():
        cap, cred = u["图注定位"], u["图源定位"]
        plate, doc = plates[f], u["文件编号"]
        dims = list(map(int, re.search(r"(\d+)×(\d+)", plate["版面规格"]).groups()))
        links = tokens(u["连读定位"])
        inner = tokens(u["图内文字"])
        review = []
        for loc in dict.fromkeys([cap, cred, *links, *inner]):
            if not loc:
                continue
            if loc in records:
                review.append(loc)
                name = "图版核对 · " + ("封面" if f == "封面" else "图 " + f)
                records[loc]["links"].insert(0, [name, dest.as_uri() + "#fig-" + str(int(f) if f != "封面" else 0)])
            references[loc] = dict(page=int(raw[loc]["PDF页"]), kind=raw[loc]["类型"],
                                   original=raw[loc]["原文合行"], reading=current[loc],
                                   alt=alt_locs.get(loc, ""), linked=loc in records)
        source = rights[f] if f in rights else rights["07"]
        if plate["署名链接"] == "单址" or f == "封面":
            urls[f] = [url(source["source"])]
        groups_here = list(dict.fromkeys(p["code"] for p in parts[f]))
        chart = {}
        if f in charts:
            c = charts[f]
            extra = [[s, url(bib[s])] for s in tokens(c["图录所引键"])]
            chart = dict(range=c["读数与范围"], advice=c["编辑建议"], basis=c["证据位置"],
                         proof=local_file(c["对读文件"], ".md", ".csv"), refs=extra)
        version = ""
        if f in jpeg:
            item = jpeg[f]
            version = ("另一网络响应与图库版的 RGB 均差为 " + item["图库网络均差"] +
                       "，与嵌图的均差为 " + item["嵌图网络均差"] + "。按版本核用图。")
        rows.append(dict(
            f=f, number=0 if f == "封面" else int(f), page=int(u["PDF页"]), loc=cap, credit=cred,
            batch=u["批次"], role=u["类别"], title=raw[cap]["章节"], img=asset(doc),
            dims=dims, size=plate["版面规格"], file=doc, sha=archive[doc]["sha256"], archive=u["图库号"],
            proof=plate["嵌入比对"], delta=plate["RGB平均绝对差"], version=version,
            status=plate["署名链接"], fix=credits[f], urls=urls[f], by=source["credit_lead"],
            caution=u["核对要点"], keep=u["撤图后保留的内容"], warning=u["另核书面许可分项"],
            inside=inner, links=links, trial=tokens(u["关联试读号"]), ids=tokens(u["撤图备选号"]),
            review=review, parts=parts[f], groups=groups_here, chart=chart, captions=choices.get(f, [])))
    marks = [[a["项目"], a["量取对象"], a["图值"], int(a["左端像素"]), int(a["右开端像素"])]
             for a in read(F / "marks.csv") if a["图号"] == "87"]
    reverse = [(k, href) for k, rec in records.items() for name, href in rec["links"]
               if name.startswith("图版核对 · ")]
    expected = [(k, dest.as_uri() + "#fig-" + str(r["number"])) for r in rows for k in r["review"]]
    require(len(reverse) == 193 and sorted(reverse) == sorted(expected), "reader back links")
    require(all(reader["aliases"][k] == k for k, _ in reverse), "reader destinations")
    return dict(rows=rows, refs=references, plans=plans, terms=policies, marks=marks,
                pdf=reader["pdf"], reader=dest.with_name("二稿对读.html").as_uri())


def validate(data):
    rows, refs, plans = data["rows"], data["refs"], data["plans"]
    require([r["number"] for r in rows] == list(range(110)), "figure sequence")
    require(len(refs) == 430 and sum(r["linked"] for r in refs.values()) == 162, "locations")
    require(sum(refs[r["loc"]]["original"] != refs[r["loc"]]["reading"] for r in rows) == 15,
            "caption readings")
    require(sum(r["status"] not in ("单址", "另核封面") for r in rows) == 37 and
            sum(bool(r["version"]) for r in rows) == 12, "links and versions")
    require(sum(bool(r["captions"]) for r in rows) == 52 and
            sum(len(r["captions"]) for r in rows) == 57 and
            all(not r["captions"] or refs[r["loc"]]["reading"] == refs[r["loc"]]["original"]
                for r in rows), "caption options are separate")
    require(len(data["terms"]) == 26 and len(plans) == 43 and
            sum(len(p["single"]) for p in plans.values()) == 30, "groups and options")
    for code, p in plans.items():
        loc = p["loc"]
        require(refs[loc]["alt"] == code and p["why"] and
                refs[loc]["reading"] == p["before"] + p["old"] + p["after"], code)
    boxes = 0
    pending = []
    for r in rows:
        require(bool(r["parts"]) != bool(r["chart"]), r["f"])
        locs = [r["loc"], r["credit"], *r["links"], *r["inside"]]
        require({k for k in locs if k and refs[k]["linked"]} == set(r["review"]), r["f"])
        require(all(r["f"] in plans[k]["figs"] for k in r["ids"]), r["f"])
        for p in r["parts"]:
            if p["box"]:
                x, y, right, bottom = p["box"]
                require(0 <= x < right <= r["dims"][0] and 0 <= y < bottom <= r["dims"][1], p["ref"])
                boxes += 1
            if p["pending"]:
                pending.append(p["ref"].split()[0])
    require(boxes == 98 and pending == ["14-1", "14-2"], (boxes, pending))
    require(rows[102]["parts"][1]["links"][0][1] == bibliography()["P/RC71"] and
            rows[102]["parts"][1]["box"] == [700, 38, 1392, 400], "RedCat 71")
    require(rows[0]["img"] == rows[7]["img"] and rows[0]["loc"] != rows[7]["loc"], "cover")
    require([p["code"] for p in rows[89]["parts"]] == ["CNR", "ASK"], "split rights")
    require(len(data["marks"]) == 18 and sum(len(r["inside"]) for r in rows) == 46, "marks")
    require(Counter(k for r in rows for k in r["groups"])["SWG"] == 1, "same site, two panels")


def render(data):
    from atlas_view import TEMPLATE
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    require(json.loads(payload) == data and TEMPLATE.count("@@DATA@@") == 1, "embedded records")
    return TEMPLATE.replace("@@DATA@@", payload)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pair", type=Path, help="create a new directory outside the checkout")
    args = parser.parse_args()
    directory = (args.pair or (ROOT.parent / "preview")).resolve()
    if args.pair and (directory.exists() or ROOT in directory.parents or not directory.parent.is_dir()):
        parser.error("choose a new folder outside the checkout, under an existing directory")
    atlas = directory / "图版核对.html"
    book = directory / "二稿对读.html"
    reader = check_reader.worklist()
    check_reader.validate(reader)
    data = build(reader, atlas)
    validate(data)
    contents = {atlas: render(data), book: check_reader.render(reader)}
    if args.pair:
        directory.mkdir()
        for dest, html in contents.items():
            with dest.open("x", encoding="utf8", newline="\n") as stream:
                stream.write(html)
            require(dest.read_text(encoding="utf8") == html, dest)
    print("PASS 110 plates, 135 parts, 98 frames, 430 locations, 162 linked to the reader. No writeback.")


if __name__ == "__main__":
    main()
