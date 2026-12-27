"""Build a trace from S00 captions to T07 records. Never infer a licence."""
import argparse
import csv
import io
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "review/figures/rights.csv"
EXCEPTIONS = {
    19: ("T07-F0084", "CN2658763Y", "专利号、转角镜、附图", "专利 PDF 第 4、7 页，三幅图仅示两种角度。核原版裁切。"),
    78: ("T07-F0087", "Rick Fienberg", "托兰斯、署名、报道", "三版报道指向同一放大图路径。二稿使用640×480全幅，已对读署名及可见图框。"),
    108: ("T07-F0083", "180SAW", "天虎、B09、海报", "核发布版次、作者和原始发布地址。"),
}
VECTORS = {
    94: "F-6647ee4cf22e", 96: "F-3574d18f97dd", 98: "F-f9d6f4bf2d99",
    106: "F-f3a59c4bcb2f", 107: "F-09fa3926d248",
}
DRAWINGS = {
    94: "155 mm 样品。逐波长追到同一序列号报告和绘图源数据。",
    96: "检查 36×24 与 44×33 画幅、两个圆的直径及比例，复算见 CAL-A。",
    98: "对准平场镜肩位、传感器与行程标记，查附件说明和绘图版本。",
    106: "确认对焦曲线属于示意，核各区坐标和最佳焦点的定义。",
    107: "查 90SAP 与 110SAW 的片数和组别来源，核示意与真实处方的界线。",
}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, field):
    with (ROOT / path).open(encoding="utf-8-sig", newline="") as f:
        records = list(csv.DictReader(f))
    index = {r[field]: r for r in records}
    check(len(index) == len(records), f"duplicate key in {path}")
    return index


def build():
    art = read("research/images/F-e58566967f92.csv", "图片编号")
    rights = read("research/images/F-ef53ac2209e9.csv", "编号")
    exported = read("data/images.csv", "image_id")
    archive = read("research/catalog.csv", "sha256_original")
    lines = read("research/science/F-bddb7fee13b6.csv", "定位ID")
    captions = read("research/science/F-b1909189c094.csv", "图号")
    check(art.keys() == rights.keys() == exported.keys() and len(art) == 342, "image inventory")
    check(len({a["SHA256"] for a in art.values()}) == 342, "non-unique image hash")
    for key, a in art.items():
        row, status = exported[key], rights[key]
        check(row["file_id"] == "F-e58566967f92", key)
        check(row["source_key"] == a["来源键"], key)
        check(row["rights"] == a["版权或授权状态"] == status["状态"], key)
        check(row["source_url"] == a["来源网页"] == status["来源"], key)
        check(a["原作者或机构"] == status["署名线索"], key)
        check(a["本地保存路径"] == status["路径"], key)
        item = archive[a["SHA256"]]
        check(item["file_id"] == "F-" + a["SHA256"][:12], key)
        check(item["stored_path"].endswith("/" + a["本地保存路径"]), key)
    check(sorted(map(int, captions)) == list(range(1, 110)), "caption numbering")
    for field, kind in (("图注", "图注"), ("署名", "图源")):
        linked = {r[field+"ID"] for r in captions.values()}
        check(linked == {x for x, r in lines.items() if r["类型"] == kind}, field)

    table = [["figure", "caption_loc", "credit_loc", "method", "image_id", "record_id",
              "source_key", "archive_file_id", "credit_lead", "source", "recorded_rights",
              "check_next", "unresolved_fallback", "permission_document", "publication_status"]]
    methods, disposition = Counter(), Counter()
    for label, r in sorted(captions.items(), key=lambda pair: int(pair[0])):
        n = int(label)
        for field in ("图注", "署名"):
            line = lines[r[field+"ID"]]
            check(line["原文合行"] == r[field], label)
            check(line["PDF页"] == r["PDF页" if field == "图注" else "署名页"], label)
        old = re.search(r"(旧图\d+)$", r["署名"])
        caption = re.sub(r"^图\s*\d+\s*", "", r["图注"])
        why = ""
        if old:
            keys = [k for k, a in art.items() if a["来源键"] == old.group(1)]
            check(len(keys) == 1, (label, keys))
            key, method = keys[0], "署名中的旧图号"
        elif n in EXCEPTIONS:
            key, marker, method, why = EXCEPTIONS[n]
            check(marker in caption and marker in str(art[key]), label)
        elif n in DRAWINGS:
            check("绘制" in r["署名"], label)
            method, key = "稿内绘图", ""
        else:
            keys = [k for k, a in art.items()
                    if caption == a["产品型号或图组"] + " · " + a["图片内容"]]
            check(len(keys) == 1, (label, keys))
            key, method = keys[0], "型号与图注描述唯一相符"
        methods[method] += 1
        if key:
            a, row = art[key], exported[key]
            state = row["rights"]
            source = row["source_url"]
            credit = a["原作者或机构"]
            file_id = archive[a["SHA256"]]["file_id"]
            record_id, source_key = row["id"], row["source_key"]
            if "事先书面" in state:
                why += "核出版方事先书面许可及摄影权利。"
                alternate = "删去图像，保留引用和文字观察。"
                disposition["书面要求"] += 1
            elif "原稿重绘" in state:
                why += "核编辑者、引图及底层数据，检查重绘版本。"
                alternate = "核准数据后独立制图，或只留文字和出处。"
                disposition["旧图重绘"] += 1
            else:
                why += "核作者、发布方与所用版本及裁切许可。"
                alternate = "撤图改引来源，或另取获准资料。"
                disposition["其余图件"] += 1
            if n == 45:
                why += "F0133 同画面，勿重复授权计数。"
            if n == 95:
                why += "F0121 同源线索，三版字节不等。"
            if n == 99:
                credit = "Scope Views（摄影另核）"
                why += "评测提及 Richard Lynch 提供部分照片，图 99 左右两幅各核归属。"
            if n == 109:
                why += "只能说明现款，勿回投到 2014 年。"
        else:
            credit, source = "绘制者和底层数据作者待核", "第二稿图注与署名"
            record_id = source_key = ""
            file_id = VECTORS[n]
            state = "未见对应 T07 单件许可"
            why = DRAWINGS[n] + "核绘制者权利。"
            alternate = "核准后重绘，或改用文字、公式。"
            disposition["稿内绘图"] += 1
        table.append([label, r["图注ID"], r["署名ID"], method, key, record_id, source_key, file_id,
                      credit, source, state, why, alternate, "", "待核，未放行"])
    check(len({r[4] for r in table[1:] if r[4]}) == 104, "duplicate or missing candidate")
    check(len({r[7] for r in table[1:] if r[7]}) == 109, "missing archive original")
    return table, methods, disposition


def run(write=False):
    table, methods, disposition = build()
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(table)
    if write:
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        TARGET.write_bytes(stream.getvalue().encode("utf8"))
    check(TARGET.read_text(encoding="utf8") == stream.getvalue(), "rights.csv differs")
    print("PASS 342 T07 records, 109 caption-credit pairs, 104 T07 images, 5 SVGs, 0 cleared")
    print(dict(methods), dict(disposition))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args().write)
