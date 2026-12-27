# 获准写回后怎样对读新 PDF

[七项交接](../handoff.md) · [二稿的表栏和链接](../screening/pdf.md) · [图源异常](../figures/credit-links.csv) · [逐定位对读](reading.md) · [192 组正文的行数与接页](copyfit.md) · [比对程序](../../tools/compare_edition.py) · [试读匹配](../../tools/edition_readings.py) · [测试](../../tools/check_edition_diff.py)

**ED-04 准备，2026-12-27。** 现在有原件和待审的改句，尚无获准写回的新版。下文记录程序实测结果，编辑验收、写回人和复核人仍待落实。工具只读本机文件，报告写到标准输出，不打开文中链接。

## 先核版本，再看差异

用装有 PyMuPDF 的 Python 3.10 或以上版本，在仓库根目录运行。首行可以直接核对二稿与自身。次行的 `NEW.pdf` 代表日后实际发来的 PDF。两种用法都不改文件。

```sh
python -X utf8 -B tools/compare_edition.py originals/draft-2.pdf --proposals --figures
python -X utf8 -B tools/compare_edition.py NEW.pdf --proposals --figures
```

要单独保存报告，可将输出重定向到仓库外一个**尚不存在**的 JSON 文件。观察终端的退出码。0 表示字节相同，1 表示字节不同且有完整报告，2 表示参数或读取错误。出现异常或没有完整 JSON 时不据退出码作验收判断。相同文件也会列出原有链接风险。

- 默认只列定位、页码、类别、变化区间和目标摘要。`--excerpts` 另列差异前后各 12 个字符，整段删除时可能很长。`--reviewer` 可写实际复核者的公开代号，原样记录，缺省为空。程序不能核实身份或代表此人签字。
- 第一次先核 `before.sha256` 与 `after.sha256`。原件是 `0a02dc5d524ec6b0323140979d2ffd60be103b33691db2853aab4acf5eae19fc`。本工具以二稿为固定起点。若另有中间稿，要同时保留实际写回前的版本，分清累积差异与本轮改动。
- 要核已批准的提案，仍应在另存的工作记录中对照批准范围、审批依据、实际写回者、前后版本、复核者、日期和处理结论。不要把私有 PDF、说明链接的本机地址或含未公开文字的报告提交进公共仓库。

## 按报告找回页面

|字段|能查什么|人工复核要点|
|---|---|---|
|`changes.text`|以 S00 原始行序和二稿页码找回数字、单位、运算符、图注、图源、书目和普通文字变化。`after_pages` 按新版 PDF 的物理页计。|位置为两本书各自非空白文字串的零起半开区间。边界插入列两侧定位。段落重排、整表替换可能合为大片差异。数字和公式标签仅提示，仍须逐字读上下文。|
|`changes.links`|对比注释的顺序、矩形、矩形中心所在行文字的摘要、类型与目标摘要，旧项带 S00 编号。|换行或页码改变也会报警。按新页、矩形与上下文核实际引用。校对目录、文献与图片署名三类落点。|
|`link_warnings`|逐版列出非网页文件目标、拼接网址和未解析链接。|移除跳转也会使警告消失。须核实应保留的文字、图源和分列后的地址，不能只清掉链接。|
|`changes.outline_entries`、`running_pages`|书签顺序、标题或目标，已知页眉及页脚的位置和文字。|书签序号从 1 起。重排后还应点开目录。无法识别的新页眉页脚转入文字差异。|
|`changes.rendered_pages`|比较同页的页面尺寸、方向和每点一像素的 RGB 渲染。|文字没变但分栏、公式字形或图面发生变化时也能提示。只比较给定分辨率，不能排除更细的差异。|
|`changes.original_boxes`、`figure_boxes`|在原页原框逐块比较，图框旁附原图注定位，含封面。|沿用旧框有助于发现位移。若重新分页或缩放，框内的变化不能说明内容被删。须翻到新图，核图号、图注、引用和实际留图范围。|

`--proposals` 另查 289 处的 328 项试读。用未改的两侧文字各至多 80 个非空白字符，连同中间连续几处的文字一起找。只报恰好命中一次的组合。`original` 是仍与原文相合的组，`candidates` 列相合的试读编号，`unresolved` 包括改用新措辞、撤图、相邻段也改动、上下文不足或重复。匹配不判断编辑意图。第 120 页三处单元格内的竖线和 142.7 的书目竖线均随原文保留。两条新增行作为各自锚点之前的文字处理。

## 换页后找图与图注

只看原框，前面插一页就可能让此后的每一幅图都报警。加 `--figures` 后，[图位比对](../../tools/edition_figures.py)另列 `figure_matches`。先以原页、图框、图注全文和[实测图位](../figures/plates.csv)逐处核二稿。旧框报警仍保留。查新版时按下列顺序看。

1. 先看 `unresolved` 和 `unpaired`。前者列二稿未能对应的图及其定位，后者列新版尚未配对的图位。`possible` 是仍可考虑的同图位置，`same_number` 只按图注编号给线索。没有精确对应可能源于换图、重编码、撤图或分栏改变。没有足够证据就不自动归并。
2. 再看 `matched` 的前后页码与图框。位图按提取字节的 SHA-256 找回，封面和图 07 用了同一份图，重复时还要求两边各只有一处图注全文相符。矢量图先找与二稿两种画幅相近且有至少三行文字的填充矩形，再依框内文字找候选。仅凭文字相同，不能认定线条和数据没改。
3. 查 `flags`。`page`、`box`、`rotation`、`geometry` 分列换页、位置或范围变化、页面旋转与图形变换。`mask` 核可提取的位图蒙版，`visible` 比较实际落版处每点一像素的 RGB 画面和尺寸，涵盖覆盖物、矢量改线和裁切。细小位移或抗锯齿也会报警。`outside` 表示没有取到有效画面。
4. 核 `number`、`caption`、`unclear_caption` 和 `repeated_number`。按下方同栏最近的文字及紧邻续行试读，先分辨图号和紧接的年份，再去空白比全文。封面无图号。并栏、图注移到上方或跨页、文字转曲和图号后不留间隔的排法都可能读错。还需对读上下文、文内指代、图中数字和末尾署名。新版增加的任意矢量图形不能依靠这一项全面找出，须另查整页渲染。

**二稿实测。** 两次独立读取找回 110 处，105 个位图图位共用 104 份不同图像，另有图 94、96、98、106、107 五幅矢量图。所有图注与 S00 相符，未配对及变化提示均为零。在表的副本上调换图 41 和图 42 的照片，报出两处图号、图注及位置变化。另加一处完全相同的图 07 时，封面仍唯一，图 07 的两处候选都留下。仅将全部图位顺延一页时只报 110 处页码变化。独立内存样页另试图上加线、只改曲线、续行、转图和转页。实验均未重写书稿。

## 原件和反例实测

```sh
python -B tools/check_edition_diff.py
python -B tools/check_edition_diff.py --pdf
python -B tools/check_edition_figures.py
python -B tools/check_edition_figures.py --pdf
```

1. 本版底本有 166 页、2,318 个文字定位、5,938 个非空文字段。移除空白和已识别的页眉页脚后为 122,670 个字符。程序以原行序核对定位，另比 110 个图框和 229 个书签。两次分别读取原件，七组差异均为空。
2. 757 个链接中有 62 处目录跳转、665 个通常网页目标、25 个多址拼接、5 个文件式目标。后两类与[图源清单](../figures/credit-links.csv)的原定位逐项对应。第 165 页图 76、80、84、87 和第 166 页图 108 的链接都没有给出可供读者访问的独立网页。账内另有 7 处本来就无跳转，须另核需否补址。未检测外站是否仍在线。
3. 只在内存片段里更动 41.8 的三位数、80.10 的指数负号、95.1 的单位、100.8 根号内的运算符和 141.22 的表格数值，差异定位恰为这五处。独立的一页样例另试纯网址变化、热区移动、可见数字与矢量线框。未另存改动书稿。
4. 连续相邻的定位合为 200 组，每组最多五个定位。逐组枚举共 1,270 种局部文字组合，另试上下文重复、丢失与未列改写。与原件核对时 200 组均报原文。原[顺序试算](priority.md)中的 682 个子集按各定位单独计，此处另把相邻定位连读，两数用途不同。
5. 实际写回后，表格空栏、字距和脚注、图片中的数字与文字、扫描页、引用是否支持内容、图权及印刷效果仍要人工逐项复核。PDF 提取顺序不是可靠的语义顺序。若更换排版引擎，应先核样页。

**English summary** · The local tool compares a supplied PDF with the pinned second draft. It checks text, page rendering, figure areas, links and navigation. It can find exact local matches to pending proposals. The optional figure check tracks moved images and chart labels separately from page geometry, captions and visible ink. It leaves ambiguous repeats unresolved. Only the baseline and test fixtures have been checked. No edited edition has been accepted or reviewed.
