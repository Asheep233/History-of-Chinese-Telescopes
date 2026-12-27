"""Cross-check the seven Meade SEC references offline, with optional draft annotation checks."""
import argparse
from collections import Counter
from hashlib import sha256
from html import unescape
import re
from urllib.parse import urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require

HERE = OUT.parent
AUDIT = HERE / "SRC-01-Meade.csv"
HEADER = ("来源键 书目定位 书目注释xref 二稿题名行 参照日期 表单或附件 原件定位 本地存档ID 关联页段 "
          "原文可支持 缺失影响与建议 原址 披露编号 同址阅读日UTC 同址正文 HTTP开始UTC HTTP结束UTC "
          "HTTP状态 跟随跳转数 返回类型 直取说明").split()
# Key, form, date anchor, draft bibliography locator (if any), relevant timeline row, archive.
ITEMS = [
    ("T03/T03-01", "8-K", "2009-01-27", "152.2", "122.16", "F-2e7b50e4586f"),
    ("T03/C-N14", "EX-99.3", "2013-05-17", "151.17", "123.15", "F-3d42d2b76ecf"),
    ("JMAY", "EX-2.1", "2013-05-17", "", "123.15", "—"),
    ("JJUL", "8-K", "2013-07-16", "", "123.16", "—"),
    ("T03/C-N16", "EX-99.2", "2013-07-16", "151.19", "123.16", "—"),
    ("T03/T03-03", "EX-2.1", "2013-08-05", "152.4", "123.18", "—"),
    ("T03/T03-02", "8-K", "2013-09-13", "152.3", "123.19", "—"),
]
GET = ["2026-12-27T18:01:50Z", "2026-12-27T18:01:51Z", "403", "0", "text/html"]


def locator(pair):
    p, n = map(int, pair.split("."))
    return f"B2-P{p:03d}-L{n:03d}"


def check(rows):
    require(len(rows) == len(ITEMS) and list(rows[0]) == HEADER, "table")
    sources = {r["模块内键"]: r["原址"] for r in read(SOURCE)}
    extra = {r["键"]: r["原址"] for r in read(HERE / "candidate-sources.csv")}
    bib = {r["模块内键"]: r for r in read(OUT)}
    archive = {r["file_id"]: r for r in read(ROOT / "inventory/originals.csv")}
    lines = {r["定位ID"]: r for r in read(S00)}
    urls = set()
    for r, (key, form, date, pos, annex, stored) in zip(rows, ITEMS):
        require(set(r) == set(HEADER) and r["来源键"] == key and
                all(r[k] and r[k].strip() for k in HEADER[4:15] + ["直取说明"]), key + " fields")
        uri = (sources if pos else extra)[key]
        url = urlsplit(uri)
        require(r["原址"] == uri and url.hostname == "www.sec.gov" and not url.query and
                not url.fragment and uri not in urls, key + " URL")
        urls.add(uri)
        path = re.fullmatch(r"/Archives/edgar/data/1032067/(\d{10})(\d{2})(\d{6})/([^/]+)", url.path)
        require(path and r["披露编号"] == "-".join(path.groups()[:3]), key + " accession")
        filename = path[4]
        require(filename.endswith({"8-K": "8k.htm", "EX-2.1": "dex21.htm",
                                   "EX-99.2": "dex992.htm", "EX-99.3": "dex993.htm"}[form]) and
                r["表单或附件"] == form and r["参照日期"] == date, key + " document")
        # Cross-references in 8-K entries also carry exhibit numbers.
        exhibits = re.findall(r"附件\s*(\d+(?:\.\d+)*)", r["缺失影响与建议"])
        if pos and form.startswith("EX-"):
            require(exhibits == [form[3:]], key + " exhibit number")
        elif key == "JJUL":
            # C-N16 is the press release attached to this very filing.
            require(exhibits == [rows[4]["表单或附件"][3:]], key + " C-N16 exhibit")
        elif key == "T03/T03-02":
            require(exhibits == ["2.1"], key + " July and August exhibits")
        refs = r["关联页段"].split("|")
        require(len(set(refs)) == len(refs) and all(k in lines for k in refs) and
                locator(annex) in refs and lines[locator(annex)]["原文合行"].startswith(date + "｜") and
                locator("63.7" if date.startswith("2009") else "64.5") in refs, key + " passages")
        if pos:
            target = locator(pos)
            require(r["书目定位"] == bib[key]["首定位"] == target and uri == bib[key]["网址"] and
                    r["二稿题名行"] == lines[target]["原文合行"] and r["书目注释xref"].isdecimal(),
                    key + " bibliography")
        else:
            require(not any(r[k] for k in HEADER[1:4]) and
                    not any(b["网址"] == uri for b in bib.values()), key + " ledger only")
        require(r["本地存档ID"] == stored, key + " archive mapping")
        if stored != "—":
            meta = archive[stored]
            data = (ROOT / meta["repo_path"]).read_bytes()
            require(sha256(data).hexdigest() == meta["sha256"], stored)
            raw = data.decode("utf-8-sig")
            require("<FILENAME>" + filename in raw and "<TYPE>" + form in raw, stored + " header")
            text = " ".join(unescape(re.sub("<[^>]+>", " ", raw)).split())
            if form == "8-K":
                terms = ["January 27, 2009", "January 29, 2009", "February 2, 2009", "at least one year",
                         "Meade Instruments Europe Corp., a California corporation", "Bresser GmbH",
                         "MIEC, a wholly-owned subsidiary of the Company, sold all of its shares "
                         "in Meade Europe to Bresser"]
                title = r["缺失影响与建议"]
                sale = "MIEC 向 Bresser GmbH 出售所持 Meade Europe 权益"
                require(re.findall(r"建议写“([^”]+)”", title) == [f"Meade 8-K · {sale}（2009）"],
                        key + " seller and buyer in title")
                require("MIEC 将所持 Meade Europe 的全部权益售予 Bresser GmbH" in r["原文可支持"],
                        key + " seller and buyer in summary")
            else:
                terms = ["May 17, 2013", "$3.45", "end of July 2013", "shareholder approval",
                         "JOC North America LLC (“JOCNA”)", "wholly-owned merger subsidiary"]
                require("JOC North America LLC" in r["原文可支持"], key + " JOCNA in the release")
            require(all(t in text for t in terms), key + " archived passages")
        require(r["同址阅读日UTC"] == "2026-12-27" and r["同址正文"] == "原址公开文本可读" and
                [r[k] for k in HEADER[15:20]] == (GET if key == "JJUL" else [""] * 5),
                key + " do not infer HTTP responses from a reader")
    counts = Counter(r["披露编号"] for r in rows)
    require(sorted(counts.values()) == [1, 1, 1, 2, 2] and
            rows[1]["披露编号"] == rows[2]["披露编号"] and rows[3]["披露编号"] == rows[4]["披露编号"],
            "filings vs documents")
    keys = "|".join(r["来源键"] for r in rows[1:])
    plans = {r["提案号"]: r for r in read(HERE / "candidate-history.csv")}
    for code, pos in [("CNH-001", "64.5"), ("CNH-002", "123.16")]:
        require(plans[code]["依据键"] == keys and plans[code]["定位ID"] == locator(pos), code)
    return lines


def check_pdf(rows, lines):
    import pymupdf
    urls = {r["原址"] for r in rows}
    with pymupdf.open(ROOT / "originals/draft-2.pdf") as doc:
        links = [(p.number + 1, x) for p in doc for x in p.get_links() if x.get("uri") in urls]
    require(len(links) == 5, "all seven addresses searched")
    for r in rows:
        if not r["书目定位"]:
            continue
        s = lines[r["书目定位"]]
        left, top, right, bottom = map(float, s["左上右下pt"].split())
        mid = (top + bottom) / 2
        matches = [x for p, x in links if p == int(s["PDF页"]) and x["uri"] == r["原址"]
                   and x["from"].y0 <= mid <= x["from"].y1 and x["from"].x0 < right and x["from"].x1 > left]
        require(len(matches) == 1 and str(matches[0]["xref"]) == r["书目注释xref"], r["来源键"] + " link")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="use PyMuPDF to verify the five draft links")
    args = parser.parse_args()
    rows = read(AUDIT)
    lines = check(rows)
    print("PASS 7 documents in 5 filings, 2 archive extracts, 2 proposals, 1 recorded GET. Offline.")
    if args.pdf:
        check_pdf(rows, lines)
        print("PASS 5 draft link boxes and URIs, 2 ledger-only URLs.")
