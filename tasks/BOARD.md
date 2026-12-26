# 协作任务总表 · Task board

2026-12-26 核对。主分支基线 5f9d9f1，研究快照 [#9 · fb27a6f](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/9) 和 [#10 · 9c7c15d](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10)。[逐段复核](REVIEW.md) · [路线图](../ROADMAP.md) · [进度记录](../PROGRESS.md)

**先查再领。** 勾选表示该行所述产物已有记录，不代表合并、科学裁定或出版许可。空框也可能正在做，最新认领以关联 Issue 或 PR 的留言为准。评论不会自动同步到 Markdown。

1. 搜索任务号、来源键、型号与页码，打开对应讨论和在途 PR。相同楼层、同一原件的转载只算一份。已有认领时先联系原认领人，只补缺项。
2. 在下列对应讨论留言，格式为「认领｜编号｜范围或来源键｜负责人｜预计交付｜依赖」。刷新确认无冲突；同一范围以最早有效认领为准。撤回或延期更新原留言。逾期先询问，不自动抢占。
3. 交付回复「交付｜编号｜成果链接和版本｜证据位置｜反证或缺口｜待复核人」。维护者在同一 PR 更新本表及 PROGRESS，变更依赖才改 ROADMAP。明确放弃时留言释放。独立复核须由另一人完成。
4. 基线变化先比较版本，新增行按定位合并，保留原勾选。每个新段仅在 REVIEW 建一个框。未决问题保留原编号，勿把提案号当成第二个任务。

## L02

[认领 #4](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/4) · [原任务](L02.md)

- [x] L02-01　115 mm 三片镜三处楼层已在 #4 留档，来源键 L02-CN514014。
- [x] L02-02　#10 已扩查 28 个楼层及 8 项报价，含 AT130 与 Meade。复用 L02-posts.csv、L02-prices.csv。
- [ ] L02-03　对照 #4 三处摘记与 #10 楼层号，交一张对应表，标明转引关系和差异。
- [ ] L02-04　只查 2015 年 AT130 试镜与销售批次能否对应。交带日期的批次依据，缺证时记录检索边界。
- [ ] L02-05　按 #10 的 APM-prices.csv 复算 140 mm 套装报价，逐笔标币种、税费和附件。生产归属交 M01。

## L07

[认领 #5](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/5) · [原任务](L07.md)

- [x] L07-01　#5 与 #9 已交天虎 70SA（2014–2016）10 个主题及价格附件。
- [x] L07-02　#10 的 L07-events.csv 已扩至 13 个主题、59 条楼层记录，含 305745、305961、305969。不要重抓全帖。
- [ ] L07-03　按主题号和楼层合并 #9 与 #10 对应关系，只报新增、冲突和未覆盖行。
- [ ] L07-04　核 2014 年 6 月预定海报的两档配置及标价；另列可核实付凭证，缺证留空。
- [ ] L07-05　对照 11 月批次和 12 月补发记录，交一张批次关系表，不能关联的分列。
- [ ] L07-06　将 2016 年 9 月 28 日公告与二稿第 139 页逐句对照。交出厂调校原话、承诺边界和页内位置。设计分工交 M01-03。

## M01

[认领 #6](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/6) · [原任务](M01.md)

- [x] M01-01　#6 已有六份工程史料摘记，未认领 70SA 主案。
- [x] M01-02　#10 已交 70SA 八项分工、395 协议对读、博冠合同与 140 mm 样镜调查。
- [ ] M01-03　复用 L07-06，按 M01-roles.csv 逐项标明装调、光学计算、设计批准的证据等级，不再抓论坛。
- [ ] M01-04　核两版 395 协议的供图与销售例外，交条款号和适用主体对照。
- [ ] M01-05　复查博冠七笔合同的日期、币种和金额，只交差异清单。
- [ ] M01-06　比对 140 mm 样镜和量产规格的后焦、配对玻璃与日期，输出版本表。报价引用 L02-05。

## 二稿复核与交接

在 [#10](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10) 认领下列子项。查 [#10 复核导读](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/README.md) 和[二稿原件](../originals/draft-2.pdf)。旧记录中的 PDF 缺失是当时状态。原件已入库，尚须实际对照。

- [x] BASE-01　166 页 PDF 与[原件索引](../inventory/originals.csv)已在主分支。重复文件检查另跟 [#11](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/11)。
- [ ] BASE-02　复核 fd90aa7 之后的三次增量，分别记录合同、附录、样镜是否可接收。不得沿用旧版本审查结论。
- [ ] S-C-01　只向原分派记录追溯，取得任务原文或明确的无记录回复。S00 的 S01–S16、任务 C、SC 编辑号不可直接映射。
- [ ] S-C-02　依赖 S-C-01。若找到成果，核路径、摘要、责任范围及验收记录；若无从确认，由编辑决定是否重新分派，不推断已完成。
- [ ] PDF-01　从 #10 的 592 条文献中提取同名多网址候选，按 PDF 实际链接交差异表，不重建书目。
- [ ] PDF-02　按 annex.csv 核第 119 页起年表的 49 处栏界，交定位、栏名和更正值。已有逐段任务只引用结果。
- [ ] H01-01　在 [#1](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/1) 核 H01-ed80.md 所引会刊刊期和页码，区分广告、评测与上市日。
- [ ] H02-01　在 [#2](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/2) 核 H02-115.csv 两支 115/805 镜尾规格及手册版本，勿重复 L02 楼层整理。
- [ ] S01-T-01　在 [#3](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/3) 独立复算 161 μm 示例，列参考面与温差。结论回填 B2-P080-L010，勿另开同段审查。

### 逐图核对

以 [rights.csv](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9c7c15d3b67e46645bc4927fee09277fa4843755/review/figures/rights.csv) 台账号分批。每批交 PDF 页码、实际图版、候选原件 ID、裁切差异、授权证据或未知。只核对已有候选，不以来源网址代授权。

- [ ] FIG-001　图 01–10
- [ ] FIG-011　图 11–20
- [ ] FIG-021　图 21–30
- [ ] FIG-031　图 31–40
- [ ] FIG-041　图 41–50
- [ ] FIG-051　图 51–60
- [ ] FIG-061　图 61–70
- [ ] FIG-071　图 71–80
- [ ] FIG-081　图 81–90
- [ ] FIG-091　图 91–100
- [ ] FIG-101　图 101–109

### 编辑关口

先完成[逐段清单](REVIEW.md)中的六段 P1，再按页分派。每段单独认领，勿整章占用。

- [ ] ED-01　汇总六段 P1 的独立意见和证据，逐段标注采纳、改写、搁置或驳回及理由。
- [ ] ED-02　其余逐段复核返回后，查同段提案冲突、替代关系和未覆盖项，列未决清单。
- [ ] ED-03　按路线图确认 S-C 处置、史实与科学审定、拟用图权及编辑许可；明确可改范围后才启动写回。
- [ ] ED-04　写回后按定位逐项复查数字、公式、图注和链接，留下前后版本及复核人。
