"""Check case IDs, references and numerical relationships. No network or downloads."""
from collections import Counter
from datetime import date, datetime
from decimal import Decimal
import re
from urllib.parse import urlsplit

from review_map import ROOT, check, read, split, uniq


CASES = ROOT / "research/cases"


def case(name, count, optional=()):
    records = read(CASES / f"{name}.csv")
    check(len(records) == count, (name, "count"))
    for i, row in enumerate(records, 2):
        check(all(v.strip() or k in optional for k, v in row.items()), (name, i))
        for k in ("url", "page", "file_url"):
            if row.get(k) and not row[k].isdigit():
                u = urlsplit(row[k])
                check(u.scheme in {"https", "http"} and u.hostname and not u.username, (name, i, k))
    return records


def posts():
    cn = uniq(case("L02-posts", 28, {"edit_seen", "stated_role"}), "post")
    for n in range(1, 29):
        r = cn[str(n)]
        page = 1 if n <= 25 else 2
        link = "https://www.cloudynights.com/forums/topic/514014-clone-wars/"
        if page == 2:
            link += "page/2/"
        check(r["page"] == str(page) and r["source_id"] == "L02-CN514014", n)
        check(r["url"] == link + "#:~:text=%23" + str(n), n)
        posted = date.fromisoformat(r["posted"])
        if r["edit_seen"] == "有编辑标记，时间待核":
            check(n == 21, ("undated edit", n))
        elif r["edit_seen"]:
            check(date.fromisoformat(r["edit_seen"]) >= posted, n)
    prices = case("L02-prices", 8)
    check(len({(r["brand"], r["model"]) for r in prices}) == 8, "price items")
    check(Counter(r["aperture_mm"] for r in prices) == {"115": 4, "130": 4}, "aperture groups")
    for r in prices:
        check(r["post"] == "1" and r["kind"] == "楼主列价" and int(r["listed_dollar"]) > 0, r)
        check(all(r[k] == cn["1"][k] for k in ("source_id", "posted")), r)

    events = case("L07-events", 59, {"edit_seen", "ask_CNY"})
    by_post = {r["source_id"] + "#" + r["post"]: r for r in events}
    sources = {r["source_id"] for r in events}
    check(len(by_post) == len(uniq(events, "pid")) == 59 and len(sources) == 13, "Mufu post keys")
    for key, r in by_post.items():
        m = re.fullmatch(r"https://bbs\.imufu\.cn/thread-(\d+)-\d+-1\.html#pid(\d+)", r["url"])
        check(m and "L07-MUFU-" + m[1] == r["source_id"] and m[2] == r["pid"], key)
        stamp = datetime.fromisoformat(r["posted"])
        check(2014 <= stamp.year <= 2016 and int(r["post"]) > 0, key)
        if r["edit_seen"]:
            check(datetime.fromisoformat(r["edit_seen"]) >= stamp, (key, "edit time"))
        origin = r["source_id"].replace("305969", "305961")
        check(r["origin_thread"] == origin and origin in sources, (key, "repost"))
    asking = {k: re.findall(r"\d{4}", r["ask_CNY"]) for k, r in by_post.items() if r["ask_CNY"]}
    check(asking == {"L07-MUFU-294397#1": ["4480", "4680"],
                     "L07-MUFU-382222#1": ["4980", "4780"]}, "reported prices")
    roles = uniq(case("M01-roles", 8), "stage")
    linked = set()
    for role in roles.values():
        for field in ("first_source", "second_source"):
            cited = split(role[field])
            check(cited <= by_post.keys() | {"R79"}, (role["stage"], field))
            linked.update(cited)
    article = (CASES / "M01-70sa.md").read_text(encoding="utf-8")
    check("R79" in linked and "[R79](https://www.sky-rover.com/shownew.asp?hqId=787)" in article,
          "R79 cross-reference")
    print("PASS 28 CN posts, 8 list prices, 59 Mufu entries in 13 threads, "
          f"8 stages with {len(linked)} distinct keys")


def sources():
    archive = uniq(read(ROOT / "research/catalog.csv"), "sha256_original")
    art = uniq(read(ROOT / "research/images/F-e58566967f92.csv"), "图片编号")
    old = case("history-sources", 7, {"catalog_exact_match"})
    sky = case("sky-sources", 34, {"catalog_exact_match", "exif_datetime_if_read"})
    travel = case("SR-70-sources", 13, {"file_url", "prior_id"})
    records = uniq(old + sky + travel, "source_id")
    matches = 0
    for key, r in records.items():
        h = r["sha256"]
        check(re.fullmatch("[0-9a-f]{64}", h) and int(r["bytes"]) > 0, key)
        check(date.fromisoformat(r["accessed"]) == date(2026, 12, 26), key)
        archived = archive.get(h, {}).get("file_id", "")
        if key in art:
            a = art[key]
            check(archived and h == a["SHA256"] and r["prior_id"] == a["来源键"], key)
            check(a["来源网页"] == r["page"] and r["file_url"], key)
        else:
            check(archived == r.get("catalog_exact_match", ""), ("archive", key))
        matches += bool(archived)
    check(sum(r["source_id"] in art for r in travel) == 8, "T07 travel sources")
    h01 = case("H01-ed80", 15, {"amount_USD"})
    check(len({(r["source_id"], r["locator"]) for r in h01}) == 15, "listing locator")
    origins = {r["source_id"]: r["origin"] for r in h01}
    check(origins["T07-C014"] == origins["T07-C018"] == "Trusock", "same reviewer")
    check(origins["H01-ENG"] == origins["H01-CN900"], "same narrative")
    check([r["amount_USD"] for r in h01 if r["source_id"] == "H01-FAAC09"] == ["", ""],
          "no verified September price")
    for r in h01:
        if r["source_id"].startswith("T07-"):
            check(r["source_id"] in records, "PDF reference")
    h02 = uniq(case("H02-115", 9), "field")
    article = (CASES / "H02-115.md").read_text(encoding="utf-8")
    for r in h02.values():
        check(split(r["source_sky"]) <= records.keys(), r["field"])
        for s in split(r["source_at"]):
            check(s in records or s in {"H02-AT115", "H02-RED"} and s in article, s)
    print(f"PASS 15 H01 records, 9 H02 fields, {len(records)} source fingerprints, "
          f"{matches} archive matches including 8 T07 items")
    return records


def spots(manifest):
    rows = case("SR-spot", 6)
    for n, (row, image_height) in enumerate(zip(rows, ("0", "8.3", "13.8", "19.4", "23.4", "27.5")), 1):
        check(row["position"] == str(n) and Decimal(row["pro_ima_mm"]) == Decimal(image_height), n)
        check(row["pro_reference"] == "主光线" and row["saw_reference"] == "Centroid", n)
        for col, src in (("source_pro", "SR-PRO-G"), ("source_saw", "SR-355A")):
            check(row[col] == src and src in manifest, col)
        for field in ("ima_mm", "rms_radius_um", "geo_radius_um"):
            pro, saw = (Decimal(row[model + "_" + field]) for model in ("pro", "saw"))
            check(pro.is_finite() and pro >= 0 and pro == saw, (n, field))
        check(Decimal(row["pro_geo_radius_um"]) >= Decimal(row["pro_rms_radius_um"]) > 0, n)
    diameter = Decimal(rows[-1]["saw_ima_mm"]) * 2
    check(diameter == 55 and diameter**2 == 44**2 + 33**2, "field diagonal")
    print("PASS 18 displayed numerical pairs, distinct reference labels, 55 mm diagonal")


if __name__ == "__main__":
    posts()
    spots(sources())
