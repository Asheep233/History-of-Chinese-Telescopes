# S-A 前置计算的独立复核试做

**独立记录于 2026-12-26 12:09:16 UTC 冻结**。后面的对照及建议另记。此记录由未参加本轮 S-A 重建的另一名同模型 Agent 完成。未评级、无主编指派，供专业复核与编辑决策，不授予正式验收。

## 1 · 复核问题与边界

在第二稿的谱线、近轴模型及标称规格下，原表计算能否由另一套方法重现？舍入、参考面或资料版次能否改变可写入正文的判断？按仓库判级规程与复算工作单，仅从下表及 S00 相邻原文、公开原件起步。已在 S-B 试做过其中的视场公式与少数示例，本轮独立改用两条边缘光线的夹角，未将 S-B 验算视为第二份独立证据。未先读本轮 S-A 重建脚本、验算表、材料索引或说明。

| 原件 | 本次核查 | 对应 S00 文字 |
|---|---|---|
| [F-3420181568a2](../../research/science/F-3420181568a2.csv) | 薄双片3行，10个非空计算输出 | B2-P073-L002 至 L011、P074-L001 至 L004、P075-L006 |
| [F-2d7183dea68d](../../research/science/F-2d7183dea68d.csv) | 8 种材料，保留旧版及缺项 | B2-P072-L008 至 L011、P074-L008 至 L009、P131-L004 至 L011 |
| [F-71453348e7c1](../../research/science/F-71453348e7c1.csv) | 4 组各 7 个谱线与色散数值 | B2-P073-L008、P131-L007、L008、L010、L011 |
| [F-2cc43d2e968f](../../research/science/F-2cc43d2e968f.csv) | 16 组各 7 个输出 | B2-P100-L006 至 L018、P101-L001 至 L012 |

[独立核算程序](../../tools/verify_a_independent.py) SHA-256 为 `8981e532781010404c64601efb749f640997d7e8cf8378f15ae8f2af207d2561`。程序固定四个原输入及 [S00](../../research/science/F-bddb7fee13b6.csv) 的 SHA-256，只读本地文件，不依赖待复核程序。原始字节的换行转换会触发版本校验。运行 `python -B tools/verify_a_independent.py`，CPython 3.14.9 标准库，使用有理数、45位十进制与双精度三角函数。退出码 0。薄双片结果转换后按相对 10⁻¹² 或绝对 10⁻¹⁴ 的浮点容差比对，显示值按原列最大小数位最近舍入，尾零不增加实测精度。所有数值容差只用于验证公式实现。没有原始熔炉批次、实镜性能、第二稿图面或图版权利核验。

## 2 · 对读前记录

### CAL-AI-01 · 一阶双片

光行方向为正，薄片相接，焦距从等效主面量起。总光焦度以 d 线为参考，单位为 m⁻¹。设 V₁>V₂>0，先按消色差约束得到负正片功率比 −V₂/V₁，再用总光焦度归一。若 V₁=V₂，则相加等于非零目标功率与一级色差为零不相容。程序精确检验两条等式，并检验 P075-L006 的 90/30 和 90/60 边界示例。

| V₁ 与假设 P₂ | Φ₁、Φ₂（m⁻¹） | (Φg−ΦF)/Φd | 一阶 fg−fF（mm） |
|---|---|---|---|
| 81.54，未给 | 3.78551532、−2.78551532 | 不适用 | 不适用 |
| 94.93，0.550 | 2.71772116、−1.71772116 | −0.000458058975 | +0.458058975 |
| 94.93，0.535 | 同上 | −0.000028628686 | +0.028628686 |

三行共10项重现。这里用单片的 ΔΦᵢ=ΦᵢPᵢ/Vᵢ 求和，取 Δf≈−ΔΦ/Φd²。精确式为 −ΔΦ/(ΦgΦF)，题设并未指定 ΦF=Φd。若另作此假设，倒数差分别给 +0.458268889 与 +0.028629506 mm，较线性结果多 0.000209914 和 0.000000820 mm。它们只作敏感性例子，不能代替原始一阶模型。P₂ 是假设值，不能据此指定实际负片或镜头色差。

### CAL-AI-02 · 材料

波长按原表 g、F、d、C 依次 435.835、486.13、587.56、656.27 nm，进入色散式前转为 µm。HOYA 以 x=λ² 对 n²=a+bx+c/x+d/x²+e/x³+f/x⁴ 嵌套求值。Sellmeier 模型用 n²=1+Σ Aᵢx/(x−Bᵢ)。OHARA 与 CDGM 的 B 或 L 已按 µm² 使用。Malitson 的表 III 同时列出极点波长及已舍入的平方，这里使用波长自行平方来复现原表。以未舍入值求 Vd=(nd−1)/(nF−nC) 与 Pg,F=(ng−nF)/(nF−nC)。OK-4 只用近似谱线的五位转录值。下表位数供计算追踪。

| 牌号 | 重算 Vd | 主色散 | 重算 Pg,F | 支持范围 |
|---|---|---|---|---|
| FCD1 | 81.60717505 | 0.00609011749 | 0.5388105274 | 两版 HOYA 系数相同 |
| FCD100 | 95.09900516 | 0.00459521740 | 0.5335782420 | 同上 |
| CaF₂ | 94.99444576 | 0.00456710198 | 0.5386206944 | 24 °C 合成晶体拟合 |
| OK-4 | 92.04526749 | 0.00486000000 | 0.5349794239 | 二手表值的运算，原厂 d 线数据待核 |

四行共28个数在规定舍入下均重现。对照第二稿第131页，8 行材料和原表前六列相符。易误判的情况有以下几种。

1. FCD1、FCD100 两组若直接减显示的 nF 与 nC，会得到 0.00609011 与 0.00459521，比未舍入值分别取八位显示少 10⁻⁸。提前舍入同样改变 Vd 和部分色散，不是充分的抄录错误证据。
2. S-FPL51 的五位折射率直接相减，得 0.00328/0.00609=0.538587849，通常取三位为 0.539。若分母另用六位主色散 0.006095，则为 0.538146021。厂方直接列 0.5375，后者与“约0.538”相容。建议保留历史数值记录，另注明厂方直接值，去掉把 0.538 唯一归于五位折射率的说法。第72页用目录主色散与 nd 计算，S-FPL51 得 81.54225、S-FPL53 得 94.92644，分别取两位为 81.54、94.93。
3. 25-04 版 S-FPL53 的拟合给 Vd≈94.94464、Pg,F≈0.534264，与厂方直接列的94.93、0.5340有别，拟合不能取代目录。S-FPL55 拟合 Vd≈94.65968，目录94.66。H-FK61 的原表 Pg,F 为空，但现行厂方单页直接列0.5379。六位谱线反算约0.537931。厂方标 g 线435.83 nm，程序以统一435.835 nm作补充敏感性试算，不据此判定原表末位有误。
4. OK-4 的 g、F、d、C 实际选取435.8、486.1、587.6、656.3 nm。若四个 n 只受末位最近舍入影响，容许各自变化 ±0.000005，极端组合给 Vd 约91.855–92.236，Pg,F 约0.53183–0.53814。该范围仅展示量化效应，不能充当测量置信区间。未证明与其他材料同温、同气压或同一折射率参考介质。

### CAL-AI-03 · 几何

无畸变直线投影、画幅居中垂轴。使用两边缘光线的叉积和点积直接求全角 atan2(wf, f²−w²/4)，宽高及焦距同以 m 代入。角采样用近轴 p/f 从 rad 换角秒，另核书中舍入系数206.265。半对角线用两半边的欧氏范数。16行112项均与四位显示一致，第二稿16行80个数值与两位舍入一致。最大绝对显示差为视场0.00004912°以内，角采样0.00004813″/px以内，角点高度0.00000766 mm以内。44×33与36×24 mm的角点差为5.866692 mm，面积增68.05556%。只检验标称输入的几何关系，不能据此核型号实测焦距、像圈照度或边缘成像。

## 3 · 独立原件核查

2026-12-26 查阅。公式、表列、再版和数据库转录按同一来源链处理。未取得转载授权，未将图页、系数库文件或书稿原件另行分发。PDF 用 pypdf 6.21.4 与 Poppler 26.11.0 作文字及图面核对。未能重开原档的状态另标。

| 来源与定位 | 读到的内容及限制 |
|---|---|
| [OHARA 谱线和拟合说明](https://oharacorp.com/optical-glass/optical-properties/)、[S-FPL51 数据字数说明](https://oharacorp.com/glass/s-fpl51/) | 已读谱线、Sellmeier 与 Dispersion and Abbe Number 相关段。目录主色散按六位折射率计算，网页五位显示不等同于计算底数。 |
| OHARA 25-04 各一页的 [S-FPL51](https://oharacorp.com/wp-content/uploads/2025/04/esfpl51.pdf)、[S-FPL53](https://oharacorp.com/wp-content/uploads/2025/04/esfpl53.pdf)、[S-FPL55](https://oharacorp.com/wp-content/uploads/2025/04/esfpl55.pdf) | 已核页眉、相对部分色散、色散常数和热膨胀数据。SHA-256 依次为 `834912e8809a9e2c217f9e127ded14c8efa3b69339149b5e6f143ed194e725bc`、`437b17d797bc5d117ef4b5670abfc3ecaad13f364c86825086058695201bc4b7`、`c06531f229882c03b367ce83d2abae3de953f78865255794c586fd4613210b4f`。 |
| [S-FPL53 旧地址](https://oharacorp.com/wp-content/uploads/datasheets/esfpl53.pdf) | 直接访问404，搜索索引中旧PDF的文字层可读24-01、94.93、0.5340及膨胀系数145，未取得旧档字节和图面。新版−30至70 °C均值为143×10⁻⁷ K⁻¹。应按版次分别记录14.5与14.3 ppm/K。 |
| [成都光明 H-FK61 单页](https://www.cdgmgd.com/webapp/pdf/H-FK61.pdf) | p1 型号497816，已核主色散、Pg,F 和 K/L 项。SHA-256 `491f5374a7869d733cc960af808682a88fd93a8e8311730815ee773b7af51da6`。 |
| [2017-04-01 HOYA 目录镜像](https://refractiveindex.info/download/data/2017/hoya_2017-04-01.agf)、[HOYA 原厂现行目录](https://www.hoya-opticalworld.com/common/agf/HOYA20261202.agf) | 已对读 FCD1 与 FCD100 的 NM、CD、TD、LD 条目，2017与2026-12-02两版色散系数一致，TD末项由20变23，不能按同一温度记录合并。2017镜像 SHA-256 `9ca6b2bda157ba18333607f07a2af2458d7b097b86651ebb0743644b0ee96823`，2026原厂 SHA-256 `830ff42acc94aea940a1f6acc231a406675dc4c6148f683273dfc93ae29608ee`。原列293 K与20 °C（293.15 K）只可按约数理解。 |
| [I. H. Malitson，Applied Optics 2，1103–1107，1963](https://opg.optica.org/ao/abstract.cfm?uri=ao-2-11-1103) | DOI 10.1364/AO.2.001103，原刊网页表 III 已核24 °C的合成萤石三对系数，[数据库转录](https://refractiveindex.info/?shelf=main&book=CaF2&page=Malitson)与之相符。未逐页核全文的空气与真空基准。 |
| [Acuitik 的 OK4 表](https://www.acuitik.com/en/materials/ok4lzos.html) | 已读11个样点中的对应4行，所引 LZOS 旧目录未重开。厂商俄文页检索摘录为 e 线，不能核定 d 线及全谱。 |

本次人员与范围声明适用于后续对照。无已知商业利益，协调者和复核者共享工作环境及模型系列，双方仍可能存在共同偏差。

```yaml
task_id: "S-A independent calculation pilot"
model: "GPT-6, build unknown"
agent_client: "Codex desktop, version unknown"
research_date: "2026-12-26"
scope_and_level: "unrated / pilot / no editorial appointment"
web_access: true
pdf_access: "Selected manufacturer data sheets, no draft PDF"
image_or_ocr: "Selected manufacturer PDF pages viewed, no OCR"
code_execution: "CPython 3.14.9 and 3.12.16"
primary_sources_checked: ["OHARA 25-04", "H-FK61", "HOYA 20261202", "Malitson Table III"]
unverified_sources: "OK-4 original catalog, OHARA legacy bytes, draft figures, production lots"
evidence_and_result_links: ["../../tools/verify_a_independent.py"]
limitations_and_conflicts: ["Shared model family", "No commercial interests known", "Prior S-B field calculations"]
checks: "10 model outputs, 28 spectral cells, 112 geometry cells, 80 draft values, 8 material rows"
independent_review: pending
```

<!-- A-INDEPENDENT-END -->

## 4 · 冻结后比对与处置

冻结范围为本页从首字节到上方 HTML 结束标记及紧随的一个 LF。SHA-256 为 `d8d2583b1358cdacd1c71ef90fdfbbc9c4aab6a60b32090893db56657830f010`。2026-12-26 12:09 UTC 之后才打开 [S-A 说明](../calculations/S-A.md)、[重建程序](../../tools/recompute_a.py)、[142 行对照](../calculations/A-cells.csv)、[21 个系数检查](../calculations/A-spectrum.csv) 和 [来源索引](../calculations/material-sources.csv)。对读时重建程序 LF 版 SHA-256 为 `db8ba35b4f8e5fab29710540e17f681705fbb746ca42891053b72edf844c083e`。

**同意数值复现结论，保留以下解释与证据边界。**

- 已按原输入的10个双片输出、8个反算主色散、12个显示折射率衍生量、112个摄影几何量另算142行，逐行核对重建值。与重建表转双精度后的最大绝对差为 1.78×10⁻¹⁵ 以内，各项符合上文计算容差。第141页附录 B2-P141-L008 至 L023 另核16行共80个显示数、型号及焦距，也全部相符。运行 `python -B tools/recompute_a.py` 和 `python -B tools/check.py` 均通过。没有使用重建写入选项。
- [21 个系数检查](../calculations/A-spectrum.csv)的输出均和独立程序在报告所留有效位内相符。若按各字段原印位数、先用显示的 n 相减，超过半末位的确为 CAL-A-019、020、023、024、025、027。两种程序有不同分母。盲核的28个数据含16个折射率，另核8个材料行的文字，未把这些都计为历史复算项。FCD100 的 Vd 原印为95.099，半单位取0.0005。前述盲核把四位当作更严的系数复原测试，不能据此把显示值反推的差额再算一项。
- 同意 S-FPL51 改引原厂0.5375。对“旧估计在原精度内”须区分估数本身与估数方法。若直接采用五位 n 并按通常规则保留三位，结果为0.539，见第2节。建议不用五位 n 的算术验证原估数。H-FK61 的0.5379另有厂方单页支持。两者均须保留出处版本及旧值。
- 使用原刊表 III 已复核 A-M63 拟合系数，未核论文全部环境修正。A-HOYA17 与2026原厂版的 CD 一致、TD 末项不同。A-O51、A-O53、A-O55 和 A-HOYA17 的文件哈希同本次独立记录。本次用成都光明的 H-FK61 单页，未把该单页和 A-C23 当成两组独立实验。其他总目录和温度专题不在本次逐版验证范围内。
- 建议对正文和附录采用相同的材料键。光焦度差需注明 g−F 与 d 线参考，负片仅为假想。此处没有裁定具体实镜、图80/81/82/96、批次、作者术语或资料授权。专业复验、编辑裁定、写回和回归待办。
