# 编辑核图时先找谁，带哪几个图号？

[按查证对象列出分项](permissions.csv) · [54 条查验依据](permission-sources.csv) · [四图的 OHARA 资料与两版权利标记](metadata.md) · [逐图权利台账](rights.csv) · [图 47、48 与 TS 另存的两张参考照](ts70.md) · [撤图时要连读的正文](alternatives.md) · [离线核对](../../tools/check_permissions.py)

**截至 2026-12-27，未确认任何一处获得本次出版许可。** 本页说明联系哪一方、要核哪一件以及现有文字能证明到哪里。未联系权利人，未判断任何法定例外是否适用。公开可读、存有原图、标了摄影者或站方许可某种用途，都不能单独回答本书这一版能否刊用。

## 从一张图到一组待查材料

封面和 78 个图号共 79 处，细分为 135 项。按当前可追查的渠道分成 26 组，分组用来备料，不代表已查定 26 名权利人。一个分项可能还需多方同意。图表另见 [31 幅重绘图](charts.md)。两部分并起来是第二稿全部 110 处。

|回查入口|项数|计数办法|
|---|---:|---|
|[会刊和评测](components.csv)|16|保留封面与内文两次使用。图 03、28 是数据重排，图 89 右侧厂方示例归到网页分幅。|
|[手册和玻璃表](manuals.csv)|7|按所取 PDF 页计，图 36 左侧说明书首页与右侧商品照分开。|
|[合成图的其余分幅](panels.csv)|81|按原稿拼入的各幅计，已有的摄影拼图按一项计。[图 14 两幅](company-seven.md)已核网页图件，出版许可仍待查。[图 27 左与图 102 右](redcat.md)须分别核导航图与另一篇评测。|
|[其他整幅](rights.csv)|31|图 19、41–68、78、108。图 19 是专利附图整页，另外保留媒体、论坛、厂商、评测等原来源。|

在仓库根目录执行 `python -B tools/check_permissions.py --show CNR` 即可查到这组的 PDF 页、版位、原文件编号、出处和待核事项。把 `CNR` 换成表中其他分组即可。用 `M33` 单查 Joe Bruessow。CNR 与 M33 共 14 项、9 处使用，均须核[两篇评测首页的出版方书面要求](components.md)。不能只按台账中原先的六个图号处理。

### 最容易寄错对象的四例

- **图 77**　左和中出自[全球站](https://www.skywatcher.com/about/)，右侧出自[美国站](https://www.skywatcherusa.com/pages/about-us)。[全球站声明](https://skywatcher.com/LegalAndPrivacyNotices/)涉及第三方获许可内容，下载限个人非商业使用。两个站和手册分成 SWG、SWU、SWM。图 93、97 用的 PDF 即使存放在经销商域名下，也按封面出版标记另查。
- **图 78**　最初直取报道遇到 403。本轮可在[2005 年 4 月 7 日的原报道](https://skyandtelescope.org/astronomy-news/celestron-sold-again/)核对 Dennis Di Cicco 的文章署名和 Rick Fienberg 的摄影署名。配图指向加州托兰斯。照片标有 S&T，依[刊方指引](https://skyandtelescope.org/using-sky-telescope-content-faq/)先找刊方核实。已补到[指引存档](https://web.archive.org/web/20261002225625id_/https://skyandtelescope.org/using-sky-telescope-content-faq/)。建议署“Rick Fienberg / Sky & Telescope”，以最终确认的指定署名为准。
- **图 89**　左半是 Trusock 横评整页。右半为 [Jones 评测](https://astrobackyard.com/askar-sqa130-review/)转引的厂方报告示例。后者单列 ASK，不能只找网页作者。图 103 的界面截图与图 104、105 的天体照片也须分别说明内容。[Jones 的 18 处用图](astrobackyard.md)中，图 104 右有两幅星区相合的相册作品，其中一幅明确写了其他设备。
- **图 38、39、101**　[Altair 第 1.3 条](https://www.altairastro.com/terms)和 [William Optics 的 General Conditions](https://williamoptics.com/pages/policies)提到复制所需的书面同意。逐幅看来源。前两图的右侧来自 [Astronomics](https://astronomics.com/pages/fine-print)，图 101 左和中来自 [Jones 评测](https://astrobackyard.com/william-optics-redcat-51/)。一家的回复不能直接填满三栏。

## 三处档案旁证

1. **图 19。** T07-F0084 与[CN2658763Y 第 7 页](../../originals/research/F-9fd91d3b1366.pdf#page=7)整页取灰度缩略样本相关 0.99884。逐页对比其余六页，最高 0.17567。图 2 为侧剖视图，三幅只示两种观测角度，配合[第 4 页说明](../../originals/research/F-9fd91d3b1366.pdf#page=4)和 B2-P029-L004、005 的 SC-010、011 读。档案图和 PDF 嵌图按解码 RGB 一致核，不能互换字节摘要。
2. **图 47、48。** [牧夫目录帖首楼](https://bbs.imufu.cn/thread-134782-1-1.html)列白管和碳纤的 70ED f/6、80ED f/7。2010 年 5 月 17 日[第 6 楼](https://bbs.imufu.cn/thread-134782-1-1.html#pid1544708)的附件号 243626、243627 分别标作 `70ED碳纤.gif`、`80白珠光.gif`。两个访客缩略链接本次均返回 404。名称按页面标签核，另将 [T07 所记直链](fetch.csv)与存档比对。两幅 GIF 各为 400 × 270、单帧，不能用缩略图访问状态替代原件核查，也不能靠附件名独证焦比。
3. **图 108。** B09 的 T07-F0083 是 768 × 1851 的单帧 WebP。海报下缘写服务号“SKYROVER天虎”。[厂方联系页](http://www.sky-rover.com/shownew1.asp?id=760)列有这个微信账号。这里读到的是 HTTP 响应，未用 HTTPS 核实站点身份。账号一致为追查首发提供线索。仍缺同版发布记录、发布日期、海报设计与素材授权。[五幅侧视图](180SAW.md)能帮助辨认海报和[后续型号资料](../../research/cases/SR-180.md)的接法，未核成同一发布版本。

## 图 99 谁拍了哪一幅

[原评测](https://www.scopeviews.co.uk/TakFSQ-85.htm)与[2023 年存档](https://web.archive.org/web/20231206171130id_/http://scopeviews.co.uk/TakFSQ-85.htm)均在开篇感谢 Richard Lynch 提供部分图像，未逐张指明。两幅照片分别核作者、提供者与能决定书用范围的一方。图 99 和[其余 16 个图号](scopeviews.md)共 31 处，回到 [28 个输入文件](scopeviews.csv)核版位。评测网站、摄影者和器材所有人可能不同。

## 图 78 实际要核哪张照片

**第 62 页用的是 640 × 480 全幅。** [二稿第 62 页](../../originals/draft-2.pdf#page=62)的图注把摄影者、刊物和刊期分列。查图时应带上[档案 T07-F0087](../../originals/images/F-7de2d19ec2a6.jpg)的身份和链接，避免只描述网页的小图。申请时列明原文和具体照片、使用方式、媒介和发行范围、读者与销售方式。若打算调整画面或题注，另列拟改内容。未向任何一方发信。

|依据|可以复核的区别|
|---|---|
|[2015 年页面](https://web.archive.org/web/20150912043650id_/http://www.skyandtelescope.com/astronomy-news/celestron-sold-again/)、[2024 年页面](https://web.archive.org/web/20240615023026id_/https://skyandtelescope.org/astronomy-news/celestron-sold-again/)、[现址](https://skyandtelescope.org/astronomy-news/celestron-sold-again/)|三版都把文署给 Dennis Di Cicco，配图署名为 S&T 和 Rick Fienberg。旧站用外层链接指向大图，后两版在同一图片标签的 `url_large` 字段给出大图。现址 HTML 沿用[图源校样第 59 项](credit-sources.csv#L60)的成功取回件，另一次访问为 403。|
|[小图现址](https://skyandtelescope.org/wp-content/uploads/celestron_bldg_m.jpg)与 [2015 年 9 月存档](https://web.archive.org/web/20150910081418id_/http://www.skyandtelescope.com/wp-content/uploads/celestron_bldg_m.jpg)|两份均为 17,176 字节，225 × 175，彼此相同。按画面看是局部。|
|[大图现址](https://skyandtelescope.org/wp-content/uploads/celestron_bldg_l.jpg)与 [2015 年 10 月存档](https://web.archive.org/web/20151015154730id_/http://www.skyandtelescope.com/wp-content/uploads/celestron_bldg_l.jpg)|两份均为 53,417 字节，与档案及[二稿嵌图](plates.csv)逐字节相同。不能由这两次存档推断 2005 年初刊时的文件编码。|
|[刊方图片说明](https://web.archive.org/web/20261002225625id_/https://skyandtelescope.org/using-sky-telescope-content-faq/#images)与[申请栏目](https://web.archive.org/web/20261002225625id_/https://skyandtelescope.org/using-sky-telescope-content-faq/#request)|按 2026 年 10 月 2 日存档，署有 S&T 的图片先向刊方查证。文章摘引、特定对外发布材料有各自条件。未找到适用于本书这张建筑照片的放行凭证。|

**小图怎样对到大图。** 以大图左上为原点，候选框取横向 [176, 600)、纵向 [93, 423)，覆盖约 45.55% 面积。这个框是估读后调四条边、按灰度相关找出的局部解。把大图转灰度后用 Lanczos 缩到小图尺寸。全幅直接缩放，相关系数 0.14721，平均绝对差 46.05 灰阶。只取候选框时，相关系数 0.99235，均差 4.81。每次只把一条边前移或后移一像素，八次相关系数均小于 0.985。只用来辨认取景，无法还原刊方每一道处理。

**再查排版裁切。** 即使嵌图字节相同，页面也可能另有裁切。按 PDF 图像变换的逆矩阵把该图框渲染到 640 × 480，分别比较整幅及四边。四个核查条带取左 126 列、右 30 列、上 70 行、下 50 行，都在上述小图取景之外。五处与归档大图对应区域的灰度相关系数均超过 0.999。若后续排版换文件、裁图或遮挡，须再核画面和相应授权范围。

## 供逐件核对

把实际拟印文件的摘要、图号、分幅、来源和预期署名放在一起。说明打算用在封面还是内文，是否截取、拼排或翻译图说，以及语种、媒介、地区、印数或传播范围。分别记载许可方、权限依据、准许范围、有效期和限制。未确定事项留待编辑，不以假设补齐。书面凭证在获准范围内留档，公开记录可只给凭证号及适用范围。没有适用依据时查 [逐图备选](uses.csv)和[相关段落](dependencies.csv)。

离线检查核对 135 项各归一处，原台账的许可凭证字段仍为空。若新增凭证，须回到具体版位复核和更新状态。可选 `--archive` 用 PyMuPDF 和 Pillow 重读存档、图面与专利页。`--web 目录` 另需 Pillow。按 `依据号.html` 和 `依据号.jpg` 读取 37 个网页和 8 份配图，核摘要、页面文字、链接字段和取景。文件名如 `ALT-1.html`、`SNT-5.jpg`。加 `--panels 分幅目录` 另查 [18 个评测分幅和四个相册预览](astrobackyard.md)。同一动态网页的不同响应可能有不同摘要。9 条档案引用包含同一篇 C014 的两个不同查证对象。程序不联网，不向外发送任何材料。
