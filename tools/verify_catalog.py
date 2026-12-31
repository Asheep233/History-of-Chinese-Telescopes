"""独立核对第二稿天虎目录、样机配置和计算。默认离线，只读 S00、锁定稿和锁定说明。"""
import argparse
import csv
import hashlib
import math
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal as D
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "review" / "independent"
S00 = ROOT / "research" / "science" / "F-bddb7fee13b6.csv"
RECORD = HERE / "catalog-input.csv"
LOCK = HERE / "catalog-lock.md"
PRICES = [4980, 3150, 2480, 3980, 3680, 4100, 4680, 7830, 7532, 4666, 7280, 7871]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def catalog_checks(rows, source):
    # 原帖分列结果在复核表，按年份筛选附录再一对一核型，防止只核总数。
    appendix = {k: v.split("｜") for k, v in source.items()
                if 135 <= int(k[4:7]) <= 138 and "｜" in v}
    original = {k: v for k, v in appendix.items() if v[0] == "2010"}
    catalog = [r for r in rows if r["类别"] == "内销目录"]
    check(Counter(r["附录定位"] for r in catalog) == Counter(original.keys()),
          "2010目录位置缺漏或重复")
    check(Counter(v[2] for v in original.values()) ==
          Counter(旗云=11, 刀锋=8, 狙击手=11, 徒步=5, 红山=4, ED=6, 附件=12), "系列分布")
    kinds = Counter(v[4].split("，")[0] for v in original.values())
    check(kinds == Counter(双筒=33, 观靶=6, 天文观测=6, 配件=12), "2010目录分类")
    for r in catalog:
        _, _, family, model, _, _ = original[r["附录定位"]]
        item = model if family in {"ED", "附件"} else family + " " + model
        check(r["对象"] == item, ("附录型号", r["复核编号"], item))
        if family == "ED":
            marks = source[r["正文定位"].split("|")[0]].split("｜")
            check(marks[0] == r["口径mm"] + "ED F" + r["焦比数"], marks)
            check(marks[1] == r["焦距mm"] + " mm", marks)
    knife = {r["结构与配置"] for r in catalog if r["对象"] in {"刀锋 8x42中调", "刀锋 8x42"}}
    check(knife == {"保罗中调", "屋脊中调"}, "刀锋同规格两型")
    print("2010", dict(kinds), "合计", len(catalog), "其中六配置、四种ED")

    quotes = [r for r in rows if r["类别"] == "玩家报价"]
    check([int(r["价格元"]) for r in quotes] == PRICES, "2022报价原次序或金额")
    offer = {k: v[3] for k, v in appendix.items() if v[2] == "报价断面"}
    check({r["附录定位"]: r["对象"] for r in quotes if r["附录定位"]} == offer, "报价定位")
    missing = Counter(r["对象"] for r in quotes) - Counter(offer.values())
    check(len(offer) == 11 and missing == Counter({"70SA V4": 1}), "2022款项差集")
    normalized = source["B2-P111-L006"].replace(" ", "")
    for i in (3, 4, 6):
        check(quotes[i]["对象"].replace(" ", "") + "列" + str(PRICES[i]) in normalized, "正文80报价")
    check("4100元" in normalized, "套装价")
    print("2022", len(quotes), "项，附录", len(offer), "项，缺", dict(missing),
          "套装较ED APO、APO分别多", PRICES[5] - PRICES[4], PRICES[5] - PRICES[3], "元")


def numerical_checks(rows):
    nominal = Counter()
    rounded = []
    for r in rows:
        if not r["焦距mm"]:
            continue
        diameter, focal, ratio = (D(r[k]) for k in ("口径mm", "焦距mm", "焦比数"))
        delta = focal - diameter * ratio
        nominal[r["焦距依据"]] += 1
        # 标称数只检验是否能以给定小数位表达。不是验收公差。
        if r["焦距依据"] == "推算":
            check(delta == 0, ("推算错误", r["复核编号"]))
        elif delta:
            half = D("0.5") * D(10) ** ratio.as_tuple().exponent
            check(abs(delta) <= D("0.5") or abs(focal / diameter - ratio) <= half,
                  ("名义值需复查", r["复核编号"]))
            rounded.append((r["对象"], str(delta)))
    print("焦距记录", dict(nominal), "非零 f−D×N，mm", rounded)
    table = {r["复核编号"]: r for r in rows}
    for number, extra in {"K102": "2.3", "K106": "3.0", "K111": "0.35",
                          "K128": "1.1", "K136": "0.3", "K157": "4.1"}.items():
        row = table[number]
        check(D(row["净重kg"]) + D(extra) == D(row["含件重kg"]), ("重量", number))
    gap = D(table["K106"]["含件重kg"]) - D(table["K105"]["含件重kg"])
    print("155两份整机标值差", gap, "kg，未对齐附带器件")
    focals = [D(table[n]["焦距mm"]) * D("0.8") for n in ("K106", "K151")]
    check(focals[1] == D(table["K157"]["焦距mm"]), focals)
    print("155与180配0.8×", *focals, "mm，差", focals[1] - focals[0], "mm")
    scale = math.degrees(1) * 3.6 / 350
    qwidth, qheight = 3032 * 0.0078, 2016 * 0.0078
    radius = lambda x, y: math.hypot(x, y) / 2
    print("70/350名义采样 ″/px", *(round(scale * p, 5) for p in (6.55, 7.8)))
    print("QHY8L有效面宽、高、半对角 mm", qwidth, qheight, round(radius(qwidth, qheight), 5))
    print("36×24与44×33半对角差 mm", round(radius(44, 33) - radius(36, 24), 5))
    print("回帖间隔 min", (17 * 60 + 58) - (15 * 60 + 31), "V3肩差 mm", D("93.78") - D("75.08"))
    print("110SAW接口肩差 mm", 62 - 55, "180SAW目视另移走100 mm后", D("156.6") + 100)


def fetch_image(item):
    # 仅在操作者明确选择 --images 时核对锁定说明中的厂家公开图。无本地文件输出。
    from PIL import Image

    key, url, size, width, height, expected = item
    check(url.startswith("http://www.sky-rover.com/kindeditor/attached/image/"), key)
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=35) as response:
        data = response.read(16_000_001)
    check(str(len(data)) == size and hashlib.sha256(data).hexdigest() == expected, ("图件变更", key))
    with Image.open(BytesIO(data)) as image:
        check(image.size == (int(width), int(height)), ("图件尺寸", key))
        if key.startswith("J"):
            exif = image.getexif()
            camera = exif.get_ifd(34665)
            print(key, image.size, exif.get(272), exif.get(305),
                  camera.get(36867), camera.get(33434), camera.get(34855))
            if key == "J1":
                check((exif.get(272), camera.get(33434), camera.get(34855)) ==
                      ("Canon EOS 6D", 301, 400), "佳能照片元数据")
        image.verify()
    return key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", action="store_true", help="联网复查厂站图件，需要 Pillow")
    options = parser.parse_args()
    lock = LOCK.read_text(encoding="utf-8")
    for path in (S00, RECORD, Path(__file__)):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        check(f"{path.name} | {digest}" in lock, ("文件哈希不符", path))
    source = {r["定位ID"]: r["原文合行"] for r in read_csv(S00)}
    rows = read_csv(RECORD)
    for i, row in enumerate(rows, 1):
        check(row["复核编号"] == f"K{i:03d}" and None not in row, ("行号或列数", i))
        check(all(row[k] for k in ("对象", "独立意见", "核对结果及限度", "证据键", "证据位置")), i)
        check(row["正文定位"] or row["附录定位"], ("空定位", i))
        for k, lo, hi in (("正文定位", 110, 118), ("附录定位", 135, 140)):
            for key in filter(None, row[k].split("|")):
                check(key in source and lo <= int(key[4:7]) <= hi, ("位置", i, key))
        for key in row["证据键"].split("|"):
            check(f"[{key}](" in lock, ("无来源键", i, key))
    catalog_checks(rows, source)
    numerical_checks(rows)
    images = re.findall(r"^\| \[([A-Za-z0-9]+)\]\(([^)]+)\) \| (\d+) \| (\d+)×(\d+) \| ([a-f0-9]{64}) \|$",
                        lock, re.MULTILINE)
    check(len(images) == len({x[0] for x in images}) == 25, ("图件清单", len(images)))
    if options.images:
        with ThreadPoolExecutor(max_workers=3) as pool:
            print("图件字节及尺寸复查", len(list(pool.map(fetch_image, images))))
    print("离线复核表", len(rows), "行。此程序不裁定史实或版本归属。")


if __name__ == "__main__":
    main()
