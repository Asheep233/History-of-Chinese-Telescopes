# 二稿哪些句子需要改？ · Draft-two proposals

[按章看覆盖](chapters.csv) · [按定位查原文](../../research/science/F-bddb7fee13b6.csv) · [149 个问题](queue.csv) · [135 条科学建议](science-changes.csv) · [42 条史实建议](history-changes.csv) · [证据键](sources.md)

**先看原问题，再决定是否采用新措辞。** 2026-12-26 的 177 条建议分布在 153 处，全部未决。原稿、原问题、独立意见及后补证据各留原位。`SC-` 和 `HI-` 仅标识候选编辑。科学审校交专业人员，版本取舍与最终写回交编辑。[二稿 PDF](../../originals/draft-2.pdf) 与 S00 底本摘要相同。定位以 S00 为准，版面以原件核。

**后续对读**　[未决清单和优先六段](remaining.md)汇入逐段意见、报价与后补改句。下表保留最初的建议号，查现行试读时以[替代表](conflicts.csv)为准。例如 SC-016 已由 OPT-002 更正两款镜子的配对顺序。

## 八个 P1 编号落在六段

| 第二稿段落 | 问题号 → 建议号 | 改前和改后的关键区别 | 核对入口 |
|---|---|---|---|
| 017-003 | REV-0109 → SC-007，兼 0093 | 把“焦内艾里斑”改为“合焦时的艾里斑”。比较环纹才用焦内、焦外。只限该台 100ED | [Vine，Star Test](https://www.scopeviews.co.uk/SW100EDPro.htm) |
| 041-008 | REV-0141 → SC-016 | “焦点却差了 115 毫米”改为标称原焦有效焦距相差 115 mm。770 与 655 没有共用一台镜筒的机械零点 | [天虎 110ED](http://www.sky-rover.com/showproject.asp?ProdNum=57) · [Megrez 110](https://support.williamoptics.com/products/megrez-110) |
| 080-010 | REV-0022、0143 → SC-044，兼 0089 | 删掉热胀和光焦度变化的固定先后次序。保留铝管缩短 161 μm 算例。感光面相对光学焦点的位移另算 | [温度与参考面](../calculations/S01-T.md) · [间隔项](gaps.md) |
| 092-014 | REV-0052、0127 → SC-080 | 将“调焦器移动焦面”限定为常规结构移动相机。内对焦、随动光学后组另说 | [Baader BDS-RT，PDF 4](https://www.baader-planetarium.com/en/downloads/dl/file/id/175/product/2859/instruction_manual_for_all_baader_diamond_steeltrack_bds.pdf#page=4) |
| 093-008 | REV-0053 → SC-081，兼 0054 | 双目和天顶改变光路占用、合焦余量和重心。保留裸镜固定基准的后焦标称 | [MaxBright II，PDF 22](https://www.baader-planetarium.com/media/mageworx/downloads/attachment/file/1614/EN_MaxBright-II-manual_0324.pdf#page=22) |
| 095-002 | REV-0129 → SC-085，另看 0136、0149 | 去掉“拿尺子”量版面。180 APO PRO 配 0.8 倍减焦镜，取图中最大像高 27.5 mm 加倍。55 mm 只给出场的几何直径 | [点列图与参考点](../../research/cases/SR-180.md) · [图 95 核对](../figures/README.md) |

这里的 017-003 对应 `B2-P017-L003`，依此类推。前两列保留原优先级。部分问题的复核者对严重程度有保留。两对跨专项编号宜各做一次正文改动和一次回归检查。

## 从问题读到原段

在项目根目录运行，Python 3.10 以上，无需下载原件。

```sh
python -B tools/check_changes.py --show REV-0129
python -B tools/check_changes.py --show HI-035
python -B tools/check_changes.py --show B2-P140-L002
```

- 第一个例子会打印上表最后一行对应的原段及合看结果。后两个例子可看到**同一段**的技术条件和史实订正如何配合。只预览、不落稿。推荐先核原件再看合成文字。
- [问题单](queue.csv)从 `统一编号` 找到旧命题和问题。`命题意见`评估陈述，`问题意见`评估原改法。两列有 43 处不同。例如 0063 的目录数字能核到，0130 的百分比分母仍待查。两项在 SC-096 合并行文，验收应分开。
- 两份建议表都以 S00 的 `原文合行` 为准，原片段需逐字唯一匹配。`↵` 在表格建议中表示另起一行。按原偏移从右往左试排，只允许第 131 页 H-FK61 行按表头补一列。第 107 页拆出像散一行，第 133 页增加三个波长的读数。字面试排不验证成书断行、图面、公式或论证。
- 126 条科学改文联系全部 149 个 REV，另有 5 条 S-A 和 4 条原命题补充。原问题涉及 107 处，科学建议实际落在 121 处，史实建议落在 40 处，其中 8 处共用。合并建议与跨段联动都会改变数量。

### 易错位的引用

| 原号 | 处理 |
|---|---|
| 0107 | 第 15 页 L006 倍率与出瞳计算保留，条件补在 L007 的面亮度推论 |
| 0004、0006 | 第 29 页 L004 联动图 19 题注 L005。第 40 页 L007 联动图 30 题注 L006。两图使用权限另核 |
| 0056、0092 | 第 96 页 L011 的版本冲突同时影响 L010 表列口径和 L012 的重量差 |
| 0133 | 第 107 页 L009 将场曲与像散分行，L006 的计数随之变更 |

## 复核覆盖与剩余工作

[614 条命题](claims.csv)中，S-B 有 403 条，S-D 有 211 条。独立对读结果为 446 同意、164 保留、4 退回。[原问题改法](queue.csv)另计 81 同意、61 保留、7 退回。原改法被退回的编号为 0004、0010、0017、0063、0071、0076、0094。各条依据见[光学对照](../independent/B-comparison.csv)及[光机对照](../independent/D-comparison.csv)。这些是复核意见，未作采纳率统计。

**缺口有两层。** 607 条能对应到事先锁定的同义判断，[另 7 条](gaps.md)只有后补核查，不能追记为当时已独立判断。另一方面，[2,318 处定位](locations.csv)里 B 有项 231 处、D 有项 145 处、重叠 56 处。其余 1,998 处含标题、署名及历史叙述，也含未判范围的科学内容。535 个表行里 444 个没有这两组命题。表行还应对照 [S-A](../calculations/S-A.md) 等专项。不能把这些数解释为漏错数或全书通过率。

**分层核对**沿用原始重大标记，350 条中 254 条为 P4。一般 264 条按主责、原等级的实际字符串分 11 组，组内以 `SHA256(底本SHA256字符串 + 原命题唯一编号)` 的 UTF-8 摘要升序，抽前十分之一，组内向上取整，合计 32 条。重大有 348 条、一般样本有 31 条匹配先前锁定的判断。该抽样为事后重现的检查清单，补查发生在首次对照之后。组间术语有重叠，使用的基础模型相同，不能据此估计独立专家的一致程度。

需要另请复核者时，以下命令只向标准输出发送定位、原文合行、前项和后项，不附旧判级、新判断或改写。由未参与原调查的人先记录自己的结论，再打开上面的对照。`gaps` 取 7 处缺口，`sample` 取 32 处一般样本，`p1` 取 6 处 P1。三组可能重叠。

```sh
python -B tools/check_changes.py --packet gaps
python -B tools/check_changes.py --packet sample
python -B tools/check_changes.py --packet p1
```

编辑确定采用时，应另记原建议号、裁定者、采用或舍弃理由、最终文本定位和实际写回提交。复查者再核前后段、异版表格、图注与交叉引用。保留当时的提案快照和未决标记，避免用新的结论覆盖旧证据。

**English** · The review distinguishes claims, proposed remedies and editorial decisions. All 149 original issue IDs lead to exact excerpts. The two proposal tables have 177 entries at 153 locations. Preview one location with `--show` or prepare a verdict-free reviewer packet with `--packet`. The seven unmatched findings, the remaining screening and the actual typeset pages still need review.
