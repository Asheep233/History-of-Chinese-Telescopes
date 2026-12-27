# 《从 80ED 到 180SAW》二稿复核导读

[路线图](../ROADMAP.md#scope) · [二稿章节](../manuscript/refractors/chapters/README.md) · [科学与史实改文](decisions/README.md) · [图证与授权](figures/README.md) · [English](#english)

**2026 年 12 月 27 日交接**　按[七项待办](handoff.md)查需要补的证据或裁定，先对读[六段优先问题](decisions/priority.md)，再看[按选片范围区分的图注](figures/retained.md)。

**2026 年 12 月 26 日，交编辑复核。** 三个优先问题各有一项有范围的调查。最容易复查的是 70SA 的调节器。2014 年的厂商回复和 2016 年的开售公告都谈到出厂调节。只读 2021 年的回顾，容易把 V3 当成首次。下面可以从原帖追到第 139 页的建议，再看哪些证据还缺。原书未改，第三稿未启动。

[生成离线对读页](decisions/reading.md) · [六段优先意见与其余未决项](decisions/remaining.md) · [按页查建议替代和撤回](decisions/conflicts.csv) · [29 处联读](decisions/linked-edits.csv) · [39 处命题补核](decisions/claims.md) · [173 条候选复读](screening/assessment.md)

[二稿原件及 2,318 处定位复查](screening/pdf.md) · [书目实际链接](screening/pdf-links.csv) · [附录分栏与空值](screening/pdf-columns.csv) · [S-C 派发线索](S-C.md)

[逐章补漏的 82 批](screening/batches.md)覆盖原 B、D 命题和逐段复核之外的 1,941 处。按[候选索引](screening/candidates.csv)追查 173 条陈述，或用[逐行结果](screening/index.csv)查每批为什么没有另立项目。

## 先选一个问题

| 问题 | 本次核到哪一步 | 可以改变判断的证据 |
|---|---|---|
| [L02 · 2015 年的 AT130 和 Meade 是一家做的吗？](../research/cases/L02-clone-wars.md) · [28 楼](../research/cases/L02-posts.csv) · [8 项报价](../research/cases/L02-prices.csv) | 第 16 楼的引文能追到一支 AT130 试镜。样机调焦座与 Meade 旧手册有别。两品牌的批次工厂仍未知 | 同批采购单、镜座号与工厂记录。目录快照的索引仍缺正文 |
| [L07 · 70SA 何时发货、何时补件？](../research/cases/L07-70sa.md) · [59 条记录](../research/cases/L07-events.csv) | 2014 至 2016 年的 13 个主题。先看 6 月收镜自述，再看 11 月新批次与 12 月补发。两次“第二批”不能直接对应 | 可判明批次的装箱清单、签收和同件复测。报价与实付分列 |
| [M01 · 谁决定 70SA 改版？](../research/cases/M01-70sa.md) · [八项分工](../research/cases/M01-roles.csv) | 厂方说明连接了减重、调整和用户反馈。可查到厂方如何描述改版与调校。光学计算、设计批准人未定 | 两代处方、变更单、装调标准或可按型号核查的访谈 |

L02 延续 [#4 原有的 115 mm 整理](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/4)，增加整帖、130 mm 与转引核对。L07 以 [#9 的主题清单](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/9/files)作线索，逐页回查并追到 305745、305961、305969。原有调查和本次查得的同一楼不算两份独立证据。M01 的 70SA 分工与 [#6 其他产品的工程案例](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/6)分开。

## 怎样复查第 139 页的一句

1. 打开 [2014 年 11 月 21 日厂帖第 1 楼](https://bbs.imufu.cn/thread-302451-1-1.html#pid3671087)以及[同帖 12 月 1 日第 7 楼](https://bbs.imufu.cn/thread-302451-1-1.html#pid3676645)。前者写出厂调节，后者谈补发。用主题号 302451 及楼号在 L07 表找发帖时间、角色和限制。
2. 看 [2015 年 2 月 2 日用户原帖](https://bbs.imufu.cn/thread-305961-1-1.html#pid3717481)中换接环与调倾的先后。另看 [2016 年 9 月 28 日二代公告](https://bbs.imufu.cn/thread-382222-1-1.html#pid4143625)。[M01 分工表](../research/cases/M01-roles.csv)把出厂操作、用户测试和设计批准分列。原文对比与保留意见见[论坛复查](independent/forum.md)。
3. 用 `B2-P139-L003` 回到 [S00](../research/science/F-bddb7fee13b6.csv)，在 [HI-035](decisions/history-changes.csv) 和 [SC-126](decisions/science-changes.csv) 查两处原句。前者建议去掉“增加”暗含的起始时间，后者据[参数图](../research/cases/SR-70.md)明确 33 mm 为有效行程。命令 `python -B tools/check_changes.py --show HI-035` 可合看两处。
4. 检验反例。2014 年的调节与 2016 年的初校可能采用不同负载和基准。缺少工艺文件时，只能写各年厂方怎么说。若编辑采纳，还要检查第 88、107、112、117、140 页、图 109 与版本表，再登记实际写回和回归结果。

分开“发帖日／事件日”和“初校／复调”的办法可移用到其他产品。具体批次、行程、螺纹和报价只适用于本案。论坛复查记录中的本地历史号 `5ba2e67`、`856c652` 分别对应公开提交 `1ea0b41cb5`、`a340ceca3d`，提交身份元数据更新，两个版本各自的文件树保持一致。

## 同期记录与科学审校

- [H01 · Orion 80ED](../research/cases/H01-ed80.md)分开 2003 年 8 月的购买回忆、经销商日志，9 月广告线索与 11–12 月号可查到版面的报价。[独立查源](independent/H01.md) · [证据表](../research/cases/H01-ed80.csv)。[H02 · 115 mm](../research/cases/H02-115.md)联查[两地目录的九项差异](../research/cases/H02-115.csv)，留存行程冲突。
- [180SAW](../research/cases/SR-180.md)将 7 月预告、9 月厂商回复和截至 12 月 26 日可见的产品资料分开。两幅点列图的 [18 对读数](../research/cases/SR-spot.csv)与[独立读图](independent/SkyRover.md)可交叉核对。参考点标注不同，共用处方、出货和实拍仍待证。
- [S-A](calculations/S-A.md)重算 142 个值，另查 21 个谱线值。[S01-T](calculations/S01-T.md)从机械参考面区分管长、径向间隙与光学焦移。[A 复查](independent/A-review.md) · [温度复查](independent/T-review.md)。
- [S-B、S-D](calculations/BD.md)复算和对查 305 行。[问题单](decisions/queue.csv)与[命题表](decisions/claims.csv)分别记录两类意见。先看[六处 P1](decisions/README.md)，再看[七条未匹配判断](decisions/gaps.md)。附加核查在首次比对之后，不能视为全盲。尚需专业复核与编辑裁决。
- [S-C 搜索范围和复跑方法](S-C.md)列出历史版本、公开 Wiki 和未取得的材料。尚未定位可交叉审定的成果包。[原件](../originals/draft-2.pdf)现已对照 166 页。[图版核对](figures/plates.md)含封面复用、5 份 SVG、25 处多址拼接和 5 处本机地址。[109 对图注和署名](figures/rights.csv)均未放行。材料归档、书稿授权和编辑批准分别记录。

## 复跑与声明

```sh
python -B tools/check.py
python -B tools/check_roadmap.py
```

第二条含第一条，在项目根目录用 Python 3.10 以上运行。执行结果列出各检查和总数。加 `--verbose` 查看算例和 S-C 搜索输出。比对 54 份原件的查阅记录，其中 18 个摘要与档案相符。离线测试检查键、散列、算术、覆盖和片段位置，不能代替重开网页或核对图文授权。五个 AiryLab 报告另在本地核对过，复跑参数见 [BD](calculations/BD.md)。初轮外查文件不随本次复核新增。上游公开的原件随仓库读取。

本次为 GPT-6、Codex desktop（版本未知）未评级试做，未获主编任命，无已知厂商利益关系。使用公开检索、网页和论坛、PDF 页面渲染、图件目读、Python 和 Git。不同复核记录来自分开的同模型会话，适用范围和先后次序见各自说明。主稿作者与专业审阅者尚未对本次建议作决定。

[准入试做 A–F](../docs/agent-guidelines/qualification.md)可按以下路径评分。A 查 H01 的两种日期界限。B 查 H02 与 L02 的版本和同厂反例。C 查 L07 的 pid 及编辑日期。D 查 L02 的 514014 → 513701 → 511705 和 L07 的 305969 → 305961 → 305745。E 查校准起始时间、Askar 净重与玻璃目录冲突。F 查关联 CSV、[证据键](decisions/sources.md)和上述命令。评分和准入范围由维护者决定。

## English

The three priority cases trace a 2015 AT130 test unit, a 2014–16 70SA timeline and the division of design responsibilities across two generations. The manufacturer described adjustments before V3. The available evidence does not establish the optical designer or final approver. The [proposals](decisions/README.md) are reversible previews of draft-two excerpts. The [image ledger](figures/README.md), [S-C search](S-C.md) and specialist review remain open. No manuscript edits or release decisions are included.
