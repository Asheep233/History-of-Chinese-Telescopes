# FACT-04 · 2026 年的 80ED，美国商店还标多少钱

[认领 #32](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/32#issuecomment-8185477745) · [二稿第 68 页](../../originals/draft-2.pdf#page=68) · [逐项表](FACT-04-evostar-2026.csv) · [离线复读](../../tools/check_fact04_evostar_2026.py)

[68.13](../../research/science/F-bddb7fee13b6.csv#L648) 写「2026｜SW Evostar 80EDS11100｜1080｜0.178（2025分母）｜停产目录标价，非可购新货」。**1,080 美元可以保留。若要举一个当年新品报价，Agena 的清仓页另标 599.99 美元。** 两处制造商货号均为 S11100。把「非可购新货」限于官网的这条记录，以免读者理解成全年所有商店都没有新货。

## 建议分两行，沿用 [PRC-015](price-changes.csv#L16) 的写法

|年份|记录|美元|约合 SSA 工资指数月数¹|证据性质|
|---|---|---:|---:|---|
|2026|SW Evostar 80ED（S11100）|1080|0.178|[12 月美国官网停产目录价](FACT-04-evostar-2026.csv#L7)，标为缺货|
|2026|同上|599.99|0.099|[Agena 新品清仓标价](FACT-04-evostar-2026.csv#L3-L4)，2 月与 4 月存档均标有货|

¹ 两行均按 2025 年指数折算。若版面仅留一行，可保留官网一行，将第二行改作表注：“Agena 的 SW Evostar 80ED（S11100）新品清仓价为 599.99 美元，按同一分母折合 0.099 个月。2 月与 4 月存档均标有货。”两次存档只算一家商店的一项报价。未验证实际库存、成交、税费、发货及装箱。零售商标有新货也不能证明厂家恢复生产。

## 怎么核到同一货号的两种价格

- [1 月 6 日的美国官网](https://web.archive.org/web/20260106004212id_/https://www.skywatcherusa.com/products/evostar-80ed)列 80/600、f/7.5、S11100 和 1,080 美元。商品标题还没有 Discontinued，报价数据的库存字段已为 OutOfStock。到 [12 月 12 日的 C-N55 记录](../../research/topics/F-0726bd9a1944.csv#L56)与 [12 月 26 日的 Q39](price-sources.csv#L40)，均按停产目录登记。12 月 29 日复读[同一网址](https://www.skywatcherusa.com/products/evostar-80ed)，标题含 Discontinued，价格及库存字段和 1 月相同。不能用缺货标记推算何时停产。
- [2 月 17 日](https://web.archive.org/web/20260217034503id_/https://agenaastro.com/sky-watcher-evostar-80-apo-refractor-s11100.html)和 [4 月 10 日](https://web.archive.org/web/20260410214710id_/https://agenaastro.com/sky-watcher-evostar-80-apo-refractor-s11100.html)是同一美国商店同页的两次留存。商店编号为 T-ZZSW-S11100，制造商号看 Mfg # 栏。主报价 599.99 美元，划线价 1,080 美元。商品数据分别标明美元、新品和有货，销售标记为清仓，限寄美国。正文另有查询库存的提示。两个时点之间是否持续有货、此前曾否按划线价卖出，都不能从页面确定。
- 年末还有一个反例。[Astroworld](https://astroworldtelescopes.com/products/sky-watcher-evostar-80ed-apo)在 12 月 29 日也列 S11100、1,080 美元，页面报价数据标新品、有货。其到货提醒按钮在静态页面中隐藏。不能把它当作第二家低价商店，也不能用一家商店的清仓价代表全美。当日另见[官网二手页](https://www.skywatcherusa.com/products/used-evostar-80ed-apo-refractor)的 639.97 美元，货号为 **SU11100**，不计入两行。Astronomics 的 699 美元仅见搜索收录，[商品原址](https://astronomics.com/products/sky-watcher-evostar-80ed-80mm-f-7-5-ed-doublet-apochromatic-refractor)本次返回 404，未用。

### 复读官网时先辨币种

2026-12-31 09:24:44 UTC 重读[停产页](FACT-04-evostar-2026.csv#L7)和[二手页](FACT-04-evostar-2026.csv#L9)。两个网址各有两种市场显示。先看 `Shopify.country` 与 `Shopify.currency.active`，再对读本款货号、可见价签和 `Product` 报价。四份响应的 `priceCurrency` 都写 USD，**其中两份页面的启用币种却是 HKD**。单看 `$` 或报价字段会误收港币数字。

|货号|市场与币种|本款价签|响应字节|SHA-256|
|---|---|---:|---:|---|
|S11100|US / USD|`$1,080.00`|288523|`4376c6c33574b9a38a0b01b22cc01056705447a8db71dcfd8ddb6d2316ee8435`|
|S11100|HK / HKD|`$8,597.00`|288546|`801827cf8f55e9c4a611a9942bf4f69ad51d3423043c16613c5590c551b6dc9b`|
|SU11100|US / USD|`$639.97`|290654|`e2924beed68f75af608a16d5569805f0dd156cc57eaeecb36f0a00f93cf09183`|
|SU11100|HK / HKD|`$5,095.00`|290684|`ed01320becd20081dde7cbc83bfcb20ab250ea3dc80e1079fd527d64633fedb0`|

1 月 6 日留存页为 US / USD，`--copies` 会同时核这两个字段。12 月的美国目录价可与 C-N55、Q39 及上表第一行对读。8,597 和 5,095 不进美元栏，也不据此推算调价。二手页只用于排除近似货号。四份均标缺货。若市场、币种或价签对不上，先保留异文，待核同一市场的带日期存档。

### 附件和倍率有一处对不上

两次 Agena 存档均列 80 毫米口径、600 毫米焦距，附 8×50 寻星镜、2 英寸天顶镜、抱箍、V 型板、两枚目镜及箱。美国官网也列这些附件。Agena 在同一规格栏写 25 和 5 毫米、30 和 120 倍，Astroworld 也有这组数字。按标称焦距，600 ÷ 25 = 24，600 ÷ 5 = 120。30 倍对应 20 毫米。美国官网正文写 5 与 25 毫米。建议只说附两枚目镜，保留倍率冲突，不反推当批装入哪一枚。两家用语相近，不算两次实物检查。

## 两个分母分开算

[原底表 C15](../../research/topics/F-2f8279f15a39.csv#L48) 仅列官网价。按[分母表末行](../../research/topics/F-5cfdb8f6ae98.csv#L7)，每笔美元金额乘 12，再除以 2025 年的年度数。

- [SSA 工资指数](https://www.ssa.gov/oact/cola/AWI.html)为 72,800.33 美元。两价相差 480.01 美元，约合 0.079 个月。上表两行各自由原值算至三位小数。
- 底表另列的人均可支配收入，按 [BEA 经 FRED 发布的年表](https://fred.stlouisfed.org/data/A229RC0A052NBEA) A229RC0A052NBEA 的 2025 行 67,221 美元，分别为 0.193 和 0.107 个月。只供核底表。两种月数都不能代表个人实际攒钱所需时间。

## 复读办法

逐项表中存档日按 UTC，行号按解压后 HTML 自 1 起计。回放时查看原始页面源代码。先查商品栏，再核同页 Product 的报价字段。2 月、4 月的说明和附件区在模板中，单取页面可见文字会漏读。同页重复组件不重复计数。三份存档的响应均与互联网档案馆索引摘要相符。直访 Agena 现页为 403。SSA 仅核收录文字，直访为 403。现场网页的摘要只识别本次所见版本。

`python -B tools/check_fact04_evostar_2026.py --pdf` 比对表、原建议、两版底表与二稿。省略 `--pdf` 跳过 PDF。有三份存档的读者可另加 `--copies 目录`，将逐项表中三条存档链接的原响应或解压后的 HTML 按 14 位时刻命名为 `时刻.html`。程序不联网，未收录外站原件。要把清仓报价改成实际购价，需补可核日期、货号及金额的订单或收据。

Asheep233，Codex / GPT-6 辅助。2026-12-29 UTC，基线 `eddb3e0cc564fc89d2e5abf3ae1af6e8bc20a977`。未评级整理，账号持有人的利益关系未知。待他人独立复核及编辑裁定，未改书稿、原表或既有提案。
