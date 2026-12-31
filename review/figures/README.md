# 第二稿 109 幅图的来源与使用条件

[图源校样](credit-proof.md) · [十处图表校样](proofs.md) · [留图时的 57 条图注备选](retained.md) · [图 102 与图 27 的错配](redcat.md) · [本地图版核对与撤图预演](atlas.md) · [135 项使用条件](permissions.md) · [Scope Views 与图 99 的署名](scopeviews.md) · [AstroBackyard 的 18 处用图和鹰状星云](astrobackyard.md) · [36 幅合成图的 81 处分幅](panels.md) · [七处说明书与参数页](manuals.md) · [31 幅图的引文与比例](charts.md) · [110 个使用位置与撤图备选](alternatives.md) · [合成图分项与 12 组三版本对照](components.md) · [11 幅图的读数和来源比对](readings.md) · [逐图台账](rights.csv) · [30 条直接链接与站点使用要求](versions.md) · [第二稿署名](../../research/science/F-b1909189c094.csv) · [T07 总索引](../../research/images/F-e58566967f92.csv) · [原权利表](../../research/images/F-ef53ac2209e9.csv) · [复跑脚本](../../tools/figure_rights.py)

**截至 2026-12-26，未找到可以据以放行的逐图授权文件。** 109 条图注与 109 条署名均可回到第二稿。已将[原 PDF 图版逐图对回](plates.md) 104 份 T07 档案和 5 份 SVG，封面与图 07 分开记用途。这里记录的比对只涉及出处、内容及现有权限证据，不作法律认定。

## 从哪一行查起

`python tools/figure_rights.py` 核验 342 件 T07 图录的图片 ID、源键、来源、署名、权利状态、路径和原件 SHA-256，随后按图注号检查 `rights.csv`。加 `--write` 仅重建此表。图号按文本导入，保留前导零。`record_id` 指向 [data/images.csv](../../data/images.csv)。该表的 `file_id` 指向索引表本身，图件原件须以 `rights.csv` 中的 `archive_file_id` 对[公开索引](../../inventory/originals.csv)的 `file_id`，再按 `repo_path` 和完整摘要取件。新表未复制图片。

| 匹配方法 | 数量 | 还不能确认的事项 |
|---|---:|---|
| 署名明确附有旧图号，与 T07 来源键一一对应 | 73 | 核是否重排、重绘或裁切，不能用新图号直接拼 T07 编号 |
| 型号与完整画面说明在 T07 唯一吻合 | 28 | 第 41–68 图仍要核真实图面、当前选片与署名 |
| 专利附图、同期报道照片、预告海报三项人工对读 | 3 | 见下表。来源材料与第二稿实际排版须分开核实 |
| 第 94、96、98、106、107 图标作依据数据绘制 | 5 | 已逐幅核对 SVG 的 46 个标注和基点。核绘制者、数据和底图，未强行匹配 T07 |

图库有 260 条未取得出版许可、45 条待确认转载、31 条原稿重绘待核、6 条明确要求事先书面许可。仅统计第二稿候选，6 条有书面要求、26 条为旧稿重绘、72 条其他图件，外加上述 5 幅稿内绘图。未将图库全数当作第二稿选片。

## 会影响正文或选片的核对

| 位置 | 查到的材料 | 对编辑的建议 |
|---|---|---|
| 图 02、07、10、11、12、13 | 分别对应 T07-F0003、0001、0010、0011、0012、0015。封面也用 F0001。[80mm.pdf 首页](https://www.cloudynights.com/documents/80mm.pdf#page=1)与[ed80f.pdf 首页](https://www.cloudynights.com/documents/ed80f.pdf#page=1)均有事先书面许可要求。[核过的字节](../../research/cases/history-sources.csv)为 T07-C018、C014 | 无凭据先撤图，保留事实及出处。申请需覆盖实际选片、裁切和媒介。 |
| 图 19，B2-P029-L004、005，REV-0004 | T07-F0084 所指[专利 PDF 的说明 p.4](https://patentimages.storage.googleapis.com/89/4c/4f/e9e844a92319f1/CN2658763Y.pdf#page=4)和[附图 p.7](https://patentimages.storage.googleapis.com/89/4c/4f/e9e844a92319f1/CN2658763Y.pdf#page=7)。原 PDF 摘要与 T07-C012，F-9fd91d3b1366 一致。图 1 是 90°，图 2 为图 1 的侧剖，图 3 是 45° | 正文“三个角度”及图注“三个观测角度”改为“三幅剖视图展示 90° 和 45° 两种观测位置”。原图库“三个姿态”也应加勘误。不可从该图推出已量产。 |
| 图 45 | T07-F0145 与 F0133 有同画面提示。两条记录具有不同文件摘要 | 核是否同一底片。图注中的内部选片说明移至工作记录。 |
| 图 78 | T07-F0087。Dennis Di Cicco，2005-04-07，[Celestron Sold (Again)](https://skyandtelescope.org/astronomy-news/celestron-sold-again/)收录文字将摄影署名归给 Rick Fienberg，建筑在加州托兰斯。首查时报道直开 403，后已[核三版原图说及网页小图取景](permissions.md#图-78-实际要核哪张照片)，[640×480 原图](https://skyandtelescope.org/wp-content/uploads/celestron_bldg_l.jpg)可读，SHA-256 与 F-7de2d19ec2a6 一致 | 留意撰稿、摄影和刊物是三个不同字段。画面不能证明苏州的制造工序。 |
| 图 95，REV-0129 | 署名旧图 66 → T07-F0066（F-e858b83da353，1392×461）。[厂方公告](https://skyroveroptics.com/blogs/blog/coming-soon-sky-rover-180apo-pro-astronomical-telescope)的[点列图](https://cdn.shopify.com/s/files/1/0661/3873/4829/files/180dian.jpg?v=1702546955)与 T07-F0121 所存网址相同，1080×820。现版 SHA-256 为 `48a28e19bec755fcb72329d7bbbd7ece7c4b12775baf49cbc87eb100fd4727e3`，不同于旧档 F-01d4fc7665e6 | 原件下角标有 180 APO PRO 加 0.8 倍专用减焦镜，六格 IMA 从 0 到 27.500 mm。55 mm 从径向像高换算。不能用图版排布测量像圈，也不能从点列图证明口径照度。三个文件不能按字节等同或重复计证。 |
| [图 108](180SAW.md) | B09、稿内署名和海报说明指向 T07-F0083（768×1851）。[2026 年 7 月相关讨论](https://www.cloudynights.com/forums/topic/1004573-sky-rover-180saw-announced/)收录文字含[外链](https://www.facebook.com/photo/?fbid=1023750686700151&set=a.186728710402357)，图页未能打开 | 不能当作与存档海报相同的文件。仍待核原始发布、日期、作者和授权。预告不证明交货。 |
| 图 109 | 旧图 76 指向 T07-F0076。2016 年参数附件另有 [T07-F0096 的核对](../../research/cases/L07-70sa.md) | 现款细节只用于对应版本。不可倒推一代镜组或沿用工艺。 |

## 交付时的权利记录

`permission_document` 空白表示未核到可用凭据。`publication_status` 为现有资料快照。将来收到许可，另存限权凭据，以不含通信及私人信息的凭据号回填独立流水。记录图号、文件版本、作者与授权主体、署名要求、裁切或修改、语言、地域、纸本或电子版、期限、审批人及核对日期。替换或重绘另给版本和来源，重跑图题、图源及跨页引用。没有向第三方发出请求。

**English** · All 342 catalog records agree with the existing rights ledger. The PDF was matched to 104 T07 images and five SVG drawings. Cover use needs its own clearance. No permission file has been confirmed. Source matches and image licences are separate checks.
