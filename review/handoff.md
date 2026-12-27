# PR-10　折射镜篇交接与验收

[总表](../tasks/BOARD.md) · [#9](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/9) · [#10 草稿](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10) · [后续进度](../PROGRESS.md)

## 七项待办与复核入口

**截至 2026-12-27**　[主线总表](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/blob/9ac9327b38ebd555bbc14b1bf4a7a2203637b105/tasks/BOARD.md)写的 8 项是初次统计。逐行数，主线已有 9 项。本草稿保留全部 309 个编号和 9 个勾，增加 293 条交付记录，其中 178 处逐段复读、82 批补漏、11 批图件、22 项其他工作。**共 302 项有记录，7 项待办**。勾选只表示有材料可查。二稿和原始档案未改，未启动第三稿。

|编号|由谁接手|交接时核什么|
|---|---|---|
|PR-10|仓库维护者|核当前头提交、工作流和 [#9 合入后的楼层差异](../research/cases/L07-guides.md#分开保留两个版本的楼层统计)，登记实际验收版本。可与 S-C 追溯并行。|
|S-C-01|原分派人或持有原始记录者|核[已检索范围](S-C.md)。补任务原文、日期及来源，或由原分派人明确回复查无记录。公开回复可略去身份、地址等无关信息。|
|S-C-02|该项负责人及编辑|有交付包则登记路径、摘要、范围和验收依据。经上一步仍无法确认，由编辑记录是否重派。|
|BASE-06|各组审定人|在 S-C 处置后，沿[72 处交集](decisions/cross-review.csv)逐条核涉及哪些组、各自依据、分歧去向和审定人。可先查[四处保留意见与审读表](decisions/cross-checks.md)。另查 [112.8 返厂原帖](../research/cases/L07-use.md)与[三组开光图](../research/cases/L07-379932.md)。|
|ED-01|编辑与独立复核者|前项完成后对[六段 P1](decisions/priority.md)（另附[六个短版和接页](decisions/copyfit.md)）逐段记录决定和理由。旧意见不覆盖新措辞。协调人可先[分开生成独立审读材料](decisions/blind.md)，锁定后再对照[逐段选择与反例](decisions/priority-options.md)。|
|ED-03|编辑及图权负责人|核史实与科学审定、[逐图来源和许可](figures/permissions.md)、[按保留范围区分的图注](figures/retained.md)，明确可写回版本与范围。另查[第 112 页四幅星图](../research/cases/L07-fields.md)、[八处归因](screening/attribution.md)、[十处图表校样](figures/proofs.md)及[图源链接](figures/credit-proof.md)。撤图也要复查文内指代。|
|ED-04|实际写回者与复核人|在获准版本上改稿并登记前后版本、复核人和结果。按定位查数字、公式、跨页、图注与链接。[内存试读](decisions/reading.md)只供选读。收到实际新版后可运行[只读 PDF 比对](decisions/regression.md)，再核差异与重新分页。[换页后找图与图注](decisions/regression.md#换页后找图与图注)可区分移位、重图和画面变化。|

### 哪个版本经过了什么检查

**2026-12-27 · #17 之后。** 主库[合入 #17](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/17)时，主线从 9ac9327 到 [5b95e3e](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/5b95e3ef4d84c1a483929906ac74dcb314fb8ecd) 只变动了 `actions/checkout` 的版本。两版总表的 Git 对象同为 `f7bb04f783b47d12af9b18cf9e7c51a0c174fd55`。下列总表增量可沿用。[主线 push 检查](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/52055795648)已成功。此前本草稿 d52b157 的 [pull_request 检查](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/52055514684)查询结果为 `action_required`。同步 #17 后应按本草稿最新头提交另查。

用 `git diff --exit-code 5b95e3e HEAD -- .github/workflows/check.yml tools/check.py originals` 检查边界。继承主线工作流，检出用 v7.0.1，仍只运行 `python3 tools/check.py`。下文的旧运行和旧试合按各自提交留档。

- [已有的审阅](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10#pullrequestreview-6515393094)关联 fd90aa7。后续提交须另核。
- [98fe5a0](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/98fe5a0d4c173a40bd789698ddfa96252cdf93ee)在干净检出中通过 51 项离线检查。[该版线上工作流](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/52012982355)在 12 月 26 日 UTC 查询时为 `action_required`。请按 [#10](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10) 当前头提交重查，版本不同不可沿用。
- 2026-12-27 UTC 又查到 [aad6aa4](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/aad6aa41c516bab9ccd381614024447b5607d4bc) 的[线上运行](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/52015058710)为 `action_required`，查询时没有启动作业。[外部分支工作流的批准说明](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)供有权限的维护者核对。已获审阅、可干净试合、已运行检查要分别记录。
- 同次从主库 `refs/pull/10/merge` 取到临时试合 `238de97bb9ae525da9d766f0fdc6454a94dcff85`，父提交按顺序为 `9ac9327b38ebd555bbc14b1bf4a7a2203637b105` 与 `aad6aa41c516bab9ccd381614024447b5607d4bc`。试合与后一提交的树均为 `a0129cfc6ac360e06afd0e5419d1833f49b7f913`，干净检出下通过当时 52 项离线检查。该引用会滚动，以上仅记录这对版本。若旧试合对象已回收，仍可用 `git rev-parse 'aad6aa4^{tree}'` 对照内容。最终验收另记实际头提交、主线版本及线上结果。
- 交接版另增[总表检查](../tools/check_handoff.py)。在含主线历史的检出中运行 `python -B tools/check_handoff.py --base`，核编号、保留勾选、增量与条目文字。BASE-01 已将去重待合并更新为 #12 合入。下载包可省略 `--base`，核表内 332 个本地目标及其标题或行范围。11 个外部链接仅统计引用，不联网判断可访问性。
- 全套离线检查用 `python -B tools/check_roadmap.py`。按问题追证据可先读[第 139 页示例](README.md)。离线检查不验证在线权限、专业结论或编辑许可。

**English**　The draft adds 293 delivery records to nine already marked upstream. Seven items remain open. The maintainer can review the current head while the original S-C assignment is traced. Editorial decisions, image permissions and checks on a revised manuscript are still pending.

## 主线合入 #9 后

- [9ac9327](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/9ac9327b38ebd555bbc14b1bf4a7a2203637b105) 已合入 #9 的 1ab60ac，主线[检查成功](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/51985333154)。本分支在 2f9478c 同步，直接沿用主线进度与作者署名。时间线 Git 对象为 `f06386f87c4b786ab66332ebe0ff5d5cd3138ae9`，不同于下方旧试合的初稿。
- [合入版对读](../research/cases/L07-guides.md)按同一口径重算为 41 楼与 59 楼，其中共有 34 楼，各自独有 7 和 25 楼。另核 #14 的 6 楼及 2 楼引文上下文。仍保留旧稿的差集，不用新数字改写旧快照。
- [公开副本](ci02-public-copy.md)按主线脱敏规则核对。[另取的 1539b7e 下载件](screening/download.md)与 9ac9327 仅差进度和时间线，原件树一致。同步后未变更主线的原件、恢复程序、去重检查或 #9 正文。
- 维护者验收时可用 `git diff --exit-code 9ac9327 HEAD -- originals tools/check.py research/cases/L07-70sa-2014-2016.md research/cases/L07-302451-followup.md` 确认上述边界，再用 `python -B tools/check_roadmap.py` 复测。主线结果不代表外部贡献分支已获工作流批准。

## 对读时保留的历史版本

|工作|固定版本|可以据此核对什么|
|---|---|---|
|#9|[fb27a6f](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/fb27a6fe0cf1e85ba4ccb8d3c8ecb5329c05c8e0)|来源表、时间线、搜索日志、原提交声明和 12 月 15 日进度|
|#10 逐段起点|[9c7c15d](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/9c7c15d3b67e46645bc4927fee09277fa4843755)|[BASE-02](independent/base02.md)另核了 df0ab33、fa87109、9c7c15d 三个增量。24 个意见单独记录，适用范围不扩至后续改文|
|#10 补漏交付|[bd6ea67](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/bd6ea673763ce31e1469aa5c09e38b3f84d7ad8c)|独立干净检出 31 项离线检查通过。[该版线上检查](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/51979899759)于 2026-12-26 UTC 查得 `action_required`。该状态不表示已通过|
|#10 与 #9 兼容性|[84a94e5](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/84a94e531b172f4dd94c7b98c9f9e30f7e871f09)|[七楼复读](../research/cases/L07-review.md)及进度分处。这里的树对象仅供本地复现|

## 早期冲突的复现

两边原在 `PROGRESS.md` 标题后的同一位置增加记录。用 bd6ea67 与 fb27a6f 试合，冲突限于该文件。本分支改在单独的“折射镜篇复核”节维护增量。在有两份 Git 历史的克隆中执行以下命令。只计算结果树，无需切换或合入任一分支。

```shell
git merge-tree --write-tree --name-only 84a94e531b172f4dd94c7b98c9f9e30f7e871f09 fb27a6fe0cf1e85ba4ccb8d3c8ecb5329c05c8e0
git diff --name-only 84a94e5 d0d3a5aa8d0f63ed91e106f12d9f5d44d37ffc56
git rev-parse d0d3a5aa8d0f63ed91e106f12d9f5d44d37ffc56:research/cases/L07-70sa-2014-2016.md
python -B tools/check_pilots.py --pr9
```

结果树相对 84a94e5 仅多 #9 的案例和对应进度。案例的 Git 对象仍为 `ec88535647e4f41dec2843b2468b32f6cc8061ea`。12 月 15 日的 10 主题记录与 26 日的 59 楼整理分列。**32 楼共有，7 楼和 27 楼分别独有**。不能把两项工作相加记成 98 个不同事件。上述计算仅在本地进行。提交或基线改变后以新版本重跑，先看有无冲突，再用新输出的树号复查。

## 旧的“未见原件”怎样读

- [可下载的二稿](../originals/draft-2.pdf)已经与 S00 核对。49 处表栏边界和 39 处空栏见[版面对读](screening/pdf.md)，18 条书目和候选另址见[实际链接](screening/pdf-links.csv)。附录和书目两条进度已补上后验结果。
- 初次盲读、冻结笔记与原问题单保留当时能看到的材料。后来对照过的 109 个图号和封面见[逐图表](figures/plates.md)。能读到排版不能代替取得底层测量、相机原片或逐图许可。
- #10 仍须以当前头提交重查线上工作流，并由维护者另记验收提交及裁定。上述快照供复核，不替代外部验收。此处不勾选 PR-10。#9 由主线接纳，#10 仍按草稿交付。
