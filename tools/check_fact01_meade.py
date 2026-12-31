"""Offline FACT-01 Meade date anchors. No live SEC requests or HTML execution."""
import csv
from datetime import date
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def table(name, key):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as src:
        return {r[key]: r for r in csv.DictReader(src)}


def require(ok, label):
    if not ok:
        raise ValueError(label)


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def main():
    import pymupdf
    inventory = table("inventory/originals.csv", "repo_path")
    package = table("research/images/F-fa9578aeff33.csv", "相对路径")

    def read(path):
        data = (ROOT / path).read_bytes()
        r = inventory[path]
        require(sha256(data).hexdigest() == r["sha256"], path)
        if path.endswith(".txt"):
            p = package["07_历史事件/" + r["filename"]]
            require(p["SHA256"] == r["sha256"] and len(data) == int(p["字节"]), path)
        return data

    def archive(fid, phrases):
        parser = Text()
        parser.feed(read("originals/research/F-" + fid + ".txt").decode("utf-8-sig"))
        s = " ".join(" ".join(parser.parts).split())
        for phrase in phrases:
            require(phrase in s, phrase)

    archive("2e7b50e4586f", [
        "a09-4168_18k.htm", "Purchase Agreement dated January 27, 2009",
        "sold all of its shares in Meade Europe to Bresser",
        "On January 29, 2009, the Company issued a press release",
        "Item 2.01 Completion of Acquisition or Disposition See Item 1.01",
        "assuming the completion of the sale", "Dated: February 2, 2009",
    ])
    archive("3d42d2b76ecf", [
        "d540411dex993.htm", "May 17, 2013", "have signed a definitive merger agreement",
        "$3.45 per share", "by the end of July 2013, subject to shareholder approval",
        "may not be completed",
    ])
    events = table("originals/research/F-13f60cd50db4.csv", "ID")
    ids = [14, 25, 26, 27, 28, 29]
    days = [date.fromisoformat(events[f"T03-E{i}"]["事件日期"]) for i in ids]
    require(days == list(map(date.fromisoformat, [
        "2009-01-27", "2013-05-17", "2013-07-16", "2013-07-16", "2013-08-05", "2013-09-13"
    ])), "event ledger")
    require(days[2] == days[3] < date(2013, 7, 31) < days[4] < days[5], "chronology")
    print("PASS two archived disclosures and six ledger dates (not proof of closing)")
    source = table("research/science/F-bddb7fee13b6.csv", "定位ID")
    memo = (ROOT / "review/fact-01-meade.md").read_text(encoding="utf-8-sig")
    locations = set(re.findall(r"B2-P\d{3}-L\d{3}", memo))

    def clean(s):
        return re.sub(r"[\s｜]+", "", s)

    with pymupdf.open(stream=read("originals/draft-2.pdf"), filetype="pdf") as pdf:
        for loc in locations:
            row = source[loc]
            text = clean(row["原文合行"])
            require(text and text in clean(pdf[int(row["PDF页"]) - 1].get_text()), loc)
    require(len(locations) == 9, "scope")
    print("PASS nine draft locations")


if __name__ == "__main__":
    main()
