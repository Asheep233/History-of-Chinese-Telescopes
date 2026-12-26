# CI-02 · 公开下载与恢复核验

2026-12-26 UTC。检查范围为 [9c53e16 的 GitHub ZIP](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/archive/9c53e163f61f5bf0fbed2c30a5760e859e2b1195.zip) 与同版 Git 工作树。[f197234 的主线检查](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/51983779339)通过，两版只差研究补充和进度记录。

|检查|复核方法与结果|
|---|---|
|下载|将 ZIP 去掉顶层目录的文件路径集合与 Git 树对照，2,218 项一致。按 inventory/originals.csv 核对 1,479 个文件，合计 366,912,697 字节。|
|恢复|从同版工作树复制 originals、inventory 和 research 到独立临时目录，对输入清单每个来源号运行一次 Windows Python 的 `python originals/restore.py 来源号`。逐条读取恢复结果，按来源映射核对位置、字节数和 SHA-256。110 个来源，6,712 个位置，共 1,578,916,876 字节，含重复件。|
|摘要例外|来源 21、22、33 均出现提示。F-89354f6e03eb 核对[公开副本摘要](../originals/README.md)，清单保留历史原件摘要。无法由副本还原被遮蔽字段。|
|去重|对比 #11 的 fdfb08f 与 f197234。1,479 条清单只有 80 个 repo_path 变化，逐对比较旧、新路径的 Git blob ID，全部相同。保留 #12 的严格查重。|

## 持续检查

运行 `python tools/check.py`。参考 [#10 的原件检查](https://github.com/jcy13220675751-png/History-of-Chinese-Telescopes/blob/91d2bfa75d8d68c25e7947718d5f6958680879bc/tools/check_originals.py)，将来源映射与 research/origins.csv 按现行相同行序核对，再比对每包展开数、唯一数和文件出现次数。增补档案时保持两张表同步。内存中分别改动摘要、原位置、包内唯一数、文件出现次数和来源文件编号，五项都能检出。

本次未验证原始上传 ZIP 的容器字节，不判断转载许可、凭据状态或史料结论。
