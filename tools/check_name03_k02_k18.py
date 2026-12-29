"""Check NAME-03 K02–K18 against draft two, figure credits and local sources."""
import argparse
from hashlib import sha256
from html import unescape

from check_annex import INDEX, compact, products, shape, table
from check_bibliography import OUT, ROOT, S00, read, require

SHEET = INDEX.with_name("NAME-03-k02-k18.csv")
FIGURES = ROOT / "review/figures"
PICTURES = "图号 图注定位 图注原文 图件 署名定位".split()
HEAD = ("组号 型号表ID 子项 图鉴定位 图鉴原文 附录定位 附录原文".split() + PICTURES
        + "建议写法 适用时期 依据键 原件定位及判别 例外与限制".split())


def check_archives(photos, rights, urls):
    pages = {r["网页键"]: r for r in table("images/7cbcc9916736")}

    require(pages["old17g0"]["网址"] == urls["BI45"] == urls["K17.1"], "2014 review")
    require(pages["old17g1"]["网址"] == urls["BI90"] == urls["K17.2"], "2015 news")
    require(urls["BIN100"] == rights[66]["source"] == urls["K17.3"], "Sky Rover")
    require(urls["OM108"] == urls["K18.1"] != rights[67]["source"], "Omegon")

    def lines(name, figure):
        source = pages[name]
        if figure:
            require(source["网址"] == rights[figure]["source"], name)
        path = ROOT / "originals/research" / ("F-" + source["SHA256"][:12] + ".txt")
        data = path.read_bytes()
        require(sha256(data).hexdigest() == source["SHA256"], name)
        return data.decode("utf-8-sig").splitlines()

    # Link each SKU or caption to the pictured asset on the same saved page.
    for n, key, picture, detail, text in [
        (51, "moreT03-05", 3606, 3774, "SKU: ES-ED127075-04"),
        (52, "moreT03-06", 3612, 3786, "SKU: FCD100-127075-02"),
        (65, "old17g0", 499, 499, ">APM 100 ED APO e Docter Aspectem</figcaption>"),
        (67, "new0x2", 21, 55, "70017"),
        (68, "new0x2", 23, 55, "70017"),
    ]:
        page = lines(key, n)
        url = photos[rights[n]["image_id"]]["原图地址"]
        require(url.removeprefix("https:") in unescape(page[picture-1]), n)
        require(text in page[detail-1], (n, text))
    news = lines("old17g1", None)
    require("APM to Lunt" in news[507] and "waiting for a specimen to test" in news[510], "BI90")
    for n, stem in [(63, "RS1788_S11195"), (64, "RS1792_S11195")]:
        require(stem in photos[rights[n]["image_id"]]["原图地址"], n)


def check_pdf(records, grid, rights):
    from pdf_layers import groups, open_book, page_links, tables, text_lines
    pages = groups(records)
    with open_book() as book:
        for n in [*range(47, 55), 127, 128, 164]:
            page, items = book[n-1], pages[n]
            lines = text_lines(page, items)
            if n in (127, 128):
                for loc, cells in tables(page, items, lines):
                    if loc in grid:
                        require([compact(c) for c in cells] == list(map(compact, grid.pop(loc))), loc)
            if n == 164:
                links = page_links(page, items)
                for num, pic in rights.items():
                    require(links[pic["credit_loc"]]["uri"] == pic["source"], num)
    require(not grid, list(grid))


def check(rows, pdf=False):
    require([r["组号"] for r in rows] == [f"K{i:02d}" for i in range(2, 19)], "scope/order")
    records = {r["定位ID"]: r for r in read(S00)}
    annex = {r["索引键"]: r for r in read(INDEX)}
    models = {r["id"]: r for r in read(ROOT / "data/models.csv")}
    versions = {r["组"]: r for r in table("images/253f32c79507")}
    photos = {r["图片编号"]: r for r in table("images/e58566967f92")}
    rights = {int(r["figure"]): r for r in read(FIGURES / "rights.csv")
              if r["figure"].isdigit() and 43 <= int(r["figure"]) <= 68}
    require(sorted(rights) == list(range(43, 69)), "figure range")
    urls = {r["模块内键"].split("|")[0]: r["网址"] for r in read(OUT)}
    urls.update({r["定位"]: r["原始网址"] for r in table("chapters/4ffe9ea2e55f")})
    urls.update({r["键"]: r["原址"] for r in read(INDEX.with_name("candidate-sources.csv"))})
    sources = set(urls)
    sources.update(r["文献号"] for r in table("images/27bb419bbcd6"))
    for stem in ["TS-70", "TS-115", "candidate-history", "history-updates", "science-extra"]:
        sources.update(r["提案号"] for r in read(INDEX.with_name(stem + ".csv")))
    sources.update(r["候选号"] for r in read(INDEX.with_name("candidate-checks.csv")))
    grid, seen = {}, []
    for row, record in zip(rows, list(products())[1:], strict=True):
        key = row["组号"]
        require(list(row) == HEAD and all(v and v.strip() for v in row.values()), key)
        loc, group, index, _, codes = record[:5]
        require(row["附录定位"] == annex[key]["定位ID"] == loc and key == group, key)
        require(row["子项"] == codes and row["型号表ID"] == f"MODELS-{int(index):03d}", key)
        model = models[row["型号表ID"]]
        grid[loc] = [model[k] for k in ("case", "domestic", "overseas", "period")]
        require(row["附录原文"] == records[loc]["原文合行"], loc)
        require(compact(shape(loc, row["附录原文"])) == compact("｜".join(grid[loc])), loc)
        main = row["图鉴定位"]
        title = main[:-3] + f"{int(main[-3:])-1:03d}"
        require(compact(records[title]["原文合行"]) == compact(key[1:] + model["case"]), title)
        require(row["图鉴原文"] == records[main]["原文合行"], main)
        require(compact(row["图鉴原文"]) == compact(model["domestic"] + "／" + model["overseas"]), main)
        refs = row["依据键"].split("|")
        require(set(refs) <= sources and len(refs) == len(set(refs)), key)
        require(any(k.startswith(key + ".") for k in refs), key)
        require(all(not k.startswith("K") or k.startswith(key + ".") for k in refs), key)

        # No captions are assigned by proximity to the next page or by aperture.
        entries = []
        for num, pic in rights.items():
            img = pic["image_id"]
            if photos[img]["关联组"] != key:
                continue
            cap, credit = pic["caption_loc"], pic["credit_loc"]
            require(img in versions[key]["已有资料"].split(), img)
            require(photos[img]["来源网页"] == pic["source"], img)
            require(records[credit]["原文合行"].startswith(f"图 {num} "), credit)
            entries.append((str(num), cap, records[cap]["原文合行"], img, credit))
            seen.append(num)
        for i, col in enumerate(PICTURES):
            expected = "|".join(entry[i] for entry in entries) or "—"
            require(row[col] == expected, (key, col))
    require(seen == list(range(43, 69)), "figure order")
    check_archives(photos, rights, urls)
    if pdf:
        check_pdf(records, grid, rights)
    print("NAME-03: 17 groups, 26 captions and credits, 5 archived pages OK"
          + (" (PDF checked)" if pdf else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="read original PDF with PyMuPDF")
    check(read(SHEET), parser.parse_args().pdf)
