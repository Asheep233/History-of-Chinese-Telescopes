"""Offline FACT-02 archive and passage checks. Never executes archived HTML."""
import csv
import hashlib
import json
import re
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    import pymupdf
    inventory = {r["filename"]: r for r in rows("inventory/originals.csv")}
    pack = {r["相对路径"]: r for r in rows("research/images/F-fa9578aeff33.csv")}
    links = {r["模块内键"]: r["原址"] for r in rows("research/editorial/F-9975883fea32.csv")}

    def get(name, key):
        r = inventory[name]
        data = (ROOT / r["repo_path"]).read_bytes()
        check(hashlib.sha256(data).hexdigest() == r["sha256"], name)
        entry = pack["05_昆明裕众与天虎产品谱系/" + name]
        check(entry["SHA256"] == r["sha256"] and int(entry["字节"]) == len(data), name)
        text = data.decode("utf-8-sig")
        check(links[key] in text, key)
        return text

    def forum(name, key, pid, posted, title, uploads):
        raw = get(name, key)
        check(title in raw and f'authorposton{pid}">发表于 {posted}' in raw, key)
        body = raw.split(f'postmessage_{pid}"', 1)[1].split("</td>", 1)[0]
        plain = unescape(re.sub("<[^>]+>", " ", body))
        check(re.findall(r"(20[0-9-]+ [0-9:]+) 上传", plain) == uploads, pid)
        return plain, unescape(body)

    text, html = forum("TA_N09.html.txt", "A/N09", 4963766, "2020-9-18 13:35",
                       "复消色差天文望远镜 上市", ["2020-9-18 13:33"] * 6)
    check("2020-9-18 13:39 编辑" in text and "购买链接" in text, "155 edit")
    href = re.search(r'href="(https://item.taobao.com/item.htm[^"]+)"', html)[1]
    check(parse_qs(urlsplit(href).query)["id"] == ["627121481515"], "155 link")
    text, _ = forum("AN12.html.txt", "A/N12", 5067179, "2023-11-9 15:28",
                    "【新品预告篇】", ["2023-11-9 15:27", "2023-11-9 15:28"])
    check("正式下线" in text and "陆续交付给预定客户" in text, "180 delivery")
    en = get("R106.html.txt", "E/106")
    check("deliveries being made to pre-order customers" in en, "English delivery")
    stamp = re.search(r'<time[^>]*datetime="([^"]+)"[^>]*>December 15, 2023</time>', en)[1]
    blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', en, re.S)
    article, = [json.loads(s) for s in blocks if '"datePublished"' in s]
    pub = datetime.fromisoformat(article["datePublished"])
    mod = datetime.fromisoformat(article["dateModified"])
    shown = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    check(pub.isoformat() == "2023-12-14T17:45:31+08:00", "publication")
    check(mod == shown and mod - pub == timedelta(hours=17, minutes=24, seconds=57), "gap")
    print("HTML PASS", pub.isoformat(), mod.isoformat(), stamp)
    passages = {r["定位ID"]: r for r in rows("research/science/F-bddb7fee13b6.csv")}
    ids = set(re.findall(r"B2-P\d{3}-L\d{3}", (ROOT / "review/fact-02-apo-pro.md").read_text(encoding="utf-8-sig")))
    expected = {
        "B2-P093-L002", "B2-P093-L003", "B2-P093-L005",
        "B2-P094-L008", "B2-P114-L003", "B2-P114-L013",
        "B2-P115-L004", "B2-P137-L016", "B2-P145-L021",
    }
    check(ids == expected, "scope")
    draft = ROOT / "originals/draft-2.pdf"
    check(hashlib.sha256(draft.read_bytes()).hexdigest() == next(
        r["sha256"] for r in inventory.values() if r["repo_path"] == "originals/draft-2.pdf"), "draft")
    def compact(s):
        return re.sub(r"[\s｜]+", "", s)
    with pymupdf.open(draft) as pdf:
        for loc in sorted(ids):
            s = compact(passages[loc]["原文合行"])
            check(s and s in compact(pdf[int(loc[4:7])-1].get_text()), loc)
    print("PDF PASS", len(ids))


if __name__ == "__main__":
    main()
