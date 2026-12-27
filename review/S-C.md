# S-C · 交付物去向

**2026-12-26 对读上游公开原件后，仍未定位可核验的 S-C 派发单或交付包。** 本轮只完成了交付状态调查。保留“待定位”，不补造档名、主责范围、审定结果或交接人。相同名称的个人副本、未发布附件和被改名的材料仍有可能存在。

## S-C-01 · 原件复查

2026-12-27 补查了改名件和派发表。[按内容追查](dispatch.md)在 296 行盲审候选和 508 行专项转交中定位了 S-B、S-D 的原记录，未发现足以确认 S-C 的派发依据。原分派人的回复仍待补。

[原件索引](../inventory/originals.csv)和[原始成员映射](../originals/来源映射.csv)已公开。用 `python -B tools/check_originals.py` 核 110 份输入、6,712 个成员和 1,479 份文件共 366,912,697 字节。逐条核对第几包、包内原路径、唯一存放路径、内容摘要、大小与重复次数。原件位置跟随索引，不假定全在同一个目录。输入包未原样保存，未核 ZIP 外壳字节。同步 #13 至 #15 后按[脱敏副本说明](screening/download.md)重跑，来源 21、22、33 的同一项按指定公开摘要核验。名称搜索限于可见内容。

- 对 894 份 UTF-8 文本（含无扩展名文本、SVG、HTML 与源代码）和 7 份 DOCX 的 Word 段落查独立 S-C 标记。另用 `python -B tools/check_originals.py --pdf`（PyMuPDF 2.3，MuPDF 1.28.7）检索 58 份 PDF、1,399 页的文字层。清单、成员路径和上述内容均未检出这一标记。另查 SC审校、SC复核、SC交付和“科学审校丙”等写法，未得到可核验的分派原文。
- 其中 17 份 PDF 的 132 页无可抽取文字。逐页看缩略图，主要是手册、目录、专利图、图像样张和早期材料。图像文字另作下列补查。仍不能排除图片小字、改名文件、未归档对话或另存派发记录。
- 本机补查 520 份独立位图、7 份 Word 文档中的 195 个媒体成员和上述 132 页的渲染图。按输入字节 SHA-256 去重后为 640 份。全部运行简体中文 OCR 并查看缩略图。190 份无识别文字。宽松匹配找到 6 处 SC，分别为 F-155c1bc91457 的器材图、F-4539b587466d 第 3、4 页和 F-c4f985b0602e 第 5、6、14 页的 Vixen 产品册。回看图面，均无派发语境。
- 再查文件名不以 T07-C 开头的 PDF 中有文字层的页面，按同文档内图像对象去重，得到 828 个资源引用，排除相同内容后另有 470 幅。OCR 唯一宽松命中在 F-7aa81496311d 第 7 页资源 xref 31，回看是器材评测页。对象可由多页共用，首个引用页不一定是展示页。两轮共 1,110 个不同输入，其中 445 个未识别出文字。不能把未命中当作文字不存在，也未据此判断获得出版授权。
- [图像复跑脚本](../tools/locate_pictures.py)默认清点，另加 `--extra` 包括后一组。加 `--ocr` 才调用 Windows 本机 zh-Hans-CN 识别器。使用 PyMuPDF、Pillow 和 Python/WinRT 的 Media.Ocr、Globalization、Graphics.Imaging、Storage 及其依赖。程序只输出命中类别、摘要前缀与来源，不导出识别全文。渲染、识别器和编码版本可能改变计数。未遍查有文字层的 T07-C 文献内部图片、独立软蒙版与行内图。
- 原件中的 S00 分工按 S01–S16 编号。现存材料未给出 S-C 对应关系。任务 C、图像库 T07-C、这次科学建议 SC- 和复核分组都不能反推派发记录。原始分派者尚未给出“无记录”确认，故 S-C-01 未结。S-C-02 仍须等待派发证据或由编辑决定是否重派，不能以此检索自行豁免。

## 2026-12-27 · 再查上游增量、文档附加字段与余下文献图像

**仍待原分派人核实。** 这次查的是归档交接记录可能出现的位置。工具返回一个编号或某处未检出，都不能替代原始分派依据。

- **上游历史。** 按下面旧快照与 [9ac9327](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/9ac9327b38ebd555bbc14b1bf4a7a2203637b105)、[另一公开分支 fdfb08f](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/commit/fdfb08ff6d777a8d35979279ba11835dc705dfb5) 的并集查 73 条提交说明、2,300 个不同路径字串，未命中。另查相对旧快照多出的 20 次提交，按 Git 首次列示路径排除 `originals/` 后有 28 个新增文件对象，命中 15 个。逐处回看是进度、依赖、协作说明和两版原件表中的[通用科学审校规范](../originals/review/F-714757a6e3ac.md)。规范规定怎样写命题，并未把哪一部分交给 S-C。可用 `python -B tools/locate_sc.py --update` 复跑，须有上述 Git 对象。原件另按公开脱敏版核查。
- **讨论与附件。** 查上游 6 个议题、9 个 PR、6 条会话评论和 1 条审阅，未见行内或提交评论。排除本草稿自述后，未找到原分派人对该任务的交接回复。Wiki 头仍为 bcdde076，未见发布包。仅限查询时能读取的公开记录。
- **文档附加字段。** [只读检查](../tools/locate_metadata.py)查 58 个 PDF 的文档信息、27 份 XML 元数据、680 个书签和 1,890 个 URI，另查 7 个 Word 包的属性、对象说明、删除文字、域和外部关系。接口未返回 PDF 批注或表单控件。10 个 PDF 内嵌文件均名为 `Content Credentials`，均有 `jumb`、`c2pa.actions` 和 `c2pa.assertions` 标记。只检查标记和字面线索，不核签名或推断授权。[OHARA 版本标记另列](figures/metadata.md)。
- **余下嵌图。** 补查 40 份 T07-C 文献有文字层的 788 页。按同文献的图像对象去重后有 2,098 个引用，按字节摘要进一步去重后又有 2,069 个输入。沿用同一识别器和匹配条件，1,797 个未识别到文字，272 个有文字，未出现新命中。资源表可能由多页共享，首次列出的页不保证是实际显示页。未穷尽内联图、软蒙版或不同图层合成后的文字。
- **复跑。** `python -B tools/locate_metadata.py` 复核附加字段。`python -B tools/locate_pictures.py --literature` 合并三组清单，按相同次序去重，核得 3,179 个输入。加 `--ocr` 才执行本机识别。分批实际识别合计 2,242 个未识别到文字，原有 7 个宽松命中不变。这里统计识别输入，不能换算为图数或图权数量。

## 线索与检索范围（原件公开前的快照）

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
2. 以 [S00 的 10 表](../research/science/F-b25e3073b1b5.csv)为准核对底本。12,313,115 字节的第二稿条目为 F-0a02dc5d524e，SHA-256 为 `0a02dc5d524ec6b0323140979d2ffd60be103b33691db2853aab4acf5eae19fc`。[原件](../originals/draft-2.pdf)已与 S00 完整核同，分别来自第 6、9 号输入。不同版本另做定位映射。
3. 核原派发范围、04 命题、05 问题、06 证据、公式与计算、位置增量、异议及复核流水。对照已登记的命题与别名，防止重复编号。交由未参与初审的人复核，编辑决定另记。在此之前不得以本轮材料替代 S-C 放行。

## 先在本地核候选 ZIP

在仓库根目录运行 `python -B tools/inspect_review.py ../candidate.zip`。换成原件在仓库外的实际路径。只读一份本地 ZIP，不解压到磁盘、不运行随包程序、不联网。输出在终端，含包的完整 SHA-256、字节数、公开来源号、计数和按序定位的提示。结果留在本地。校验不判断投递者身份，不能替代原派发或验收凭证。

**遇到同名、改名和重号，按以下顺序判读。**

1. `same_zip` 对[输入清单](../originals/输入清单.csv)的原 ZIP 摘要。`same_paths_and_bytes` 对成员相对路径和内容摘要，`same_bytes_with_multiplicity` 忽略路径但保留重复次数。目录条目不计文件。`shared_files_by_source` 按 3、5、6、7 号分别报交集，不能相加。`unregistered` 列未登记成员的序位。第 13 号 PR 涉及的脱敏副本单列，若遇历史原件请保持私下核验。
2. `tables` 每行给 ZIP 条目序位、表类及表内不同主键数。`distinct_ids` 合并同类表，按 S00 列名顺序与既有记录逐字段比较。`same`、`changed`、`unseen` 分别指同号同值、同号异值、未见该号。查到新号也可能只是另编别名。`marker_candidates` 仅表明成员名或可读文本命中字面模式。未把 ZIP 外层文件名当派发依据。
3. `inspect_locally` 中的位置按 **[ZIP 条目序位，CSV 记录序位]** 查，均从 1 起，前者含目录，后者含表头。清单按行号，只有一个序位的先查对应文件。`repeated_rows` 为同号同值重现。`conflicting_rows` 并列首条与冲突条的位置，后续计数暂按首条，须回原件查版本。`outside_` 开头表示所指编号未在本包相应表中识别到。`location_or_text` 与 `other_baseline` 须先排查不同底本。`different_context` 可能是跨页另加定位。遇到 `partial_`、脚本路径或摘要差异、清单外引和嵌套包，另查原件。
4. `s00_pdf` 计实际字节相同的二稿文件，`s00_reference` 只计版本表内底本摘要和字节数相符的条目。空缺不能认作匹配。未解析手工变体、扫描件、嵌套附件和专用格式。只按六类 S00 表的完整列集读 UTF-8 CSV，另认版本表及 `SHA256.txt`、`SHA256SUMS.txt` 的两空格或星号格式。版本、异议、独立锁定时间、证据是否成立与谁有权验收，一律回到上面的人工步骤。

**用已有四组材料检验。** `python -B tools/check_receipt.py` 从公开成员在内存重包，比对结果如下。重包外壳均与原 ZIP 摘要不同，原路径与内容全部对回。测试没有创建任何 S-C 记录。

|来源|文件数|与交接直接相关的结果|
|---|---:|---|
|3 · S-D|31|清单 30 件，版本表引用二稿。分表与总表重复 211＋105＋48＋103＝467 行。按不同主键仍是 211 条命题。|
|5 · S-B|23|清单 22 件，403 条命题。另将全部文件改名再比，仍识别 23 件和同一批命题，202 行脚本路径需重查。|
|6 · S00|23|含二稿文件、版本引用及六张空模板。[复核流水](../originals/review/F-9ed1d6830488.csv)同时见于 5、6，不能视为新增审定。|
|7 · S-A|9|清单中 4 件在包内换了目录，6 件在其他来源，1 件只与输入包摘要相符。另见[清单的具体解释](dispatch.md)。|

当前检查只接受未加密的普通 ZIP 成员（存储或 Deflate），包和单文件均不超过 64 MiB，合计展开量不超过 128 MiB，最多 1,024 条目，每张主表最多 25,000 条数据。遇到路径冲突、特殊文件、损坏、超限或表形异常时，保留原件，另行核实。工具未覆盖的材料仍待人工检查。

**English** · No identifiable S-C package was located within the public archive, reachable Git history, Wiki, releases or issue search. A handover mention establishes a search obligation only. The original PDF now matches S00. We checked the extracted text of 58 PDFs and seven Word files alongside 894 text files. Local OCR across 3,179 distinct inputs produced seven loose matches, all unrelated on inspection. In 2,242 inputs no text was recognized. The absence of a label does not establish a missing assignment. The original dispatcher or editor must resolve it.
