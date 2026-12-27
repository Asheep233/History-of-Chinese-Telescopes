# S01-T · #3　热致焦移与配合间隙的独立核算

## A　对读前记录

2026-12-26，UTC。收到的材料为第二稿页码、示例参数、厂商名与原件线索。记录 A 时未读提案的计算程序、说明或其输出。此前参与 S-D 的独立试做，接触过第二稿相关命题和原问题单，故本次独立性只针对**新增算例的推导和数值**。后续对读仅追加记录。

**结论。** 在等温、自由膨胀、固定共同镜片平面、准直入射的薄透镜模型中，升温 20 K 后，d 线近轴焦点沿光路移动约 +404 µm，探测器移动约 +330 µm，两者相差约 **+73 µm**。若只沿轴调探测器，需再远离镜片约 73 µm。玻璃与同心圈孔的直径间隙由 100 µm 增至约 128 µm，单边由 50 µm 增至约 **64 µm**。两项是不同方向的量，不能彼此相加。保留更多位数仅供对算。

### 定位和原件

- 第二稿段落索引 [F-bddb7fee13b6](../../research/science/F-bddb7fee13b6.csv) 中的 B2-P042-L005、B2-P079-L006/L007、B2-P080-L004/L010、B2-P081-L001/L003。原文 700 mm 杆、23 × 10⁻⁶ K⁻¹、降温 10 K 得 −161 µm，属长度变化。原文另有相同名义直径、系数差 10 × 10⁻⁶ K⁻¹、温差大小 20 K 的 80/150 mm 例，其差量绝对值分别为 16/30 µm。下文改用 S-FPL55、6061 和有初始间隙的升温例，不将其结果回填到原 S-FPL53 或降温命题。
- T-G，[OHARA 25-04，S-FPL55 单页表](https://www.ohara-inc.co.jp/assets/en/product/pdf/esfpl55.pdf#page=1)，Code(d) 439948。氦 d 线 587.56 nm 的目录折射率 1.438750。20–40 ℃ 的相对折射率温度系数 d 列为 −6.4 × 10⁻⁶ K⁻¹。20–30 ℃ 和 30–40 ℃ 的平均线膨胀系数分别为 142 和 143，另有 −30 至 +70 ℃ 的 141，三者单位均为 10⁻⁷ K⁻¹。PDF 的 SHA-256 为 `c06531f229882c03b367ce83d2abae3de953f78865255794c586fd4613210b4f`。
- T-R，[OHARA 技术说明 §2.1、2.5、2.6、3.5](https://www.ohara-inc.co.jp/en/product/technology/)。采用与玻璃同温的干空气，压强 101.3 kPa。相对系数已含空气影响，不能再扣一次空气项。厂方温度公式参考点为 25 ℃，故以 25 ℃ 为目录折射率锚点，并假设该温段内相对折射率线性。这一步是模型近似，20 ℃ 的值并非实测。另列直接拿目录值近似 20 ℃ 的结果。
- T-M，[Kaiser Aluminum，Soft Alloy Tube，第 13 页](https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1011/Kaiser_Aluminum_Soft_Alloy_Tube.pdf#page=13)，6061 管材典型物性，公制栏 20–100 ℃ 线膨胀系数 23.6 µm/(m·K)。以其代替 20–40 ℃ 局部值并用于镜圈是两项假设，缺实际批次、状态、环件测量和温段误差。PDF 的 SHA-256 为 `6f33553bc84f476d27920f199b644676a79c3a25c1e58cc969256231c029b45d`。
- 原件查阅日为 2026-12-26。数值来自两份厂商原表的页面核读，推导如下。20 ℃ 时长与初始焦距各为 700 mm，玻璃外径 150 mm、圈内径 150.10 mm，均为题设。

### 两次折射和两项尺寸差

取镜片平面为原点，沿出射光方向为正。令玻璃、铝的线应变分别为 εg、εm。将两个 10 K 温段的伸长相对共同初始长度相加，εg = (142 + 143) × 10⁻⁷ × 10 = 0.000285。εm = 23.6 × 10⁻⁶ × 20 = 0.000472。相对折射率的变化量 Δn = −0.000128，按上列线性锚点得 n₂₀ = 1.438782、n₄₀ = 1.438654。

取对称双凸薄透镜，初始曲率半径为 ±2(n₂₀ − 1)f₀，即 ±614.2948 mm。令光线高度 y = 1 mm，约化倾角 u = nθ。初始 u = 0，在同一平面依次折射两次，每次更新 u ← u − (n出 − n入)y/R，外介质相对折射率为 1。两面曲率半径均乘 (1 + εg)。末次折射后的交轴坐标为 −y/u。此法只用轴旁光线，不把玻璃外径当成通光口径。

消去 u 得 f₁ = f₀(1 + εg)(n₂₀ − 1)/(n₂₀ − 1 + Δn)。支承末端坐标 z₁ = L₀(1 + εm)，初始合焦，因此 Δz = f₁ − z₁。孔和玻璃直径分别乘各自的尺度，直径间隙 g₁ = B₀(1 + εm) − D₀(1 + εg)。初始两直径不同，若一律按 150 mm 代入差式，会漏掉 0.0472 µm。

| 模型，长度均用 µm | 焦点位移 | 探测器位移 | Δz | 玻璃增径 | 孔增径 | 末态直径间隙 | 末态单边间隙 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 两段相加，25 ℃ 锚点 | 403.819432 | 330.400000 | 73.419432 | 42.750000 | 70.847200 | 128.097200 | 64.048600 |
| 改用宽温区 141 | 401.718819 | 330.400000 | 71.318819 | 42.300000 | 70.847200 | 128.547200 | 64.273600 |
| 两段按各自起点连乘 | 403.833650 | 330.400000 | 73.433650 | 42.753046 | 70.847200 | 128.094154 | 64.047077 |
| 目录值近似 n₂₀ | 403.834338 | 330.400000 | 73.434338 | 42.750000 | 70.847200 | 128.097200 | 64.048600 |

- 只保留一阶量，Δz ≈ f₀[εg − Δn/(n₂₀ − 1)] − L₀εm = +73.301631 µm。与直接代回折射式相差 +0.117801 µm（代回值减一阶值）。保留分母不能消除材料输入和薄透镜近似的误差。
- 固定 n₂₀ 和设计焦距，各自单独把玻璃膨胀系数、铝膨胀系数、相对折射率温度系数提高 10⁻⁶ K⁻¹，Δz 的改变量依次为 +14.0041、−14.0000、−31.9328 µm，直径间隙的改变量依次为 −3、+3.002、0 µm。仅作有限扰动检查，厂商没有为本组合提供这样的误差限。
- 该例比较两个平衡态。不能推出管、圈、玻璃谁先响应，不能用于确认真实复消色差镜组焦移、角分辨率、装配无应力或环境适用范围。实际还需镜组处方、主平面移动、镜间距、支承和调焦机构、温度场、配合公差、偏心与压圈预紧。
- 同输入同模型对读数值以绝对容差 10⁻⁶ µm 加相对容差 10⁻¹² 为准。对展示舍入按末位半个单位核对。模型和取值不同须另列差因。基础恒等式以有理数检验，零温差、等比例且 Δn 为零、仅支承伸长、仅折射率下降四种极限均已检查。

### 独立复算代码

用 Python 3 标准库执行下段。前三行及最后一行的字段依上表排列，第一阶行依次为一阶 Δz 和余差，三行扰动为 Δz 与直径间隙的改变量，单位均为 µm。

```python
from fractions import Fraction as Q

um = Q(1, 10**6)
mm = Q(1, 1000)
f0 = L0 = 700 * mm
d, bore = 150 * mm, Q("150.10") * mm
n25 = Q("1.43875")
beta = Q("-6.4e-6")
metal = Q("23.6e-6")
dt = 20
a, b = Q("142e-7"), Q("143e-7")
n = n25 - 5*beta
R = 2 * (n - 1) * f0
y = mm

def crossing(index, scale):
    u = Q(0)
    for n_in, n_out, radius in ((1, index, R), (index, 1, -R)):
        u -= (n_out - n_in) * y / (radius * scale)
    return -y / u

def run(eg, em, dn):
    focus = crossing(n + dn, 1 + eg)
    sensor = L0 * (1 + em)
    gap = bore * (1 + em) - d * (1 + eg)
    assert (focus - f0) * (n - 1 + dn) == f0 * ((n - 1)*eg - dn)
    assert gap - (bore - d) == bore*em - d*eg
    assert gap > 0
    return (focus - f0, sensor - L0, focus - sensor,
            d*eg, bore*em, gap, gap/2)

def emit(label, values):
    print(label, *(format(float(v/um), ".9f") for v in values))

eg = (a+b)*10
em = metal*dt
dn = beta*dt
assert run(0, 0, 0)[2] == 0
assert run(eg, eg, 0)[2] == 0
assert run(eg, eg, 0)[5] == (bore-d)*(1+eg)
assert run(0, em, 0)[2] < 0 < run(0, 0, dn)[2]
base = run(eg, em, dn)
emit("piecewise", base)
emit("wide", run(Q("141e-7")*dt, em, dn))
emit("chained", run((1+10*a)*(1+10*b)-1, em, dn))
linear = f0 * (eg - dn/(n-1)) - L0*em
emit("first_order, residual", [linear, base[2]-linear])
for name, da, dm, db in (("glass", um, 0, 0),
                         ("metal", 0, um, 0),
                         ("index", 0, 0, um)):
    test = run(eg+da*dt, em+dm*dt, dn+db*dt)
    emit(name, [test[2]-base[2], test[5]-base[5]])
n = n25
R = 2 * (n - 1) * f0
emit("nominal_n20", run(eg, em, dn))
```

### 复核声明

- task_id 为 S01-T / #3。model 为 GPT-6，agent_client 为 Codex desktop，客户端版本未核。research_date 为 2026-12-26，scope_and_level 为未评级的计算复核试做，无主编指派或验收权限。
- web_access、pdf_access、image_or_ocr、code_execution 分别为公开网页可查、原 PDF 可读、已渲染核对无需 OCR、Python 可执行。primary_sources_checked 包括 T-G、T-R 和 T-M。unverified_sources 包括原书实际器材的处方、样件测量与熔次证书。
- evidence_and_result_links 见本节原件、逐面折射程序和结果表。limitations_and_conflicts 见本节首段及边界说明。checks 为原表、单位、符号、极限、灵敏度和逐面折射与解析恒等式核对。independent_review 为对提案另行复算，待对读与主编裁决。本次记录不改变原审定级或书稿。

<!-- END-OF-INDEPENDENT-CALCULATION -->

## B　与提案逐项对读

独立记录 A 于 2026-12-26 12:07:48 UTC 核验，文件起始 8904 字节（UTF-8、LF，含结束标记和换行）SHA-256 为 `b8f2c3fae67b6988c86ac638721590b55d2e65d0608dd6edfc1344eb71d18089`。下文在此后追加。复核对象为 [S01-T 说明](../calculations/S01-T.md)、[数据表](../calculations/T-values.csv)、[程序](../../tools/thermal_focus.py)，首次对读时 SHA-256 依次为下列三值。

```text
e2051dbeedd63878c752f1241c720d176d71f5059d90326362be4ac639a3f1ba
342de55839c37353e5c593f61e5cdcefc8beaa1a5c855aaef5f4bef4a9817280
eb7185922ffbee181d30cdf615a6337ae5fbda99273591cbfc9dc48f5d0e0e48
```

| 对象 | 意见 | 复核依据和边界 |
| --- | --- | --- |
| CAL-T-001 | 同意 | −161 µm 是原文假设下单段镜筒的缩短。重读 B2-P042-L006 后确认该段已有部分抵消的条件，不能对此另作绝对化批评。 |
| CAL-T-002 至 005 | 同意 | 原文只指定差值大小。16、8、30、15 µm 各自按直径和单侧区分。 |
| CAL-T-006 至 013 | 同意计算，保留图版对应 | 重开 [A-O23 印页 25](https://oharacorp.com/wp-content/uploads/2023/06/ohara-pocket-catalog-2023-05.pdf#page=27) 和 [A-O53 单页表](https://oharacorp.com/wp-content/uploads/2025/04/esfpl53.pdf)。升降方向、单位和两种年代分别算得 −25.5、−26.1 µm 直径变化差。名义直径相同只宜说明自由变化差。图 86、24-01 原件仍待核。[厂商 2025-04-18 公告](https://www.ohara-inc.co.jp/en/news/2025/0414/15458/)支持设备和目录更新，无法证明特定批次换料。 |
| CAL-T-014 至 019 | 同意 | A-O55 与本记录 T-G 的 PDF 哈希相同。T-K6061 同 T-M。按共同起点的分段相加复算，玻璃增径与孔增径之差按孔减玻璃取 +28.0972 µm，单边增加 14.0486 µm。支承只变长度，固定镜片平面未引入额外平移。 |
| CAL-T-020 至 023 | 同意名义输入的算术，保留引文和参考温度说明 | 提案取 n₂₀ ≈ 1.438750。两项一阶焦移为 +199.5 和 +204.216524 µm，净差 +73.316524 µm，逐面折射 +73.434338 µm，与 A 中另列的目录近似值一致。相对 A 的 25 ℃ 锚点结果仅高约 0.015 µm。原提案链接指向目录附注第 9 节。定义见 [OHARA Optical Properties 的温度系数及参考温度两节](https://oharacorp.com/optical-glass/optical-properties/)，建议直链该页并讲明名义近似。 |
| CAL-T-024 | 同意 | 只让轴向支承不伸长，一阶净差 +403.716524 µm。只说明存在部分抵消的例子，不能移用到任何具体碳纤维管、特定加热带或复合镜组。 |
| 第 3 节改稿建议 | 保留编辑裁定 | 去除无时序测量支撑的固定先后叙述有物理依据。跨版数值宜并列，图、处方、温循和装夹测量不足以判断实物。未向外部 Issue 或 PR 发言，未作编辑验收、写回或书稿回归。 |

在仓库根目录顺序执行 A、B 两段 Python。B 沿用 A 最后设置的名义 n₂₀，只读数据表，不调用提案的计算函数。24 行的温差、编号与 27 个结果逐个核对，最大绝对差为 4.47 × 10⁻³⁸ µm 以内。另执行 `python tools/thermal_focus.py`，原程序与原数据表相符。

```python
import csv
from pathlib import Path

def expansion(diam_mm, ppm, change_K):
    return diam_mm * Q(ppm) * change_K * Q(1, 1000)

rows = list(csv.DictReader(Path("review/calculations/T-values.csv").open(
    encoding="utf-8-sig", newline="")))
assert len(rows) == 24
v = [expansion(700, 23, -10)]
for nominal in (80, 150):
    diff = expansion(nominal, 10, 20)
    v.extend([diff, diff/2])
for value in ("14.5", "14.3"):
    g = expansion(150, value, -20)
    h = expansion(150, 23, -20)
    v.extend([g, h, h-g, (h-g)/2])
z, ds, dr, g, h, total, side = (x/um for x in run(eg, em, dn))
fr = f0*eg/um
fi = -f0*dn/((n-1)*um)
v.extend([g, h, h-g, (h-g)/2, side, ds, fr, fi, fr+fi, fr+fi-ds, fr+fi])
finite = {22:z, 23:dr, 24:z}
temps = [-10] + [20]*4 + [-20]*8 + [20]*11
errors = []
for i, (row, val, temp) in enumerate(zip(rows, v, temps, strict=True), 1):
    assert row["id"] == f"CAL-T-{i:03d}"
    assert int(row["delta_T_K"]) == temp
    for key, ref in (("first_order_um", val), ("finite_model_um", finite.get(i))):
        if ref is None:
            assert row[key] == ""
        else:
            error = abs(ref - Q(row[key]))
            assert error <= Q("1e-6") + abs(ref)*Q("1e-12")
            errors.append(error)
print(len(rows), len(errors), float(max(errors)))
```
