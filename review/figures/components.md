# 合成图里分别用了什么？

[19 个分项](components.csv) · [12 幅 JPEG 的三个版本](jpeg-versions.csv) · [图号与原件](plates.csv) · [原权利台账](rights.csv) · [复查程序](../../tools/check_components.py)

**FIG 补证 · 2026-12-27**　图号、原图版本和用图位置分别计数。这里核第 1、2 章相关的两份 Trusock 评测与一期会刊，另回查图 28、89 的复用。只摘录文献写明的要求。没有向权利人发信，没有放行任何用途。

## 先交回编辑的两处订正

- **图 10，B2-P012-L005。** 原图注让读者查看物镜端和前端压圈。[C014 第 2 页](../../originals/research/F-2cfa2e7f300f.pdf#page=2)是左侧镜筒，[第 5 页](../../originals/research/F-2cfa2e7f300f.pdf#page=5)是右侧拆下的调焦轮、轴与支架。第 3、4 页另有物镜端画面。若沿用当前选片，建议图注改为“图 10　左为 Trusock 评测的 ED80 镜筒，右为拆下的调焦机构。镜身来历见原评测第 6 页。” T07-F0010 的内容说明一并记勘。若另换物镜端图，须另核文件与使用范围。
- **图 13，B2-P013-L007。** T07-F0015 登记 C014 第 7–8 页。左侧月面在[第 9 页](../../originals/research/F-2cfa2e7f300f.pdf#page=9)，原注写 ED80 直焦和 Canon D60。右侧 M33 在[第 8 页](../../originals/research/F-2cfa2e7f300f.pdf#page=8)，Joe Bruessow、ED80 与 ST-8 均有明文。保留右图署名，左图摄影按原件另核。C014 文献索引原列第 2–6 页也不足以查这两幅。

上述建议随具体选片而定，不直接写入书稿或改动原图库。第 12 页正文引用信达 100 mm F6 镜身的判断在[第 6 页](../../originals/research/F-2cfa2e7f300f.pdf#page=6)有文字依据，图 10 右侧照片不能代替这项出处。

## 六个原标记怎样关联到九处用途

[C014 首页](../../originals/research/F-2cfa2e7f300f.pdf#page=1)与 [C018 首页](../../originals/research/F-541271cb8663.pdf#page=1)都写明复制或传播文章内容须事先取得出版方书面许可。原台账中有六个图号单列了这个要求。逐部件追查时还要看另三处用途。下表只计实际节选或用图，不把独立重排的数据表列入同一类。

|来源|原台账显式标记|另查的用途|
|---|---|---|
|C014，2004 年 2 月 ED80 评测|10、11、12、13|第 13 图右幅另有独立摄影署名。|
|C018，2004 年 4 月横评|02、07|封面与图 07 复用[第 2 页合影](../../originals/research/F-541271cb8663.pdf#page=2)。图 08 右侧来自[第 5 页](../../originals/research/F-541271cb8663.pdf#page=5)，图 89 左侧来自[第 11 页](../../originals/research/F-541271cb8663.pdf#page=11)。|

这九处有 14 个分项。图 02 左右各一栏，图 10、12、13 各为二、三、两幅。封面与图 07 使用同一文件，仍按不同用途列出。另五项也有各自的来源与待核内容。

- 图 01 的金额段与图 08 左半来自[会刊第 1 页](../../originals/research/F-2080579d81b4.pdf#page=1)。[第 2 页声明](../../originals/research/F-2080579d81b4.pdf#page=2)指向非营利天文团体按要求注明会刊、协会、期号和作者后转载文章。未确认本书主体及整页缩览适用。图 01 的 429 美元还要另加运费。
- 图 03 是四项报价重排，分别查 C018 第 3、5、6、7 页。图 28 的 Orion 行取 C014 第 6 页的镜身说明，其余各行有各自索引。两图另查数据、制图者及原稿编辑范围，不能因数据可核就放行原图。
- 图 89 右侧见 [J09](reading-sources.csv)，是评测所引厂方示例。左侧有八格 Ronchi 图的原页与右侧报告没有同一样品的对应关系。

## 如何复查图内位置

`components.csv` 的框以仓库档案图左上为原点，单位为像素，左、上界包含，右、下界不含。对照原评测的图像对象号按文件分别计数。整页以每点 2 像素渲染。共 11 个不同区域，另列封面复用。目视核对后以同一套框复算。

先解码成 RGB，再转灰度并用 Lanczos 缩放到 128×96，计算逐像素的皮尔逊相关系数。对照项取同一来源 PDF 内其他高度超过 90 像素的嵌入图像中相关最高者。整页对照项只取该文档的嵌图，不与其他整页排名。所选区域的系数为 0.99650 至 0.99971。框按画面边缘调过，分数只作同一文件中的定位辅助，不能证明逐像素一致、摄影署名或权利归属。

## 商品图须指定实际版本

对[先前两次取回均同一摘要的 12 件](fetch.csv)再次以原址取回，摘要仍相同。将对应稿内嵌图、归档 JPEG 与这次响应按相同尺寸和坐标对读。每组三个文件的字节、通道量化表和解码像素均有区别。网络与图库的内嵌 ICC 配置字节相同。没有据此认定是同一次上传或某一种压缩过程。

- 八位 RGB 各通道绝对差取全图平均。图库对网络为 0.1130 至 1.3489，二稿嵌图对网络为 0.1608 至 1.8896。最大单通道差另列。页面上的白底也计入分母。
- 量化表摘要按 JPEG 三个分量的实际表号展开，每分量取 64 个整数。图库与嵌图用 0、1、1，网络用 0、1、2。按分量顺序对三组整数的紧凑 JSON 数组取 SHA-256，避免只按表号判断不同。
- 图 51 虽同样返回 `Vary: Accept`，该次却与档案同字节。响应头不能解释其他 12 个文件的差异。

```sh
python -B tools/check_components.py
python -B tools/check_components.py --pdf
python -B tools/check_components.py --external PATH
```

第一条只用标准库。后两条需 PyMuPDF 和 Pillow。最后一条另需提供 12 个与 `fetch.csv` 摘要完全一致的旧响应，按 `49.jpg` 至 `66.jpg` 中实际列入的图号命名。程序不联网，不输出原图。更换渲染库可能改变抗锯齿和低位读数。差异须回到原文件查，不用后来出现的网页图覆盖旧摘要。

**English** · The two reviews with explicit publication notices appear at nine uses, including the cover and two composite panels. The right panel of figure 10 shows focuser hardware. The lunar image in figure 13 is on page 9 of C014. Twelve web files also differ from both archive and draft images. None of these comparisons grants publication rights.
