# PR-10　两份 70SA 记录与二稿原件

[总表](../tasks/BOARD.md) · [#9](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/9) · [#10 草稿](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/10) · [后续进度](../PROGRESS.md)

## 固定到哪一版

|工作|固定版本|可以据此核对什么|
|---|---|---|
|主分支|[6cf7033](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/6cf7033211c0005d532a31cec37740454e3c9295)|[主分支验证记录](screening/download.md)。原件去重已合入，主分支检查不能代替草稿检查|
|#9|[fb27a6f](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/fb27a6fe0cf1e85ba4ccb8d3c8ecb5329c05c8e0)|来源表、时间线、搜索日志、原提交声明和 12 月 15 日进度|
|#10 逐段起点|[9c7c15d](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/9c7c15d3b67e46645bc4927fee09277fa4843755)|[BASE-02](independent/base02.md)另核了 df0ab33、fa87109、9c7c15d 三个增量。24 个意见单独记录，适用范围不扩至后续改文|
|#10 补漏交付|[bd6ea67](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/bd6ea673763ce31e1469aa5c09e38b3f84d7ad8c)|独立干净检出 31 项离线检查通过。[该版线上检查](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/51979899759)于 2026-12-26 UTC 查得 `action_required`。该状态不表示已通过|
|#10 与 #9 兼容性|[84a94e5](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/commit/84a94e531b172f4dd94c7b98c9f9e30f7e871f09)|[七楼复读](../research/cases/L07-review.md)及进度分处。这里的树对象仅供本地复现|

## 合并前的检查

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
- #10 仍须以当前头提交重查线上工作流，并由维护者另记验收提交及裁定。上述快照供复核，不替代外部验收。此处不勾选 PR-10，也没有关闭或合并任一提交。
