# CI-02　主分支的下载与逐件恢复

2026-12-26 UTC。复核 [#12](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/12) 合入后的主分支 [6cf7033211c0005d532a31cec37740454e3c9295](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/6cf7033211c0005d532a31cec37740454e3c9295)。检查范围止于这个版本。保留原件映射，没有叠加 #11 的豁免。

|核验|实测结果|
|---|---|
|主分支状态|[push 工作流 51972123772](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/actions/runs/51972123772) 完成，结论 success。与贡献者分支 PR 的运行分开。|
|[GitHub 仓库 ZIP](https://codeload.github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/zip/6cf7033211c0005d532a31cec37740454e3c9295)|HTTP 200，327,226,137 字节。本次传输 SHA-256 为 `22855ee076b290be89cf651348dd8cd2df673f7e1db3fe95890c4d547a7bd32b`。GitHub 可重新打包，以解出的树为准。|
|下载内容|去除唯一顶层目录后，2,218 个文件路径与 `git ls-tree -r` 一一对应。各文件按 Git blob 格式计算的对象号与树一致。下载目录单独运行 `python -B -E -X utf8 tools/check.py` 通过。|
|按来源恢复|110 个来源号分别运行一次，6,712 条展开位置共 1,578,916,876 字节。返回数、位置、文件大小、SHA-256 均与映射一致，零覆盖、零缺失。|

## 复查路径

1. 在干净临时目录解包并核对上述树，检查 [恢复程序](../../originals/restore.py) 与 [来源映射](../../originals/来源映射.csv)。不要运行原件内部的程序。
2. 在解包后的 `originals` 目录按映射中每个不同的来源号运行 `python -B -E -X utf8 restore.py 来源号`。对每个来源，从上一级的 `恢复_来源号` 逐行查找，将原位置中的 `!/` 映射为 `_展开/`。同一来源的展开位置必须唯一，逐件比较字节数与摘要。全量测试需为临时副本预留空间。
3. 抽核分组可用下表。相同字节出现在多条原位置时，恢复计数保留每条路径。实际独立原件数按全库摘要另计，见[原件核对](../../tools/check_originals.py)。本次仅验证展开内容，未尝试重建外层压缩包的压缩参数、时间戳或签章。

|来源号|展开位置|不同摘要|
|---|---:|---:|
|0|2,273|1,064|
|21|419|390|
|6|23|23|
|9|1|1|

复核由 #10 提交者在独立下载目录执行。主分支的维护验收仍由维护者记录，不能由此推断 S-C 分派或出版许可。
