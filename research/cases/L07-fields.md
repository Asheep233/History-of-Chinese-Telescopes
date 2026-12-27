# 70SA 的原生采样和四幅发布图

[第 112 页](../../originals/draft-2.pdf#page=112) · [原图地址和摘要](../../review/independent/catalog-lock.md) · [135 个星点](L07-sky.csv) · [核算程序](../../tools/check_sky_scale.py) · [原生采样算例](../../review/calculations/addenda.md) · [L07 的时间线](L07-70sa.md)

**2026-12-27 · BASE-06、ED-03 待核。** 天虎网站上，两幅 QHY8L 星云照每像素约占 6.86 角秒，彗星照约占 13.73 角秒。按标称焦距和像元尺寸计算的 4.60 角秒，只适用于 350 mm、每个原生像元单独读出的情形。若将它直接用在彗星照上，算出的角距离会缩到实测值的约三分之一。这里比较图像比例，未评定镜头或传感器性能。

[2016 年振旺的另三幅成图](L07-379932.md)可与 J2 对读。两次 M8、M20 有 11 颗共同星，可直接核 55 个星间距离。

## 先认照片，再对时间

|文件与图说|发布尺寸|定标星和留验星|每像素角秒，合用全部星点|留验均方根偏差，像素|
|---|---:|---:|---:|---:|
|[J1，蠕洞，佳能 6D](http://www.sky-rover.com/showimg.asp?hqId=781)|5472 × 3648|48 + 24|3.839|0.845|
|[J2，BG4AHZ，M8 与 M20](http://www.sky-rover.com/showimg.asp?hqId=782)|2026 × 1344|13 + 6|6.862|0.759|
|J3，同页，IC 5146|2026 × 1344|21 + 10|6.862|0.504|
|J4，同页，彗星 C/2014 E2|1013 × 672|9 + 4|13.728|0.328|

- **J1** 的 [HIP 99546](L07-sky.csv) 落在横 3525、纵 1545 像素附近。它另名 [HD 192163、WR 136](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=HD+192163)，是[新月星云 NGC 6888 的中心星](https://www.chandra.harvard.edu/photo/2003/ngc6888/ngc6888_hand.html)。实测比例接近按 6.55 μm 推算的 3.86。能认出星区，不足以判定照片是否裁过、标称焦距是否精确，也不能用来校时。
- **J2 和 J3** 每像素覆盖约为标称值的 1.49 倍。J4 的横纵尺寸恰巧都减半，比例又约增至两倍。若只按 2016 行等比缩至 1344 行，3032 列应缩至约 2021 列，和发布的 2026 列并不吻合。这几张图所拍的天区不同。缺原始帧、读出设置、配准、裁切和导出记录，不能还原出唯一的处理流程。
- **7 月 27 日的牧夫帖须另算。** [296790 第 10 楼](https://bbs.imufu.cn/thread-296790-1-1.html#pid3593006)和[296802 首楼](https://bbs.imufu.cn/thread-296802-1-1.html#pid3593012)的附件号分别为 681224、681225，均标 `NGC6960.jpg`，页面所示上传时间为 11 时 31 分和 11 时 35 分。未核两份附件原图的字节。厂方称获作者许可的语境是前一帖。不能把帖中的“上一周”、第一批镜或许可移给 J2 至 J4。296802 第 5 楼的现场回忆也不替三张图逐张确定日期。

## 彗星给出的时间约束

J4 的彗头亮部在 $(526.1,144.5)$ 像素附近。以左上角第一个像素中心为 $(0,0)$。在距 $(523,146)$ 小于 18 像素的圆内，取 RGB 三通道均不小于 235、248、251 的像素，分别有 63、37、22 个。三次几何中心离上述点都不到 0.25 像素。这个点代表处理后的亮区，未被当作可精定位的彗核。

查 [JPL Horizons](https://ssd-api.jpl.nasa.gov/doc/horizons.html) 的 Jacques (C/2014 E2)，解算编号 54，地心，ICRF，读光行时修正后的天测赤经赤纬。先从[7 月 18 日至 8 月 1 日每三小时](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%27DES%3DC%2F2014%20E2%3B%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-07-18%27&STOP_TIME=%272014-08-01%27&STEP_SIZE=%273%20h%27&QUANTITIES=%271%2C3%2C20%27&REF_SYSTEM=%27ICRF%27&TIME_DIGITS=%27MINUTES%27&ANG_FORMAT=%27DEG%27&EXTRA_PREC=%27YES%27&CSV_FORMAT=%27YES%27&OBJ_DATA=%27YES%27)查找邻近时段，再取[7 月 29 日 18 至 23 时每十分钟](https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=%27DES%3DC%2F2014%20E2%3B%27&EPHEM_TYPE=%27OBSERVER%27&CENTER=%27500%40399%27&START_TIME=%272014-07-29%2018%3A00%27&STOP_TIME=%272014-07-29%2023%3A00%27&STEP_SIZE=%2710%20m%27&QUANTITIES=%271%2C3%2C20%27&REF_SYSTEM=%27ICRF%27&TIME_DIGITS=%27MINUTES%27&ANG_FORMAT=%27DEG%27&EXTRA_PREC=%27YES%27&CSV_FORMAT=%27YES%27&OBJ_DATA=%27YES%27)复核。以下是两次查询中的几个取样点，按 J4 同一切平面计算与亮区中心的距离。

|2014 年 7 月，UT|22 日 18 时|27 日 03 时|29 日 18 时|29 日 19 时 20 分|19 时 30 分|19 时 40 分|21 时|
|---|---:|---:|---:|---:|---:|---:|---:|
|平面距离，角秒|20495.9|8367.2|209.1|27.7|5.1|17.9|199.8|

最近的样点相当于北京时间 **7 月 30 日 03 时 30 分**。它与图中位置差约 0.37 像素。相邻十分钟的预报位置约差 23 角秒，一像素约当六分钟的运动。地心与观测地的视差、亮区偏移、叠加时是否对齐彗核、后期处理都会影响结果。只把它作为 **30 日凌晨附近** 的线索。它不提供观测地点、首末曝光时刻或相机时钟校正。若合成时曾挪动彗头，这项断代也不能成立。

## 第 158 页的相机手册要注明版本

[二稿定位 158.19 所链的 29 页本](https://www.manualsdir.com/manuals/627678/qhyccd-qhy8l.html?page=20)在第六章第 20 页写 `Active pixels`，对应 3032 × 2016。[封面](https://www.manualsdir.com/manuals/627678/qhyccd-qhy8l.html)写 QHY8L-C，所印 `1/4/13` 按原样保留。[经销商页](https://www.cyclopsoptics.com/camera/deep-sky/qhy8-l/)把同一组数字列作有效阵列，并另给约 23.4 × 15.6 mm。这里据像元尺寸乘出的 23.65 × 15.72 mm 应注明推算方法。

[ICX413AQ 资料第 1 页](https://www.riddle.ru/dl/ccd/sony/icx413aq.pdf#page=1)把 3040 × 2024、3032 × 2016 与 3000 × 2000 分列为有效、工作与推荐记录的像元数。经销商标了该芯片型号，本次未拆验样机。第 112 页可写“按手册列的 3032 × 2016 个工作像元推算”，避免同一个“有效”跨表移用。

[QHY 英文 V1.0](https://qhyccd.com/file/repository/PDF/QHY8L%20user%20manual.pdf#page=17)是另一种排版。PDF 第 17 页右栏（印页 32）说明彩色拍摄选 1 × 1、2 × 2 和 4 × 4 返回灰度。第 22 页（印页 42）的导星模式还会把 2 × 2 放回 1 × 1 的图幅。[中文 V1.0](https://www.qhyccd.com/file/repository/PDF/QHY8L%E4%BD%BF%E7%94%A8%E8%AF%B4%E6%98%8E%E4%B9%A6.pdf#page=3)的 PDF 第 3、4 页也有相应说明。不能把导星示例当成拍摄星云时的设置，更不能用英文 V1.0 的 PDF 第 20 页替换旧链接。

## 怎样复核星点

1. 以[已有记录的 J1 至 J4](../../review/independent/catalog-lock.md)为准。用亮星三角形的边长比找同形候选，再按旋转角、尺度及中心位置聚类，逐次缩小配对半径。初找用 [HYG 4.1](https://github.com/astronexus/HYG-Database/blob/main/hyg/README.md)，改用 ESA 1997 的 Hipparcos 主表从头匹配，四组 HIP 编号相同。两星表有共同来源。表中起点、光心和分组固定，程序从对应点重算，未做全天盲解。
2. 读 [NASA HEASARC 的主表说明](https://heasarc.gsfc.nasa.gov/W3Browse/star-catalog/hipparcos.html)与[数据](https://heasarc.gsfc.nasa.gov/FTP/heasarc/dbase/tdat_files/heasarc_hipparcos.tdat.gz)。按 HIP 号取 `ra_deg`、`dec_deg`，由 J1991.25 以 `pm_ra`、`pm_dec` 作线性自行改正至 J2014.57。前者已含赤纬余弦。沿东西和南北方向投到各自切平面，单位角秒。四个投影中心依次为 $(302.78°,37.48°)$、$(270.83°,-23.78°)$、$(327.04°,47.56°)$、$(76.29°,35.15°)$。忽略周年视差、差分大气折射和更高阶畸变。
3. 对 JPEG 转灰度。每处以表中整数像素为起点，取半宽为 $r=\operatorname{round}(6s)$ 的方框。四图的 $s$ 依次为 1.65、1.42、1.26、0.88 像素。用框内半径大于 $r-1$ 处的中位亮度作背景。在半径 $r$ 内用扣背景后的正值乘 $\exp[-\rho^2/(2(2.45s)^2)]$ 求光心。此法供定位，不做测光和星点宽度测量。
4. 令 $p=x+iy$ 为横向右、纵向下的像素，$q=E+iN$ 为切面坐标。最小二乘拟合 $q=ap+b$，取 $|a|$ 为全图平均比例。每图按 HIP 升序，留出第 2、5、8 等行，用其余点拟合，按二维距离报告留验偏差。匹配阶段已见过这些星，属于内部一致性检查。再用所有星点重算表内尺度和彗星位置。小数保留至复算所需位数，不代表实测精度。

## 复现与输入版本

另取[哈佛 VizieR 的 I/239 原表](https://vizier.cfa.harvard.edu/ftp/cats/I/239/hip_main.dat)，按[字段说明](https://vizier.cfa.harvard.edu/ftp/cats/i/239/ReadMe)读第 9–14 位的 HIP，再核第 52–63、65–76、88–95 和 97–104 位。135 颗星的两项坐标和两项自行与 HEASARC 表逐值相符。这是同一星表的两个存放版本。原表 53,316,318 字节，SHA-256 为 `58ceabb104d647160d9437ce6e513a02a036bb4ad9f8879a5a22fd52943616e0`。

在仓库根目录执行。首行只用标准库与仓内表。次行参数可分别使用，文件夹按本地保存位置替换。核 JPEG 需 Pillow，核手册需 PyMuPDF。星历响应包含请求时刻，核对实际坐标值。全程不联网，不复制原图。

```sh
python -B tools/check_sky_scale.py
python -B tools/check_sky_scale.py --gallery images --hip heahip.gz --horizons jpl.txt JPLhi.txt --manuals reference
```

|本地命名|文件说明|本次 SHA-256|
|---|---|---|
|heahip.gz|118,218 条，HEASARC 原压缩表|`e0e1e94344ada0010a1843c03cd4fc0e5276d28c5e2770bd86b7361ecc0fe10d`|
|jpl.txt|三小时查询|`49090633d441198ad460045aee953869d6d6e7dc2de75636298b5338db85f23b`|
|JPLhi.txt|十分钟查询|`4bbc92bafffed828b4312293293176bb8e93f45a8a934df18335f4b23f991e9f`|
|Q8src.pdf|ICX413AQ 数据单|`d1466631a4c85da5e38b0e7f5323da5ef57914a09d79fabc372c586bca078611`|
|Q8en.pdf|厂方英文 V1.0，22 页|`7a2faa0d27cdedc8f39449a627b130c3200091f6af6ddd100d79b659d0b27d74`|
|Q8te.pdf|[经销商的英文 V1.0](https://www.teleskop-express.de/shop/Bilder/shop/Astrolumina/alccd8l/QHY8L-user-manual.pdf)，22 页文字及 72 dpi 渲染相同|`b20f05bea9bd456f8e72dbab347bdbe88dc1dec0276e2637f924703769944c41`|
|Q8zh.pdf|厂方中文 V1.0，4 页|`084527cd25916939c7d788eca65c88b116a8c3517c85e3d9a0f5f6968141f6f5`|

**English** · We measured the plate scales of four published JPEGs. A split check uses 44 of 135 matches. The comet is consistent with the early hours of July 30 in China, conditional on its position relative to the stars being preserved. The July 27 forum attachments are labelled NGC 6960. No raw-camera settings, exposure timestamp, comparative image quality or publication rights are established.
