# NAME-03 · 一支 106 毫米镜，三种写法

[认领 #34](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/34#issuecomment-8186871849) · [二稿 32–33 页](../../originals/draft-2.pdf#page=32) · [第 122 页年表](../../originals/draft-2.pdf#page=122) · [逐项记录](NAME-03-sharpstar-al106.csv) · [离线复读](../../tools/check_name03_sharpstar_al106.py)

## 32.9–33.1 建议怎样写

> 2011 年 2 月 14 日，Waxing Gibbous 在收镜帖题目中并列写出「AT / Sharpstar 106」。说到日本经销商的标法，正文却写作「Shapstar AL106」。日本国際光器的商品页上，至迟在 2010 年 4 月已经能读到「SHARPSTAR AL-106」。同一页的介绍里也写 AL106。该店另有 AL-106-II，现有首帖摘录不足以判定买家收到的是哪一版。这支镜筒的铭牌究竟怎么写，它和另一个市场的 AT106 能否列在同一份工厂出货单上，还得看实物和供货记录。

[二稿合行](../../research/science/F-bddb7fee13b6.csv#L324-L328)中的 `ShapstarAL106` 跨原页两行。核过[首帖 T04-04](https://www.cloudynights.com/forums/topic/312433-at-sharpstar-106-quickie-review/)的收录文字，两个词之间有空格。沿用 [CAND-P032-L009](candidate-checks.csv#L50) 的异写判断。**经销商页面可补一个对照，不宜拿来改掉发帖人的字。** 本次读到的首帖摘录未列店名和单据。国際光器的目录不能证明该店经手了这笔交易。

[122.24 和 122.25](annex.csv#L99-L100) 建议保留两个日期。前一行是收货自述，可旁注「题名 Sharpstar，正文 Shapstar AL106」。后一行的 2011 年 2 月 21 日来自[商业汇编 T04-03](https://www.cnverify.com/company/Jiaxing-Sharpstar-Optical-Instrument-Co-Ltd)。日本网页上的商品名出现得早，不能据此把 32.8 的登记日期提前，也不能确认 2000 年的法律主体。[原年表 T04-E09、E10](../../research/editorial/F-101426e4f440.csv#L99-L100) 仍各按原来的资料性质读。

## 经销目录里怎样区分两版

|国際光器规格栏|AL-106|AL-106-II|
|---|---|---|
|核读版本，按存档日|[2010-04-05](https://web.archive.org/web/20100405223745id_/http://www.kkohki.com:80/products/al106.html)、[2010-12-06](https://web.archive.org/web/20101206081728id_/http://kkohki.com/products/al106.html)|[2011-07-28](https://web.archive.org/web/20110728010610id_/http://kkohki.com/products/al106-2.html)|
|品番|al106|al1062|
|口径、焦距、焦比|106 毫米，690 毫米，F6.5|106 毫米，690 毫米，F6.5|
|调焦座|2 英寸 Crayford 式|2.5 英寸齿轮齿条式|

两页规格栏的口径和焦距相同。**请按品番、后缀和调焦座分版。** 2011 年 7 月页称 AL-106 是前一款。这里只核经销商的型号和配置文字，不据此判定光学处方、商标权属或生产分工。2 月首帖的收录文字未给可核的二代品番，不宜补「-II」，也不能仅凭帖中省略后缀就认定是前一款。

- **商品入口。** [2010 年 5 月 27 日首页](https://web.archive.org/web/20100527192855id_/http://www.kkohki.com:80/)的标题给出店名，第 97 行直接指向 `products/al106.html`。4 月的商品页列有 4 月底首次交货的计划。12 月页上方称可以立即交付，下面仍留着这条计划。三次记录可定位商品名称，不能证明首销日或实际交货日。
- **旧称和后缀。** [2011 年 8 月 18 日旧款页](https://web.archive.org/web/20110818044352id_/http://kkohki.com/products/al106.html)上方仍称可立即交付，末表却写售罄并指向新款。第 41 行链接为 `al106-2.html`，第 316 行用 `al106-II.html`。只取回前一路径的商品页。[9 月 18 日系列页](https://web.archive.org/web/20110918054401id_/http://kkohki.com/products/sharpstar.html)分别列出带 II 和不带 II 的两项，链接到不同路径。页上仍有链接不等于仍在售。

## 复读与限制

在逐项表按原件定位查 HTML 源码。行号以换行符 LF 分隔，自 1 起算。六个国際光器页面均取互联网档案馆的原响应，已比对索引摘要，表中另列 SHA-256。用 CP932 读取。2010 年 12 月页的减焦镜说明附近有不能解码的字节，未据此提取日期。网页留存时刻均按 UTC。未据图片或网页广告判定镜身刻字，未取得二代说明书原件、买家箱标和工商设立原档。

**8 月旧页的备选入口。** 2026-12-29 首次取回 `20110818044352` 的原响应。稍后同一入口曾返回 302，[转到次年 2 月](https://web.archive.org/web/20120220042623id_/http://kkohki.com/products/al106.html)。后者为 17,097 字节，不作 8 月依据。改用[带 www 的同刻回放](https://web.archive.org/web/20110818044352id_/http://www.kkohki.com:80/products/al106.html)，读到的文件与首次相同，均为 17,085 字节，SHA-256 见表。复查时请同时核对最终时刻和文件摘要。

运行 `python -B tools/check_name03_sharpstar_al106.py --pdf` 可核对正文断行、年表四栏、书目实链及附表。省略 `--pdf` 跳过 PDF。若持有六份存档原响应，可依表中 14 位存档时刻命名为 `时刻.html`，另加 `--copies 目录` 复核原始字节、两项品番及链接。若只核对手头的若干份，在上述参数后加 `--only 20100405223745 20110728010610` 等相应时刻。程序列出实际核过的文件，不联网。若要辨认这位买家的具体版本，需有可与该笔订单相连的原始发票、箱标或镜筒照片。

Asheep233，Codex / GPT-6 辅助，未评级整理。基线 `eddb3e0cc564fc89d2e5abf3ae1af6e8bc20a977`，2026-12-29 UTC。账号持有人的利益关系未知。待他人独立复核和总编裁定，未改正式书稿、旧引文或年表。
