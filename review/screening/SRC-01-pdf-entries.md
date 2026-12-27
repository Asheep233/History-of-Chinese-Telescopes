# SRC-01 · 无跳页的九个 PDF 入口

[逐项记录](SRC-01-pdf-entries.csv) · [附录 10](../../originals/draft-2.pdf#page=142) · [书目](bibliography.csv) · [来源表](../../research/editorial/F-9975883fea32.csv) · [#35 认领](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/35#issuecomment-8130594172)

Asheep233，2026-12-27 UTC，Codex / GPT-6 辅助，未评级存量整理。基线 `137b1bdda982c47486eebcd4bb1ad69d519bfcb5`。待独立复核及总编裁定。

本批九个二稿链接的地址都和来源表一致。五个可读原页，两个只读到网页提取文字，一个仅见页数。另一个首轮返回 404，补核时读到同址索引文本。**优先补两处引页，另区分蔡司重组方案与实施。** 下文 “142.12” 等为二稿 PDF 页及 S00 行号，外件物理页从 1 开始。

## 两处容易引错的表

**142.12 · E/8、原/8**　[统计局《金砖国家联合统计手册 2015》](https://www.stats.gov.cn/zt_18555/jzgj/jz2015/202302/P020230218542106985745.pdf)表 6.2.4 从物理页 12（印页 74）起，表首只列至 2009。要找 2010 年，翻到**物理页 14（印页 76）续表 2**，看上部“住户人均收入（人民币）”下“城镇居民可支配收入”一行的第一个年份栏。上一行的全国数据在这一年留空，下一行为农村居民纯收入。

| 二稿所在 | 数字及用途 | 复核入口 |
|---|---|---|
| 7.6、9.5 | 19,109 元，除以 12 约为每月 1,592.42 元 | 手册续表 2，按图面取整数 |
| 69.9–10 | 19,109.4 元，除以 12 为每月 1,592.45 元 | [既有记录 Q25](price-sources.csv)，2012 年鉴表 10-2 的 2010 行 |
| 同上三处 | 37,147 元，城镇非私营单位在岗职工年平均工资 | 同表 Q24，工资统计表 1，分母另列 |

建议给前两处补上续表号及双页码，保留各来源的精度。手册部分文字抽取后为乱码，不能只搜数字。首次响应及 21:14:25、21:15:18 UTC 两次复取均为 2,233,845 字节，SHA-256 前 12 位均为 `45fbee4f2234`。Q24、Q25 只对项目记录，本次未重取。

**148.19 · T05-S070**　[宾得天文望远镜目录](https://www.ricoh-imaging.co.jp/japan/support/catalog/pdf/telescope200812.pdf)物理页 4 是印页 6–7 的跨页。看**右半印页 7** 上部，同页有两种 330,000 日元，括号内含税价均为 346,500 日元。以下按税前价读。

| 型号或配置 | 先看印页 7 | 再看物理页 7 末页 | 二稿 |
|---|---|---|---|
| 75SDHF 单筒 | 米色区分购清单首项 | 上表最右列，108,000 日元 | 24.5、130.11 |
| 100SDUF II 单筒 | 右侧蓝色区下方镜筒价 | 上表倒数第二列，330,000 日元 | 130.12 |
| 75SDHF-XW 套装 | 米色区架台图右侧，套价 330,000，分购合计 386,800，相差 56,800 日元 | 下表可对 MS-3N 赤道仪，套价查前述米色区 | 24.12、130.17 |

末页右下角标明 2008 年 12 月，上表共六款镜筒。23.14 的配置和 122.10 的目录条目可按型号查列。建议套装和单筒保留分别引页。本次文件字节数及 SHA-256 与 Q13 相同。

## 两处首轮未读到正文

| 二稿书目 | 本次观察及旧记录 | 复核条件 |
|---|---|---|
| 148.2 · T05-S053 | [ZEISS 公司史](https://www.zeiss.com/content/dam/corporate-new/about-zeiss/history/downloads/the_companys_history_of_zeiss-at_a_glance.pdf)直取 404，未取得同版图文。来源表第 1119 行记 1995 年重组。[CAND-P021-L009](candidate-checks.csv) 还用到 1991 年一段。 | 补核已对读两公司名、五个业务组及集团处置条件，详见下节。页位与版本待核。 |
| 149.6 · T01/S14 | [Meade 2007 财年 10-K 扫描件](https://www.sec.gov/Archives/edgar/vprr/0706/07067839.pdf)直取 403。网页只报 91 页，浏览器未显示可读图面。来源表第 939 行把 Competition 指到物理页 14–15，印页 10 末至 11 首。 | 上述页码留作旧线索。拿到图面后按 07067839 复对 62.3 两个公司实体和全部成员权益的表述。121.27 的 T01-23 另列 S12、S13，4 月 6 日是公告日，交割日另核。 |

## 148.2 · 蔡司的两段公司史分别支持什么

2026-12-27 UTC 补核。书目对象 535 的原址没有页码。网页阅读工具从上述同址的两条检索结果读到英文正文，题名为 *The Company’s History of ZEISS – At a Glance*。两条结果只计一份。下列 `#page` 是检索所带的定位线索。**未核页面图像、物理页序、版本或文件摘要**。若原站仍报错，可用题名和表中检索词查找同一段。

| 二稿位置与索引键 | 检索入口与段内标记 | 对读结果和建议 |
| --- | --- | --- |
| 21.9 · [CAND-P021-L009](candidates.csv) | [检索指向第 7 页](https://www.zeiss.com/content/dam/corporate-new/about-zeiss/history/downloads/the_companys_history_of_zeiss-at_a_glance.pdf#page=7)，搜 `Jenoptik GmbH` | 先述 1990 年 6 月底启动私有化，再说 1991 年形成 Jenoptik GmbH 与 Carl Zeiss Jena GmbH。保留两家公司的名称及年份，勿把 1990 写成两家公司的成立年。 |
| 21.9 末至 22.1 · 同上 | [检索指向第 9 页](https://www.zeiss.com/content/dam/corporate-new/about-zeiss/history/downloads/the_companys_history_of_zeiss-at_a_glance.pdf#page=9)，搜 `16 February 1995` 与 `five-pillar model` | 这部分摘自 Stephan Paetrow 的 2011 年著作。2 月 16 日是 Carl Zeiss Jena GmbH 监事会通过重组方案的日期。方案将集团业务分为消费光学、医疗技术、显微技术、光电系统、工业计量五组。 |
| 22.1、120.7 · [T05-E022](annex.csv) | 紧接五组名单的下一段，搜 `core competencies` | 对不盈利**或**不符核心能力的业务，方案列出的办法有出售、改为合资或关闭。保留[年表底表](../../research/editorial/F-101426e4f440.csv)的集团层级和年份。不能据此确定 APQ 的损益、处置方式或停产日。 |

建议 21.9 后半句接 22.1 时写作“1995 年通过的重组方案把集团业务分为消费光学、医疗技术、显微技术、光电系统和工业计量五组”。这样可区分方案通过与各项措施实际完成。查到可读的同版 PDF 后，再核两段页位及版次。

## 其余五个入口

| 二稿书目 | 外件位置及识别点 | 使用范围 |
|---|---|---|
| 145.7 · E/90、原/90 | [Askar 140APO 英文手册](https://www.astroshop.eu/Produktdownloads/88498_1_Anleitung-EN.pdf)，网页文字第 2 页介绍段、第 3 页参数栏。口径 140 mm，焦距 980 mm，f/7，空气间隔三片物镜含一片 ED。 | 58.6 的规格可定位。96.6 另查公告时间，勿外推至 185APO。 |
| 148.23 · T01/S02 | [舜宇模具申报稿镜像](https://pdf.dfcfw.com/pdf/H2_AN201410290007477355_1.pdf)第 26 页（印 1-1-25）末，九（一）董事第 3 项列沈达忠。第 27 页（印 1-1-26）首三行列任职，1978-08 至 1990-08 中山科学院，1990-09 至 2002-10 台湾幸达，2002-11 起苏州公司。 | 27.10、28.2、29.3 宜两页合引。[年表](annex.csv) 119.16、120.2、121.16 对应三段。至今只到申报时点。字节数和 SHA-256 与[原记录](candidate-documents.csv)相同。公司名另见 [#37](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/37)。 |
| 149.11 · T01/S19 | [安大略诉状](https://www.consumerlawgroup.ca/pdf/0/5/5/1/Statement-of-Claim.pdf)网页文字第 1 页列案号 CV-20-00084692-00CP 和电子签发日 2020-10-13，第 7 页第 5 段并列 Dazhong/Dar Tson “David” Shen。 | 28.2 只取英文名线索。集团关系为诉方陈述，未据此认定事实。任期、工种及年龄各回到履历和品牌介绍。 |
| 155.2 · A/N41 | [成都光明 H-FK61 单页](https://www.cdgmgd.com/webapp/pdf/H-FK61.pdf)表头代码 497816，nd 1.497000、νd 81.61、nF−nC 0.006090。中栏相对部分色散 Pg,F 0.5379。 | 74.9 和 131.9 按牌号查。[原图空栏](pdf-columns.csv)与 [SC-122 补栏建议](../decisions/second-pass.md#b2-p131-l009)分开。单页不提供 2023 年版页码。旧核全目录第 65 页为本牌号，第 66 页 H-FK61B 为 0.5378。 |
| 162.11 · D/D50 | [高桥 FC-100DZ 英文手册](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FC-100DZ_instruction_manual_EN.pdf)第 22 页右栏上部建议至少提前 30 分钟适温、每变 3 °C 重新调焦。中图比较 10 mm 未镀膜 CaF₂ 和 BK7 的透射，下图比较色差。 | 81.3 限本机使用建议，82.5 引中图，不能推出整镜镀膜效率。字节数和 SHA-256 同[记录 BF7、BF8](../calculations/Borg-sources.csv)，含一份存档，合计同一版本。BF9 为另件日文版。 |

### 148.23 同一地址返回两种内容

[独立复测记录](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/55#pullrequestreview-6524140634)报同址两次 HTTP 200，分别收到 988、987 字节。响应标为 `application/pdf`，正文以 `script` 标签开头，未见 PDF 文件头。复核人未执行脚本，未据此确认三段履历。应记作该次未取得 PDF，不能仅凭状态码判定可读或永久失效。

2026-12-27 22:40:24 UTC，我用 Python urllib 匿名复取同址，未跳转。HTTP 200，文件以 `%PDF-` 开头，2,882,417 字节，SHA-256 为 `82b216a0b438dae157b0b53b489c6d6a49b557f8944a79a7450cf76614966e8d`。PyMuPDF 解析出 167 页，按相同参数渲染第 26、27 页，两个 PNG 均与首轮各自对应的图像逐字节一致。与 [既有记录第 4 行](candidate-documents.csv#L4) 同版，仍只算一个来源。表中状态和时间保留首轮观测。

如已持有该版本，可在仓库根运行 `python tools/check_src01_pdf_entries.py --s02 本地文件路径`。先验文件头、字节数、摘要，再用 PyMuPDF 核页数、姓名和三段任职单位。此项只读指定本地文件，不下载或保存外件。其他版本需另核版面。另于当日 22:42:17 UTC 用同址同摘要的响应在内存中验证此项。

## 取样与复算

附录 10 共 592 条。对书目首址用 `urlsplit`，取路径转小写后以 `.pdf` 结尾的 70 条，按完整网址去重得 51 个。这个筛选不涵盖所有可下载 PDF 的入口。

| 范围 | 书目数 | 地址数 |
|---|---:|---:|
| [#43](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/43) · 有 T07 文献号的 45 条，另加 D/D53（162.14）与[实测登记](../../research/images/F-068caa91b80e.csv)同址的 T07-C039 | 46 | 28 |
| [#54](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/54) · 另有页码片段且符合路径条件的条目，排除 146.22、153.14、160.19 三个其他路径 | 15 | 14 |
| 本批未指定跳页的其余地址 | 9 | 9 |

原表行含表头。关联定位包括引用处及不能移用的对照例。以 Python urllib 匿名 GET 登记的 HTTPS 原址，正常校验证书。CSV 记首轮时间及响应，只对直取成功且可解析的 PDF 记大小和 SHA-256。五个 200 均已查看相关图面。三个 403 中两件可读网页提取文字，另一件仅见页数。另一个 404 按同址索引文本登记，直取结果不变。网页可能有缓存，明确标记零基页序的才转换为物理页。一次报错不足以判定永久失效。

在仓库根运行 `python -B -X utf8 tools/check_src01_pdf_entries.py`，从基线表重建范围并核对字段。加 `--pdf` 复查本批二稿书目页的文字、链接矩形、对象号和完整地址，另核二稿第 21、22、120 页原文。两种方式均离线，不复现外站响应或替代人工读图。未上传外站文件，转载另核。
