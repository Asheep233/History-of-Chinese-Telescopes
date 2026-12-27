# 从图号查图件和署名链接

[110 处逐图安排](credit-plan.csv) · [85 个来源与访问记录](credit-sources.csv) · [二稿署名页](../../originals/draft-2.pdf#page=162) · [原标注异常](credit-links.csv) · [分幅](panels.csv) · [使用范围](permissions.md) · [核查程序](../../tools/check_credit_targets.py)

**图 102 的图片对象为 1443，链接对象为 1088。** 旧版[分幅笔记](redcat.md)把两个编号混用了。第 106 页绘出的 JPEG 为 1392 × 438，提取字节与 F-9f21d1551735 相同。第 166 页的 1088 只跳到 [Jones 的 SQA130 评测](https://astrobackyard.com/askar-sqa130-review/)。右侧另据 [RedCat 71 评测](https://astrobackyard.com/william-optics-redcat-71/)。若决定撤去一侧，还须同时更改图注和链接。原署名表保留用于追溯。另核到[图 101 中的同一文件在两篇评测出现](astrobackyard.md)，仍保留原评测作为出处。

**图 99 的网页作者和摄影署名分开读。** 第 77 项是 Scope Views 评测，开篇另有供图致谢。两幅选图仍须[逐一确认摄影者](scopeviews.md)。

## 从什么地方点进去

`credit-plan.csv` 以图号逐行列出二稿图片对象和署名链接对象。空白有三种情况。五幅矢量图不占位图对象，七处署名没有可点的链接，封面另计使用、没有单独的署名链接。图 07 与封面在不同页调用同一图片对象 1345。**同一文件仍有两种用途**。对象号只对这一份二稿有效，重新排版后须以页面、图框、内容和署名重新匹配。

- “依次查来源”用竖线分开，依次指向 `credit-sources.csv` 的“顺序”。有“分幅或页码”时与之逐一对读。图 77、92、101 各有两项出处，第一项同时管左、中两幅。图 27 左侧实际来自网页导航中的 Sidara 照片，不能用 FCD1 栏目名认定镜型。
- 72 条原单址照列。25 条拼接目标拆为 73 项。图 19 和 78 补原有专利和报道，图 102 补右幅，共 148 项。原来的 5 个本机地址均不进入校样。图 76、80、87、94、98、107 另列 12 项核算材料、报告或实例，封面另列 1 项，共 **161 个可分别点击的区域**。
- 34 处给出 PDF 的 `#page=` 页序锚点，多页来源先到第一处相关内容。部分阅读器可能只打开文件，旁注与[分项表](components.csv)、[手册表](manuals.csv)保留定位。图 84、96、106 用正文条件查算例，图 108 只留海报档案号和待核事项，均不另造网址。

## 本轮可查到哪里

2026-12-27 对原表整理出的 81 个不同网址逐个请求。计入复取成功的四项后，54 个返回网页，13 个返回 PDF，9 个返回 403，5 个遇到 TLS 错误。另列的 4 个地址为两篇查证材料和两款英文参数页，其中 RedCat 71 与两款参数页可读，同号报告讨论返回 403。**共 85 址，70 个保存了本次响应的摘要，15 个直取受限。** 再计同一 PDF 内的不同页，校样共 98 个不同跳转目标。21 个带星号的链接分布在 15 处用图。

1. 13 份 PDF 中 12 份与[仓内原件](../../inventory/originals.csv)逐字节相同。另 1 份是 [OHARA 2025 合集第 39 页](https://oharacorp.com/wp-content/uploads/2025/04/all-detailed-data-20250418.pdf#page=39)所在文件，151 页。摘要按整个响应记。URL 中的页码不改变摘要。
2. 顺序 53 的终址只把 `%3A%3A` 写成两个冒号。产品网站的 HTML 可能因会话、语言和更新变化。HTML 摘要相同或不同都不代替[图片版本核对](versions.md)。
3. 初次直取受限的四项在同日复取成功。顺序 1 的[会刊](https://buffaloastronomy.com/wp-content/uploads/spectrum/SpectrumV5I6_NovDec2003.pdf)与 T07-C015 相同，8 的 [100ED 页](company-seven.md)已核两组图址，17 的[锐星企业页](https://gb.sharpstar-optics.com/about.html)可查公司自述。59 的[托兰斯报道](https://skyandtelescope.org/astronomy-news/celestron-sold-again/)整页在 `fw_attachment_1719312` 下署摄影 Rick Fienberg，放大图地址与 T07-F0087 一致。[旧站的两个文件和二稿图框](permissions.md#图-78-实际要核哪张照片)进一步证实书稿选用全幅。页面可读不代表使用获准。天虎五个旧网址保留原协议，先前 HTTP 读数另见[四款短管](short-tubes.csv)和[115 毫米档案](../../research/cases/H02-115.md)。

**另查同一发言的历史页面。** 顺序 20、23 的直取标记仍按当次响应保留。另以旧站的 `/topic/` 地址查得[2013 年供货计划](https://web.archive.org/web/20150630023211/http://www.cloudynights.com:80/topic/402659-apm-apo-delivery-plan-for-the-year-2013/#entry5160248)和[2019 年套装报价](https://web.archive.org/web/20191020034404/https://www.cloudynights.com/topic/673732-apm-apo-astrograph-4inch-f6-to-6-inch-f6-in-stock/#entry9593971)的存档正文，分别核到评论号 5160248、9593971。可按[版本表](../../research/cases/forum-versions.csv)的 AP05、AP19 查字节与摘要。[报价复算](APM-tables.md)从 31 笔取其中十笔，图 26 又从十笔选了八笔。历史存档和现址的搜索收录只算同一发言。

**图 30、32、36、37 的备用入口。** 顺序 32 的 [110ED 历史页](https://web.archive.org/web/20260413014608/http://www.sky-rover.com/showproject.asp?ProdNum=57)列 F/7、双分离和 2 英寸双速无齿调焦座。顺序 38 的 [115 APO 历史页](https://web.archive.org/web/20241014075506/http://www.sky-rover.com/showproject.asp?ProdNum=297)已在 2024 年 10 月列 115/805、2.5 英寸双速调焦座、120 mm 延长筒和 M63×1，并说明旋转器随平场镜销售。两张网页按各自时间读，未把抓取日当改版日。顺序 37 的 [2023 年存档](https://web.archive.org/web/20230408094225/https://agenaastro.com/downloads/manuals/meade-series-6000-apo-manual.pdf)和 [Meade 英国站副本](https://www.meadeuk.com/pdf/Meade/Meade_Series_6000_APO_instructions.pdf)均与 [T07-C024](../../originals/research/F-d9d648398c5b.pdf)相同，图 36 左幅取自第一页。按[目录存本](../../research/cases/catalog-versions.csv)的 SER57、SER297、MEA-AR 与 MEA-UK 复核。原校样星号仍标最初直取状态，不用存档代替原址的实时访问结果。

## 离线复查与校样

```sh
python -B -X utf8 tools/check_credit_targets.py
python -B -X utf8 tools/check_credit_targets.py --pdf
python -B -X utf8 tools/check_credit_targets.py --captures ../captures
python -B -X utf8 tools/check_credit_targets.py --proof ../credit-proof.pdf --font /path/to/NotoSansSC-VF.ttf
```

第一条只用标准库。第二条需 PyMuPDF。按二稿各页内容流中的绘制指令找资源名、图框与图片摘要，独立按署名定位找链接区域，避免将共享资源字典当作逐页用图清单。该方法针对已核定的这份二稿。第三条可选，需保存的 70 个响应，依一开始的顺序号用两位数文件名，如 `02.pdf`、`03.html`。空号不补。程序不会联网。

最后一条需 ReportLab、fontTools、PyMuPDF 和本地可嵌入的 Noto Sans SC 可变 TTF。在仓库外新建一份[不带原图的审读校样](../../tools/credit_proof.py)。本次实测 9 页，逐页回读标题、来源、备注、书签和跳转顺序。校样的图题为查阅简记，署名据台账，未据此认定权属。使用目的、撤留、图注和实际写回仍待处理。未改书稿。

**English** · The two registers separate 104 embedded bitmap objects from 102 link annotations. A standalone nine-page proof gives 161 independent links, including 34 PDF page anchors. Figure 102 now points to both reviews. Restricted requests are marked for follow-up. No permission or publication decision is inferred.
