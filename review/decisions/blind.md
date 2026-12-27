# 给协调人 · 如何准备独立审读材料

**ED-01 的复核准备，尚未派发。** 两项工作分别出包。审读人只接收自己那一包和必要的原始资料。请勿把本页、原审校意见、选择理由、批注稿、对照表或 PR 说明随包转交。按[双轨复核与放行](../../originals/review/F-17304411b8f4.md)由主编指定未参与相应初审的人，保留分派范围、日期和回执。后台依据为[审校规范](../../originals/review/F-714757a6e3ac.md)及[计算复核规范](../../originals/review/F-393be330371a.md)。

## 先分包

在检出的仓库根目录运行 `python -B tools/check_blind.py --out ../refractor-readers`。目标选仓库外的空缺目录。仅依赖 Python 标准库。生成的两个压缩包各含一份网页和一份与 S00 摘要相符的[原 PDF](../../originals/draft-2.pdf)，没有答案文件。`key.csv` 单独放在压缩包外，包含 382 行原命题映射和 55 行排除项映射，供揭盲后对照。实际填答和个人信息留在本地。

| 协调人持有的文件 | 给审读人的内容 | 揭盲后要核什么 |
|---|---|---|
| `passages.zip` | 62 页上的 181 处原文、相邻两段和原页入口 | 对齐独立拆分、主张和依据，补查同段未抽中的内容 |
| `pages.zip` | 46 个原页入口，未标位置，无摘录 | 把自主发现的命题与按章抽出的 55 个位置比对，查漏报 |
| `key.csv` | 不发 | 先按入口找定位，再按语义对齐。同行不同主张或不同条件需分开看 |

两包有 17 个页码重合。若一人分担两项工作，先完成只看原页的部分并锁定，之后再给逐段包，记录实际接触次序。网页不会代替协调人核实人员关系或判断已有阅读是否影响独立性。

## 样本如何重现

1. 从 [S-B](../../originals/review/F-49ffedfd07ae.csv) 和 [S-D](../../originals/review/F-8c003bf338dc.csv) 两份 04 表取 614 条命题，先全取重大标记为“是”的 350 条。其余 264 条按主责和原等级分 11 层。把底本 SHA-256 的小写十六进制字符串直接接上命题 ID，以 UTF-8 取 SHA-256，分层升序取前 10%，每层向上取整，共 32 条。与[已有清单](claims.csv)的逐条选择相同。
2. 合并同一定位后按原页顺序呈现。181 处中有 116 处只因 S-B 入选，58 处只因 S-D，7 处两边都入选。八个 P1 所在六段全部在内。另有 65 个未抽中的原命题恰好落在这些段落。不能按段落数量或填表数量推定完成了这些命题的独立比对。
3. 另从[后续筛查表](../screening/index.csv)中暂记“无独立命题”的 404 个位置取样。按[章序](locations.csv)分 33 组，以定位 ID 代替命题 ID，沿用相同算法。这里只为复查排除理由提供一份可重复的样本。该表不覆盖全书所有分工，也未将任何位置认定为已经排除验收通过。
4. 如发现实质误漏，按规范扩查所属层并单列结果。未拆完、未复核、未决及新增项分别记录。不能据样本估算全稿的误差率。

## 留下哪份记录

解压后打开 `index.html`，按 PDF 物理页码回看底本。草稿和锁定稿都通过浏览器另存为本地 JSON，页面不联网，不会自动备份。浏览器需支持本地 Web Crypto。草稿可在同批页面重新载入。每个位置可按相同序号写多条独立拆分、结论和依据，复算另附计算号或文件名。锁定范围仅为有内容且前三栏齐全的位置，余下的空白位置仍待复核。

协调人收到锁定稿后，用 `python -B tools/check_blind.py --check-return PATH` 核对记录格式、批次、底本、范围、时间字段和内容摘要。程序只报告批次类型、状态、时间、条数和摘要。请把结果与审读人锁定时另行保留的完整摘要比对，保留原稿。摘要按 `record` 的原字段顺序、无多余空白、UTF-8、非 ASCII 字符直接编码的 JSON 计算。锁定时间取自本机。单靠文件内摘要无法认证身份、证明锁定时间或鉴别同时重算摘要的替换。

独立记录收齐后再对照[原派发号](../dispatch.md)、[命题表](claims.csv)与[复核流水格式](../../originals/review/F-9ed1d6830488.csv)，把异议、重开和新增命题分别记下。初审和复核对同一转述的一致引用还要追原件。涉及新改句的审查另行安排。工具不写入审定或采纳字段。

**English** · Generate two local, offline reading packages and keep the crosswalk separate. One gives 181 passages with context. The other gives only 46 page numbers to recheck exclusions. A returned record can be checked for scope and integrity. Independence, evidence, adjudication and editorial acceptance require separate review.
