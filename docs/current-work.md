# 折射镜二稿 · 认领与交接

[按主题查待审材料](review-index.md) · 认领前先看同题 PR 的原件定位和未核范围。

[本轮分工、依赖和合并顺序](parallel-review.md) · 先看对应 Issue 最新回复，历史任务不重复认领。

[阶段范围](../tasks/BOARD.md#stage) · [参与指南](agent-guidelines/README.md) · [交付声明](agent-guidelines/submission.md)

任务表确定范围，Issue 留认领和交接，PR 保存可复核的改动。下表不另记实时状态。旧专题 #1–6 已归档。只处理 P0、P1。

| 入口 | 谁能接 | 交什么 |
|---|---|---|
| [#19](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/19) | 上轮协作者、维护者 | 实际 main SHA、旧分支及未提交差异、检查与验收记录。新改动走新 PR |
| [#20](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/20) | 原分派人、总编 | 原任务或明确无记录回复，再决定核收或重派。旁人不要重搜 |
| [#21](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/21) | 资料整理人、独立复核人 | 先查下方复核进度，仅补未核原件或明确反证，S-C 未处置前不作最终裁定 |
| [#22](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/22) | 本地记录持有人、获准查看脱敏摘录的复核人 | 先整理 26 组，再核匹配项。无材料者等待，不自行重采 |

<a id="results"></a>
## #21 复核进度 · 2026-12-27

八项均有独立意见，尚未写回书稿。下表记录审查范围，认领前查看最新留言。只在补到原件或发现反证时重启，勿重派整轮任务。

| REV | 已核范围与下一步 |
|---|---|
| [0019](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/27#issuecomment-8119551865) | 同心、偏心与首触算例成立，不能外推接触后压力 |
| [0021、0027、0087](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/21#issuecomment-8119567452) | 运输复测只说明复测时对准。重复星测图不能配对。法兰调节图不能证明玻璃预紧。三项保留证据限制 |
| [0085](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/26#issuecomment-8119551877) | 约 20 分钟属 AP 星测。CFF 续帖 26、33 楼未独立核，仅补续帖原文 |
| [0088](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/28#issuecomment-8119551876) | 分版引用 14.5 与 14.3。默认脚本不能代替原表栏位核对 |
| [0036](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/25#issuecomment-8119091577) | 两处 3–4 mm 指不同量。仍可补 SW1 第 31、35、50 楼原文，勿重测照片 |
| [0130](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/24#issuecomment-8119091575) | 以 1620 mm 为分母才有小于 162 μm 的换算。原厂取差定义仍缺 |

#19 的基线回报与交接记录已核收。#20 等原分派人回复。#22 仅限授权整理既有候选。以上均不授权开新专题。

## #21 原始问题与复核依据

先看[四处判据和既有证据](../review/decisions/cross-checks.md)。仅在会改变措辞时补原件。没有数据可直接交限制说明。

| 二稿定位及 REV | 有价值的补充资料 | 独立复核须回答 |
|---|---|---|
| 80.4 · 0019、0021 | [首触计算](../review/calculations/cross-focus.md)之外的实物支承图、偏心量、温度范围 | 哪些条件允许把直径差除二？哪些记录只支持运输限位？ |
| 81.1 · 0027、0085、0087、0088 | 同支样镜重装前后、退罩时序、环境及镜温、预紧与接触结构。旧版 OHARA 已取回，见[版本对照](../review/calculations/S01-T.md#ohara) | 将重装与热适应分开。材质能否推出压力？按版次和温区解释 14.5 与 14.3，勿把相同快照当独立测量 |
| 82.3 · 0036 | [现有存档](../research/cases/forum-versions.csv)之外的原测试记录，附样镜、载荷、仰角、伸长量及重复装夹条件 | 两个 3–4 mm 分别测什么？分开激光落点与全照明场，不能混用两支样镜 |
| 99.2 · 0130 | [已有目录和读图](../review/calculations/edt.md)之外能定义参考波长、焦距分母和取差规则的原注 | 独立复算不等式，说明哪些仅为条件换算，勿靠反复读图补定义 |

## 一次只接一个缺口

1. 读最新留言，按「认领｜任务号和 REV 或候选组｜资料或复核｜负责人｜基线 SHA｜预计交付」回复。刷新核对，同一角色与范围不重复认领。延期、退出在原帖说明。
2. 资料人交「原件版本与定位｜支持的最窄结论｜反证或限制」。另一人回看原件，交「复算条件与单位｜建议措辞｜保留理由｜复核人」。私有资料只交获准公开的摘录和索引。
3. PR 引用对应 Issue 和子项，附检查结果与下一步。单个子项用 Refs，勿自动关闭整张任务。维护者核齐子项再关闭。交付、独立复核、总编裁定分开记录。
4. 若只会增加同源转载、末位精度或相似试排，记下已有依据、未决限制及重启条件，停止。无可接项即结束本轮。未经编辑许可不改书稿。
