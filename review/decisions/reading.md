# 在本地对读原段、试读与依据

[获准写回后的 PDF 比对](regression.md) · [六段 P1 的跨页和选片检查](priority.md) · [用图、出处和正文联读](../figures/atlas.md) · [跨组补核](cross-addendum.md) · [515 处索引](remaining.md) · [39 处后补判断](claims.md) · [173 条候选复读](../screening/assessment.md) · [计算与命题范围](scopes.md) · [查阅程序](../../tools/check_reader.py)

**ED-02 · 2026-12-27**　先核原文和证据，再开试读。每个定位保留原有问题号、分轮意见和后补说明。页面无编辑、验收或写回功能。复核人如需盲读，请从原题与底本另行起步，不要先看本页。

## 用法

以 Python 3.10 或更高版本在仓库根目录运行。第一条只读核对。第二条在仓库外生成一个本地 HTML 文件，指定已有目录和新文件名。

```sh
python -X utf8 -B tools/check_reader.py
python -X utf8 -B tools/check_reader.py --html ../refractor-reader.html
```

双击打开。数据嵌在单个文件内，使用标准库生成，无需本地服务器。内含原文选段、试读和本机文件路径，**仅留在本地**。移动仓库或更新版本后另取文件名重建。指向二稿、原件和核查笔记的链接依赖当前检出。浏览器不支持本地 Markdown 预览时，请在编辑器打开对应笔记。点击外部来源才会访问对应网站。

- 初始显示第 80 页第 10 个定位。搜 `80.10`、`REV-0022` 或 `REV-0143` 都回到这段。P1 选项共六段八个问题。第 95 页另有图注联动。
- `SC-016` 跳到第 41 页。试读使用 `OPT-002`。展开“历史版本”可追查旧提议。搜 `MW-011` 则只有原段和撤回记录。
- 搜 `CNH-002`，按“终止费异文”回第 64 页。搜 `CAND-P031-L008`，可从第 31 页跳到第 32 页的续段。单条候选仍按一个编号计。
- `SC-041` 跳到 `XOP-003` 的新试读。搜 `XAS-002` 可从测试讨论直接查到前段的退镜时间和后段的目视比较。
- `81.3`、`SC-049`、`REV-0028`、`BFT-001` 指向同一段。[调焦原图复算](../calculations/Borg.md)后，第二次温跨暂不写入试读，原帖统计保留署名。SC-050、051 仍各自待审。
- `48.9`、`SC-019`、`REV-0008`、`TSD-001` 都指向第 48 页第 9 段。早先未找到的 [TS 侧视图](../figures/ts70.md)已核回。旧建议放在历史版本里，补查后的文字待另审。
- `XH-006` 和 `TSP-001` 都指向第 44 页同一段。[TS 115 的德英页面与镜座规格](../../research/cases/H02-TS.md)补了五处试读，其中一处替代。搜 `TSP-004` 对读第 45、87 页的同一支借测样镜。
- 按章、按范围和关键词可组合筛选。完整编号按定位查，多个检索词用空格分隔。筛选不到时先重置，再选“全部定位”。网址末尾可加 `#B2-P041-L008` 等定位。
- 颜色只标出两个字符串的差异。表格中的 `│` 和 `〔空〕` 用于分栏演示。遇有换行、栏内竖线或空格，请对回 PDF。原件核读和权限查验各自独立。

## 哪些条目计入查阅范围

|范围|定位数|来源|
|---|---:|---|
|未决与附录|520|[原索引](conflicts.csv) 515 处，加 [T03-E26](../screening/annex.csv) 一处及第 97 页相邻两段，再加图 37 的图注与第 45 页第 4 段。289 处有试读，合计 326 条片段建议和 2 行插入。|
|另查复算与命题|122|索引外的 [A 组复算](a-scope.csv) 22 处和 [B、D 命题](bd-scope.csv) 100 处。没有由此新增改句。|
|全部定位|642|去重的 S00 定位。只收这里列出的范围。|

主题筛选会重叠。72 处[跨组记录](cross-review.csv)含 41 处有试读、31 处未列替换。20 处曾有保留意见，可选“跨组保留”集中查阅。里面的 16 组摄影数据在正文和附录各有一处，共用核对号。A 组 163 个核对号对应 251 个定位引用，B、D 两组共 614 个命题。页面不把同址不同键、重复引用或同一位置的多项命题当作独立证人。

离线核查覆盖原段与试读重建、提案替代、跨页候选和筛选分母。来源键保留所在表和可识别的网址，同键多址并列。未解析成链接的键从[专项入口](sources.md)或原表查找。网站更新、原图真实性和专业审定须另核。

**English** · Run the second command to build a read-only HTML index outside the checkout. Its 520 decision locations and 122 additional calculation or claim locations are disjoint. The file contains manuscript excerpts and local links. Keep it private. Suggested readings, proposed withdrawals and earlier opinions remain distinct.
