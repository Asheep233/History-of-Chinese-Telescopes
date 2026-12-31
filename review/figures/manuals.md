# 图 97 上哪一幅能用来量后距？

三幅都不能直接用。左边装目镜，中间接 CCD，右边介绍减焦附件。要核实正文的 **98 mm 和 90 mm**，从[平场镜的量距照片](../../originals/research/F-c39833d59ba5.pdf#page=9)和[减焦兼平场镜的剖面](../../originals/research/F-c39833d59ba5.pdf#page=12)看。两个距离的终点都是感光面。

[七幅定位与测量](manuals.csv) · [二稿图号及用途](uses.csv) · [T07 文献号](../../research/images/F-27bb419bbcd6.csv) · [复查程序](../../tools/check_manuals.py)

## 同一份手册中的两套附件

所据为 T07-C007，[Esprit 150 ED 说明书](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484)，文件名带 V2，封面标 SL131119。以下用 PDF 页序。规格表在[第 15 页](../../originals/research/F-c39833d59ba5.pdf#page=15)，螺纹与量距脚注在[第 16 页](../../originals/research/F-c39833d59ba5.pdf#page=16)。

|配件|表列焦距与无渐晕直径|装配时看哪里|不能混用的读数|
|---|---|---|---|
|双片平场镜|1050 mm，44 mm|第 9 页左下照片标 98 mm，从镜座边缘量到感光面。平场镜相机侧为 M62×1 外螺纹。|同页的 100 mm 从末片镜片量起。两处数值相差 2 mm，不能拿这个差当调焦容差。|
|0.77 倍三片减焦兼平场镜|810 mm，36 mm|第 12 页左下剖面标 90 mm，文字指定从 M78×1 外螺纹起始边量到感光面。|同页还有以末片表述的 90 mm，安装时引出图示基准。没有依据照搬上一行的 2 mm 差值。|

[第 8 页](../../originals/research/F-c39833d59ba5.pdf#page=8)介绍平场镜时写到 44 mm。[第 11 页](../../originals/research/F-c39833d59ba5.pdf#page=11)在说明减焦附件照明和色边表现时写 34 mm，规格表则列无渐晕直径 36 mm。未查到两种表述的判据、样品测试或勘误。**按栏目保留两个数**，不能确定相差 2 mm 的成因。36 × 24 mm 画幅的对角线为 √1872 ≈ 43.27 mm。无论取 34 还是 36，都不能据此向读者保证全画幅四角无渐晕。44 mm 的规格也不能代替装上滤镜、接环和相机后的实测。

## 供编辑试放的短注

- **图 93 · B2-P090-L005**　“Esprit 150 ED 说明书的调焦座介绍和部件图，PDF 第 3、4 页，印刷页 2、3。” [左](../../originals/research/F-c39833d59ba5.pdf#page=3)和[右](../../originals/research/F-c39833d59ba5.pdf#page=4)均按旧版手册。上一段 SC-074 的“第 3 页”也宜加 PDF，避免与印刷页 14 并读时混淆。
- **图 97 · B2-P102-L008**　“从左至右为[目视安装](../../originals/research/F-c39833d59ba5.pdf#page=7)、[平场镜接 CCD](../../originals/research/F-c39833d59ba5.pdf#page=10)、[减焦兼平场附件](../../originals/research/F-c39833d59ba5.pdf#page=11)，见说明书 PDF 第 7、10、11 页。两套附件的量距图分见第 9、12 页。” 图上三个印刷页码依次为 6、9、10。
- **正文 B2-P102-L007 与附录 B2-P141-L004–006**　保留原表列值。在减焦一行下加“本表据说明书 PDF 第 15 页。减焦附件说明另提 34 mm 成像面，见第 11 页。两款附件分别从平场镜镜座边缘及减焦镜 M78×1 外螺纹起始边量至感光面。” [表行复查](../screening/candidate-checks.csv)中的 CAND-P141-L005 可从这里回看原页。保留 DAT-006 另述的 180SAW 接口，勿把本注并入另一机型的 55 mm 初装值。

## 另外两份文件

- 图 36 左侧见 [T07-C024 第 1 页](../../originals/research/F-d9d648398c5b.pdf#page=1)。[经销商托管本](https://agenaastro.com/downloads/manuals/meade-series-6000-apo-manual.pdf)的页首列 Meade 80、115、130 mm。图右是另一品牌的物镜端。两侧相似性不足以确认同批代工。
- 图 81 见 [T07-C017 第 1 页](../../originals/research/F-437b17d797bc.pdf#page=1)。[OHARA 原表](https://oharacorp.com/wp-content/uploads/2025/04/esfpl53.pdf)表头 S-FPL53，页脚 25-04。上端 d 行是 1.438750 与 94.93，e 行是 1.439854 与 94.49。图内能看到这两行，版本标志在裁切范围外，建议随出处附上。玻璃表不证明哪支成镜使用了该料。

## 怎样核对

2026-12-27 用 `python -B tools/check_manuals.py --pdf` 逐项核原件摘要，按 T07 图件像素左闭右开、上闭下开取框。三个 PDF 均按每点 2 像素渲染。只对图 81 截页顶 182 点。两侧各转灰度，以 Lanczos 缩到 128 × 96，求相关系数。逐文献对比其余非恒值页，单页文件留空。七项结果为 0.98373 至 0.99271，次高不超过 0.69634。最后按标题、图版和页脚人工对读。默认运行只核离线索引、规格表和关系，渲染另需 PyMuPDF 和 Pillow。

以上只定位所收版本。没有增补原图，没有申请使用许可，也未改二稿、试读合并表或验收状态。
