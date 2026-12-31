# SRC-01 · 书目跳到了哪一页

[18 条记录](SRC-01-page-targets.csv) · [二稿附录 10](../../originals/draft-2.pdf#page=142) · [书目](bibliography.csv) · [来源表](../../research/editorial/F-9975883fea32.csv) · [#35 认领](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/35#issuecomment-8130016592)

2026-12-27 UTC，Asheep233，Codex / GPT-6 辅助，未评级整理。基线 `137b1bdda982c47486eebcd4bb1ad69d519bfcb5`，待独立复核和总编裁定。

附录 10 的 592 条书目中有 23 条指定 `#page=`。[#43](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/43) 已核带 T07 文献键的 5 条。余下 18 条的 **PDF 注释均与来源表原址一致**。143.30 和 159.29 同址，合计 17 个地址。首轮 6 个读到 PDF 图文，6 个读到网页提取文字，1 个仅见页数，4 个原址未读到正文。另有两项可用库内已登记的对读网址查页，见下文。

## 先核三处

| 二稿书目 | 原跳页及查到的内容 | 建议 |
|---|---|---|
| 146.17 · T05-S009 | [博物馆战后史](https://www.telescope-museum.com/wp-content/uploads/2017/02/8a4b2f58c56a0101e787fcd887d86414.pdf#page=18)跳到 18。来源表第 1075 行指定「昭和 40 年代以后」第 2 项，网页文字层把该项列在物理页 **21**。 | 建议 20.7、119.18（T05-E012）的需求背景改引[物理页 21 下半第 2 项](https://www.telescope-museum.com/wp-content/uploads/2017/02/8a4b2f58c56a0101e787fcd887d86414.pdf#page=21)。此处把 1986 年哈雷彗星热退潮和日元升值并列。20.7 年均汇率另见 [T05-S037](https://fred.stlouisfed.org/data/AEXJPUS)，不下单厂结论。 |
| 146.26 · T05-S018 | [Miotti 目录](https://www.specola.altervista.org/alterpages/files/CATALOGOMEADE1992VENTENNALE1972_1992LISTINOMIOTTIGIUGNO1992.pdf#page=2)跳到 2。HTTPS 证书验证失败。[Q08](price-sources.csv) 旧核用 HTTP，记第 2 页为简史，含税表头在 **33**，四款 Vixen 价目在 **37**。 | 129.11–14 的报价与 1972 年回顾分开引。比对版本后再加两页，本次未改用 HTTP，未确认两份文件相同。 |
| 155.22 · A/N61 与 160.19 · D/R61 | [旧商店入口](https://www.schott.com/shop/medias/schott-tie-41-large-optical-glass-blanks-eng.pdf?context=bWFzdGVyfHJvb3R8NDk4MTU2fGFwcGxpY2F0aW9uL3BkZnxoY2MvaDk1Lzg4MTc0MTAxMTM1NjYucGRmfGE2ZmYyNjQyOTAxNTI2ZGJjNGFmZTMyODgzZGYwODllMzc3ZTM2ZGZkOWYzM2RhZjU5M2IxZGMyYzhjNzJhYTI#page=6)从 301 转入错误页并返回 503。来源表第 62 行记 2006 年 9 月版第 6 页。[可读版本](https://media.schott.com/api/public/content/982f584171b541b189c3976f897e005a?v=81f700a1#page=3)末页标 2022 年 12 月，第 3 页右栏及图 4 谈厚度、温差和 N-BK7 快慢退火模拟。 | 79.9 的检测成本可另引下表 tieAZ 第 6 页。80.2 可补新版版次，均匀性检测另见 4，析晶限制另见 10–11。83.2 只引通用机制，不据此估具体厂商工时或良率。 |

### 博物馆两份 PDF 的复测

物理页从 1 起算。我复读网页提取文字，战后史的第 20 号页（从零计数）确有昭和 61 年和两项背景。第 18 页附近的文字合并提取，无法凭它辨图。2026-12-27 UTC 22:46:29–22:46:44 用 urllib 依次复取两址均遇 TLS-EOF，22:47:17–22:47:25 用 curl 复取战后史也在握手阶段中断。

[独立复核人取得两份 PDF 并核图](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/54#pullrequestreview-6524159760)。以下是复核人报告的文件信息和观察，未填入我的直取栏。

- **146.17 · T05-S009**　26 页，2,719,778 字节，SHA-256 `d392fb28bd3c498a90c85f3b2a2e0888a5d7962e4db00d00646c4f8c524ee078`。物理页 21 下半与上表定位相合。第 18 页为生产额图，图注说明缺天体望远镜专数，改用望远镜统计，1950–1955 年还用望远镜和双筒合计数估算。不能用它表示天文镜出口量。未见单独印页号。
- **146.16 · T05-S008**　17 页，4,823,406 字节。复核人报告与[存量登记第 2 行](candidate-documents.csv#L2)同摘要。物理页 17 左上为 AE-80，右上为 AE-106、AE-105，下方是多品牌铭牌。保留原跳页。该图不足以确认 Sears 菱形标识的归属。

## 旧站打不开时，哪两份对读件可用

2026-12-27 UTC，沿[独立核查记录](../independent/pass2-first.csv)的 tieAZ 和[价格复核记录](../independent/prices-first.md)的 EPA 网址补查。按原地址去掉页码片段请求，两件均直接返回 200、`application/pdf`。下表时间为 UTC，页码和摘要只属这两件，**不回填原址列，不计作独立证据**。

| 查阅入口 | 请求起止 | 字节 | PDF 总页数与本次读图页 | SHA-256 |
| --- | --- | ---: | --- | --- |
| [tieAZ · SCHOTT 第 6 页](https://wp.optics.arizona.edu/optomech/wp-content/uploads/sites/53/2016/10/tie-41_large_optical_glass_blanks_us.pdf#page=6) | 22:21:03–22:21:04 | 497927 | 17 页，读 1、6、17 | `d781b67491b0d4372a9b1c1e8503d290ce88154f8e7a78842cf79f54b09f7399` |
| [EPA · 2004 年 11 月号第 67 页](https://epa.oszk.hu/03000/03054/00318/pdf/EPA03054_meteor_2004_11.pdf#page=67) | 22:21:04–22:21:07 | 5087663 | 76 页，读 1、67 | `7a0f7a9925fee7fa7bb72871690344cfc03d9f46d3ae6f28f3deca6fdeb31a4e` |

- **155.22 → 79.9**　亚利桑那大学所存 TIE-41 的首页、第 6 页及末页均标 2006 年 9 月。第 6 页页眉标 6/17，前三段依次涉及初检与精退火、板内温差与厚度平方、退火后的检验。第三段说明当时 SCHOTT 的均匀性测量口径上限为 500 mm，更大口径的干涉仪实现困难且昂贵。建议在 155.22 另列该版入口，保留[既有判断](../independent/pass2-rows.csv)的适用条件。不能把该数值推广为现行行业上限，也未证实与旧商店下载件逐字节相同。
- **148.18 → 23.4、23.6–10**　EPA 版《Meteor》封面标 2004/11，物理页 67 下方印 61。ÉG-BOLT 广告右上是四款高桥，左中是宾得 75 SDHF。二稿按金额升序列五款，可依次按右一、左中、右二、右三、右四复读。右二为 FS 78/630 的 435,000 福林，左中为 348,000 福林。保留广告价限定。
- **两份摘要的对象不同。** EPA 本次摘要与价格复核记录相同。[Q12](price-sources.csv)记的是杂志站的另一份文件，31,172,723 字节，摘要以 `b4bdf0b82d86` 开头。书目可保留原址，注明 EPA 为查阅副本，不能把两者标作同一字节流。本次未取到原站文件做逐页比较。

## 可保留的入口与补充页

| 书目 | 页内标识 | 引用范围 |
|---|---|---|
| 143.30、159.29 · E/53、原/53、D/53 | [OHARA 25-04](https://oharacorp.com/wp-content/uploads/2025/04/all-detailed-data-20250418.pdf#page=39)第 39 页为 S-FPL51，第 40、41 页才是 S-FPL53、S-FPL55。 | 131.4–6 逐行对页。图 79、82、86 依所用牌号补页。79.6 的两个数要读后两页底部 20–40 °C 行、d 列。两个入口合计一份目录。 |
| 147.3 · T05-S024 | [晶华申报稿镜像](https://pdf.dfcfw.com/pdf/H2_AN202312281615150244_1.pdf%3F1703777982000.pdf#page=99)物理页 99、100 对应印页 1-1-98、99，另两页 104、105 对应 1-1-103、104。 | 26.5 的阶段、客户及投产见 99，生产流程另引 104–105。保留网址中的 `%3F`，不凭客户表补首单时间。 |
| 147.4 · T05-S025 | [Berta 评测](https://www.kasonline.org/primefocus/1999/PF0199.pdf#page=6)物理页 6 对印页 5，网页文字可见篇名、作者、229 美元，旧核 Q10 定位左栏。 | 129.17 保留 6。注意两栏文字相互穿插，Orion 与 Celestron 两段的附件各归各款。 |
| 148.20 · T05-S071 | [HOYA 2009](https://www.hoya.com/wp-content/uploads/2022/03/09.pdf#page=50)物理页 50 对印页 48，宾得分部表、比较注和右栏经营说明同页。 | 24.14 的营业亏损为 11571 百万日元。留意上期并表六个月与全年参考数，不能分派给望远镜。 |
| 150.1 · T02/C/C-N42 | [昆明第四批名单](https://www.kmszpt.com/upload/2024-12-10/600dc7baeefd94668fa362711c0f511e.pdf#page=2)表头在 1，序号 36 在 2。名称格带西山区前缀，代码与 61.4、125.8 相符。 | 只证项目列名。保留页码和序号，不补股权沿革。 |
| 153.14 · T04/T04-07 | [加拿大商标卡](https://ised-isde.canada.ca/cipo/trademark-search/pdf/2224910?lang=eng#page=1)第 1 页左栏申请号 2224910、注册号 TMA1250149 和两日，右栏第 9 类。 | 66.8、125.5、125.15 日期可留。来源表第 1061 行和附表回查提示写 Registrant，本件对应栏名为 **Registered Owner**。 |

## 其余七个入口

| 书目 | 本次观察 | 可沿用的边界 |
|---|---|---|
| 146.10 · T05-S002 | [Pedro Ré](https://pedroreastrophotography.com/UNITRON_POLAREX_WELTBLICK_TELESCOPES_20221117_PRE.pdf#page=1)直取 415，标为 PDF，复取响应体为空。网页文字第一页见 Nihon Seiko 与多个品牌。 | 20.4 中涉及藏品 5、6、10 的部分仍须分别回查。开篇还提到四英寸物镜有不同来源。 |
| 146.16 · T05-S008 | [博物馆演示](https://www.telescope-museum.com/wp-content/uploads/2017/02/6f79020b5c97b33a8bc52d3cb2d8e267.pdf#page=17)文字层末段合并多页，只辨出山本制作所出口镜标题。 | 20.9 的 AE-80 规格与 6×30 沿用 [CAND-P020-L009](candidate-checks.csv) 第 17 页旧核。版面见上文复测，铭牌未由我另行辨认。 |
| 146.19 · T05-S011 | [双筒代码](https://manuals.plus/m/c13ec2f5cc85caa9304640b6d9858c1bf468531415010ffdf8d90895ccbe4022.pdf#page=1)直取去掉 .pdf 后为 403。提取文字开头带 HTML 标记，首段区分 JB 成品与 JE 镜体。 | 20.9 可保留首段提示，未验证跳页行为，不能移用于天文镜认厂。 |
| 146.22 · T05-S014 | [Tasco 收藏资料](https://www.astrotreff.de/index.php?attachment%2F137037-der-ewige-klassiker-pdf%2F=#page=1)握手中断。Q07 旧核位置为第 1 页图 1 下段。 | 129.7–8 应说明所见为收藏者转述。未见其所据百货价表，图 2 本次也未核。 |
| 146.24 · T05-S016 | [Meade 目录](https://www.microscopemuseum.eu/catalogues/Meade_Instruments_1985_Telescopes.pdf#page=1)的第 1 页提取文字列 226、291、300，下一页可见 PG 字样，部分错码。 | 留作型号入口。不能拿 291 代替 129.9 中另一年份的 289，也不能移用整组价格。 |
| 147.2 · T05-S023 | [SEC 扫描件](https://www.sec.gov/Archives/edgar/vprr/0302/03021076.pdf#page=18)直取 403，网页仅报 64 页。第 18 页与来源表所记印页 7–8 的对应未明。 | [MW10](../../research/cases/M01-395.csv) 另有 HTML 采购段，可对 26.7。不能据此断定扫描件落页、121.20 的巡厂位置或 35.1 的工装去向。 |
| 148.18 · T05-S069 | [Meteor](https://meteorarchiv.mcse.hu/2004/Meteor-2004-11.pdf#page=67)直取 403，浏览器未显示可核页。 | 23.4–10 沿用 Q12 的 PDF 67、印页 61 两栏，另可由 EPA 读图。五款均属广告标价。 |

## 不同文件摘要怎么核

晶华、昆明两件与[早先的文件记录](candidate-documents.csv)字节数和 SHA-256 相同，HOYA 与 [Q18](price-sources.csv) 相同。商标卡的情况有别。旧记录与本次首次响应同为 16432 字节，但 SHA-256 不同。再从相同地址读两次，结果如下。表内为 SHA-256 前 12 位。

| 2026-12-27 UTC 复取完成 | 文件 | 页 1、页 2 文字 | 页 1、页 2 RGB |
|---|---|---|---|
| 20:56:53 | cd9a6337ffdf | 86c8c42272af、f7eca4569ea2 | 8b954e050611、a567185aa7bf |
| 20:56:58 | e39444c854d6 | 86c8c42272af、f7eca4569ea2 | 8b954e050611、a567185aa7bf |

两份复取件的创建、修改时间各随生成时刻变化。用 PyMuPDF 1.28.2，逐页按 `" ".join(page.get_text("text").split()).encode("utf-8")` 和 `page.get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6), alpha=False).samples` 分别计算，两页均相符。只能说明这两次复取的规范化文字和该设置下的画面一致。未比对旧件全文，也未认定元数据是唯一字节差异。复核优先比申请号、注册号、日期、权利人栏及类别。

## 复查方法

CSV 每行对应一条书目。原表行含表头，关联定位含正文、[附表](annex.csv)、对照例和不可移用的段落。用 Python urllib 匿名 GET 原 HTTPS 地址，保留路径、查询串和编码，仅去掉本地处理的片段。直取列记首轮请求，复读不覆盖首轮。TLS-EOF 为握手中断，TLS-CERT 为证书验证未通过，两者未取得 HTTP 响应。只记 200 且可解析 PDF 的字节数和散列。未关证书验证，未绕过访问限制。

网页文字和页数可来自缓存，不能证明当前下载成功。部分失败或错误路线不足以断言永久失效或需要登录。后续拿到相同版本的可读原件，或站点变更页数、重定向、关键字段时，再核对应条目。未上传外站文件，引用和转载权另核。

在仓库根目录运行 `python -B -X utf8 tools/check_src01_page_targets.py`，核对范围、来源表、关联定位、旧核记录与请求字段。另核博物馆原跳页与建议页、T05-E012 两个来源键、两个对读入口与已记摘要，复算不访问外件。加 `--pdf` 后检查本批二稿书目页的文字、链接矩形、对象号及完整 URI，另核 20、23、79、80、119 页的二稿文字。两种模式均离线，不验证外站当前响应或替代人工读图。
