# 第一次分段复核 · 第二稿 61 处

[逐处对照表](pass1-rows.csv) · [冻结初判表](pass1-first.csv) · [第二稿](../../originals/draft-2.pdf) · [S00](../../research/science/F-bddb7fee13b6.csv) · [原提交 #10](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10)

本轮核了 39 页上的 61 处。按原段处理，**41 处同意、17 处保留、3 处退回**。三处退回分别涉及图表顺序、库存去向和部分色散的计算。这里的“同意”只覆盖列出的判断及条件。专业审定、编辑验收、书稿写回、正文回归均未进行。

| 统计对象 | 同意 | 保留 | 退回 | 合计 |
|---|---:|---:|---:|---:|
| 原段主处置 | 41 | 17 | 3 | 61 |
| SC 科学建议 | 33 | 10 | 3 | 46 |
| HI 史实建议 | 10 | 7 | 0 | 17 |
| REV 原问题及替换意见 | 38 | 2 | 2 | 42 |

按定位 ID 查两张表。初判表列原件、复算和缺口。对照表沿用冻结判断，在“依据与边界”分列同一处不同编号的意见。主处置按该处 SC 或 HI 记录，有多条时取较严格的结果。第 15 页 L006 仅有 REV-0107，按该问题处理。105 个编号共指 61 处，不按编号数推算整书完成率。

## 先处理两处优先段落

- [第 17 页 L003](../../originals/draft-2.pdf#page=17) 这支样镜的焦内外环纹并不完全相同，合焦时的艾里斑却规整。[Vine 的 Star Test](https://www.scopeviews.co.uk/SW100EDPro.htm) 把这两种情形分开，REV-0109 与 SC-007 的术语修改成立。Focuser 段还有挂相机时调焦管滑出的经历。预紧、仰角是分析滑移的条件，作者没有给出临界载荷。
- [第 41 页 L008](../../originals/draft-2.pdf#page=41) REV-0141 正确指出不能拿焦距差代替相对镜尾的焦点位置差。SC-016 保留了正确的差值，却把“分别”之后的数字排成图 32 的逆序。建议写“Megrez 110 和天虎 110ED 口径都是 110 毫米，标称原焦有效焦距分别是 655 和 770 毫米，相差 115 毫米”。前者见 [WO 规格](https://support.williamoptics.com/products/megrez-110)，后者见 [天虎参数图](http://www.sky-rover.com/kindeditor/attached/image/20140509/20140509171136953695.jpg)。图中 10 毫米目镜对应 65.5 和 77 倍，27 毫米光阑在理想投影下约 2.36° 与 2.01°，顺序也与型号相合。

## 另外两处退回

### 库存从哪里送到哪里

[第 58 页 L008](../../originals/draft-2.pdf#page=58) 中，SC-022 把重新准直和重磨写成假设，避免把它们当作维修实例，段首却仍称“库存退回经销商”。[APM M.Ludes 的公告](https://www.cloudynights.com/forums/topic/520445-new-lunt-engineering-quality-control-introduced/) 收录正文写的是 Lunt 和经销商把库存送到德国 APM 检查。公告还说明问题物镜拟在德国修理，无法修理时再送制造方更换。不能由公告推出已经有某台重磨、换组或撞伤。[第 52 页 L003](../../originals/draft-2.pdf#page=52)与[第 57 页 L005](../../originals/draft-2.pdf#page=57)也已写明送德国 APM。建议明确回指这批 152 ED 库存镜，另起一句介绍可能的维修情形。

### OK-4 该列几个有效数字

[第 131 页 L010](../../originals/draft-2.pdf#page=131) 的 SC-123 只改最后一格，却称使用四个波长样点。按本书[第 73 页](../../originals/draft-2.pdf#page=73)，这一格用 g、F、C 三线。另一格 Vd 还要用 d 线。建议两格同注取数口径，读者表列 **Vd 约 92.05、Pg,F 约 0.535**，复算保留更多位供核查。

| 取数 | n_g | n_F | n_d | n_C | Vd | Pg,F |
|---|---:|---:|---:|---:|---:|---:|
| [Acuitik 转录](https://www.acuitik.com/en/materials/ok4lzos.html) | 1.45331 | 1.45071 | 1.44734 | 1.44585 | 92.04527 | 0.534979 |
| [ГОСТ Р 72015-2025 表3](https://meganorm.ru/Data/854/85435.pdf#page=17) | 1.453310 | 1.450709 | 1.447341 | 1.445849 | 92.04547 | 0.535185 |

取 Vd＝(nd−1)/(nF−nC)，Pg,F＝(ng−nF)/(nF−nC)。后者分母约 0.00486，很容易放大舍入误差。若五位数均按最近一位取整，单项扰动至多 0.000005，考虑 nF 同时进分子、分母，极端值约为 0.00259/0.00487 和 0.00261/0.00485，即 0.53183 至 0.53814。这是舍入敏感性边界，未给出任何炉次的测量不确定度。

锁前核对[俄标准局登记](https://protect.gost.ru/gost/details/eab64822-e16a-4587-bc34-b1e3304355f6)、表 3 文字转录和 [RU2498950C1 表 2](https://patents.google.com/patent/RU2498950C1/ru)。锁后重读标准扫描件，印页 13 即 PDF 第 17 页的 ОК4 列与转录相合。[印页 21 的表注](https://meganorm.ru/Data/854/85435.pdf#page=25)明确六位折射率只供计算。[表 4](https://meganorm.ru/Data/854/85435.pdf#page=26) 的 γg 分子是 ng−ne，分母是 ng−nC，按此算得约 0.6447，定义与书中 Pg,F 有别。

专利表 2 的 ОК4 栏另给 0.5308。若只把分母改成 F′、C′ 两线之差 1.450984−1.446084，则 0.002601/0.004900≈0.530816，能复现该数的四位小数。专利未明示这样计算，不据数值相合判定成因。[厂方目录](https://lzos.ru/upload/iblock/818/818322c0e82195aba7b3c9b1441649b9.pdf#page=29)未能直接打开。能读到的目录收录行及同表转载支持 Vd＝92.05，尚不能从该行独立读出本书的 Pg,F。

## 哪些原件改变了判断

**论坛与手册。** 冻结后找到了 [11320 次页第 28 楼](https://www.cloudynights.com/forums/topic/11320-someone-tell-me-i-dont-need-this/page/2/)的原站收录正文。访客在 2004 年 8 月 10 日回忆买镜时权衡 429 美元，另谈后来的 499。能补这层叙述，原楼版本与实际支付仍待核。[Wing Eng 同文异本](https://www.lonnic.com/astro-new/orion.html)的店内试镜段、付款段和 2003 年 8 月 14 日观测可连读，另查 [Company Seven 八月更新](https://www.company7.com/c7news.html)。这组材料把购买叙述的时间上界提前，未查到首销日。六月报价、九月试镜、十月拟购分别见 503750、511705 和 514014，收录文字不提供批次链条。[Meade Rev3 第 2 页](https://4glaza.ru/external/upload/uf/8e8/hkd3tgi9eh3j807qkcv0jgwmi8x5vcra/meade-ota-6000-apo-80-115-130-crayford-focuser-um-en.pdf#page=2)的 3 英寸与第 1 页的 30MM 同存，不能只报其中一项而不给出处位置。

**原图。** [第 48 页](../../originals/draft-2.pdf#page=48)图 47、48 内嵌图像与两张牧夫 GIF 都是 400×270 像素。按原尺寸解码为 RGB，不移动、不缩放，配对平均绝对差均为 0，交叉配对各通道均超过 53。两图均未见 305 mm。[第 50 页](../../originals/draft-2.pdf#page=50)图 56 的 486×700 嵌图与在售页照片按同法得 1.849638、1.834480、1.984550。两者构图接近，不能据此声称是同一个原始文件。

**APQ。** [Pudenz 回顾](https://de.scribd.com/document/86874349/Jurgen-Pudenz-Zeiss-APQ)第 5 节写明 100/1000 样品在环境箱中检查功能和镜片与座的余隙，后文还讨论油隙。锁后以[作者索引第 8 页](https://www.technikgeschichte-jena.de/wp-content/uploads/2023/08/Autorenverzeichnis_JJB-Bd.1-25.pdf#page=8)核到《Jenaer Jahrbuch》第 10 卷，2007 年，385–402 页。索引只核书目信息。回顾为转载文字，温度正负号等细节仍需核印本。建议把作者记述与尚未获得的原试验单区分开。

**第 141 页工作距离。** [180SAW 参数图](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092752855285.jpg)与[接环说明](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092756075607.jpg)合读，M48×0.75 初装参考 55 mm，M54 及更大口径应另核更大的轴向距离。另一个 55 mm 是像圈直径。首表中 Esprit 脚注的表述需补明。[Esprit V2 印页 14](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484#page=15)的 98、90 mm 两行都带双星号，次页注释说附件出口平面至焦面并列 ±1 mm，回指印页 8。装配时按[印页 8](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484#page=9)平场镜座出口面至感光面 98 mm、末片至感光面 100 mm，按[印页 11](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484#page=12)减焦平场镜 M78×1 外螺纹起始边至感光面 90 mm。不能把双星号只分给一行或把公差外推至其他附件。

## 波前、焦位与图表复算

[2016-40002](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf)封面的准直栏写 Non，第 7 页另有对准后的标题，保留两处记载。第 5 页写按最小 PTV 选焦，Z 轴精度 10 μm，PV 取 99% 区域。第 6、7、10、13 页各图上的 RMS 和 PV 从 μm 乘 1000 到 nm。下表右端按 exp[−(2πσ/λ)²] 独立估算，仅查量级。特别是到货红光和蓝光原栏，不能用估式覆盖报告。

| 条件 | λ（nm） | RMS（nm） | PV（nm） | 报告 Strehl | 指数近似 |
|---|---:|---:|---:|---:|---:|
| 到货，Zonal | 635 | 41 | 155 | 0.886 | 0.84825 |
| 对准后，Zonal | 635 | 31 | 127 | 0.910 | 0.91020 |
| 对准后最佳焦点，Modal Zernike | 635 | 17 | 116 | 0.971 | 0.97210 |
| 波前栏，Zonal | 543 | 23 | 99 | 0.933 | 0.93162 |
| 最佳焦点，Modal Zernike | 543 | 16 | 98 | 0.965 | 0.96630 |
| 波前栏，Zonal | 473 | 39 | 152 | 0.801 | 0.76461 |
| 最佳焦点，Modal Zernike | 473 | 25 | 138 | 0.897 | 0.89558 |

该报告第 17 页的三色焦移为 0、−20、+10 μm。解读 30 μm 总跨度时，须另看第 18 页球差分量。三色 WFE 栏未证明使用同一固定焦面，原栏与最佳焦点栏还换了处理模式。第 87 页图 90 若只换图注，跨三色的“校准后波前栏”仍暗示绿蓝两栏也明确记过对准。建议一并修改行名。[第 87 页 L003](../../originals/draft-2.pdf#page=87)的标题“一次重新准直”还预设了具体操作，可改为“对准前后与最佳焦点栏”。

[第 85 页图 87](../../originals/draft-2.pdf#page=85)嵌图 1392×421。以左上首像素为坐标原点，五个刻度线中心横坐标约 420、648、877、1105、1333.5，图底的 0 字中心却在 854.5。对每个彩点在约 19 像素高的局部条带里取色，求圆点主体的横向中心，逐台核对如下。表中“预计位置”用 x≈877＋0.914Δz，Δz 以 μm 计，绿蓝两色按顺序列出。

| 样镜 | 原报告及 PDF 页 | Δz 绿、蓝（μm） | 预计位置（px） | 读图位置（px） |
|---|---|---:|---:|---:|
| 150/1200 普消 | [2010-44001，第12页](https://airylab.com/contenu/mesures/astro/rapport%202010-44001.pdf#page=12) | −490、+420 | 429.1、1260.9 | 429.0、1260.5 |
| 80 ED | [2014-20003，第14页](https://airylab.com/contenu/mesures/astro/rapport%202014-20003.pdf#page=14) | −160、−110 | 730.8、776.5 | 730.5、776.5 |
| Esprit 150 | [2012-03001，第12页](https://airylab.com/contenu/mesures/astro/rapport%202012-03001.pdf#page=12) | 0、−10 | 877.0、867.9 | 876.5、867.5 |
| TS 150 | [2016-40002，第17页](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf#page=17) | −20、+10 | 858.7、886.1 | 858.5、886.0 |

八个位置偏差都不超过一个像素。第 133 页的 SC-125 三组数据与[原报告](https://airylab.com/contenu/mesures/astro/rapport%202010-44001.pdf)可逐个对回。原稿表格从第 132 页延续，有七列，三行数据也要按原七列排列。以下仅示意如何保留原七列，原入口行另存。

| 样品 | 记录 | 光色（nm） | 条件 | RMS（nm） | PV（nm） | 斯特列尔比 |
|---|---|---:|---|---:|---:|---:|
| SW150/1200 普消 | 2010-44001 第4页 | 635 | 轴上波前，测量瞳径 140 mm | 43 | 173 | 0.874 |
| SW150/1200 普消 | 2010-44001 第6页 | 543 | 轴上波前，测量瞳径 140 mm | 57 | 234 | 0.761 |
| SW150/1200 普消 | 2010-44001 第9页 | 473 | 轴上波前，测量瞳径 140 mm | 78 | 340 | 0.429 |

报告第 3 页写实际瞳径 145 mm。上述 140 mm 为测量瞳径，150 mm 为型号标称，三者分别保留。

## 复核范围与冻结记录

1. 采用 v1.2、T05 v1.3 与第二稿页码。先读 61 个中性定位、S00 合行、[原版 PDF](../../originals/draft-2.pdf)和公开来源，先做第 17、41 页。随原稿查厂表、论坛、期刊、专利、报告与实物照片，按下方来源键记录读取限度。
2. 于 2026-12-26 16:18:42 UTC 写入并回读[初判表](pass1-first.csv)，记录 SHA-256。此后才打开本次任务总表的编号与 #10 固定版建议，冻结初判不追改。后续补到的证据和对原判断的修正留在本页与[逐处对照表](pass1-rows.csv)。
3. 对照提交 `9c7c15d3b67e46645bc4927fee09277fa4843755` 的[科学建议](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/decisions/science-changes.csv)、[史实建议](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/decisions/history-changes.csv)、[原问题表](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/issue-register/scientific-issues.csv)、[协调表](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/decisions/queue.csv)与[来源表](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/decisions/sources.md)。记录原问题中的 2 个 P1、16 个 P2、15 个 P3、9 个 PX。未把先前的协调结论直接移为本轮处置。
4. 在原图及上下文核读之外，用 S00 的坐标向各边放宽 1 pt，从 PDF 抽取区域文字。忽略空白和表内分栏符，60 处与合行一致。第 16 页 L007 与 L006 共用一行，“550”和“nm”分属两个定位，截框实际包含两条合行，按顺序合读吻合。63 段 SC、HI 旧文片段在对应的 S00 行各命中一次。表中保留原行号，未执行替换。
5. 对照表于 2026-12-26 16:32:09 UTC 生成。复核范围含 48 段正文、7 个表行、5 个图注、1 个小节标题。未以图像相合确认权利，也未独立实验、拆镜或取得未公布的厂商记录。

**既往接触与利益披露。** 复核者未起草本次核对的 SC、HI 建议。此前做过 D 组光机问题及命题复核、S01-T 的复算和 K 目录核对，接触过相同段落、早期建议及来源，尤其是 SC-014 至 SC-016、天虎目录与 180SAW 资料。此次执行先判后比，不能称全盲首审。旧问题 42 条中，协调表有 21 条沿用 D 组复核，分别为 REV-0001 至 REV-0014、REV-0043、REV-0093 至 REV-0097、REV-0102。本轮只对照原问题文字、拟改片段和重开的原件，不能为先前 D、T、K 记录作第二人背书。涉及先前本人调查或判断的内容，仍须无该接触的复核者复核。未获专业或编辑裁定，无已知厂商利益关系。

| 文件 | SHA-256 |
|---|---|
| 第二稿 PDF | `0a02dc5d524ec6b0323140979d2ffd60be103b33691db2853aab4acf5eae19fc` |
| S00 合行 | `0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89` |
| 中性定位清单，顺序同初判表 | `e1f4973d11c5154fbde76a972721ca5046b2d8a0dbc0183815563e03b8e03b9a` |
| pass1-first.csv | `c718d3cbe0c51da8899f64f5ec36115e1f1c6e5700c1f4889c85a77cafec96fc` |
| pass1-rows.csv | `041741c5b806f66314f601d4b371ccee039dd245fafdf8a226eb6fb28ea9a9d3` |
| #10 科学建议 | `095333dd2e02c2065c7da24c24c431cd9fd6f69c401f59368b0886c61cca0204` |
| #10 史实建议 | `10dbd671fab90ad9574f10ebb302a2bf23c2d78c9b9932dfcccfc834f64cbc8b` |
| #10 原问题表 | `1ef68fee5ceb8beeebf925bb3c3ae7383a33e574ca034fb82d9decd9fd434647` |

## 原文与证据入口

原文定位链接指向 S00，页码链接指向 PDF。引号内为原稿定位片段，完整上下文按定位 ID 读取。后补键只列初判表以外的材料，原先待核的 142-005 在冻结后找到原站收录文字，原表保持不变。

<details>
<summary>展开 61 处原文定位</summary>

| 原段 | PDF 页 | 原文定位片段 | 后补键 |
|---|---:|---|---|
| [B2-P017-L003](../../research/science/F-bddb7fee13b6.csv#L183) | [17](../../originals/draft-2.pdf#page=17) | “重附件可能滑移。”　“焦内艾里斑却很规整” | — |
| [B2-P041-L008](../../research/science/F-bddb7fee13b6.csv#L401) | [41](../../originals/draft-2.pdf#page=41) | “两支镜子口径一样，焦点却差了115毫米。” | — |
| [B2-P004-L004](../../research/science/F-bddb7fee13b6.csv#L85) | [4](../../originals/draft-2.pdf#page=4) | “随后报出429美元，运费另计。” | — |
| [B2-P004-L007](../../research/science/F-bddb7fee13b6.csv#L88) | [4](../../originals/draft-2.pdf#page=4) | “再加上那位8月还记得自己少花了70美元的买家，前后顺序已经相当清晰。” | — |
| [B2-P005-L002](../../research/science/F-bddb7fee13b6.csv#L93) | [5](../../originals/draft-2.pdf#page=5) | “账单却相差近1500美元。” | — |
| [B2-P006-L006](../../research/science/F-bddb7fee13b6.csv#L102) | [6](../../originals/draft-2.pdf#page=6) | “镜筒越长，目镜绕着俯仰轴画出的圆越大，手指碰一下调焦轮，支架受到的力矩也可能更大。” | — |
| [B2-P006-L008](../../research/science/F-bddb7fee13b6.csv#L104) | [6](../../originals/draft-2.pdf#page=6) | “把同一口径的焦距做长，衍射斑在焦平面上也随之长大，残余色斑与它相比就没那么显眼。” | — |
| [B2-P010-L003](../../research/science/F-bddb7fee13b6.csv#L135) | [10](../../originals/draft-2.pdf#page=10) | “有人比我们早省了七十美元” | — |
| [B2-P010-L004](../../research/science/F-bddb7fee13b6.csv#L136) | [10](../../originals/draft-2.pdf#page=10) | “前一个数字来自Carlino的购置记录，后一个见于TomTrusock在2004年2月的评测和4月的横评。”　“单凭这几处报价，还不能确定经销商在哪一天调过价。” | H01-ENG、H01-CN900、H01-C7LOG |
| [B2-P011-L003](../../research/science/F-bddb7fee13b6.csv#L142) | [11](../../originals/draft-2.pdf#page=11) | “那年冬天，读者第一次有机会带着四百多美元的预算” | H01-ENG |
| [B2-P013-L002](../../research/science/F-bddb7fee13b6.csv#L156) | [13](../../originals/draft-2.pdf#page=13) | “Tom接触过两支ED80。” | — |
| [B2-P013-L004](../../research/science/F-bddb7fee13b6.csv#L158) | [13](../../originals/draft-2.pdf#page=13) | “ED80换上两英寸Crayford，靠压紧的驱动轴与调焦管摩擦传力，反向时少了齿隙，预紧不足又会在重物下打滑。” | — |
| [B2-P015-L006](../../research/science/F-bddb7fee13b6.csv#L170) | [15](../../originals/draft-2.pdf#page=15) | “100ED把焦距拉长到900毫米。” | — |
| [B2-P015-L007](../../research/science/F-bddb7fee13b6.csv#L171) | [15](../../originals/draft-2.pdf#page=15) | “把钱花在这多出来的20毫米上，得到的是在相近面亮度下把天体放大一点的自由。” | — |
| [B2-P016-L005](../../research/science/F-bddb7fee13b6.csv#L178) | [16](../../originals/draft-2.pdf#page=16) | “他在火星上同时注意到红色晕散，说明所谓复消色差并不代表所有波长在任何倍率都完全重合。” | — |
| [B2-P016-L007](../../research/science/F-bddb7fee13b6.csv#L180) | [16](../../originals/draft-2.pdf#page=16) | “瑞利角约1.38角秒，经验Dawes极限约1.16角秒。” | — |
| [B2-P018-L001](../../research/science/F-bddb7fee13b6.csv#L188) | [18](../../originals/draft-2.pdf#page=18) | “镜片直径增加了，边缘光线离光轴更远，又要在同样的距离里赶回焦点。” | — |
| [B2-P025-L007](../../research/science/F-bddb7fee13b6.csv#L265) | [25](../../originals/draft-2.pdf#page=25) | “2003年末，美国爱好者已经能以429美元的镜筒标价买到由Synta制造、Orion进口的ED80，运费和部分附件另计。” | — |
| [B2-P026-L008](../../research/science/F-bddb7fee13b6.csv#L276) | [26](../../originals/draft-2.pdf#page=26) | “Synta制造，Orion进口，镜筒429美元，运费和若干必要附件另计。” | — |
| [B2-P027-L004](../../research/science/F-bddb7fee13b6.csv#L280) | [27](../../originals/draft-2.pdf#page=27) | “长春光机所的回顾还记载了精密退火与光学性能测试。”　“1958年南京建立天文仪器厂” | — |
| [B2-P029-L004](../../research/science/F-bddb7fee13b6.csv#L298) | [29](../../originals/draft-2.pdf#page=29) | “附图把同一套机构画成三个角度” | — |
| [B2-P029-L005](../../research/science/F-bddb7fee13b6.csv#L299) | [29](../../originals/draft-2.pdf#page=29) | “转角镜的三个观测角度” | — |
| [B2-P029-L006](../../research/science/F-bddb7fee13b6.csv#L300) | [29](../../originals/draft-2.pdf#page=29) | “同年末，布法罗天文协会会刊刊出” | — |
| [B2-P033-L003](../../research/science/F-bddb7fee13b6.csv#L330) | [33](../../originals/draft-2.pdf#page=33) | “摘要分别介绍主镜、承载、减焦和调焦系统。文件没有给出相应的零售型号。” | — |
| [B2-P034-L004](../../research/science/F-bddb7fee13b6.csv#L337) | [34](../../originals/draft-2.pdf#page=34) | “只有供应声明、图纸、订单或批次编号可以将关系推进到更强的证据等级。” | — |
| [B2-P040-L006](../../research/science/F-bddb7fee13b6.csv#L391) | [40](../../originals/draft-2.pdf#page=40) | “四份天虎中文产品页依次为。焦距由标题标称焦比换算，舍入焦比未必反映精确处方。” | — |
| [B2-P040-L007](../../research/science/F-bddb7fee13b6.csv#L392) | [40](../../originals/draft-2.pdf#page=40) | “两英寸1比11双速无齿调焦、360度旋转后座” | — |
| [B2-P043-L006](../../research/science/F-bddb7fee13b6.csv#L413) | [43](../../originals/draft-2.pdf#page=43) | “80毫米F6卖749美元，115毫米F7卖1299美元，130毫米F7卖1799美元。” | — |
| [B2-P044-L001](../../research/science/F-bddb7fee13b6.csv#L415) | [44](../../originals/draft-2.pdf#page=44) | “等了几层楼，采购消息已经在论坛里长出一整套供应链猜想。” | L02CN511、L02CN514、M6000R3、M6000B、M6000C |
| [B2-P044-L003](../../research/science/F-bddb7fee13b6.csv#L417) | [44](../../originals/draft-2.pdf#page=44) | “1799美元已经可以买到一支130毫米三片。” | L02CN514 |
| [B2-P044-L004](../../research/science/F-bddb7fee13b6.csv#L418) | [44](../../originals/draft-2.pdf#page=44) | “读者遇到缺货时，照着这份名单找很实用。” | H02SR、H02ATM、ATpost |
| [B2-P045-L005](../../research/science/F-bddb7fee13b6.csv#L425) | [45](../../originals/draft-2.pdf#page=45) | “量一量镜座，能验证机械互换性。” | — |
| [B2-P048-L009](../../research/science/F-bddb7fee13b6.csv#L455) | [48](../../originals/draft-2.pdf#page=48) | “TS图有305mm标注”　“为80白管。” | FIG47、FIG48 |
| [B2-P050-L011](../../research/science/F-bddb7fee13b6.csv#L482) | [50](../../originals/draft-2.pdf#page=50) | “镜尾轴向” | — |
| [B2-P055-L006](../../research/science/F-bddb7fee13b6.csv#L540) | [55](../../originals/draft-2.pdf#page=55) | “但要合焦，调焦筒拉到头还不够，还得加延长筒。” | — |
| [B2-P058-L008](../../research/science/F-bddb7fee13b6.csv#L569) | [58](../../originals/draft-2.pdf#page=58) | “库存退回经销商以后”　“重新准直后恢复的样品，与需要重新加工光学表面的样品，维修内容相差很大。” | — |
| [B2-P065-L003](../../research/science/F-bddb7fee13b6.csv#L618) | [65](../../originals/draft-2.pdf#page=65) | “ES美国站另有两种口径、焦距相同的产品。” | — |
| [B2-P070-L003](../../research/science/F-bddb7fee13b6.csv#L663) | [70](../../originals/draft-2.pdf#page=70) | “最终使用Vixen经纬仪及脚架”　“这个数字是买家本人回忆的系统支出，不是106APO裸镜价。” | — |
| [B2-P072-L004](../../research/science/F-bddb7fee13b6.csv#L674) | [72](../../originals/draft-2.pdf#page=72) | “对一支折射望远镜来说，这些数字最终会影响调焦轮需要转动多少。” | — |
| [B2-P073-L002](../../research/science/F-bddb7fee13b6.csv#L683) | [73](../../originals/draft-2.pdf#page=73) | “用Φ表示光焦度，以米为单位时它等于焦距的倒数。” | — |
| [B2-P073-L010](../../research/science/F-bddb7fee13b6.csv#L691) | [73](../../originals/draft-2.pdf#page=73) | “对前文的薄双片，单片g与F之间的光焦度差近似为ΦᵢPᵢ÷Vᵢ。” | — |
| [B2-P074-L006](../../research/science/F-bddb7fee13b6.csv#L698) | [74](../../originals/draft-2.pdf#page=74) | “蔡司曾把装好的APQ物镜送进环境试验箱，原因就在于晶体和镜座的热膨胀量不同。” | JJB |
| [B2-P076-L007](../../research/science/F-bddb7fee13b6.csv#L714) | [76](../../originals/draft-2.pdf#page=76) | “片数越多，设计者手里的变量越多。”　“在下一章里，会有两家卖家给相同的115毫米F7选了不同的玻璃。” | — |
| [B2-P076-L011](../../research/science/F-bddb7fee13b6.csv#L718) | [76](../../originals/draft-2.pdf#page=76) | “若两回都用同一种颜色，对焦位置却有系统差别，就要考虑球差。把这组试验从绿色换到蓝色，要是内外圈差距也跟着变，便碰上了球差随波长改变的问题，常叫球差色差。” | — |
| [B2-P077-L005](../../research/science/F-bddb7fee13b6.csv#L723) | [77](../../originals/draft-2.pdf#page=77) | “点像峰值仍会降低” | — |
| [B2-P084-L008](../../research/science/F-bddb7fee13b6.csv#L777) | [84](../../originals/draft-2.pdf#page=84) | “Strehl  是相同孔径、波长及总能量归一条件下”　“对同一绝对角频率，大口径拥有不同的衍射截止频率。” | — |
| [B2-P084-L013](../../research/science/F-bddb7fee13b6.csv#L782) | [84](../../originals/draft-2.pdf#page=84) | “对准后最佳焦点｜635” | — |
| [B2-P085-L004](../../research/science/F-bddb7fee13b6.csv#L789) | [85](../../originals/draft-2.pdf#page=85) | “若只看焦移或每色最佳焦点，会漏掉真正使用固定焦面的代价。” | — |
| [B2-P085-L007](../../research/science/F-bddb7fee13b6.csv#L792) | [85](../../originals/draft-2.pdf#page=85) | “横轴零点按每台的红光单独设定，焦点正负号沿用原报告。” | — |
| [B2-P087-L001](../../research/science/F-bddb7fee13b6.csv#L800) | [87](../../originals/draft-2.pdf#page=87) | “星点测试要在充分热平衡、视宁度允许时比较相同离焦量。” | — |
| [B2-P087-L002](../../research/science/F-bddb7fee13b6.csv#L801) | [87](../../originals/draft-2.pdf#page=87) | “至于MTF，可以想象一排越来越密的亮暗相间细线。横坐标是每毫米多少线对，纵坐标是输出反差除以输入反差。比较不同焦距的望远镜，别忘记相同线对数在天上对应不同的角尺度。” | — |
| [B2-P087-L004](../../research/science/F-bddb7fee13b6.csv#L803) | [87](../../originals/draft-2.pdf#page=87) | “2016-40002号报告把很容易混淆的三步试验写进了小标题。”　“若只读最后一个数字，就再也看不见前两步了。” | — |
| [B2-P087-L005](../../research/science/F-bddb7fee13b6.csv#L804) | [87](../../originals/draft-2.pdf#page=87) | “三组条件分开，未从颜色数据推算宽带值。” | — |
| [B2-P087-L008](../../research/science/F-bddb7fee13b6.csv#L807) | [87](../../originals/draft-2.pdf#page=87) | “还得回报告里找调制传递函数。” | — |
| [B2-P131-L004](../../research/science/F-bddb7fee13b6.csv#L1403) | [131](../../originals/draft-2.pdf#page=131) | “约0.538（按目录五位折射率估）” | — |
| [B2-P131-L009](../../research/science/F-bddb7fee13b6.csv#L1408) | [131](../../originals/draft-2.pdf#page=131) | “1.497｜81.61｜0.00609” | C23 |
| [B2-P131-L010](../../research/science/F-bddb7fee13b6.csv#L1409) | [131](../../originals/draft-2.pdf#page=131) | “0.534979” | G4pdf |
| [B2-P132-L007](../../research/science/F-bddb7fee13b6.csv#L1417) | [132](../../originals/draft-2.pdf#page=132) | “对准后最佳焦点” | — |
| [B2-P133-L003](../../research/science/F-bddb7fee13b6.csv#L1438) | [133](../../originals/draft-2.pdf#page=133) | “SW150/1200普消｜2010-44001｜定性/入口” | — |
| [B2-P141-L006](../../research/science/F-bddb7fee13b6.csv#L1585) | [141](../../originals/draft-2.pdf#page=141) | “180SAW留待正式说明书。” | — |
| [B2-P141-L020](../../research/science/F-bddb7fee13b6.csv#L1599) | [141](../../originals/draft-2.pdf#page=141) | “180SAW（推算）” | — |

</details>

`142-024` 这类键指原稿 B2-P142-L024 的链接。来源页码按各自 PDF 计，印刷页码另注。字母键为本表短名，第三列按同一网址对照 [#10 的来源登记](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/research/cases/sky-sources.csv)。长图、页面和同文转载不可相加作独立证据。读取日期均为 2026 年 12 月 26 日。论坛若只能从收录文字读到日期、楼层和正文，仅作为原站所收录的发言记录，原楼变动、附件与历史版本仍待核。产品图片的网址日期不能证明上市时间。

<details>
<summary>展开初判表的 86 个来源键及对应网址</summary>

| 来源键 | 材料与边界 | #10 同址键 |
|---|---|---|
| [142-024](https://www.scopeviews.co.uk/SW100EDPro.htm) | Vine，Sky-Watcher 100ED DS-Pro，Focuser、Star Test、Moon、Mars、Doubles | P1-VINE |
| [143-020](https://www.sky-rover.com/showproject.asp?ProdNum=57) | 天虎 110ED，产品号 57，底本所链 HTTPS，另见 K110、SR110 | — |
| [SR110](http://www.sky-rover.com/kindeditor/attached/image/20140509/20140509171136953695.jpg) | 天虎110ED f7参数图，645×454 | P1-SR57G |
| [143-023](https://www.cloudynights.com/forums/topic/94224-megrez-110-doublet-apo/) | Cloudy Nights 94224，Canadian 首楼，2007 年1月27日，收录文字 | — |
| [WO110](https://support.williamoptics.com/products/megrez-110) | WO Megrez 110，2025-08-21规格表 | P1-WO110 |
| [142-007](https://buffaloastronomy.com/wp-content/uploads/spectrum/SpectrumV5I6_NovDec2003.pdf) | Carlino，《The Spectrum》5(6)，2003 年11–12月号，第1、4页 | — |
| [142-005](https://www.cloudynights.com/forums/topic/11320-someone-tell-me-i-dont-need-this/page/2/) | Cloudy Nights 11320，次页第28楼，锁后读到收录文字 | — |
| [142-006](https://www.cloudynights.com/documents/80mm.pdf) | Trusock，2004 年4月四镜比较，第2、3、5、7页 | — |
| [142-008](https://www.cloudynights.com/documents/ed80f.pdf) | Trusock，2004 年2月 ED80 评测，第2、4–6页 | — |
| [US1](https://groups.google.com/g/sci.astro.amateur/c/nTsZ-q0noVQ/m/NhCvYftTHJEJ) | Tom T.，sci.astro.amateur，2004 年1月29日回复 | — |
| [Exit](https://skyandtelescope.org/stargazing-and-observing/stargazers-corner/simple-formulas-for-the-telescope-owner/) | Sky & Telescope，目镜与出瞳 | — |
| [Torque](https://openstax.org/books/university-physics-volume-1/pages/10-6-torque) | OpenStax, University Physics I §10.6 | — |
| [143-027](https://telescope-optics.net/designing_doublet_achromat.htm) | Telescope-Optics，消色差双片设计 | — |
| [143-028](https://www.telescope-optics.net/secondary_spectrum_spherochromatism.htm) | Telescope-Optics，二级光谱与球色差，留意参考谱线 | — |
| [142-023](https://www.company7.com/orion/telescopes/orion100EDf9.html) | Company Seven，Orion 100ED 规格 | — |
| [SB](https://skyandtelescope.org/astronomy-resources/astronomy-questions-answers/larger-aperture-or-lower-f-number-in-order-to-make-objects-look-brighter/) | Sky & Telescope，扩展天体面亮度 | — |
| [142-021](https://www.cloudynights.com/forums/topic/800036-round-2-orion-ed100-skywatcher-vs-takahashi/) | Cloudy Nights 800036，2021 年 100ED 比较，收录文字 | — |
| [Round1](https://www.cloudynights.com/forums/topic/18905-4-inch-apo-refractor-shootout/) | Cloudy Nights 18905，早年比较，收录文字 | — |
| [Dawes](https://skyandtelescope.org/stargazing-and-observing/pushing-limits-a-spring-sky-double-star-romp/) | Sky & Telescope，Dawes双星判据 | — |
| [142-026](https://www.scopeviews.co.uk/SW120ED.htm) | Vine，Sky-Watcher Equinox 120ED 评测 | — |
| [146-028](https://www.sec.gov/Archives/edgar/data/1032067/0000892569-97-000258.txt) | Meade 向 SEC 披露的协议附件 10.17，定义与 10.2 | — |
| [147-001](https://www.sec.gov/Archives/edgar/data/1032067/000089256902001217/a81827e10vk.htm) | Meade 2002 财年 10-K，来源分散段 | — |
| [148-003](https://apq.de/de/unternehmen.htm) | Norbert Strömich，APQ 回顾 | — |
| [148-004](https://www.company7.com/zeiss/history.html) | Company Seven，蔡司历史，二手叙述 | — |
| [148-018](https://meteorarchiv.mcse.hu/2004/Meteor-2004-11.pdf#page=67) | ÉG-BOLT 广告，《Meteor》2004 年11月，印页61 | — |
| [147-013](https://yn.yunnan.cn/system/2026/05/09/034001078.shtml) | 云南网，二九八厂早期熔制，地方报道 | — |
| [147-012](https://www.cas.cn/zt/sszt/cas70/swshs/zw/201910/t20191022_4721061.shtml) | 中科院，赵汝成，2019 年10月22日，长春光机所材料研究回顾 | — |
| [147-014](https://m.fx361.com/news/2017/0628/13332440.html) | 苏一光张福弟访谈，转载 | — |
| [153-008](https://niaot.cas.cn/gkjj/lsyg/) | 中科院南京天文光学技术研究所，历史沿革 | — |
| [153-009](https://www.nairc.ac.cn/zjty/lsyg/) | 中科院南京天文仪器有限公司，历史沿革，收录文字 | — |
| [149-001](https://patentimages.storage.googleapis.com/89/4c/4f/e9e844a92319f1/CN2658763Y.pdf) | CN2658763Y，PDF 第1、4、6、7页 | FIG19 |
| [142-018](https://www.skywatcher.com/about/) | Sky-Watcher，About Us，企业自述 | — |
| [153-013](https://patentimages.storage.googleapis.com/2c/d7/d4/15feb5726dfcba/CN112731644A.pdf#page=1) | CN112731644A，摘要、权项1、2、说明书第0023段及图3 | — |
| [K70](http://www.sky-rover.com/showproject.asp?ProdNum=86) | 70ED，旧站同页 | ED-SR86 |
| [K80](http://www.sky-rover.com/showproject.asp?ProdNum=58) | 80ED，旧站同页 | ED-SR58 |
| [K102](http://www.sky-rover.com/showproject.asp?ProdNum=87) | 102ED，旧站同页 | ED-SR87 |
| [K110](http://www.sky-rover.com/showproject.asp?ProdNum=57) | 110ED，旧站同页 | P1-SR57 |
| [SR70](http://www.sky-rover.com/kindeditor/attached/image/20140509/20140509172241844184.jpg) | 天虎70ED参数图 | ED-SR86G |
| [SR80](http://www.sky-rover.com/kindeditor/attached/image/20140514/2014051409580684684.jpg) | 天虎80ED参数图 | ED-SR58G |
| [SR102](http://www.sky-rover.com/kindeditor/attached/image/20140512/20140512112181568156.jpg) | 天虎102ED参数图 | ED-SR87G |
| [ATpost](https://www.cloudynights.com/forums/topic/503750-new-astro-tech-at80-at115-at130-edts/) | Cloudy Nights 503750，第1、4、8、10楼，收录文字 | — |
| [144-018](https://www.cloudynights.com/forums/topic/503750-new-astro-tech-at80-at115-at130-edts/?comment=6679625&do=findComment) | Cloudy Nights 503750，原始楼层链接，另见 ATpost | — |
| [144-021](https://www.cloudynights.com/articles/astro-gear-today/reviews/telescopes1701492819/apo-quality-affordable-price-astro-tech-at115edt-r4375/?tab=comments) | Ed Ting，AT115EDT 评测及文末结论，收录文字 | — |
| [144-023](https://www.teleskop-express.de/de/teleskop-zubehoer-5/teleskop-selbstbau-verbesserung-299/selbstbau-optiken-spiegel-linsen-91/ts-optics-115mm-f-7-triplet-apo-objektiv-in-fassung-9311) | TS，115 mm 三片带座物镜，内文列 800 mm | — |
| [144-010](https://www.cloudynights.com/forums/topic/873207-dpac-test-of-ts-photoline-115mm-f7/) | Cloudy Nights 873207，115 mm DPAC，收录文字 | — |
| [155-019](https://bbs.imufu.cn/thread-134782-1-1.html) | 牧夫 134782，2010 年目录及5月17日回帖 | — |
| [TS70](https://www.teleskop-spezialisten.de/ED-APO-TS_70_420mm_Ined70_Refraktor.html) | Teleskop-Spezialisten INED70，碳管款 | — |
| [TS70pic](https://www.teleskop-spezialisten.de/images/TS_APO_INED70_70_420_Teleskop.jpg) | INED70 经销商展示图，1024×768 | — |
| [144-020](https://astronomics.com/collections/ota/products/astro-tech-at130-edt-f-7-ed-triplet-ota) | Astronomics，AT130EDT，商品页及第6图 | — |
| [ATphoto](https://astronomics.com/cdn/shop/files/AT130EDT_6-9630_61a63743-eb1a-4fde-8212-1dfdacf25ec2_487x700.jpg?v=1739225367) | Astronomics AT130EDT 第6图，486×700 | FIG56 |
| [144-029](https://www.scopeviews.co.uk/TMB130F9.htm) | Vine，APM/TMB LZOS 130/1200，摄影段 | VINE-130 |
| [145-008](https://www.cloudynights.com/forums/topic/520445-new-lunt-engineering-quality-control-introduced/) | Cloudy Nights 520445，APM M.Ludes，2015 年12月4日首楼，收录文字 | — |
| [152-005](https://www.hotechusa.com/v/vspfiles/assets/images/es127review-craig%20stark.pdf) | Craig Stark，Explore Scientific 127 ED 评测，第2–3页 | — |
| [152-006](https://explorescientific.com/products/ed127-essential-series-air-spaced-triplet-refractor) | ES 美国站，Essential，ED127075-04 | — |
| [152-007](https://explorescientific.com/products/127mm-fcd100-apochromatic-refractor) | ES 美国站，FCD100-127075-02 | — |
| [144-014](https://www.cloudynights.com/forums/topic/184047-firstsecond-light-w-127edt-telescope/) | Cloudy Nights 184047，第1、5楼，收录文字 | — |
| [150-009](https://bbs.imufu.cn/thread-195522-1-1.html) | 牧夫 195522，锐星 106APO 首帖 | — |
| [M2](https://bbs.imufu.cn/thread-195522-2-1.html) | 牧夫195522第2页 | — |
| [143-029](https://oharacorp.com/technical/optical-glass-properties/) | OHARA，Optical Glass Properties | — |
| [155-001](https://oharacorp.com/wp-content/uploads/2023/06/ohara-pocket-catalog-2023-05.pdf#page=26) | OHARA 2023 年5月玻璃目录，印页24，PDF 第26页 | — |
| [S51](https://oharacorp.com/wp-content/uploads/2025/04/esfpl51.pdf) | OHARA S-FPL51 2025-04 厂家单页 | — |
| [Lens](https://openstax.org/books/college-physics-2e/pages/25-6-image-formation-by-lenses) | OpenStax College Physics 2e §25.6 | — |
| [148-014](https://de.scribd.com/document/86874349/Jurgen-Pudenz-Zeiss-APQ) | Pudenz，耶拿 APQ 物镜发展史，§1、§5、图4前后，转载文字 | — |
| [161-005](https://refractiveindex.info/?book=CaF2&page=Malitson&shelf=main) | Malitson 1963，CaF₂ 折射率资料库条目 | — |
| [144-019](https://astronomics.com/collections/refractors/products/astro-tech-at115edt-f-7-ed-triplet-refractor-ota?_fid=281b803e5&_pos=5&_ss=c) | Astronomics，AT115EDT，The Optics 和调焦配置 | — |
| [144-008](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf) | AiryLab 2016-40002，第1、5–8、10、13、17–18页 | — |
| [Star](https://telescope-optics.net/star_testing_telescope.htm) | Telescope-Optics，Star testing | — |
| [Mar](https://wp.optics.arizona.edu/optomech/wp-content/uploads/sites/53/2016/10/for-Sheng-yuan.pdf#page=1) | Mahajan 1982，散焦与主像差 | — |
| [M83](https://opg.optica.org/josa/abstract.cfm?uri=josa-73-6-860) | Mahajan 1983，Strehl ratio for primary aberrations，摘要 | — |
| [144-005](https://airylab.com/contenu/mesures/astro/rapport%202010-44001.pdf) | AiryLab 2010-44001，第1、3、4、6、9、12页 | — |
| [144-006](https://airylab.com/contenu/mesures/astro/rapport%202014-20003.pdf) | AiryLab 2014-20003，第14页 | — |
| [144-007](https://airylab.com/contenu/mesures/astro/rapport%202012-03001.pdf) | AiryLab 2012-03001，第3、12页，裸镜 | — |
| [MTF](https://www.edmundoptics.com/knowledge-center/application-notes/optics/introduction-to-modulation-transfer-function) | Edmund Optics，Introduction to MTF | — |
| [Sine](https://optics.synopsys.com/hc/en-us/articles/42661772706835-Methods-for-analyzing-MTF-in-OpticStudio) | Ansys Optics，Methods for analyzing MTF | — |
| [155-002](https://www.cdgmgd.com/webapp/pdf/H-FK61.pdf) | CDGM，H-FK61 单页，相对部分色散 | — |
| [161-019](https://www.acuitik.com/en/materials/ok4lzos.html) | Acuitik，OK4（LZOS）折射率样点，转录 | — |
| [G4ref](https://protect.gost.ru/gost/details/eab64822-e16a-4587-bc34-b1e3304355f6) | ГОСТ Р 72015-2025，俄罗斯标准局条目 | — |
| [G4doc](https://meganorm.ru/mega_doc/dop_norm_update_30092025/0/gost_r_71951-2025_natsionalnyy_standart_rossiyskoy/0/gost_r_72015-2025_natsionalnyy_standart_rossiyskoy.html) | ГОСТ Р 72015-2025，表3与表末注，文字转录 | — |
| [L4pdf](https://lzos.ru/upload/iblock/818/818322c0e82195aba7b3c9b1441649b9.pdf#page=29) | ЛЗОС 目录，PDF 第29页，原站未直读，检索与 L4copy 交叉 | — |
| [L4copy](https://ru.scribd.com/document/797185071/JSC-LZOS-Optical-glass) | JSC LZOS Optical Glass 转载，ОК-4 行 | — |
| [L4pat](https://patents.google.com/patent/RU2498950C1/ru) | RU2498950C1，表2，末列 ОК4 | — |
| [145-019](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484) | Esprit 150ED V2，印页8、11、14、15 | ESPRIT |
| [145-020](https://www.skywatcher.com/product/esprit-150edx/) | Sky-Watcher，Esprit 150EDX，厂列光学系统关系 | — |
| [P355](http://www.sky-rover.com/showproject.asp?ProdNum=355) | 天虎 180SAW，产品页 | SR-355 |
| [I355a](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092752855285.jpg) | 天虎 180SAW 产品页图一，参数、摄影焦面及目视版图 | SR-355A |
| [I355b](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092756075607.jpg) | 天虎 180SAW 产品页图二，调节说明与接环条件 | SR-355B |

</details>

<details>
<summary>展开锁后补查的 15 个来源键</summary>

| 来源键 | 材料与边界 | #10 同址键 |
|---|---|---|
| [H01-ENG](https://www.lonnic.com/astro-new/orion.html) | Wing Eng，自述在 Cupertino 试镜、付款与首夜使用，2004 年5月18日传本 | — |
| [H01-CN900](https://www.cloudynights.com/articles/user-reviews/telescopes/80mm-90mm-refractors/orion-80mm-f75-ed-refractor-vs-masked-80mm-televue-102-ed-refractor-r900/) | Wing Eng，同文 Cloudy Nights 传本，收录文字 | — |
| [H01-C7LOG](https://www.company7.com/c7news.html) | Company Seven，Changes through August 2003 | — |
| [H02SR](http://www.sky-rover.com/showproject.asp?ProdNum=297) | 天虎，产品号 297，旋转器及可选平场镜段 | H02-SR297 |
| [H02ATM](https://astronomics.com/cdn/shop/files/AT_EDT_3.2_focuser_manual.pdf?v=921945118189505853) | Astronomics EDT，3.2 英寸调焦座说明书，第1页 | — |
| [L02CN511](https://www.cloudynights.com/forums/topic/511705-first-light-image-at-130-edt/) | Cloudy Nights 511705，2015 年9月10日 turbo399 首楼，收录文字 | — |
| [L02CN514](https://www.cloudynights.com/forums/topic/514014-clone-wars/) | Cloudy Nights 514014，2015 年10月1日 JohnMcF 首楼，收录文字 | — |
| [M6000R3](https://www.sirius-optics.com.au/assets/manuals/meade/series_6000_ed_apo_manual.pdf#page=2) | Meade 55-09003 Rev3，文号及第1、2页，供应商存本 | — |
| [M6000B](https://4glaza.ru/external/upload/uf/8e8/hkd3tgi9eh3j807qkcv0jgwmi8x5vcra/meade-ota-6000-apo-80-115-130-crayford-focuser-um-en.pdf) | Meade 55-09003 Rev3，另一存本，与 M6000R3 同版 | — |
| [M6000C](https://www.astroshop.es/Produktdownloads/59598_1_Anleitung-EN.pdf#page=2) | Meade 系列说明书，另一版第2页，双速齿条 | — |
| [FIG47](https://image.imufu.cn/forum/month_1005/1005171730cf3701bfa37c4071.gif) | 牧夫目录 70ED 原图，400×270 | FIG47 |
| [FIG48](https://image.imufu.cn/forum/month_1005/1005171730fc82e87b09335ab4.gif) | 牧夫目录 80ED 原图，400×270 | FIG48 |
| [C23](https://www.cdgmgd.com/accessory/2023-09-01/client/www.cdgmgd.com/456361a8-7b3f-448a-b759-7e157b6279cc.pdf#page=65) | CDGM 2023 年目录，PDF 第65、66页 | — |
| [G4pdf](https://meganorm.ru/Data/854/85435.pdf) | ГОСТ Р 72015-2025，镜像扫描件，PDF 第17、25、26页 | — |
| [JJB](https://www.technikgeschichte-jena.de/wp-content/uploads/2023/08/Autorenverzeichnis_JJB-Bd.1-25.pdf#page=8) | Jenaer Jahrbuch 作者索引，第1–25卷，PDF 第8页 | — |

</details>

<details>
<summary>展开本次取回的 20 份 PDF 及 10 幅原图的文件摘要</summary>

散列取自下载到的公开原件，不对重新渲染的页面或 PDF 内嵌图计算同一散列。这里记录的是所用版本，未在仓库复制受限图文。

| 来源键 | SHA-256 |
|---|---|
| SR110 | `6623e14a70d42725653d62c851535ef02d1a82c7cc0c05c30016aac2855d628b` |
| 142-007 | `2080579d81b42e1f388c7b45da63918cc93b4b0b6a7f7e258f0f2ab8e0c83805` |
| 142-006 | `541271cb866338e5da3456a112a846394b94e04451dde4b1945f4529c565172a` |
| 142-008 | `2cfa2e7f300fd82c856f6d282407572a961593264cae2d520537c6fdfed323dc` |
| 148-018 | `b4bdf0b82d8671c97252d93097a5f6cad369e259c9f8f9e7f62b384977ce4861` |
| 149-001 | `9fd91d3b1366cd7a730ad28de564662872e43de0dedcb307d98b77316605ec3f` |
| 153-013 | `0f71e3720abdc04d8b94a9547404b3547fe43878789a545091d0d0d75012008a` |
| SR70 | `a96e19842fd5f4f495f69c9a324efabb649b9deea2ae773bcc5269965b98966a` |
| SR80 | `9cd71b6da53a12647fe06c0517b00ceebf1c9b2be6518cba9249b29906b4b635` |
| SR102 | `b8a9410b00792bfc3a4389d2c379661a0cd1de55c52aff4b2e77be2cea661472` |
| TS70pic | `2c61b16839322f4abd5025ffe34c22aa2e127980b8f63ac979b7a72abf1001b9` |
| ATphoto | `068e0a47f949df45f3202681efb096c50212a277be09ca4dfa97cbd69dffc67b` |
| 152-005 | `513f387ac6d9309a1499b006a698b8be0c12c8b78167f9231424174a8703db7b` |
| 155-001 | `7d4f5f0cde7a1f65b12f47572b694324f10c10498dd9fdf01ec33819bda13f09` |
| S51 | `834912e8809a9e2c217f9e127ded14c8efa3b69339149b5e6f143ed194e725bc` |
| 144-008 | `10dc0ecf69bc744807705a92123c2875999091cec44a8675fd8ef9a66023ec93` |
| 144-005 | `54130fefc487c7ef50f9865582c05bf8b76f605c97ff56575b18a07e1d9a803d` |
| 144-006 | `2d16dcf25db0affd8149a962a6430aa885c2463a62b5d6398be384aa5d3a76ac` |
| 144-007 | `0022e9361a87cbde71c926475e0f64f4eee5cf452280fdd4916799b396f00420` |
| 155-002 | `491f5374a7869d733cc960af808682a88fd93a8e8311730815ee773b7af51da6` |
| 145-019 | `c39833d59ba52aed5b69e7b35dd49778a891d3ab21ddf52ecc2a409b0dc0c901` |
| I355a | `38c47791852886c524b4681eedbf3f941fc24ff500c5479bc2b730ebcd348b1e` |
| I355b | `a4e0c30323e302f69b6e894ace69541cc1c90ce0f366d05a884d3e11a10e473f` |
| H02ATM | `e2713af855e593e8155c60deb0cb40780eba6ed0782f30e807d97d3bba3bfc1f` |
| M6000B | `c41fc78a32944d4125cff9a68c37ce29bf3bdda8ad8181231b8d98fa31bd9bd3` |
| FIG47 | `bc26f8b84e4dee19829c939bfd820664e38b0293b2e685dc3847064f33a11b88` |
| FIG48 | `f19c3025c1bd2484a354e7ff7b0cf8d2fb2c9da5bbb444c25527a3615e967d7d` |
| C23 | `2488ccb6f314fa3ab9732bfb8f32908a4ef99e6d07d0a800507cacec7a10edb2` |
| G4pdf | `5027d8f368d338bb92038ab14fa38fb2f83abb2c9a5c6958f199e5dd157b0d11` |
| JJB | `9eb479972121eedf9f648669ef9884381fac56cb36b492b63926474ad9ee77ae` |

</details>

## 提交声明

```yaml
task_id: "#10 · 第二稿 61 处定位复核"
model: "GPT-6"
agent_client: "Codex Desktop 子 Agent，客户端版本 unknown"
research_date: "2026-12-26"
scope_and_level: "未评级协作试做，限本表 61 处"
web_access: "公开网页、检索收录文字、厂家图与公开 PDF，逐件列出限制"
pdf_access: "第二稿与原始报告、目录、专利、手册的相关页"
image_or_ocr: "Poppler、PyMuPDF 渲染及目读，像素对照，未以 OCR 代读图"
code_execution: "Python 与 JavaScript，算式复算、坐标取文、同位图像对比、SHA-256、两表读回"
primary_sources_checked: "原件和位置见初判表、原文索引及来源清单"
unverified_sources: "部分论坛原楼及删改史、LZOS 官网目录原件、APQ 试验单、批次和实付记录"
evidence_and_result_links: ["pass1-first.csv", "pass1-rows.csv", "pass1.md"]
limitations_and_conflicts: ["非全盲，既往 D、T、K 工作见上", "未作独立实验或验证图文权利"]
checks: "两表按 UTF-8、LF 读回，61 处、105 编号、101 个来源键及 20 份 PDF 摘要核对通过。2026-12-26 16:36 UTC 运行 python -B -X utf8 tools/check.py，PASS 2354 files 1479 archive IDs 897 data records。"
independent_review: "本轮为未参与所评改文起草者的先判后比，重叠调查仍需独立复核，专业与编辑裁定待办"
```
