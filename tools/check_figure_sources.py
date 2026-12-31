"""Cross-check the public 2026-12-26 response ledger against T07, S00 and Appendix 10."""
from collections import Counter
import re

from check_bibliography import ROOT, address, read, reconstruct, require


def by(source, column):
    records = read(ROOT / source)
    index = {r[column]: r for r in records}
    require(len(index) == len(records), source)
    return index


def main():
    figures = by("review/figures/rights.csv", "figure")
    files = by("inventory/files.csv", "file_id")
    photos = by("research/images/F-e58566967f92.csv", "图片编号")
    docs = by("research/images/F-d47d957d3b1c.csv", "编号")
    current = by("review/figures/fetch.csv", "图号")
    online = {i for i, f in figures.items() if f["image_id"]
              and photos[f["image_id"]]["原图地址"].startswith(("https://", "http://"))}
    require(current.keys() == online and len(online) == 30, "direct image and PDF links")
    section = {address(u) for row in reconstruct() for u in row[6:8] if u}
    missing, pages = set(), {}
    for i, f in figures.items():
        urls = [address(u) for u in f["source"].split("；") if u.startswith(("https://", "http://"))]
        if urls and not set(urls) <= section:
            require(len(urls) == 1 and i in online, ("unlisted source", i))
            missing.add(i)
    require(len(missing) == 13, "figure sources outside Appendix 10")
    results = Counter()
    for i, entry in current.items():
        figure = figures[i]
        photo = photos[figure["image_id"]]
        require(entry["候选图"] == photo["图片编号"] and entry["核对日"] == "2026-12-26", i)
        url = entry["原图或原文献网址"]
        require(url == photo["原图地址"], i)
        if i == "19":
            doc = docs["T07-C012"]
            require(entry["比对对象"] == doc["编号"] and address(url) == address(doc["原址或原包"]), i)
            require(entry["类型"] == "application/pdf" and not entry["宽px"] and not entry["高px"], i)
            ref = doc["SHA256"]
        else:
            require(entry["比对对象"] == entry["候选图"], i)
            require((entry["宽px"], entry["高px"]) == (photo["图像宽度"], photo["图像高度"]), i)
            require(entry["类型"] == "image/" + photo["文件格式"].lower(), i)
            ref = photo["SHA256"]
        digest = entry["二次同一SHA256"]
        require(re.fullmatch("[0-9a-f]{64}", digest) and int(entry["响应字节"]) > 0, i)
        same = digest == ref
        size = files["F-" + ref[:12]]["bytes"]
        if same:
            require(entry["响应字节"] == size, i)
        else:
            require(i != "19" and entry["Vary"] == "Accept" and entry["响应字节"] != size, i)
        require(entry["比对结果"] == ("同字节" if same else "同尺寸异字节"), i)
        page, title = entry["附录外来源页SHA256"], entry["附录外页面标题"]
        if i in missing:
            require(title and re.fullmatch("[0-9a-f]{64}", page), i)
            require(entry["来源页与附录"] == "附录外", i)
            require(pages.setdefault(figure["source"], (page, title)) == (page, title), i)
        else:
            require(not page and not title and entry["来源页与附录"] == "附录有来源页", i)
        results["pdf" if i == "19" else "same" if same else "different"] += 1
    require(results == {"pdf": 1, "same": 17, "different": 12} and len(pages) == 8, results)
    print("PASS 29 image links, 1 source PDF, 13 figure references on 8 additional pages. No clearance.")


if __name__ == "__main__":
    main()
