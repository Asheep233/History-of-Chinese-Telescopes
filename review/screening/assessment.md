# 逐章筛查后，哪些说法要改？

**图 37 后补**　[TS 单售件、整镜和借测样镜](../../research/cases/H02-TS.md)分列。TSP-001 替代 XH-006，另有四处联改。下表保留原批次的判断计数，最新试读见[合读索引](../decisions/reading.md)。

[82 批筛查范围](batches.md) · [173 条原候选](candidates.csv) · [逐条核查](candidate-checks.csv) · [史实与表格改文](candidate-history.csv) · [科学改文](candidate-science.csv) · [计算条件](../calculations/candidate-limits.md)

**ED-02 补证，2026-12-27。** 从二稿第 20 页起，按候选表原顺序复读。173 条跨 187 个 S00 定位，其中 14 处是续行。下列数字按候选计，不能当作错误数或采纳数。未经独立复核和编辑验收，书稿未动。

|建议|条数|编辑接手时怎么读|
|---|---:|---|
|沿用|84|在表列范围内暂留，原陈述所引的回忆、广告和推算仍须保留归属。|
|限定|30|核对适用的年份、样品、口径或计算前提，再判断是否需要收窄。|
|补证|24|保留证据缺口，先看「补核及边界」再决定是否采用。|
|改写|31|每条有新提案。第 64 页牵动第 123 页附录，另补一处。|
|前案|4|沿用 GEO-003、DAT-001、DAT-002、SER-003 的试读，不重复增列。|

本次共 32 处试读，含 30 处史实与表格、2 处科学表述。它们与[前 235 处](../decisions/remaining.md)及[另 15 处](../decisions/claims.md)不重叠，合计 282 个定位。一个定位可以含多条建议，连读时以整句为准。

## 一笔终止费，两种收款方写法

**B2-P064-L005 与 B2-P123-L016，CNH-001、CNH-002。** [2013 年 5 月 17 日合并协议](https://www.sec.gov/Archives/edgar/data/1032067/000119312513226285/d540411dex21.htm)开头区分了母公司 JOC North America LLC 与合并子公司 JOCNA Inc.，第 8.2(b)(i) 条指定前者收取 25 万美元。另一个方向的 50 万美元有自己的触发条件。

[7 月 16 日 Meade 的 8-K 正文](https://www.sec.gov/Archives/edgar/data/1032067/000119312513291829/d568142d8k.htm)在 Item 1.02 写向 JOC 付款，按同一文件的简称指母公司。[附件 99.2 新闻稿](https://www.sec.gov/Archives/edgar/data/1032067/000119312513291829/d568142dex992.htm)写的却是 JOCNA Inc.。两处都指这笔 25 万美元。没有入账凭证，正文并列异文，附录 T03-E26 指回正文。每股 3.45、4.21、4.50 美元是不同阶段的对价，分列时间，不能混进终止费。

## 怎样回到原资料

- **第 40 页，XH-005。** [Vixen 80 mm 讨论](https://www.cloudynights.com/forums/topic/63426-vixen-80mm-apos/)中，第 14 帖说实际花费低于 600 美元。第 24 帖用 580 美元比较套装。Orion 的各项估价相加为 500 + 80 + 60 + 90 + 20 + 15 = 765 美元，表内差 185 美元。发帖者写 Vixen 配 8×50，手册列 9×50，两个配置分开记。
- **第 44 页，XH-006。** 图 37 的 115 mm F7、四行 805 mm 型号对应 K08。第一列是型号，后两列才是各家说明及可查区别。只标 ED，不能据此断言玻璃不同。
- **第 54 页，XH-008。** [2014 年 45° 实评](https://www.binomania.it/recensione-del-binocolo-apm-100-ed-apo-45-i-parte-osservazione-terrestre/)未提 Lunt 送样。[2015 年 1 月 31 日的 90° 消息](https://www.binomania.it/en/new-apm-100-and-apo-binoculars-with-90-prisms/)说 APM 向美国 Lunt 供货，Ludes 提供照片，评测者还在等样机。供货方向、照片来源和样机到手时间各有依据。
- **第 92 页，CT-002。** [厂方 72 mm 页面](https://www.sky-rover.com/showproject.asp?ProdNum=321)简介称不到 2 kg，参数图却给镜身 2.1 kg，另列附件 0.4 kg。保留两个读数。未取得同一批次和同一称量范围的实测记录。
- **第 98 页，CT-005、CT-006。** [1993 年价目表第 46 页](../../originals/research/F-5bc262a37ed5.pdf#page=46)的 180EDT 和 206EDF 分别为 4,995 和 12,500 美元，后者含 4 英寸调焦座、4 英寸平场镜和箱。表列 F8，[206EDF 原厂说明](../../originals/research/F-876b7f94123b.pdf)给 1,620 mm 和 F7.9。1,620 ÷ 206 ≈ 7.864，可同时说明两种舍入。

**保留追查过程。** 原表中的检索入口原样保留，核查表另列复读键。第 41 页查 E/45，第 44 页查图 37，第 68 页查 T01/S30，第 70 页查 E-S21。原入口 E/44、K07、Q34、Q43 不作对应句的证据。尤其要区分 2013 年 80APO 和 2016 年 80ED 两个交易帖。

## 复现

从仓库根目录运行。第一条只用标准库。第二条显示正文与附录的联动，第三条跨页显示第 31、32 页。

```sh
python -B tools/check_candidates.py
python -B tools/check_candidates.py --show CNH-002
python -B tools/check_candidates.py --show CAND-P031-L008
```

[补充来源](candidate-sources.csv)列 9 个新键。[文件指纹](candidate-documents.csv)列 14 份 PDF 和 3 张参数图。PDF 从第 1 页起，图中纵向像素从 0 起，范围包括两端。回查[原有来源表](../../research/editorial/F-9975883fea32.csv)要同时对键和网址，同名键可能指向不同文件。

有 9 份 PDF 与仓库原件逐字节一致，默认重验。另 5 份 PDF 和 3 张图只存来源与摘要。已另行取得这些文件时，在同一目录按 SHA256 小写前 12 位加 `.pdf` 或 `.jpg` 命名，运行 `python -B tools/check_candidates.py --external PATH`，需 PyMuPDF、Pillow。程序复算摘要、页数或尺寸，不联网，不作图权判定。文件一致只证明所核版本，史料解释仍须逐条核读。

**English** · ED-02 follow-up. The 173 screening leads cover 187 locations. Retain 84 within scope, qualify 30, seek evidence for 24, propose changes to 31 and refer four to earlier proposals. One additional annex edit keeps the conflicting recipient names in Meade's disclosures visible. All changes remain proposals pending independent review and editorial approval.
