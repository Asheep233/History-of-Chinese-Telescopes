# 十处图表的读数校样

按[二稿](../../originals/draft-2.pdf)页序对读，先看图所用的数字和基准，再定版式。[原图处理表](charts.csv)和[权限表](rights.csv)保留原状。这组图没有替换原件，也没有取得编辑或出版放行。图 87、90 沿用[同一张校样](../../tools/check_addenda.py)，图 107 沿用[片数图](../../tools/check_catalog_proofs.py)。其余七幅与两个附例由[代码](../../tools/plot_proofs.py)依下表重新排绘，无需取用商品照片、站点截图或字体文件。

在仓库根目录执行。第二条在仓库外**新建**目录。把整个目录交给审读人，打开 `index.html`。浏览器打印时按图分页，SVG 中的文字可直接选取。只须 Python 标准库。

```sh
python -B -X utf8 tools/check_plot_proofs.py
python -B -X utf8 tools/check_plot_proofs.py --out ../refractor-diagrams
```

## 配着哪段话看

|图与页|图中保留的量|如采用此排法，须同步核对|
|---|---|---|
|30 · 40|[E/40–43](short-tubes.csv)依次为 420、560、714、770 mm，横条从零起。各数还可由标称口径乘焦比得到|[OPT-001](../calculations/addenda.md)原说“表中”。改图时可用“图 30　天虎 70ED、80ED、102ED 和 110ED 的标称原焦距依次为 420、560、714、770 毫米。”|
|32 · 41|[P1-WO110 和 E/43](short-tubes.csv)明列 655、770 mm。10 mm 目镜给出两项倍率。另按直线投影取 27 mm 光阑，视场直径为 `2 atan(13.5/f)`，f 以毫米计|保留原焦限定。光阑和目镜是两道独立算例。焦距之差不能当作镜筒端面到焦面距离之差。|
|37 · 44|依图录次序列 E/75、72、76、77。前两款见[配置表](../../research/cases/H02-115.csv)，第三行是[连座物镜](../../research/cases/H02-TS.md)。[Altair 规格段](https://www.altairastro.com/altair-wave-series-115-f7-ed-triplet-apo-453-p)列 805 mm、SFPL-53 和检测报告。这里保留网页拼法，未核熔单和随具体实物交付的文件。|表首栏合列型号与焦距，右两栏分别列物镜说法、配置或销售方式。与 [TSP-001、002](../screening/TS-115.csv)联读。勿把 TS 另售页的两种数字折成同一个值，也勿据此推测早年改版日期。|
|84 · 77|[离焦算例](../calculations/defocus.md)画直径，不画光强。几何直径取 `50/N` 微米，圆孔正焦第一暗环直径取 `2.44 × 0.55 × N` 微米。|若用此图，建议改题“图 84　焦面相差 50 微米时的几何离焦直径，与 550 纳米光在正焦处的第一暗环直径。两列共用同一比例尺。”去掉旧题“几何光锥示意”。|
|87、90 · 85、87|[四个零点与七项比值](../calculations/addenda.md)沿用原校样。四台镜各自以 635 nm 为零。|图 87 与 88 同核，原零字移回网格中心。图 90 未列的两项留空或写未列，交代处理模式变化。|
|96 · 101|[画幅与名义圆](readings.md)每毫米六个绘图单位，半径减半对角线得 0.867 和 0 mm。虚、实圆的含义沿用图内标示。|分两栏各自居中。建议将“四角相切”写作“55 毫米圆通过名义 44×33 毫米画幅的四个角点”，以免把角点落在圆上理解成圆与矩形边相切。|
|98 · 103|保留外接与一体式两种功能关系。附例据[手册第 9、12 页](manuals.md)，按每毫米六个绘图单位画 98 与 90 mm。|主图框宽不表示尺寸。附例只讲 Esprit 150 ED 的两种外接附件，核第 105 页 SC-104。前后群固定、调焦管带动相机是示意机构，不外推到所有镜型。|
|106 · 108|沿中心截线，横坐标 x 取毫米，纵坐标取微米。斜线为 `1000 x tan(0.05°)`，端差约 31.416 微米。虚线为举例的 `x²/25`，点线为零。|对照 [SC-111、113、114](../decisions/science-changes.csv)。实测宜在每个焦位从同帧读各区。附例取[九区第一组](../calculations/focus-map.md)，中行跨 30 mm、相差 20 微米，与主图跨 36 mm 的单一斜面分开。|
|107 · 113|[厂方参数与图示](../independent/catalog-result.md)只给 90SAP 总片数和 110SAW 前后两群的片数。|核 GRP-004 至 007，勿将功能群数写成光学组数。|

[检查程序](../../tools/check_plot_proofs.py)逐项核图号、原页和本地入口，按成图核条长、光阑反算、货号、直径、同心余量、量距起点、端差、曲线顶点和九区符号。图 87、90、107 的原检查仍单独运行。程序无法确认商品页是否更新、图件使用许可或编辑是否采纳。候选图注未混入[已登记的试读改句](../decisions/regression.md)。

**English** · Eleven editable SVG sheets cover ten figure positions and two extra examples. Figures 87 and 90 share a sheet. The offline index keeps source keys, assumptions and proposed caption changes together. These are reading proofs pending editorial and rights review.
