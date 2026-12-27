# P0、P1 并行分工与合并顺序

[总表](../tasks/BOARD.md#stage) · [八项复核结论](current-work.md#results) · [开放任务](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues)

**认领前**　先看对应 Issue 最新留言。以下编号只划分范围，不表示仍空闲。任务已满足验收条件时不要重做。没有原件或访问条件时跳过。未认领者可先查在途 PR，独立复核自己没有整理过的材料。

在原帖回复 `认领｜子项｜整理或复核｜账号｜基线 SHA｜预计交付｜涉及文件`。刷新确认没有同范围认领。每人一次一项。交付回复 `编号｜提交或留言链接｜原件定位与限制｜检查结果｜待谁处理`。撤回或延期更新原留言。

## P0 · 交接与阻塞

A1–A3 已完成核收，保留为历史流程。当前只跟进 C1、C2。

| 原帖及编号 | 执行者与动作 | 完成依据 |
|---|---|---|
| [#19](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/19) A1 | 维护者核对 #18 的 #9 重叠记录、旧 PDF 说法与 #10 的合并 SHA | 在 #18 列出核对结果和未决差异，不再要求协作者重复报告基线 |
| #19 A2 | 独立测试者以最新 main 试合 #18，核对任务表变化 | 有历史提交 9ac9327 时运行 python tools/check_handoff.py --base。另跑默认检查，区分缺历史与真实不一致 |
| #19 A3 | 维护者等 A1、A2 和草稿就绪后验收 | 记录最终 SHA、检查和失败项处置，更新 PR-10 行后再关闭 |
| [#20](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/20) C1 | 仅原分派人核对 S-C | 提供可公开的原任务依据或明确无记录回复。无人回复保持等待 |
| #20 C2 | C1 后由总编对照范围、版本与验收记录 | 记录核收或重派决定和理由。在此之前不作 BASE-06 最终裁定 |

## P1 · [#21](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/21) 只补缺件

| 编号 | 唯一核查对象 | 交付边界 |
|---|---|---|
| S1 | SW1 第 31 楼 | 给出原文定位、编辑时间及转罩方法。区分检查方法与实测结果 |
| S2 | SW1 第 35、50 楼 | 与第 31 楼逐一比对，标出转引或新增观察。不能将转引计作独立样本 |
| S3 | CFF 第 26 楼 | 定位镜号、时间起算点及是否改变已有时序 |
| S4 | CFF 第 33 楼 | 区分作者自述和引用，注明是否影响 CFF 与 AP 的归属 |

先查 [SW1 记录](../review/decisions/cross-checks.md#rev-0036) 和 [CFF 记录](../review/decisions/cross-checks.md#rev-0085)。S1 至 S4 可分头读，S2 的转引判断需第 31 楼原文。每项在 #21 交楼层永久链接或存档、短摘要、结论影响。无法访问保留待核。没有正文变化只回帖，不为每楼新建 PR。

## P1 · [#22](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/22) 存量候选

仅限持有本地记录者。按 URL、版本、主张区分候选，保留运行定位。下列是一次快照的分母，不能当作独立史料数量。禁止扩搜型号或公开原始日志。

| 子项 | 已有对象 | 候选组 | 含恢复副本的记录数 |
|---|---|---:|---:|
| H01 | Askar FRA400 | 6 | 46 |
| H02 | Askar FRA500 | 5 | 35 |
| H03 | Askar FRA600 | 7 | 49 |
| H04 | S50 | 2 | 6 |
| H05 | S50 Pro | 4 | 12 |
| H06 | Sky-Watcher Evostar 72ED DS-Pro | 2 | 6 |

各批只交四类计数及可公开索引。按冲突待核、重复或同源、可补缺口、暂不匹配的顺序确定唯一主类，另保留关联标签。匹配项须写任务号和能改变的判断。无匹配也可结项。

- H07 由整理人汇总六批，核对 26 组、154 条定位，跨批同源另标，未匹配项留本地。
- H08 由另一人仅对获准公开的匹配和冲突摘录回看原件。无可公开材料时等待，不能据计数批准史实。

## 每批合并

1. 维护者从最新 main 检出临时分支。记录 PR、实际 head SHA、依赖和原认领链接。草稿、未经复核的脚本和缺前置条件的改动分别等待。
2. 运行 `python tools/pr_overlap.py origin/main REF1 REF2`，将 REF 换成已抓取的本地 PR 引用。按输出检查共享路径。重叠仅提示人工核查，不等于文本冲突。脚本不联网、不改分支。
3. 先合被依赖项。无重叠的独立项可并行审阅。同文件逐项试合，每次刷新基线。冲突时逐段保留来源与反证，不整文件覆盖。作者提交单项材料，维护者集中更新 BOARD、PROGRESS 和总目录。
4. 在合并结果上运行 `git diff --check origin/main...HEAD`、`python tools/check.py` 和受影响专项。成批交付另跑 `python tools/check_roadmap.py`。记录未覆盖的外部原件。上游或 PR 变化时重查受影响项。
5. 所有主线变更走 PR，满足 GitHub 审核和检查后再合并。整合 PR 列原提交与复核链接，保留贡献记录。核对 main 实际内容、原 PR 状态并回填 Issue。只关闭达到整体验收条件的任务。出现回归时暂停依赖项，单独提回退 PR，保留原始交付。
