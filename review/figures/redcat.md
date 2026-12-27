# 图 102 的两支镜，图 27 的两层网页

[二稿第 106 页](../../originals/draft-2.pdf#page=106) · [二稿第 38 页](../../originals/draft-2.pdf#page=38) · [分幅定位和原网址](panels.csv) · [图源索引](rights.csv) · [图权待核](permissions.md) · [本地逐图查看](atlas.md)

**ED-03 备料 · 2026-12-27**　两幅都可以把“照片在哪里出现”和“照片拍的是什么”分别查清。建议图 102 只留左幅，图 27 优先考虑整幅撤下。下面的备选都要另核许可和版式。原图录、图源、独立意见和书稿未改。

## 图 102　右边物镜的压圈写了什么

[旧图 80](../../originals/images/F-9f21d1551735.jpg)与二稿第 106 页的图片对象 1443 字节一致。先前误写的 1088 是第 166 页的署名链接对象，只指向左幅所据的评测。见[分幅和链接核查](credit-proof.md)。右侧压圈上沿是 RedCat 71 Petzval APO，下沿为 William Optics，右侧标焦距 350 mm、F4.9。左侧镜筒上可见 SQA130。两侧用图如下。

|版位|原页和图件|回看结果|
|---|---|---|
|102 左 · E/62|Trevor Jones，[SQA130 评测](https://astrobackyard.com/askar-sqa130-review/)，2026-06-29，[现场照](https://astrobackyard.com/wp-content/uploads/2026/06/askar-sqa130-telescope.jpg)|评测所列 130 mm、624 mm、F4.8 与这支镜相应。相机和接驳长度回查评测文字。|
|102 右 · P/RC71|同一作者，[RedCat 71 评测](https://astrobackyard.com/william-optics-redcat-71/)，2021-11-16，2025-02-24 更新，[文内照片](https://astrobackyard.com/wp-content/uploads/2021/11/cat71-review.jpg)|文中所列 71 mm、350 mm、F4.9 与压圈相符。[厂方参数](https://williamoptics.com/products/redcat-71)供查型号，后续版本与照片所示附件仍须分清。|

取右半部像素框 `[700,38,1392,400)`，按[同一比对程序](../../tools/check_panels.py)缩放候选。页面预览图和第 101 图的近似型号都可能引错，故列出对照。

|固定右幅，另取候选|灰度相关|每通道平均绝对差，满量程 255|
|---|---:|---:|
|正文 `cat71-review.jpg`，688 × 360|0.99977|1.553|
|同一页 `og:image` 的 [1200 × 628 预览图](https://astrobackyard.com/wp-content/uploads/2021/11/william-optics-redcat71-review.jpg)|−0.22739|63.574|
|图 101 中，RedCat 51|0.24696|68.455|
|图 102 左，SQA130|0.06840|73.860|

- **图注 B2-P106-L002**　若只保留左幅，建议写“Trevor Jones 架设 Askar SQA130。该次评测采用 APS-C 画幅的 ASI2600MC Air。”若为说明错配而保留两幅，须明确右图是另一篇评测中的 William Optics RedCat 71。
- **署名 B2-P166-L002**　左幅随 E/62，右幅须另列 P/RC71。即使作者相同，也要分列文章、图件和许可范围。P/RC71 是本次补证键，不占二稿的 E 号。若撤右幅，不将补证键排进左幅署名。
- **正文 B2-P105-L007、B2-P106-L005**　保留 SQA130 的 624 mm 算例，约 56 mm 只随 Jones 所用的一套接驳。VIS-164 所审是主传感器和画幅，SC-105 限定实测配置。两项都不能给右侧物镜定名。图 103、104 仍分别回 E/62 查。

## 图 27　商品页的哪一部分用了河畔三镜照片

[旧图 44](../../originals/images/F-94e4ea79c3fd.jpg)左幅与 [E/68 页面](https://explorescientific.com/collections/ed-triplet-fcd1-series)的 [Sidara 河畔图](https://explorescientific.com/cdn/shop/files/sidara-lineup-river.jpg?v=1791841405&width=1000)吻合。查页头 Telescopes 菜单。该图片位于 `nav`，外层链接指向 [Sidara 系列](https://explorescientific.com/collections/sidara-series-telescopes)，图片说明也指向这个系列。不能用商品页标题给菜单照片中的三支镜定型号。

左幅取框 `[68,0,624,370)`，与 1000 × 667 响应的灰度相关为 0.99819，平均差 4.801。与未指宽度的 2400 × 1600 响应同框比得 0.99819、4.853。仅据二者不能指认当时选用的下载尺寸。图右仍可查 [Jones 的 ED102 CF 评测](https://astrobackyard.com/explore-scientific-ed102/)。

- **正文 B2-P038-L006、B2-P038-L008**　原段讨论 2008 年 Davis 所说的 127EDT，后段区分提案、亚洲型号和后来量产版。撤两幅后仍可连读。两图均不支持辨认当年样机或供应关系。
- **图注 B2-P038-L007、署名 B2-P163-L017**　若另作系列对照，可写“左为 Explore Scientific 网站导航中的 Sidara 系列宣传照，右为 Trevor Jones 的 ED102 CF 架设照。”按两个出处分别查权。如只留右幅，删去左侧图说及其署名。

## 复核快照

```sh
python -B tools/check_panels.py
python -B tools/check_panels.py --external PATH --controls --article PATH/102-2.html --menu PATH/27-1.html
```

`PATH` 的图片名见[分幅复算](panels.md)。`--controls` 另取 `102-og.img`（同页预览图）和 `27-wide.img`（[未指宽度的响应](https://explorescientific.com/cdn/shop/files/sidara-lineup-river.jpg?v=1791841405)）。可选参数 `--article` 和 `--menu` 各读一份未改写的原响应。核网页摘要、原图链接与所在位置，网页如已变更须另存新版本。照片和网页不在此增发。

|材料|本次响应 SHA-256|
|---|---|
|P/RC71 文章|`f79ca54234f9dd6d3969c3e9ad240b299a86aab18b24e4f3d611e1c151b06edb`|
|同页预览图|`1cce89feaa5bede6586f100ac3f51ef5efcd9a5cfb9e44aeb3953bfd93be63d9`|
|Sidara 未指宽度|`d30189558b0e3a019459acd7dd2762fa0dd77d2a14e4cc6e906d8e496324cb9b`|
|E/68 商品页|`8ab4fba8c1c3a7ed5a21331d6e864b5fa7b4266bda1d4658403785288f99fba7`|

检索由压圈文字和原页各处图片说明起步。两处补证修正了先前只查 SQA130 文章和 FCD1 商品正文的范围。旧图录中“整机与物镜”的记载只作追溯。以上由提交者复核，待独立复看。
