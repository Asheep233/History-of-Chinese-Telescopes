# S-B 盲审记录 · 折射镜第二稿

**锁定于 2026-12-26 11:48:50 UTC**。这是一份未评级 Agent 的独立试做，供光学审阅者和编辑逐条复验。没有主编任命，不是正式验收。冻结对象限以下两个文件的原始字节。后续对照另表保存，不能覆盖这里的判级。

| 冻结对象 | SHA-256 |
|---|---|
| [91 条初始判断](B-blind.csv) | `6428f43d992103de3c3d41cac7bb052e817496155f27a3c0191f653258453bad` |
| [独立复算脚本](../../tools/recompute_b.py) | `037a793cf7a2889246ed977b484b66d8241953dd720bd4236014b5ba12bae3f4` |

## 问题、范围和职责

能否从第二稿引述的光学模型、厂商目录和个别测试，得到原文所述的物理量、测量条件及样品结论？反例包括同一 RMS 对应不同峰值、测量瞳小于标称口径、不同处理栏被读成机械操作，以及画幅覆盖被当成像质保证。

本地复核任务于 2026-12-26 当日接收并交付。按 AGENTS.md、路线图、进度中的项目状态、贡献指南及 Agent 参与指南执行，方法见 [判级规程](../../research/science/F-714757a6e3ac.md)、[锁定与比对](../../research/science/F-17304411b8f4.md)、[复算工作单](../../research/science/F-393be330371a.md)。未参与对应初审。只接收中性定位及相邻原文，先读报告、算式和反例。未打开初审问题单、04、05、历史验算输出或批注稿。与协调者属同一模型和工作环境，存在共同偏差，后续需另一位有专业资格者审定。

- 底本为 [S00 合行表](../../research/science/F-bddb7fee13b6.csv) 的文字，SHA-256 `0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89`。中性 B.csv 的 SHA-256 为 `6f9ac0c6e8243fa41bf25a9b56008858c5a6fad7caf3d0e437ea4b48fd782f8f`。后者不随稿分发。按盲审 CSV 中每个定位第一次出现的次序提取原表的定位ID、原文合行、前项、后项即可复查文字。
- 与底本逐行相等的 53 个定位拆成 91 条局部命题或追证项。P4 有 57 条，P2 有 11 条，P3 有 8 条，PX 有 15 条。本表未判 P0 或 P1。该分布只描述试做，不代表原始命题分母、通过率、全书错误率或编辑决定。没有复看书稿 PDF 图面。图83、87、90、94、95、106的图面或配套标注仍需核对。P4 可限于“报告列有此数”，不等于独立重现仪器输出。
- 编号 SB-B2-P… 为临时别名，不占主表编号。证据栏 E1/nn 指下述推导和脚本 CAL-B-00nn。E2 为专业出版物或教学说明，E3 为厂方，E4 为具备条件的样品报告，E5 为观察者记述或转述，EX 表示尚缺材料。报告原图、重绘图、样品实测和由数据推断的性能分别判断。未开 Issue，未改书稿或主表。正式复核、裁决、采纳、写回、回归均待办。

## 复算口径与结果

运行 `python -B tools/recompute_b.py`，本次使用 CPython 3.14.9 标准库，无随机输入。退出码 0。脚本保留未舍入值及显示单位。数值恒等检查事先取相对容差 10⁻¹²、绝对容差 10⁻¹⁴，仅供双精度运算，不能作为测量容差。排版数字按最近末位核对，近似模型与报告只列残差，未预设合格阈值。复核脚本与表的哈希可用 `Get-FileHash -Algorithm SHA256 -LiteralPath review/independent/B-blind.csv,tools/recompute_b.py`。换行转换也会改变字节哈希。

取无穷远天体、空气中等效焦距 $f$、有效入瞳直径 $D$、焦比 $N=f/D$。长度用 m，毫米、微米、纳米分别乘 $10^{-3},10^{-6},10^{-9}$。入射自左向右，主面起沿像方为正，角度用 rad，换算角秒乘 $648000/\pi$。各报告的相对焦移另保留原表符号。标称和转录值不补精度。波长按报告给出的 nm 数值，同一式中光程差与波长用一致基准，不擅自折算真空波长。

- 01–05、10、17。无阻挡均匀圆瞳的夫琅禾费振幅为 $2J_1(x)/x$，$x=\pi D\sin\theta/\lambda$。展开为 $\sum_{k\ge0}(-x^2/4)^k/[k!(k+1)!]$，在 3.8–4 二分首零得系数 1.21966989。算例角度小于 $7\times10^{-6}$ rad，正弦线性化相对误差小于 $10^{-11}$。手算 $1.22(550\times10^{-9})/0.1\times206265=1.38404$ 角秒，级数计算的近轴角为 1.38366 角秒。焦面第一暗环直径约 $2.44\lambda N$。锥面相似三角形给几何斑 $|\Delta z|/N$，示例相对焦移 0.0005 只作说明。目镜焦距 $e$，倍率和出瞳分别为 $f/e$ 与 $D/(f/e)=e/N$。
- 06–09、18。法向空气与无损玻璃界面反射率 $R=[(n_2-n_1)/(n_2+n_1)]^2$。独立直透 $m$ 面为 $(1-R)^m$。波前光程差 $W$ 去活塞、位置及给定参考焦面影响后，令 $\phi=2\pi W/\lambda$。固定瞳振幅下相位平均给出 $S=|\langle e^{i\phi}\rangle|^2$，小相位下首个修正为 $-\langle\phi^2\rangle$。扩展近似 $\exp[-(2\pi\sigma/\lambda)^2]$ 与之首阶相同，$\sigma$ 为波前 RMS。等面积两级相位 $\pm a$ 给 $\cos^2a$，与指数式不同。由 $\cos x\ge1-x^2/2$ 可得均匀照明下 $S\ge\max(0,1-\langle\phi^2\rangle/2)^2$，下界不能验证报告算法。A16 红光到货、蓝光原栏的“近似值减报告值”分别约 −0.03775、−0.03639。A16 p1 列 RMS 不确定度 0.6 nm，无法代替瞳权、去除项、采样和模型差异分析。
- 11–16。直线投影 $x=f\tan\theta$ 给出全角 $2\arctan(w/2f)$。中心像元角宽将 $w$ 换成像元宽度 $p$，小角下取 $p/f$。对传感器倾角 $\alpha$，投影跨度 $w$ 对应离焦 $w\tan\alpha$，若用芯片面内宽度则为 $w\sin\alpha$。36 mm、0.05° 时差约 $1.20\times10^{-5}$ µm。折射率 $n$、厚 $t$ 的平行平板在近轴会聚束中使焦点向后移动 $t(1-1/n)$，例取 2 mm 与 1.5。减焦倍率乘原焦距，入瞳不变才同比改变焦比。

## 原件记录

访问日期均为 2026-12-26。公开网页或厂商自述只能支持对应表述。未取得图文复制、商业使用或重绘授权。检查仅保留追溯信息和必要事实。

### 有页码的检测报告和厂商目录

[AiryLab 公开报告目录及最佳焦点说明](https://airylab.com/astronomy-test-reports/)列出五件。前三件目录旧链接指向 .net，本次在同机构 .com 的同一路径取得对应编号报告。只按下列实际读本核对，未证明旧站字节一致。使用 Python 3.12.16、pypdf 6.21.4 查页，再用 Poppler pdftoppm 26.11.0 在内存中查看指定报告图面。Poppler 报过显示字体缺失，关键数值通过图面或可提取正文核对。A10 页眉标公开，A12、A14、A15、A16 页眉标私有。目录可达与授权范围应分别记录。均未保存报告副本或源图。

| 键与原页 | 版次、对象及定位 | PDF SHA-256 |
|---|---|---|
| [A10](https://airylab.com/contenu/mesures/astro/rapport%202010-44001.pdf) | 2010-44001，2010-10-28，Sky Watcher 150/1200。p1、3、12，§1.4.1。标称150、实际145、测量140 mm | `54130fefc487c7ef50f9865582c05bf8b76f605c97ff56575b18a07e1d9a803d` |
| [A12](https://airylab.com/contenu/mesures/astro/rapport%202012-03001.pdf) | 2012-03001，2012-01-10，Esprit 150。p1、7、12、15–17，§2.4.1 与 §3。检测日期按日月年读 | `0022e9361a87cbde71c926475e0f64f4eee5cf452280fdd4916799b396f00420` |
| [A14](https://airylab.com/contenu/mesures/astro/rapport%202014-20003.pdf) | 2014-20003，2014-05-13，Skywatcher 80/600。p1、4–5、8、11、14，§2.2–2.4.1 | `2d16dcf25db0affd8149a962a6430aa885c2463a62b5d6398be384aa5d3a76ac` |
| [A15](https://airylab.com/contenu/mesures/astro/rapport%202015-47001a.pdf) | 首页2015-47001，页眉2014-20001 FJ，2015-11-18，TSA102。p1、5、6、9、12、19–21。区分全瞳及35%瞳 | `eda68648beb7434bc978aaf0fce433d6ed27afdee70e34d00e2a81e9962c3ec1` |
| [A16](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf) | 2016-40002，日期印作27/09/20165，TS 150/1000。p1、5–7、10、13、17，§3.1–3.4 与 §3.6.1 | `10dc0ecf69bc744807705a92123c2875999091cec44a8675fd8ef9a66023ec93` |
| [APT](https://www.astro-physics.info/products/telescopes/180edt/180edt.pdf) | Astro-Physics 180 EDT，p1、2 规格与色差宣传 | `3c6de3bbaf886ae0550c58bc6d02db12808267b9a1be3a847d7e8316fc25c18a` |
| [APF](https://www.astro-physics.info/products/telescopes/180edf/180edf.pdf) | Astro-Physics 180 EDF，p1 油隔与规格 | `f83633643e10f12c03e82fbb9f00438846df579f0a5631e7c2512661fc3a5e6d` |
| [AP6](https://www.astro-physics.info/products/telescopes/206edf/206edf.pdf) | Astro-Physics 206 EDF，p1 摄影组合、焦距和镜尾。三种 [AP 原厂历史页](https://www.astro-physics.info/products/producthistory.htm) 条目均未据此推定年份 | `876b7f94123b2c9c7556c56c12171da0db03fbd7d3c54bf8a966ed0178d67dd6` |

### 网页、教材与玩家记录

- [MOR](https://assets.cambridge.org/97811076/19609/excerpt/9781107619609_excerpt.pdf) 为 Ian Morison，Cambridge University Press，*An Amateur’s Guide to Observing and Imaging the Heavens*，ISBN 978-1-107-61960-9，试读本第1章 p5 “The Resolution of a Telescope”，已读经验式与瑞利定义。另一项 [MTF](https://www.microscopyu.com/microscopy-basics/modulation-transfer-function) 为 Nikon MicroscopyU 同名教学页，已读图1前后对正弦和方波的区分。只取通用定义。
- [V100](https://www.scopeviews.co.uk/SW100EDPro.htm) 与 [V120](https://www.scopeviews.co.uk/SW120ED.htm) 为 Roger Vine 的 100ED DS-Pro 和 Equinox 120ED 评测。已读相应规格、调焦、星测、月面与行星、深空及摄影相关段落。两页来自同一作者，日期未核。V120 的薄霾曝光不移给其他 120ED 版本。
- RICOH IMAGING 日本 [P75 介绍](https://www.ricoh-imaging.co.jp/japan/products/telescope/normal/75sdhf-xw/)、[P75 规格](https://www.ricoh-imaging.co.jp/japan/products/telescope/normal/75sdhf-xw/spec.html)、[P100 规格](https://www.ricoh-imaging.co.jp/japan/products/telescope/normal/100sduf2/spec.html)、[P125 介绍](https://www.ricoh-imaging.co.jp/japan/products/telescope/normal/125sdp/) 与 [P125 规格](https://www.ricoh-imaging.co.jp/japan/products/telescope/normal/125sdp/spec.html)。已读对应型号的光学配置、焦距和像圈栏。同一厂商多页，不重复计独立证据，网页未定年。
- [T180](https://skyroveroptics.com/blogs/blog/coming-soon-sky-rover-180apo-pro-astronomical-telescope) 为天虎英文站2023-12-15发布文，已读介绍及规格栏，原图刻度未核。[T70](https://skyroveroptics.com/products/70mm-f-5-super-astrograph-v4-telescope) 仅核现行产品介绍，不能替代历史出厂通知。
- [C115](https://www.cloudynights.com/forums/topic/873207-dpac-test-of-ts-photoline-115mm-f7/) 对应 D115-01，Joe G，2023-04-22，第1帖已读，后续颜色图未独立判读。[C155](https://www.cloudynights.com/forums/topic/997420-stellarvue-ownersany-hard-data-in-green/?comment=14636524&do=findComment) 对应 D155-01 线索，检索摘录为 amoy 第11帖，4月17日，年份未核。打开主题后未完整读取第11帖及图源，摘录不构成原件核验。

### 声明

```yaml
task_id: "S-B optics blind sample"
model: "GPT-6, build unknown"
agent_client: "Codex desktop, version unknown"
research_date: "2026-12-26"
scope_and_level: "unrated / pilot / no editorial appointment"
web_access: true
pdf_access: "Selected optical reports and catalog pages. No draft PDF."
image_or_ocr: "Visual checks of source PDF pages. No OCR."
code_execution: "CPython 3.14.9 and 3.12.16, pypdf 6.21.4, Poppler 26.11.0"
primary_sources_checked: [A10, A12, A14, A15, A16, APT, APF, AP6, P75, P100, P125, V100, V120, T180, C115]
unverified_sources: "Draft figures, instrument arrays, C155 images, T70 notices, D110-02 and all PX items"
evidence_and_result_links: ["B-blind.csv", "../../tools/recompute_b.py"]
limitations_and_conflicts: ["No known commercial interest", "Same model family and working environment as coordinator", "No manuscript acceptance or image license"]
checks: "Recomputed CAL-B-0001 through 0018. Verified 53 locators and 91 unique pilot IDs. Repository check reserved until unblinding."
independent_review: pending
```
