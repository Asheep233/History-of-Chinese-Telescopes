# 光阑、玻璃和检测图的二次核对

这批[科学修订候选](../screening/science-extra.csv)有 36 条。它们保留原段、原建议号和反证，供编辑与[逐段复核意见](../decisions/second-pass.md)一起读。新提案还没有独立验收。下面的算例不改变原审校记录，也不表示有关图片获准出版。

## 第 40、41 页的两张规格表怎样读

[图 30](../../originals/draft-2.pdf#page=40)的四个焦距可在[四幅原厂参数图](../figures/short-tubes.csv)找到，不能把读数一律写成编辑推算。四页正文的第 1 项均明列双分离。第 5 项和第 7 项之间的“6.2寸”要拆为第 6 项、2 寸。调焦方式一栏给出 2 寸、1∶11 和 360 度旋转，另见[旧站网页与图址](../independent/pass1.md)。70 mm 款列 L 型支架，80、102、110 mm 款分别列镜箍与鸠尾板。102ED 图内只写两片，分离结构另据页内第 1 项。110ED 的两项镜长没有数值。

[图 32](../../originals/draft-2.pdf#page=41)原焦对照如下。[WO 规格](https://support.williamoptics.com/products/megrez-110)更新于 2025 年 8 月 21 日，按明列的 655 mm。2007 年的[首批条件](https://www.cloudynights.com/forums/topic/94224-megrez-110-doublet-apo/)另查。天虎焦距据[110ED 参数图](http://www.sky-rover.com/kindeditor/attached/image/20140509/20140509171136953695.jpg)。

|物镜口径均为 110 mm|原焦焦距 f|f ÷ 110|用 10 mm 目镜|27 mm 视场光阑的角直径|
|---|---:|---:|---:|---:|
|Megrez 110|655 mm|5.9545…|65.5 倍|约 2.36°|
|天虎 110ED|770 mm|7|77 倍|约 2.01°|

角直径按 2 arctan(27/(2f)) 换算为度。按理想直线投影估算，未计畸变和机械遮挡。5.95 是取位后的焦比，不能用 110 × 5.95 覆盖明列焦距。相差 115 mm 的是原焦有效焦距，两个镜尾没有共同的起算端面。OPT-002 保留图中先短后长的对应，避免旧 SC-016 的反序。

## 第 43 页到底哪段在谈光阑

[第 43 页](../../originals/draft-2.pdf#page=43) L002 讲场外亮星。L003 算裸玻璃界面的菲涅耳反射。到 L004 才讲镜筒光阑。[S07-B2-P043-L002-015](../independent/D-claims.csv) 仍按原号退回，不能给它换段后算通过。

- GEO-002 回答原段。[S7-C1 至 C5](../independent/seven-first.csv)分开查了亮源、反射鬼影、管壁杂光和反差。场外源有进入画面的实例，不能凭一片亮雾断言反光面在调焦管，更没有“最怕”的调查。
- GEO-003 回答 L004。证据 [E/28](https://bbs.imufu.cn/thread-788267-1-1.html) 的 80 mm F6 三片镜介绍第 3、4 项列了结构。画角试验是对[第 81 页 L005](../../originals/draft-2.pdf#page=81)的应用。不能拿该页另一件 60ED 奖品的参数代入。
- GEO-001 在[第 15 页 L006](../../originals/draft-2.pdf#page=15)区分两次比较。[VIS-068、069](../independent/visual-input.csv)中，600 和 900 mm 焦距各配 9 mm 目镜，约为 66.67 和 100 倍。用口径除以倍率得出瞳 1.2 和 1 mm。要让两支镜的出瞳都是 2 mm，改配 15 和 18 mm，得到 40 和 50 倍。

### 让轴上光通过，还能挡住什么

下面是自拟的反例，**没有量过参展镜的光阑**。设薄透镜和圆入瞳重合，半径 R，焦距 f。镜后至像面之间为空气，没有其他折射元件。取垂直于光轴的圆孔，位置 z 介于二者之间。令 s＝z/f。取入瞳上一点 **u** 和近轴像点 **h**，横坐标都用二维向量表示。这条直线在孔平面的截点是

```text
(1 − s) u + s h
```

整个光束在该平面占半径 (1−s)R 的圆盘，圆心偏离轴线 s|h|。从轴上到像高 H 的各方位全部通过，圆孔居中时要求净半径至少为 (1−s)R＋sH。上界可由 **u** 和 **h** 同向的边缘光线达到。若孔心偏了 d，要包住所有方位，再加 |d|。只查矩形画幅的特定点时，可直接算各束圆心到孔心的距离。

假设口径 80 mm、焦距 480 mm，圆孔在镜后 240 mm，画幅 36×24 mm。半对角约 21.633 mm。

|检查对象|净半径至少多少|说明|
|---|---:|---|
|轴上|20 mm|半径 25 mm 的孔有余量|
|像高 10 mm|25 mm|同一孔径刚好容下整个截面|
|画角|约 30.817 mm|需直径约 61.63 mm，前述 50 mm 孔已截束|
|孔偏 1 mm，覆盖到画角像高的全部方位|约 31.817 mm|直径约 63.63 mm|

实镜应逐个检查压圈、调焦管、转接环和附件。若有平场镜、减焦镜、厚窗或瞳位变化，要按实际光路追迹。圆孔恰能通光不意味着画角照度与中心相等。要查消光还需知道亮源方向、受光面及后续光路，不能从孔径反推出鬼影强度。[Baffle placement](https://www.berfield.com/baffles.html) 收录文字也用像面边沿到物镜边沿作图，直连未核到原图。上面的数值只用直线插值。

## 第 131 页 OK-4 的四条谱线

LAB-004 读的是[表头](../../originals/draft-2.pdf#page=131)的 d、F、C、g。按俄标登记 [ГОСТ Р 72015-2025](https://protect.gost.ru/gost/details/eab64822-e16a-4587-bc34-b1e3304355f6) 对照扫描版。共 58 页，20,482,227 字节，SHA-256 为 `5027d8f368d338bb92038ab14fa38fb2f83abb2c9a5c6958f199e5dd157b0d11`。读 [PDF 第 17 页表 3](https://meganorm.ru/Data/854/85435.pdf#page=17) 的 ОК4 列时，小字末位也要计入。[第 25 页表注](https://meganorm.ru/Data/854/85435.pdf#page=25)限定六位折射率供计算。这里没有熔炼批次的实测精度。

|输入|ng|nF|nd|nC|Vd|Pg,F|
|---|---:|---:|---:|---:|---:|---:|
|[161-019 五位转录](https://www.acuitik.com/en/materials/ok4lzos.html)|1.45331|1.45071|1.44734|1.44585|92.045267|0.534979|
|表 3 六位值|1.453310|1.450709|1.447341|1.445849|92.045473|0.535185|

两组 nF−nC 均为 0.00486。Vd＝(nd−1)/(nF−nC)，Pg,F＝(ng−nF)/(nF−nC)。用两组输入对算后，建议 Vd 写约 92.05，Pg,F 写约 0.535。[首轮对读](../independent/pass1.md)另列了只有五位转录时的舍入敏感性。这几位小数不能当作允差。

**容易误代的三个值**

1. [PDF 第 8 页表 2](https://meganorm.ru/Data/854/85435.pdf#page=8)并列 VD 92.04 和 Vd 92.05。表 3 的大写 D 是 1.447303，算得 92.037654，能对上前者。
2. 表 2 另列 nF′−nC′ 为 0.00488、νe 为 91.90。表 3 却给 1.450984−1.446084＝0.004900。用 ne＝1.448500 算得 νe 约 91.53，与[厂录转载](https://ru.scribd.com/document/797185071/JSC-LZOS-Optical-glass)对应读数接近。这一差异大于六位输入与五位结果的末位舍入量。尚未确定原因，保留两表原读数。
3. [RU2498950C1 表 2](https://patents.google.com/patent/RU2498950C1/ru)列 0.5308。用 g−F 的差除以 F′−C′ 的差，可得 0.530816。数值相近，专利没有说明采用这一算法，不能据此改掉本书的分母。

## 第 85、87 页两张图和附录的七列

**图 87**　[嵌图量读](../independent/pass1.md)显示零线在横坐标约 877，零字中心约 854.5。读数取自报告表格。独立设置每台的 635 nm 零点，保留符号。三色跨度是三个读数的最大值减最小值。

|样品与报告页|543 nm 焦移 μm|473 nm 焦移 μm|三色跨度 μm|
|---|---:|---:|---:|
|[C020 普消第 12 页](https://airylab.com/contenu/mesures/astro/rapport%202010-44001.pdf#page=12)|−490|+420|910|
|[C021 80 ED 第 14 页](https://airylab.com/contenu/mesures/astro/rapport%202014-20003.pdf#page=14)|−160|−110|160|
|[C022 Esprit 150 第 12 页](https://airylab.com/contenu/mesures/astro/rapport%202012-03001.pdf#page=12)|0|−10|10|
|[C023 TS 150 第 17 页](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf#page=17)|−20|+10|30|

**图 90**　[C023 第 6、7 页](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf#page=6)给到货红光 0.886、对准后原栏 0.910 和最佳焦点栏 0.971。封面准直记录和分节标题须并读，不能推算对准次数。绿光第 10 页 0.933、0.965，蓝光第 13 页 0.801、0.897。后二色无到货对照。第二行建议改作“原波前”，只在红光两格附对准后注记。最佳焦点列还从 Zonal 换到 Modal Zernike，不能把数值变化全部归因于移动焦面。保留旧数据键供回查，输出文字按页区分。LAB-002、003、005 需与第 84、85、132 页一起读。

**第 133 页**　[PDF 原栏](../screening/pdf-columns.csv)的 L003 只有一、二、四栏有值。LAB-006 保留入口行和空位，下面分列 C020 第 4、6、9 页，光色、RMS、PV 各用 nm，最后一栏是报告的斯特列尔比。原焦移表不提供固定同一焦面上的三色性能。新增三行可能影响分页，须待排版后再查页码、表头、单位与跨页承接。

## 第 112 页相机与第 113 页结构图

CAM-001 把[两份旧款说明](../../research/cases/L07-guides.md)的用途分别写回提案栏。两个 M48 的用途不能只看直径，也不能推定天顶镜的英寸数。CAM-002、003 用[佳能像元规格](https://www.cla.canon.com/en/p/eos-6d)和 [QHY8L 手册第 20 页](https://www.manualsdir.com/manuals/627678/qhyccd-qhy8l.html?page=20)作同焦距算例。取每弧度 206,264.806 角秒，像元边长和焦距都换成 mm，相除后乘这个系数。

|相机|取值与结果|能从厂站展示图复核的部分|
|---|---|---|
|佳能 6D|0.00655 ÷ 350 得每像素约 3.860″。以 36×24 mm 为画幅示例，半对角约 21.63 mm|[J1](http://www.sky-rover.com/showimg.asp?hqId=781) 5472×3648，EXIF 拍摄时间字段为 2014-07-26 04:18:15，ISO 400、301 秒。文件名为 7 月 29 日，另有 7 月 31 日汇总。三项不合并成同一时点|
|QHY8L|0.0078 ÷ 350 得每像素约 4.597″。按 3032×2016 个工作像元，名义宽高 23.6496×15.7248 mm，半对角约 14.20 mm|[J2 至 J4](http://www.sky-rover.com/showimg.asp?hqId=782)中，M8 和 M20、IC 5146 分别合计 24×5 和 18×10 分钟，均发布为 2026×1344，另有彗星图 1013×672。这三个尺寸都没有确定传感器读出方式|

2026-12-27 按[四幅图内的 135 个星点](../../research/cases/L07-fields.md)复量。J1 约 3.84，J2、J3 各约 6.86，J4 约 13.73，单位为角秒每发布图像素。QHY8L-C 手册所称工作像元与 ICX413AQ 的有效像元口径有别。第 112 页 CAM-002、003 的试读已补这一层，未改独立意见。

四份 JPEG 的容量及 SHA-256 均与[先前的记录](../independent/catalog-lock.md)逐项相符。原生角采样是使用规格的条件计算，发布图可能经过裁剪或重采样。还没有取得原始帧、逐帧坐标解、处理脚本或同场对照。图说、EXIF、帖子仅分别用在各自能说明的地方。

**图 107**　[110SAW 中文规格图](http://www.sky-rover.com/kindeditor/attached/image/20250801/20250801113272687268.jpg)货号 99720 和[英文规格图 EN110](../independent/catalog-result.md)均支持前 3 片、后 4 片。厂家称七片七组，另按前后两个功能群配对优化。[68SAW 图](http://www.sky-rover.com/kindeditor/attached/image/20250424/20250424100477347734.jpg)货号 99727 也标成前 3 后 4，两支镜的处方不能互推。GRP-002、004 至 008 联动参数表、图注、图内两处标记、图末说明和次页正文。90SAP 只示意五片。GRP-003 中 66、86、106、126MA 的焦距均以口径乘 7 复查。没有按焦距排序推测发布次序。

## 复算与查阅

运行 `python -X utf8 tools/check_catalog_proofs.py`，加 `--proof` 时仅输出图 107 的 SVG 校样。若已有 J1.jpg 至 J4.jpg，可用 `--gallery DIR` 核实图件摘要、尺寸和 J1 的拍摄时间、曝光、感光度。此项需要 Pillow。常规检查不读取额外图片。


运行 `python -X utf8 tools/check_addenda.py`。加 `--proof` 时标准输出只有 UTF-8 SVG 校样，可在工作树外查看。以 [FOCI、READINGS](../../tools/recompute_archive.py) 和 [25 行报告转录](../../research/science/F-e59a83a017fa.csv)为输入，对照 S00 和候选文字，另查零线与标签同坐标、未列值和红光注记。图形按数值新排，没有嵌入底稿图片。校样用于审读，出版图仍须单独确认。

OPT、OBS 其他键按[光学来源表](../independent/pass1.md)、[光机初读](../independent/pass2-first.csv)和[补查更正](../independent/pass2.md)回查。此处 M2 为牧夫 195522 次页。S7-G 见[旧新接口逐问](../independent/seven-first.csv)，REV 见[问题表](../decisions/queue.csv)，图号见[图版表](../figures/plates.csv)。数字键与带连字符的键各依原表，不按字形推定同一证据。

**English** · Reading proofs for the baffle, glass and laboratory passages. The ray example is hypothetical. AiryLab values retain the report pages, pupil conditions and processing modes. The two displays are regenerated from numbers. Changes and publication rights remain pending.
