# S-C · 交付物去向

**2026-12-26 查至公开分支和 PR #7–9，尚未定位可核验的 S-C 包。** 本轮只完成了交付状态调查。保留“待定位”，不补造档名、主责范围、审定结果或交接人。相同名称的个人副本、未发布附件和被改名的材料仍有可能存在。

## 线索与检索范围

| 入口 | 结果及边界 |
|---|---|
| [交接总表第 160 行](../research/handover/record-0.txt#L160) | 只要求搜集实际存在的成果，不能据此认定已交。另见 [record-31 第 7 行](../research/handover/record-31.txt#L7)的前次检索。record-30、34 为路线及状态。7 份 record 文本中共 8 行提及。 |
| [原始路径](../research/origins.csv)、[清册](../inventory/files.csv)、[原件目录](../research/catalog.csv) | 6,712 条成员路径，1,479 个唯一档案 ID，719 份具备仓库公开路径的文本。名称与这些文本均未命中独立的 S-C 标记。760 项没有公开文件路径，只核元数据。S00、S-A、S-B、S-D 前缀分别有 23、9、23、32 条路径记录，包含重复件与日志。 |
| [主分支快照](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/tree/aa292bd80f60aaeceb112a9bc558f4104aa011a9)、[PR 7](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/7)、[8](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/8)、[9](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/9) | 两个公开分支，无标签。主线与三个 PR 头合计 53 个可达提交、860 个不同文件对象。21 个文本对象命中，路径落在 AGENTS、ROADMAP、PROGRESS、项目沿革及上述四份交接记录。9 号分支仅增改 70SA 个案与进度。 |
| [项目 Wiki](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/wiki)、[公开发布](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/releases)、[议题检索](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues?q=%22S-C%22%20in%3Atitle%2Cbody%2Ccomments) | Wiki 快照 `bcdde076`，2 次提交、6 个文件对象，无命中。公开 Releases 接口为空。GitHub 议题按标题、正文与评论查询未返回匹配。未取得私有草稿或站外附件。 |

`python tools/locate_sc.py` 只读本地清册、公开文本和交接记录。名称采用 NFKC 归一化，匹配大小写、连字符及异体、空格或下划线，两侧避开英文字母。另查目录中 `SC_`、`SC审校` 等无连接符的形式和其他 `04`、盲审、审定文件名。现有 [S00 责任矩阵](../research/science/F-de0fbefae484.csv)和[专项分工](../research/science/F-9bb02280feac.md)按 S01–S16 组织，没有足够依据把其中任何一个缩写直接认作整包 S-C。跨品牌任务 C 属另一套分工。

脚本内列出完整提交号。需要复跑历史查询时，在能访问这些提交的本地仓库加 `--history`。原分支未必含已合并 PR 的所有提交，可先用 `git fetch --no-tags origin refs/pull/7/head refs/pull/8/head refs/pull/9/head` 取回对象。加 `--wiki` 和本地裸 Wiki 仓库路径可单查 Wiki。默认运行不联网。在线结果是当日快照，不能保证未来没有新材料。

## 拿到候选包后的核对顺序

1. 登记提供渠道、包名、原路径、版次、访问条件和文件摘要。保留原件，检查同一文件是否已在其他来源号出现。
2. 以 [S00 的 10 表](../research/science/F-b25e3073b1b5.csv)为准核对底本。12,313,115 字节的第二稿条目为 F-0a02dc5d524e，SHA-256 为 `0a02dc5d524ec6b0323140979d2ffd60be103b33691db2853aab4acf5eae19fc`。仓库中是版本记录，本次未重获这个 PDF。不同版本另做定位映射。
3. 核原派发范围、04 命题、05 问题、06 证据、公式与计算、位置增量、异议及复核流水。对照已登记的命题与别名，防止重复编号。交由未参与初审的人复核，编辑决定另记。在此之前不得以本轮材料替代 S-C 放行。

**English** · No identifiable S-C package was located within the public archive, reachable Git history, Wiki, releases or issue search. A handover mention establishes a search obligation only. Preserve the gap and verify the manuscript hash before importing any candidate.
