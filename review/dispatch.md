# 从表内追查原派发记录

2026-12-27 · 供原分派人与合稿人查档。材料范围为[公开清册](../inventory/originals.csv)的 1,479 件。按表头、命题编号、成组交付和内容摘要追查改名的文件。下表的派发号仅定位到候选表。尚无由此确认的 S-C 范围、接收人或交付物。[S-C-01、S-C-02 后续核对](S-C.md)。

## 六处最容易误认的记录

两份[盲审派发模板](../originals/review/F-56c6dfd550cc.csv)的填表实例为 [S-B 的 231 行](../originals/review/F-184a76487afa.csv)和 [S-D 的 65 行](../originals/review/F-97395a2560d4.csv)。两份表的“复核人”栏分别一律为“待主编指定”和“主编另派”。反查[优先处置的六段](decisions/priority-options.md)如下。空格表示 S-D 候选表未列这一处。此表会泄露优先级，只交管理方。

| 第二稿定位 | S-B 派发号 | S-D 派发号 |
|---|---|---|
| B2-P017-L003 | B0013 | |
| B2-P041-L008 | B0021 | |
| B2-P080-L010 | B0053 | SD6 |
| B2-P092-L014 | B0094 | SD16 |
| B2-P093-L008 | B0095 | SD30 |
| B2-P095-L002 | B0105 | |

逐行对过[底本](../originals/draft-2.pdf)的基线摘要与 [S00 定位表](../originals/review/F-bddb7fee13b6.csv)的页号、原文合行、前后项。S-B 表列满该包 231 个命题位置。S-D 选出 145 处中的 65 处，对应 211 条命题中的 125 条。两表有 18 处重合，共 278 个不同定位。重合只能说明同一段文字同时入选。按[独立复核规范](../originals/review/F-17304411b8f4.md)，要认定完成复核，还要查锁定稿、时间、摘要与揭盲后的逐条对照。

两种跨组转交表也有编号。[S-B 的 403 个别名](../originals/review/F-5ec4ed53bddb.csv)逐个对应 [S-B 命题](../originals/review/F-49ffedfd07ae.csv)，状态均为“待独立核对”。[S-D 的 105 项](../originals/review/F-d76c47f9f904.csv)与[该包问题表](../originals/review/F-cb964b100584.csv)按命题和定位一一配对，期限均写“合稿前”。协作方、接收方写的是 S01 至 S16 体系中的专项号。不能推定其中某号就是 S-C。

## 合稿时，谁提出来，交给谁核？

按 [S00 规范](../originals/review/F-714757a6e3ac.md)和 [S-B 的交接说明](../originals/review/F-57370a4b3843.md)，编号开头保留本地提出方。合稿按 04 的“主责”栏找[专项](../originals/review/F-de0fbefae484.csv)，同时保留原别名。下面三条 P1 最容易按开头的 S03 投错。

|问题与二稿位置|原别名|04 主责|合读方向|
|---|---|---|---|
|REV-0141 · 41.8|S03-B2-P041-L008-001|S01 近轴光学与成像|标称焦距与机械参考面|
|REV-0143 · 80.10|S03-B2-P080-L010-001|S06 热学与热光学|同段另有 REV-0022，S06 转 S07|
|REV-0127 · 92.14|S03-B2-P092-L014-001|S07 光机结构与力学|同段另有 REV-0052，S07 转 S14|

- **S-B**　217 条别名的提出方与主责不同。除上述三条，另 214 条 P4 按主责分到 S10、S14、S11、S15 各 112、64、22、16 条。217 条的转交表“协作方”恰为 04 主责，04“跨专项关联”回指提出方。其余 186 条由提出方主责。403 条的交接条件和问题号也能逐条对回。
- **S-D**　211 条别名的前缀均与主责一致。105 次转交的“提供”对应主责，“接收”对应跨专项关联。接收栏写了专项号，不证明有人已接手。另查原表[九条前提和跨页关系](decisions/prerequisites.md)，包括 103.1 指向 93.8 的 P1。
- **05 的两处留白**　两组 149 项问题正好覆盖非 P4 命题，原文、定位、主责、判级、理由和证据号逐一相符。其中 147 项可替换文字与 04 的修改建议相同。余两项是 [S-B 问题表](../originals/review/F-79daca813faa.csv)的 IS03-0025（99.2，原厂焦移定义）与 IS04-0033（94.17，测试硬件记录）。两处 PX 有补证要求，“可替换文字”留空。合稿时不要把补证要求放进正文。
- **同名脚本**　[S-B 的 202 行](../originals/review/F-b6c5c7ed4bbd.csv)与 [S-D 的 103 行](../originals/review/F-24cda2b3acad.csv)都写 `check.py`，分别对应[第 5 号](../originals/review/F-e00c35e8b30a.py)与[第 3 号](../originals/review/F-8864c6cbbdad.py)包中摘要不同的原文件。只读字节核完整摘要，未运行原脚本。两份表的“独立复算人”均空白。后来[另写算法的复算](calculations/BD.md)单列。

## 别名与空表

从第 6 号包取六份空表。对公开存档的 328 个 CSV 读首行，只要与任一模板重合至少一半列名就调出核对。得到 24 个文件，全部与对应模板连顺序也相同。其中 6 个仅有表头。按首列主键对齐后，S-D 两个分表互不重号，拼合内容逐列等于总表。分表行数不再加进分母。

| S00 表类 | S-B | S-D | 其中 S06 与 S07 |
|---|---:|---:|---|
| [04 命题](../originals/review/F-30b6f17a73b1.csv) | 403 | 211 | 64 + 147 |
| [05 问题](../originals/review/F-6a690bc86317.csv) | 44 | 105 | 29 + 76 |
| [06 文献](../originals/review/F-848ed3bf5db3.csv) | 403 | 48 | 19 + 29 |
| [计算](../originals/review/F-141098b4b648.csv) | 202 | 103 | 33 + 70 |
| 盲审派发 | 231 | 65 | 无分表 |
| [复核流水](../originals/review/F-9ed1d6830488.csv) | 0 | 未找到单列的同表 | 无分表 |

S-B 的复核流水和 S00 空模板共用一个摘要。原交付时两包的 614 条命题均未填复核记录 ID，连同 149 条问题的复核状态都写“待独立复核”。这里记录原表形成时的状态。后来产生的[独立复算及对照](independent/)另行保留。

对 894 份 UTF-8 文本和 7 份 Word 段落文本做 NFKC 归一化，另查形如 `S07-B2-P006-L006-001` 的命题号。21 份文件命中，所有编号均能归入已知的 614 条。未沿用列名和编号的交付、仅以图片出现的片段，以及未公开的回复，可能漏检。其他媒介的检索边界见[去向记录](S-C.md)。

## 从校验清单查漏件

- [第 5 号包](../research/science/F-15ea910c214d.txt)和[第 3 号包](../research/science/F-6f7445db7edf.txt)各列 22、30 件。除清单自身，逐一核同包内路径、摘要和公开文件内容。
- [第 7 号包的 S-A 清单](../research/science/F-3402d780a6a9.txt)列的是 11 项输入。4 件在本包，6 件能在其他成员中按摘要找到。余下一项为[第 21 号输入](../originals/输入清单.csv)的 ZIP 文件名及摘要。可追到其 419 条展开记录，原 ZIP 外壳未单独存放，未重算外壳摘要。
- [总交付清单](../originals/handover/F-d68805beed0d.csv)的 2,272 行和[图像库清单](../originals/research/F-fa9578aeff33.csv)的 571 行分别与[成员映射](../originals/来源映射.csv)的第 0 和第 33 号包按原路径、字节数、历史摘要逐条核对，保留重复次数。[脱敏项](screening/download.md)的公开副本另按公开摘要核验。

在仓库根目录依次运行 `python -B tools/check_originals.py` 与 `python -B tools/check_dispatch.py`。首项核公开副本，次项核以上关系。检查通过只说明这批清单和文件能相互解释。仍需原分派人确认实际分工及是否留有记录。

**English** · We matched two blind-review candidate lists to 278 distinct passages and reconciled their dispatch numbers, 508 specialist transfers, six table schemas and five manifests. All formatted claim IDs found in public text or Word paragraphs trace to the known S-B and S-D sets. No named S-C assignment can be established from these records. Keep the six-item priority crosswalk away from blinded reviewers.
