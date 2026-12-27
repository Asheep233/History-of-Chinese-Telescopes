"""Editable SVG reading proofs. All coordinates are local, all text is live."""
from html import escape
from math import atan, degrees, hypot, radians, tan

from check_addenda import proof, proposals, report_values
from check_bibliography import ROOT, read
from check_catalog_proofs import figure
from check_focus_map import grid

PAPER, INK, MUTED, LINE = "#fffefd", "#142e42", "#415d6a", "#cbd9de"
TEAL, COPPER, BLUE, PALE = "#006d62", "#a04221", "#235cbe", "#edf5f4"
W = 1160
FIG = ROOT / "review" / "figures"


class Page:
    """One diagram with a shared margin, title and interpretation note."""

    def __init__(self, ident, title, description, height=610):
        self.h = height
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
            f'width="{W}" height="{height}" role="img" aria-labelledby="t d" xml:lang="zh-CN">',
            f'<title id="t">图 {ident}　{escape(title)} · 读数校样</title>',
            f'<desc id="d">{escape(description)}</desc>',
            '<g font-family="Microsoft YaHei, Noto Sans CJK SC, Noto Sans SC, sans-serif">']
        self.box(0, 0, W, height, PAPER)
        self.text(48, 54, title, 32, bold=True)
        self.text(1112, 51, f"图 {ident}   /   校样", 21, TEAL, "end", True)
        self.rule(48, 84, 1112, 84, INK, 2)

    def text(self, x, y, value, size=22, color=INK, anchor="start", bold=False):
        self.svg.append(f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">'
                        f'{escape(str(value))}</text>')

    def rule(self, x1, y1, x2, y2, color=LINE, width=1.5, dash="none"):
        self.svg.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" '
                        f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def box(self, x, y, w, h, fill, border="none"):
        self.svg.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" '
                        f'fill="{fill}" stroke="{border}" stroke-width="2"/>')

    def ring(self, x, y, r, stroke, fill="none", width=3, dash="none"):
        self.svg.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:.6f}" stroke="{stroke}" '
                        f'fill="{fill}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def finish(self, note):
        self.rule(48, self.h-78, 1112, self.h-78)
        self.text(48, self.h-32, note, 20, MUTED)
        return "\n".join(self.svg + ["</g></svg>"])


def tubes():
    data = read(FIG / "short-tubes.csv")
    series = [(int(q["口径mm"]), q["标称焦比"], int(q["明列焦距mm"])) for q in data]
    p = Page("30", "四款天虎 ED 的标称焦距", "按口径递增，四款原焦距依次为 420、560、714、770 毫米。")
    p.text(48, 134, "口径 mm", 20, MUTED)
    p.text(188, 134, "焦比", 20, MUTED)
    p.text(320, 134, "原焦距 mm", 20, MUTED)
    for i in range(0, 801, 200):
        x = 320 + 0.9*i
        p.rule(x, 160, x, 458, INK if i == 0 else LINE)
        p.text(x, 497, i, 20, MUTED, "middle")
    for i, (d, n, f) in enumerate(series[:4]):
        y = 196 + 76*i
        p.text(48, y+9, d, 26, bold=True)
        p.text(188, y+9, "F"+n, 24)
        p.box(320, y-12, 0.9*f, 24, TEAL)
        p.text(337+0.9*f, y+9, f, 25, TEAL, bold=True)
    a = p.finish("四个焦距均取自产品参数。横条表示原焦距，镜筒长度须另从结构图或实物核对。")

    p = Page("32", "同为 110 毫米口径，换一支镜子能看多宽？",
             "两圈直径按 27 毫米光阑的真视场估值成比例绘制。倍率另用 10 毫米目镜计算。")
    p.text(48, 135, "型号及原焦距", 20, MUTED)
    p.text(455, 135, "10 mm 目镜", 20, MUTED, "middle")
    p.text(840, 135, "27 mm 视场光阑", 20, MUTED, "middle")
    for i, (name, (_, n, f), color) in enumerate(zip(("Megrez 110", "天虎 110ED"),
                                                     (series[4], series[3]), (TEAL, BLUE))):
        y = 247 + i*184
        angle = degrees(2*atan(13.5/f))
        p.text(48, y-6, name, 26, bold=True)
        p.text(48, y+36, f"{f} mm    F{n}", 23, MUTED)
        p.text(455, y+12, f"{f/10:g}×", 32, color, "middle", True)
        p.ring(840, y, 35*angle, color)
        p.text(840, y+10, f"≈ {angle:.2f}°", 26, color, "middle", True)
    b = p.finish(f"两支原焦距相差 {series[3][2]-series[4][2]} mm。倍率与视场分开举例，圆直径按无畸变投影的视场角绘制。")
    return a, b


def triplets():
    p = Page("37", "115 毫米级产品，先认清出售的部件",
             "天虎、Astro-Tech、Altair 三款整镜列 805 毫米。TS 单售连座物镜列 800 毫米。")
    for x, label in zip((48, 455, 814), ("型号与原焦距", "物镜说明（网页用词）", "配置或销售方式")):
        p.text(x, 130, label, 21, MUTED)
    items = (("天虎 115 APO", "三片，含一片 ED", "2.5 英寸调焦座", 805),
             ("AT115EDT", "三片，中片 FK-61", "3.2 英寸调焦座", 805),
             ("TS  APO115F7-O", "三片，连座物镜", "单售，筒侧 M125×1", 800),
             ("Altair Wave 115", "三片，列 SFPL-53", "附光学检测报告", 805))
    for i, (name, lens, kit, f) in enumerate(items):
        y = 200 + i*93
        shade = COPPER if f == 800 else TEAL
        if f == 800:
            p.box(28, y-54, 1104, 93, "#fbf0e9")
        p.rule(48, y-54, 1112, y-54)
        p.text(48, y, name, 23, bold=True)
        p.text(406, y, f"{f} mm", 24, shade, "end", True)
        p.text(455, y, lens, 23)
        p.text(814, y, kit, 23)
    return p.finish("按各自商品页摘记。TS 的整镜另查，玻璃牌号、镜筒配置和供货批次须分别核对。")


def defocus():
    p = Page("84", "同样偏离焦面 50 微米，光斑有多大？",
             "两列分别画几何离焦直径与理想圆孔在焦点的第一暗环直径，直径共用一把尺。", 666)
    for x, label, formula in ((380, "几何离焦直径", "50 μm ÷ N"),
                              (856, "正焦第一暗环直径", "2.44 × 0.55 μm × N")):
        p.text(x, 126, label, 24, INK, "middle", True)
        p.text(x, 163, formula, 21, MUTED, "middle")
    p.rule(610, 112, 610, 552)
    p.rule(48, 374, 1112, 374)
    for y, n in ((272, 5), (474, 9)):
        p.text(48, y+9, f"F{n}", 28, bold=True)
        for x, value, color in ((286, 50/n, TEAL), (758, 2.44*0.55*n, BLUE)):
            p.ring(x, y, 7*value, color)
            p.rule(x-7*value, y, x+7*value, y, color, 2)
            p.text(x+116, y+9, f"{value:.2f} μm", 26, color, bold=True)
    return p.finish("N 为焦比数。两列按相同比例画直径。右列取 550 nm 理想圆孔，两种直径不能直接相加。")


def corners():
    p = Page("96", "圆能盖住四个角吗？", "两个矩形都与各自的圆同心。按同一比例画出半对角线和名义圆。", 710)
    for cx, w, h, d in ((310, 36, 24, 45), (850, 44, 33, 55)):
        cy, scale = 340, 6
        a, b = w*scale/2, h*scale/2
        half = hypot(w, h)/2
        p.text(cx, 133, f"{w} × {h} mm     /     直径 {d} mm", 24, INK, "middle", True)
        p.box(cx-a, cy-b, 2*a, 2*b, PALE, INK)
        p.ring(cx, cy, d*scale/2, TEAL, dash="12 6" if d == 45 else "none")
        p.rule(cx, cy, cx+a, cy-b, COPPER, 3)
        for x, y in ((cx, cy), (cx+a, cy-b)):
            p.ring(x, y, 4.5, COPPER, COPPER, 1)
        p.text(cx, 556, f"半对角线  {half:.3f} mm", 23, MUTED, "middle")
        p.text(cx, 599, f"径向余量  {d/2-half:.3f} mm", 25, TEAL, "middle", True)
    return p.finish("画幅与名义圆同心。余量等于圆半径减半对角线。过角只说明几何覆盖，照度和像质另测。")


def chains():
    p = Page("98", "调焦与配间距是两件事",
             "上排是随调焦管移动的附件与相机组合，下排是前后群相对固定、移动相机的例子。", 678)
    p.text(48, 132, "A   外接平场镜", 24, bold=True)
    p.text(48, 396, "B   一体式原生平场", 24, bold=True)
    for y in (210, 474):
        p.rule(48, y, 1092, y, MUTED, 2, "9 7")
        p.rule(1032, y-35, 1032, y+35, INK, 6)
        p.text(1032, y-56, "感光面", 21, INK, "middle")
    for y, x, w, title, color in (
            (210, 48, 211, "物镜与镜筒", INK), (210, 275, 112, "调焦座", INK),
            (210, 412, 137, "调焦管", TEAL), (210, 568, 158, "平场镜", TEAL),
            (210, 745, 229, "转接环等", TEAL),
            (474, 48, 474, "前后群联合设计，间距由厂方确定", INK),
            (474, 538, 137, "调焦座", INK), (474, 701, 273, "调焦管与转接环", TEAL)):
        p.box(x, y-32, w, 64, color)
        p.text(x+w/2, y+7, title, 21, "#ffffff", "middle")
    for y, x in ((298, 412), (562, 701)):
        p.rule(x, y, 1032, y, TEAL, 3)
        for end, sign in ((x, 1), (1032, -1)):
            for dy in (-9, 9):
                p.rule(end, y, end+sign*15, y+dy, TEAL, 3)
        p.text(x-24, y+7, "随调焦一起移动", 21, TEAL, "end")
    p.rule(726, 163, 726, 266, COPPER, 3)
    p.rule(726, 266, 1032, 266, COPPER, 3)
    p.rule(1032, 245, 1032, 266, COPPER, 3)
    p.text(726, 154, "规定肩位", 21, COPPER, "middle")
    p.text(880, 154, "规定工作距离", 20, COPPER, "middle")
    p.rule(48, 342, 1112, 342)
    return p.finish("只示意两种机构，方框宽度不代表实际尺寸。一体式系统也要留足调焦行程。另接减焦镜时重查间距。")


def distances():
    p = Page("98 · 附", "从哪里量到感光面？", "Esprit 150 ED 手册的两套外接附件。下行起点与上行不同。")
    for y, part, base, length, color in (
            (216, "双片平场镜", "镜座边缘", 98, TEAL),
            (416, "0.77× 减焦兼平场镜", "M78×1 外螺纹起始边", 90, BLUE)):
        x = 1040 - 6*length
        p.text(48, y-38, part, 24, bold=True)
        p.text(48, y+6, "手册第 9 页" if length == 98 else "手册第 12 页", 21, MUTED)
        p.box(x-84, y-62, 84, 99, PALE)
        p.rule(x, y-71, x, y+42, color, 4)
        p.rule(1040, y-71, 1040, y+42, INK, 5)
        p.rule(x, y, 1040, y, color, 3)
        p.text((x+1040)/2, y-22, f"{length} mm", 31, color, "middle", True)
        p.text(x, y+79, base, 22, color, "middle", True)
        p.text(1040, y+79, "感光面", 22, INK, "middle")
    p.rule(48, 320, 1112, 320)
    return p.finish("SL131119 版。上行另列的 100 mm 从末片量起。两处相差的 2 mm 不能当作调焦容差。")


def section():
    p = Page("106", "沿过中心直线的最佳焦位变化示意",
             "倾斜、二次场曲与无焦位变化的三个独立理想算例，截线位置有正负。", 678)
    p.text(48, 128, "相对中心的最佳焦位 / μm", 21, MUTED)
    for v in (-16, -8, 0, 8, 16):
        y = 334 - 10*v
        p.rule(119, y, 767, y)
        p.text(96, y+7, v, 21, MUTED, "end")
    for x in (-18, -9, 0, 9, 18):
        sx = 443 + x*18
        p.rule(sx, 174, sx, 494, MUTED if not x else LINE)
        p.text(sx, 533, f"{x:+d}" if x else "0", 21, MUTED, "middle")
    p.text(443, 579, "沿截线的有符号距离 x / mm", 22, INK, "middle")
    tan_angle = 1000*tan(radians(.05))
    p.rule(119, 334+180*tan_angle, 767, 334-180*tan_angle, TEAL, 4)
    # A quadratic Bezier through (+/-18,12.96) with its vertex at (0,0).
    p.svg.append(f'<path d="M119 204.4 Q443 463.6 767 204.4" stroke="{COPPER}" '
                 'stroke-width="4" fill="none" stroke-dasharray="12 5"/>')
    p.rule(119, 334, 767, 334, BLUE, 4, "3 6")
    for y, title, note, color, dash in (
            (193, "倾斜 0.05°", "跨 36 mm 差 31.4 μm", TEAL, "none"),
            (320, "二次场曲", "举例取 x²/25，单位 μm", COPPER, "12 5"),
            (447, "焦位不变", "仍可能有跟踪拖线", BLUE, "3 6")):
        p.rule(824, y-8, 871, y-8, color, 4, dash)
        p.text(892, y, title, 24, color, bold=True)
        p.text(824, y+42, note, 20, MUTED)
    return p.finish("三个独立算例。斜线取平面最大坡度方向。无可测坡度时沿画幅长边取样，实测应另查其他方向。")


def nine():
    p = Page("106 · 附", "同一批穿焦帧，九处一起读",
             "九区模拟数据。每一帧同时取九个区域，各区用相同的五个焦位估计最小星点位置。", 644)
    p.text(48, 133, "相机纵坐标 y / mm", 20, MUTED)
    p.text(712, 133, "拟合最佳焦位 / μm", 24, bold=True)
    for (x, y), value in grid(0).items():
        sx, sy = 364 + x*11, 316 - 11*y
        p.box(sx-80, sy-52, 160, 104, "#fbf0e9" if value < 0 else PALE if value else "#f1f2f5")
        p.text(sx, sy+11, f"{int(value):+d}" if value else "0", 32,
               COPPER if value < 0 else TEAL if value else INK, "middle", True)
        if x == -15:
            p.text(90, sy+8, y, 22, MUTED, "end")
        if y == -10:
            p.text(sx, 512, x, 22, MUTED, "middle")
    p.text(364, 550, "相机横坐标 x / mm", 20, MUTED, "middle")
    for y, label, value in ((203, "第一组 · 相机 0°", "中心焦位取零"),
                            (337, "同帧读取九区", "每组用五个焦位"),
                            (471, "同一截线的左右端", "中行相差 20 μm")):
        p.text(712, y, label, 23, TEAL, bold=True)
        p.text(712, y+40, value, 22)
    return p.finish("模拟数据。横纵坐标仅标采样点，色块按正负分组。相机转动后，须在同一坐标系比较两次结果。")


def pages():
    patches, original = proposals()
    a, b = tubes()
    return {"30": a, "32": b, "37": triplets(), "84": defocus(),
            "87-90": proof(report_values(patches, original)),
            "96": corners(), "98": chains(), "98b": distances(), "106": section(),
            "106b": nine(), "107": figure(patches)}
