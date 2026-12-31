# 180 EDT 的焦移百分数能换成微米吗？

**BASE-06 · B2-P099-L002 · REV-0130 · 2026-12-27**　[交集中的四段](../decisions/cross-checks.md) · [三款镜的区别](../decisions/gaps.md) · [二稿出处 B2-P155-L024](../screening/bibliography.csv)

**建议保留厂方原单位和小于号。** 180 mm f/9 的目录在 405 至 706 nm 范围内标称焦移小于 0.01%。同厂较早的说明和 130 EDT 的跨版图支持用焦距作分母。若按标称焦距 1620 mm 折算，界值为 $1620\times 0.0001=0.162$ mm，即 162 μm。这个条件数只供复核。未找到 180 EDT 这张图选择参考焦点、取极差或取单侧最大偏离的完整说明。不可自行添 ±，也不可给某一台镜写入实测值。

## 同厂资料能补哪一步

|记录与 PDF 页|可复查处|限制|
|---|---|---|
|[911023 第 4 页](https://www.astro-physics.info/products/brochures/911023.pdf#page=4)|页首讨论 4 至 8 英寸、焦比慢于 f/8 的镜头，举例把色差与焦距之比同 0.05% 比较。|提供同厂表述习惯。该处讲目视判断，不能把 0.05% 移到 180 EDT 的规格栏。|
|[911023 第 8 页](https://www.astro-physics.info/products/brochures/911023.pdf#page=8)与 [920801 第 4 页](https://www.astro-physics.info/products/brochures/920801.pdf#page=4)|130 EDT 两页均列焦距 1016 mm，实线峰在约 650 nm，虚线标 125 mm 萤石镜。前图纵轴标 0.1、0.5 mm，后图相应刻度为 0.01%、0.05%。按 1016 mm 换算得 0.1016、0.508 mm，与前图的标注精度相容。|只对照图的标尺。没有证据证明两版用了同一组原始计算结果。切勿把 130 EDT 的毫米格直接套给 180 EDT。|
|[920801 第 7、8 页](https://www.astro-physics.info/products/brochures/920801.pdf#page=7)、[960731 第 7、8 页](https://astro-physics.info/products/brochures/960731.pdf#page=7)和 [180 EDT 单行本第 2 页](https://www.astro-physics.info/products/telescopes/180edt/180edt.pdf#page=2)|核对型号行、实线名称、波段及色差栏。三处均列 1620 mm、收罩长 1524 mm、含罩重 15.9 kg。两份合册的第 7 页另有与萤石双片、普通消色差双片的比较。|同厂多次刊载，只计一种来源。比较条件不足以建立跨产品性能排名。|
|[920801 第 10 页](https://www.astro-physics.info/products/brochures/920801.pdf#page=10)|有光线追迹、波长和轴向比例说明。|图中 StarFire 为 155 EDT。不能用这一页的比例、波长或判焦条件补 180 EDT。|

**辨认版本的反例。** 920801 第 8 页箱体外长列 68 英寸，960731 和单行本列 64 英寸，公制均写 173 cm。按 2.54 cm/英寸分别得 172.72、162.56 cm。后者与 173 cm 不能靠取整互得。箱体外长与同页所列的收罩镜长 60 英寸分栏，后者才是二稿用的 1524 mm。箱长矛盾不据此订正，也不据此推断硬件换代。

<a id="rev-0130"></a>
## REV-0130　广告的“零”和规格的上限能否互换？

**不能。** [原厂广告刊次表](https://astro-physics.info/about_us/adhistory/pages/1992aprilst.htm)列出《Sky & Telescope》1992 年 2、4 月等期。[广告原图](https://astro-physics.info/about_us/adhistory/images/1992aprilst.jpg)左起第一支标为 180 StarFire EDT f9。标题称二级色差为零，左下角 *Tech Talk* 却明说仍有三级光谱残差，比较波段为 4000–7000 Å（400–700 nm）。这条系列广告不能把 [T07-C003 第 2 页](../../originals/research/F-3c6de3bbaf88.pdf#page=2)的 405–706 nm 焦移上限改成零。刊次据厂方索引，未逐期核杂志。广告与目录同源。

**同一张表能算出三种差。** 仅作取差方法的反例。[同厂 160 EDF 规格页](https://www.astro-physics.info/products/telescopes/160edf/160edf.htm)在色差栏明写正负号，所链[焦移图](https://www.astro-physics.info/products/telescopes/160edf/160colorcurve3.jpg)上方列范围 0.10652，图内另标 ±0.053 mm。按右栏 SHIFT 印出的三位小数复算，单位为 mm。

|取法|图中波长栏与读数|所得差值（mm）|
|---|---|---:|
|两端之差的绝对值|0.7065 处 −0.026，0.4046 处 +0.053|0.079|
|全表最大值减最小值|0.4046 处 +0.053，0.4650 和 0.4499 处 −0.053|0.106|
|相对图中零点的最大绝对偏离|全表均在 −0.053 至 +0.053 之间|0.053|

表内已取整，不能据此恢复范围栏的末位。网页标 f/7.5，图内标 F7，差异保留。**180 EDT 的规格没有正负号**，也没有说明沿用了哪一种取法。建议沿用 [SC-096](../decisions/science-changes.csv) 对 99.2 的处理。若分母为 1620 mm，厂方所指的量小于 162 μm。待有本型号的归一化分母、判焦准则、零点或参考波长及取差定义再改。以上两图于 2026-12-27 核读，仅给出处，不转载。

**English**　The ad for the EDT series acknowledges residual colour over a different band. The endpoint difference, range and maximum absolute shift differ even in one manufacturer's table. The example does not define the 180 EDT convention. Keep the catalogue inequality pending review.

## 在原图上抽查

以仓内 [T07-C003](../../originals/research/F-3c6de3bbaf88.pdf#page=2) 第二页为准。整页灰度图为 1075 × 1532 像素，按页面矩阵将原位图旋转 180°。左上角为 (0, 0)，横轴向右波长递减，纵轴向上焦移增大。横轴 700 至 400 nm 各 50 nm 的刻度中心依次为 233.5、336.5、439.5、542、644.5、746.5、850.5。零线至 0.05% 刻度的行中心依次为 548.5、497.5、446.5、395.5、345.5、294.5。

取 $x=233.5+(700-\lambda)617/300$ 最近的整数列，正中时取偶数。按实线形状人工选取七处，沿该列及左右各一列求灰度和，在第 495 至 546 行中取最暗行 $y$。表末栏是 $0.05(548.5-y)/254$ 的百分数读数，保留末位供复算。若仅将读线位置上下移两行，结果就相差约 ±0.0004 个百分点。该扰动未涵盖印刷、轴倾斜和插值误差。

|波长 nm|列 x|行 y|图读约值 %|
|---:|---:|---:|---:|
|700|234|518|0.0060|
|650|336|503|0.0090|
|600|439|511|0.0074|
|550|542|524|0.0048|
|500|645|542|0.0013|
|430|789|534|0.0029|
|410|830|509|0.0078|

样点的量级与目录相容。跳过实线、虚线相交处及实线与横轴难分处，未用两端外推，不能凭七点证明全波段上界。上方点列图的 12 μm 标在艾里斑**直径**旁。按 546 nm、f/9，圆孔第一暗环直径约为 $2.44\times0.546\times9=11.99$ μm。这个横向尺寸不能标定纵向焦移，也不能确定下图的参考色。

## 复核文件

2026-12-27 对照公开 PDF。以下用文件名区分合册，页数从第一张 PDF 页面起算。扫描文件的创建时间不用作出版日期。合册留在本地，未把扫描图另发入库。

|档名|字节|SHA-256|
|---|---:|---|
|911023.pdf|6465532|`dddc76280997fbaec32c2480b371dd9d36d7515a29d537c60befa0bb299a0125`|
|920801.pdf|6505752|`1e0fd17651ae86a7b86cbc9b6a9f14e682b2ef1789da7f7b2ec43ac5c4679957`|
|960731.pdf|10101318|`5d0b7c57fab14025789b3709976050bc313ee3bed87fe4ea9fbd06460bfe283f`|
|F-3c6de3bbaf88.pdf|666824|`3c6de3bbaf886ae0550c58bc6d02db12808267b9a1be3a847d7e8316fc25c18a`|

在仓库根目录运行 `python tools/check_cross_decisions.py` 核表和换算。加 `--edt-pixels` 用 PyMuPDF 从仓内 PDF 重读刻度和七点。指定 `--edt-catalogs DIR` 可核对另存的三份同名合册。文字、曲线归属及版本判读仍需审读人复查。

**English**　The maker’s general guidance and two scales for the 1016 mm 130 EDT support a focal-length interpretation. Preserve the published inequality for the 180 EDT. The conditional 162 μm limit, the sampled curve and the transverse Airy diameter answer different questions. The manufacturer’s reference and range convention remain open.
