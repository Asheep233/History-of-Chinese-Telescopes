# 图 79、81、82、86 引的是哪一版 OHARA 资料？

[用图清单](rights.csv#L80-L87) · [材料表、URL 和完整摘要](../calculations/material-sources.csv#L2-L6) · [图 81 裁切核对](manuals.md) · [图件与来源组](permissions.md) · [文档字段复查](../S-C.md)

**2026-12-27 · ED-03 备查**　四幅图的 OHARA 地址都指向 25-04 资料。三个牌号的单页与合订本对应页内容吻合，重复引用不增加独立来源数。2023 年版另有一条权利标记，不能把它移给这四幅图。没有改动图权状态。

## 两版分别查

1. [2023 年 5 月目录](https://oharacorp.com/wp-content/uploads/2023/06/ohara-pocket-catalog-2023-05.pdf)有 118 页，1,635,686 字节。再次取回与原件 F-7d4f5f0cde7a 摘要相同，对应 T07-C001 和 A-O23。其 XML 写有 `xmpRights:Marked` 为 `False`。[Adobe 字段说明](https://developer.adobe.com/xmp/docs/xmp-namespaces/xmp-rights/)把这个值解释为将该资源标作公有领域。保留这一线索，同时保留[原表第 2 行](../../research/images/F-27bb419bbcd6.csv#L2)的内部查阅限制。没有另行查明标记者、适用范围或所含各项材料的权利。历史物性数值可回[第 26 至 27 页](https://oharacorp.com/wp-content/uploads/2023/06/ohara-pocket-catalog-2023-05.pdf#page=26)核对。
2. [25-04 合订本](https://oharacorp.com/wp-content/uploads/2025/04/all-detailed-data-20250418.pdf#page=39)有 151 页，10,943,860 字节。与以下三份单页均按材料表核对字节数与摘要，四件未见上述标记，三个对应页都印有 OHARA INC. 保留权利的声明。另查本次使用图号、出处和版本，未见本书转载放行记录。缺字段本身不能判定许可状态。

|牌号与原厂单页|合订本 PDF 页|72 dpi RGB 摘要前 16 位|144 dpi RGB 摘要前 16 位|二稿台账中的 OHARA 地址|
|---|---:|---|---|---|
|[S-FPL51](https://oharacorp.com/wp-content/uploads/2025/04/esfpl51.pdf)|39|`708e43d3a91a297c`|`d75cc4b23b54d392`|图 79、82、86 引合订本|
|[S-FPL53](https://oharacorp.com/wp-content/uploads/2025/04/esfpl53.pdf)|40|`36b487fa13206c4c`|`00178fa61ba77c45`|图 79、81、82、86 引单页|
|[S-FPL55](https://oharacorp.com/wp-content/uploads/2025/04/esfpl55.pdf)|41|`af059a21c4d53233`|`85b11723700d9af5`|图 79、82、86 引单页|

图 81 是截页，另核转载与裁切。图 79、82、86 是重绘，另核数据来源、编辑者及本次使用条件。表中只处理 OHARA 的部分，其他厂家和编图本身须分别核。S-FPL51 单页是比对件，未替换书中合订本链接。

## 本地复核

在仓库根目录运行 `python -B tools/locate_metadata.py --ohara 路径/合订本.pdf 路径/S-FPL51.pdf`。另两张单页和 2023 年版从原件索引取。程序不下载、不写出图像，依赖 PyMuPDF。先比页面大小、牌号和完整抽取文本。关掉批注与透明层，在本次环境下得到 596 × 842 和 1191 × 1684 像素，两档均逐像素一致。表中是每页原始 RGB 字节的 SHA-256 前缀，渲染器变更可能影响摘要。判定用同次运行的两份完整字节，不能推出不同 PDF 文件的字节或权利相同。

**English**　The 25-04 single sheets for S-FPL51, 53 and 55 match pages 39–41 of the compilation in extracted text and rendering at both resolutions. A metadata flag in the separate May 2023 catalogue cannot settle the rights for these four placements.
