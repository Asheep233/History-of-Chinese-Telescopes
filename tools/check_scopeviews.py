"""Follow the 31 Scope Views placements to 28 distinct image inputs."""
import argparse
import base64
from collections import Counter
from hashlib import sha1, sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit

from check_components import F
from recompute_archive import require, rows


def index(name, field):
    data = rows(F / (name + ".csv"))
    by_key = {r[field]: r for r in data}
    require(len(by_key) == len(data), name)
    return by_key


def snapshot(url):
    m = re.fullmatch(r"https://web\.archive\.org/web/(\d{14})id_/(https?://[^?&#]+)", url)
    require(m and urlsplit(m[2]).netloc in {"www.scopeviews.co.uk", "scopeviews.co.uk",
                                           "www.scopeviews.co.uk:80", "scopeviews.co.uk:80"}, url)
    return m[1], urlsplit(m[2]).path


def verify():
    records = index("scopeviews", "分幅或整幅")
    history = index("scopeviews-history", "文件")
    groups = index("permissions", "分组")["VNE"]
    panels = index("panels", "分幅号")
    evidence = index("permission-sources", "依据号")
    whole = {r["图号"]: r for r in rows(F / "fetch.csv") if r["图号"] in "41 42 43 44 45 46".split()}
    credits = index("credit-sources", "顺序")
    plan = index("credit-plan", "图号")
    plates = index("plates", "图号")
    pages, seen, years = {}, [], Counter()
    require(len({r["SHA256"] for r in records.values()}) == len(records) == 28, "28 files")
    require({k for k in records if "|" in k} == {"15-3|43", "17-1|45", "17-2|46"}, "reuse")
    for key, r in records.items():
        ids, printed = key.split("|"), r["PDF页"].split("|")
        require(r["出版状态"] == "未放行" and r["内容与用途"] and int(r["页内图序"]) > 0, key)
        for label, page in zip(ids, printed, strict=True):
            fig = label.split("-")[0]
            plate = plates[fig]
            require(plate["PDF页"] == page and plate["嵌入比对"] == "字节一致", label)
            credit = credits[plan[fig]["依次查来源"]]
            require(credit["书目或另查键"] == r["评测键"], label)
            pages[r["评测键"]] = credit
            if "-" in label:
                p = panels[label]
                expected = p["原图址"], p["对照件SHA256"], p["对照宽高"]
                seen.append(fig + p["分幅"])
            else:
                w = whole[fig]
                expected = w["原图或原文献网址"], w["二次同一SHA256"], w["宽px"] + "×" + w["高px"]
                require(plate["提取字节SHA256"] == r["SHA256"], key)
                seen.append(fig + "整幅")
            require(expected == (r["原图址"], r["SHA256"], r["对照尺寸"]), key)
        if key in ("42", "29-1", "99-1", "99-2"):
            require(not r["同字节回放"] and not r["CDX摘要"], key)
        else:
            stamp, path = snapshot(r["同字节回放"])
            require(path == urlsplit(r["原图址"]).path and re.fullmatch("[A-Z2-7]{32}", r["CDX摘要"]), key)
            years[stamp[:4]] += 1
    require(len(pages) == 8 and sorted(seen) == sorted(groups["版位与分项"].split("|")), "31 uses")
    require(years == {"2020": 19, "2024": 1, "2025": 4}, years)
    require(history["E115-2023.html"]["回放"] == evidence["VNE-3"]["入口"] and
            history["E115-2023.html"]["SHA256"] == evidence["VNE-3"]["SHA256"] and
            pages["E/115"]["SHA256"] == evidence["VNE-2"]["SHA256"], "photo credit")
    require(history["E16-2019.html"]["SHA256"] == history["E16-2020.html"]["SHA256"], "2019 vs 2020")
    require(len(history) == 10 and len({r["SHA256"] for r in history.values()}) == 9, "captures")
    for k, r in history.items():
        stamp, path = snapshot(r["回放"])
        if k.endswith(".jpg"):
            require(stamp.startswith("20200914") and path == "/SWEq80ED_files/image" + k[4:] and
                    r["对照项或内容"] and r["CDX摘要"], k)
        else:
            require(path == urlsplit(pages["E/"+k[1:].split("-")[0]]["网址"]).path and
                    stamp.startswith(k.split("-")[1][:4]), k)
    rights = index("rights", "figure")["99"]
    require("摄影另核" in rights["credit_lead"] and "Richard Lynch" in rights["check_next"] and
            "Richard Lynch" in groups["核到的文字或图面"] and not rights["permission_document"], "credit")
    return records, history, pages


class Article(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.images, self.words = [], []
        self.skip = False
        self.feed(raw.decode("cp1252", errors="replace"))
        self.close()
        self.text = " ".join(" ".join(self.words).split()).lower()

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = True
        if tag == "img" and dict(attrs).get("src"):
            self.images.append(dict(attrs)["src"])

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, text):
        if not self.skip:
            self.words.append(text)


def payload(p, r):
    raw = p.read_bytes()
    require(sha256(raw).hexdigest() == r["SHA256"], p.name)
    if r.get("CDX摘要"):
        require(base64.b32encode(sha1(raw, usedforsecurity=False).digest()).decode() == r["CDX摘要"], p.name)
    return raw


def compare(a, b):
    from PIL import Image, ImageChops, ImageStat
    a, b = a.convert("L"), b.convert("L")
    if a.size != b.size:
        a = a.resize(b.size, Image.Resampling.BICUBIC)
    count = a.width * a.height
    x, y, diff = (ImageStat.Stat(q) for q in (a, b, ImageChops.difference(a, b)))
    cov = (x.sum2[0] + y.sum2[0] - diff.sum2[0]) / (2*count) - x.mean[0]*y.mean[0]
    return cov / (x.stddev[0] * y.stddev[0]), diff.mean[0]


def read_files(folder, records, history, pages):
    from PIL import Image
    articles = {k: Article(payload(folder / (k.replace("/", "") + ".html"), v)) for k, v in pages.items()}
    pictures, old = {}, {}
    for key, r in records.items():
        page = r["评测键"]
        path = articles[page].images[int(r["页内图序"])-1]
        require(urljoin(pages[page]["网址"], path) == r["原图址"], key)
        name = folder / (key.split("|")[0] + ".jpg")
        payload(name, r)
        with Image.open(name) as im:
            require("×".join(map(str, im.size)) == r["对照尺寸"], key)
            pictures[key] = im.convert("L")
    for key, r in history.items():
        data = payload(folder / key, r)
        require(len(data) == int(r["字节"]), key)
        if key.endswith(".html"):
            old[key] = Article(data)
        else:
            with Image.open(folder / key) as im:
                require("×".join(map(str, im.size)) == r["尺寸"], key)
                old[key] = im.convert("L")
    for page in (old["E115-2023.html"], articles["E/115"]):
        require("richard lynch" in page.text and "some of the images" in page.text and
                [page.images[n] for n in (2, 7)] ==
                ["TakFSQ-85_files/image006.jpg", "TakFSQ-85_files/image016.jpg"], "FSQ-85")
    earlier, later = old["E22-2015.html"], old["E22-2020.html"]
    require("equinox moon" in earlier.text and "image012.jpg" not in str(earlier.images) and
            earlier.images[-1] == later.images[-2] == "SW120ED_files/image010.jpg" and
            later.images[-1] == "SW120ED_files/image012.jpg" and "one-minute frame of m42" in later.text, "M42")
    require(len(old["E16-2020.html"].images) == 9 and "deep sky images" in old["E16-2020.html"].text, "80ED")
    expected = {"002": ("41", 1., 0.), "004": ("42", .9999891, .0310),
                "006": ("29-1", .9999919, .0590), "018": ("29-2", .9990188, 2.4198)}
    for num in ("002", "004", "006", "012", "014", "018"):
        name = "E16-" + num + ".jpg"
        im = pictures["41"] if num == "002" else old[name]
        if num != "002":
            require(history[name]["对照项或内容"] == (expected[num][0] if num in expected
                    else {"012": "鸟与树枝", "014": "星野"}[num]), num)
        for dest in ("41", "42", "29-1", "29-2"):
            corr, mae = compare(im, pictures[dest])
            if num in expected and dest == expected[num][0]:
                require(abs(corr-expected[num][1]) < .000001 and abs(mae-expected[num][2]) < .001, (num, dest))
            else:
                require(abs(corr) < .237, (num, dest))
    print("PASS 8 current reviews, 28 inputs, 5 earlier pages, 5 additional images, 24 comparisons")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="same source files and Pillow, see scopeviews.md")
    folder = parser.parse_args().sources
    ledger = verify()
    if folder:
        read_files(folder, *ledger)
    print("PASS 31 uses in 17 figures, 24 matching archive digests. No permissions inferred.")
