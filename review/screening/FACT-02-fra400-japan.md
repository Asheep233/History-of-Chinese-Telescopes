# FRA400 在日本何时开售

[认领](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/32#issuecomment-8187287123) · FACT-02 · [逐项记录](FACT-02-fra400-japan.csv) · [核对程序](../../tools/check_fact02_fra400_japan.py)

第 61 页第 5 段把正式发售日留空。现在可以补进日本一家店的开售日。更早的日文开箱记述来自个人进口，两条时间线可以同时成立。

## 可用文字

沿用 [DAT-001](history-updates.csv#L11) 对 4 月介绍、次日答价和 6 月回引的处理。第 61 页规格句后，末句可换成以下三句。

> 2020 年 8 月，已有日文博客记下从海外订购 FRA400 的开箱经过。10 月 6 日，日本店铺シュミット已接受预订，9 日宣布开售。这些记录不足以确定日本全国首售日或全球何时首售，首笔成交也未查明。

如需把日本渠道集中写在第 66 页，可只在 66.6 的 61EDPH II 句后补一句，61.5 仍用 DAT-001，避免重复。

> 这年 10 月，Sightron Japan 又公布了 Askar FRA400 的日本开售日。日本店铺シュミット在 6 日接受预订，9 日宣布包括 FRA400 在内的三款镜筒开售。

## 日期分别能证明什么

- **4 月和 6 月。** [4 月 14 日英文介绍](https://www.cloudynights.com/forums/topic/702184-new-askar-fra40056-quintuplet-super-apo-astrograph/)、[次日第 4 帖答价](https://www.cloudynights.com/forums/topic/702184-new-askar-fra40056-quintuplet-super-apo-astrograph/?comment=10220567&do=findComment&hl=%2Baskar)和 [6 月 5 日讨论](https://www.cloudynights.com/forums/topic/711071-askar-quintuplet-astrograph-b-any-good/)沿用既有核读。153.4 和 153.12 是同一主题的两个入口。124.23（T04-E14）只记答价。124.24（T04-E15）虽列 Sightron Japan，[8 月 7 日那条](https://www.creators-station.jp/news/20200820-7)的型号是 **Sharpstar 61EDPH II**。
- **个人进口。** 《星撮り日記》作者 nabe 的[开箱记](https://starphotographing.blog.fc2.com/blog-entry-113.html)标明 8 月 9 日发表，10 日修改。作者称在 Ali 下单，15 天到货。该页不能证明日本境内当时已有或没有经销商。[8 月 12 日同一作者的试拍文](https://starphotographing.blog.fc2.com/blog-entry-115.html)回顾近日到货，又提到购入两天后便能测试。两个间隔起点未必相同，不倒推下单或签收日期，也不把试拍当作全球首评。
- **店铺预订和开售。** Sightron Japan 在 [10 月 6 日公告](https://prtimes.jp/main/html/rd/p/000000027.000007828.html)中列出三款镜筒和三种附件，定于 9 日开售。其中 FRA400 标称 72/400、F5.6、五片含两片 ED，与原款[产品页](https://www.sharpstar-optics.com/Products_1/34.html)相合，型号沿用 [#64 的区分](https://github.com/Asheep233/History-of-Chinese-Telescopes/blob/571a324af0535ea8f56ce507fe752250514eabdb/review/screening/NAME-03-fra400.md)。シュミット[同日文章](https://syumittoblog.blog.fc2.com/blog-entry-1793.html)写明正接受预订。[9 日文章](https://syumittoblog.blog.fc2.com/blog-entry-1796.html)标题称三款镜筒当天开售，正文开头称 Askar 产品已开始出货，接着专门介绍 FRA400。没有 FRA400 逐件发货单，不能断言第一支已于当天寄出或送达。
- **事后报道。** [10 月 20 日《デジカメ Watch》](https://dc.watch.impress.co.jp/docs/news/1281707.html)报道 9 日开售，只列两款镜头和两种附件，含 FRA400。该报道可能源自同一公告。以发布方为准看清单，以店铺为准看是否已接受预订和宣布开售。

## 价格旁证

|日期和来源|FRA400 镜筒|能用来判断的事|
|---|---|---|
|4 月 15 日，T04-E14|995 美元|论坛答价，税、运费、随件及实际成交未明|
|10 月 6 日，发布方|未税约 135,000 日元|开放定价下的市场预估。专用 F3.9 减焦镜另售，预估未税约 30,000 日元|
|10 月 6 日、9 日，店铺|未税 133,000 日元|预订时和宣布开售时两次标价相同|

不能用日本的标价补足 4 月报价条件，也不据这些金额推算成交价。开箱作者另买减焦镜，不能说明其他订单的配置。

## 复读

`python -B tools/check_fact02_fra400_japan.py --pdf` 核对二稿 61、66 页正文，124 页两行年表及 152、153 页书目实链。去掉 `--pdf` 可只核对表和文字。程序不联网。六页均按当前可读的日文网页核对，日期取自文章，未取得 2020 年的网页快照。表中列出读取时的字节数与 SHA-256，动态网页更新后摘要可能有变。PR TIMES 的 .jp 入口本次转到[同一路径的 .com 页面](https://prtimes.com/main/html/rd/p/000000027.000007828.html)。不随表分发网页或图片。

若取得更早的具名发售公告、预订凭据或可核日期的订单，再分别更新相应地区和事件。商标首登、生产关系不在本项结论内。

Asheep233，Codex / GPT-6 辅助，未评级整理。基线 `eddb3e0cc564fc89d2e5abf3ae1af6e8bc20a977`，2026-12-29 UTC。账号持有人的利益关系未知。待他人独立复核和总编裁定，未改正式书稿、原表或 DAT-001。
