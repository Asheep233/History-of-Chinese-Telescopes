"""Check the scope of the FRA400 Japan dates and prices against the draft. Offline."""
import argparse
from urllib.parse import parse_qs, urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("FACT-02-fra400-japan")
FIELDS = ("事项 原文定位 原文主张 依据键 日期 日期含义 原始证据 原件定位 证据支持范围 "
          "反证与局限 可信程度及理由 修改建议 取件UTC 字节 SHA256").split()
PAGES = {
    "open": ("https://starphotographing.blog.fc2.com/blog-entry-113.html",
              "2026-12-29T13:36:40Z", "109125", "f90791da747d31392d143e3a321a370f89b55a3182d086dcf3879cc242300dba"),
    "light": ("https://starphotographing.blog.fc2.com/blog-entry-115.html",
               "2026-12-29T13:36:42Z", "100711", "f620f391ee2bfec54598a112357b05e7a1dc1f88b9c5a59af9070806bf28b712"),
    "pr": ("https://prtimes.jp/main/html/rd/p/000000027.000007828.html",
            "2026-12-29T13:36:39Z", "264996", "3f011c33af418e6d13beb00f469d242cc1b52b0475591fc8568ae190d52e092e"),
    "pre": ("https://syumittoblog.blog.fc2.com/blog-entry-1793.html",
             "2026-12-29T13:39:15Z", "54160", "d83e0e0ef2478ec2783ea1864038f7aeb20827787d976216bebaf64e44ab587c"),
    "release": ("https://syumittoblog.blog.fc2.com/blog-entry-1796.html",
                 "2026-12-29T13:39:19Z", "56621", "33a7a6ae8b6362da1dcd1fbf64317ad9772743222e5310b55355466148e8fe06"),
    "press": ("https://dc.watch.impress.co.jp/docs/news/1281707.html",
               "2026-12-29T13:36:43Z", "133010", "18c5d7721aff5d82600620d48c192a55af8012c5f2c7c7a64da9d3349e6b31c8"),
}
# Day in 2020, source, nature of the date and key evidence in the ledger.
DATES = {
    "开箱": ("08-09", "open", "文章初刊", ("Ali", "个人进口")),
    "试拍": ("08-12", "light", "文章刊日", ("近日收到", "72 mm、F5.6")),
    "公告": ("10-06", "pr", "公告刊日", ("10 月 9 日", "72/400", "五片含两片 ED")),
    "预订": ("10-06", "pre", "店铺公告刊日", ("10 月 6 日", "接受预订", "10 月 9 日")),
    "开售": ("10-09", "release", "店铺宣布当日开售", ("三款镜筒当日开售", "Askar 产品开始发货")),
    "报道": ("10-20", "press", "报道刊日", ("回顾 10 月 9 日开售",)),
    "预估价": ("10-06", "pr", "发布方预估", ("预估约 135000 日元", "约 30000 日元", "未税")),
    "店铺标价": ("10-09", "release", "当日挂牌", ("标价 133000 日元", "未税")),
}

# Thread, displayed post number, permalink ID, forum date and evidence. No original HTML is bundled.
POSTS = {
    "答价现文": ("153.4", 4, 10114956, "04-15", ("现文为 995 美元",)),
    "回引异文": ("153.4", 21, 10218128, "05-27", ("1099 美元", "content_commentid=10114956")),
    "原链落点": ("153.4", 23, 10220567, "05-28", ("comment=10220567", "44 mm")),
    "六月回引": ("153.7", 2, 10240979, "06-05", ("comment=10220567", "第 23 楼")),
}


def loc(n):
    p, i = map(int, n.split("."))
    return f"B2-P{p:03}-L{i:03}"


def baseline():
    source = {r["定位ID"]: r for r in read(S00)}
    changes = read(OUT.with_name("history-updates.csv"))
    dat, = [r for r in changes if r["提案号"] == "DAT-001"]
    require(dat["定位ID"] == loc("61.5") and dat["原片段"] == source[loc("61.5")]["原文合行"], "DAT-001")
    require(dat["依据键"] == "T04-E14|T04/C/C-N51|T04/C/C-N52|CN711071", "DAT-001 links")
    annex = {r["索引键"]: r for r in read(OUT.with_name("annex.csv"))}
    timeline = {r["ID"]: r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")}
    for ref, line, day, model in [
            ("T04-E14", "124.23", "2020-04-15", "Askar FRA400"),
            ("T04-E15", "124.24", "2020-08-07", "61EDPH II")]:
        a, t = annex[ref], timeline[ref]
        require(a["定位ID"] == loc(line) and a["对读键"] == t["来源键及原件位置"], ref)
        require((t["事件日期"], t["型号"]) == (day, model) and model in source[loc("66.6")]["原文合行"], ref)
        cells = [day, t["主体"], t["工序或事件"], t["可写结论"]]
        require("｜".join(cells) == source[loc(line)]["原文合行"], line)
    require(timeline["T04-E14"]["可写结论"] == "#4 零售995美元", "answer")
    src = read(SOURCE)
    bib = {r["首定位"]: r for r in read(OUT)}
    links = {}
    for mark, line, ref in [("152.23", 1041, "B/N36"), ("153.4", 1051, "C/C-N51"),
                            ("153.5", 1052, "C/C-N52"), ("153.7", 1054, "C/C-N60"),
                            ("153.12", 1059, "T04-05")]:
        b, r = bib[loc(mark)], src[line - 2]
        require(b["原表行"] == str(line) and b["模块内键"] == r["模块内键"] == "T04/" + ref, mark)
        require(b["网址"] == r["原址"], ref)
        links[loc(mark)] = b["网址"]
    require(links[loc("153.12")].partition("?")[0] == links[loc("153.4")], "same topic")
    require(parse_qs(urlsplit(links[loc("153.12")]).query).get("comment") == ["10220567"], "153.12")
    return source, links


def check_post(row, notes, source, links):
    key = row["事项"]
    topic, number, post, day, evidence = POSTS[key]
    url = f"{links[loc(topic)]}#findComment-{post}"
    require(row["原始证据"] == url and f"]({url})" in notes, key)
    require(f"第 {number} 楼 {post}" in row["原件定位"] and row["日期"] == "2020-" + day, key)
    require(all(x in row["证据支持范围"] for x in evidence), key)
    require([row[x] for x in FIELDS[-3:]] == ["2026-12-31", "", ""], key)
    if key == "六月回引":
        marks, refs = ["61.5", "153.7"], "DAT-001|T04/C/C-N60"
    else:
        marks = ["153.12", "124.23"] if key == "原链落点" else ["66.6", "124.23", "153.12"]
        refs = "T04-E14|T04/T04-05"
    require(row["依据键"] == refs and row["原文定位"].split("|") == list(map(loc, marks)), key)
    require(row["原文主张"] in source[loc(marks[0])]["原文合行"], key)


def validate(rows, notes):
    source, links = baseline()
    keys = set(DATES) | set(POSTS)
    require(len(rows) == len(keys) and {r["事项"] for r in rows} == keys, "events")
    for r in rows:
        key = r["事项"]
        require(list(r) == FIELDS and all(r[x] and r[x].strip() for x in FIELDS[:-2]), key)
        if key in POSTS:
            check_post(r, notes, source, links)
            continue
        day, page, role, evidence = DATES[key]
        url, at, size, digest = PAGES[page]
        require([r[f] for f in FIELDS[-3:]] == [at, size, digest], key)
        require((r["日期"], r["日期含义"], r["原始证据"]) == ("2020-" + day, role, url), key)
        require(f"]({url})" in notes and all(x in r["证据支持范围"] for x in evidence), key)
        require(r["依据键"] == "DAT-001|T04-E14|T04/C/C-N52", key)
        marks = ["61.5", "66.6", "124.23"] if key in ("公告", "预估价", "店铺标价") else ["61.5"]
        require(r["原文定位"].split("|") == list(map(loc, marks)), key)
        price = key in ("预估价", "店铺标价")
        quote = "帖子没有交代这笔报价的税费、运费和完整附件清单" if price else "正式发售日期仍待确认"
        require(r["原文主张"] == quote and quote in source[loc("66.6" if price else "61.5")]["原文合行"], key)
    for url in links.values():
        require(f"]({url})" in notes, url)
    for x in ("8 月 9 日发表，10 日修改", "从海外订购 FRA400", "已接受预订，9 日宣布开售",
              "全球何时首售", "T04-E15", "Sharpstar 61EDPH II", "995 美元", "未税约 135,000 日元",
              "未税 133,000 日元", "1,099 美元", "content_commentid=10114956",
              "实际成交未明", "没有 FRA400 逐件发货单"):
        require(x in notes, x)
    return source, links


def check_pdf(source, links):
    items = groups(source)
    with open_book() as doc:
        for n, mark in [(61, "61.5"), (66, "66.6")]:
            p = doc[n - 1]
            lines = text_lines(p, items[n])
            raw = "".join(p.get_text(clip=rect) for rect in lines[loc(mark)])
            require("".join(raw.split()) == "".join(source[loc(mark)]["原文合行"].split()), mark)
        p = doc[123]
        grid = dict(tables(p, items[124], text_lines(p, items[124])))
        for mark in map(loc, ("124.23", "124.24")):
            require(len(grid[mark]) == 4 and "｜".join(grid[mark]) == source[mark]["原文合行"], mark)
        for n in (152, 153):
            refs = page_links(doc[n-1], items[n])
            for mark, url in links.items():
                if int(mark[4:7]) == n:
                    require(refs[mark]["uri"] == url, mark)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check draft pages 61, 66, 124, 152, 153")
    args = parser.parse_args()
    data = read(STEM.with_suffix(".csv"))
    result = validate(data, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        check_pdf(*result)
    print(f"PASS {len(data)} FRA400 readings, {len(PAGES)} Japan pages, {len(POSTS)} forum posts, PDF={args.pdf}.")
