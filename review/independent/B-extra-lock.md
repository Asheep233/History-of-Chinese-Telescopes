# S-B 补充复核 · 独立记录锁定

取证完成并计算哈希的时刻为 **2026-12-26 12:23:46 UTC**。本次核查补齐中性清单的 178 个定位，检验书稿数字、解释及所引个案能支持什么判断。版本沿用 v1.2、T05 v1.3 与第二稿页序。未获主编指派，未评级，属于试做。证据状态与初审、正式复核、编辑验收分开。

| 对象 | 字节 SHA-256 |
|---|---|
| [补充判断](B-extra.csv) | `766a133e298293fa89e8747d3ce241975724ffe41830efeae6104ac8e5d71320` |
| [独立核算脚本](../../tools/verify_b_extra.py) | `ccfe738e8fcd05c64e36e1c5cd2d5cae589ce769b969bed8c49541ee5c25d0e1` |
| [原文定位表](../../research/science/F-bddb7fee13b6.csv) | `0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89` |
| 中性 Bplus.csv，仅作派发 | `2d782f5cd630c80a18f346769bf89f5a99bb9e9ed36f14f915bcedbf3cbd44bb` |
| [第一轮判断](B-blind.csv)，保持原锁 | `6428f43d992103de3c3d41cac7bb052e817496155f27a3c0191f653258453bad` |

## 独立程度和分母

本轮开始前已完成 [首轮 53 处盲审及解锁后问题对照](B-lock.md)，读过问题单中的 S01、S03、S04 等指定部分和 [S-A 复核](A-review.md) 范围内的初审代码、数表及补充稿。协调者曾提及 OHARA 在 2025 年 4 月更新测量设备的通告。因此本轮属于有信息交叉的独立补复核，不能算正式双盲。此前没有参与旧命题表的初审。在本锁写入前未打开 S-B 全量原命题表。后续逐项对照另表保存，保留原判和本次初始判断。

- 核对 Bplus.csv 各行的定位、原文、前后项与 S00 完全一致。按原文顺序读 91 处正文、70 处表格、9 处图注与 8 处图内文字。在缺少图面的 17 个定位均另列 PX。未访问书稿 PDF。图的说明、检测报告原图和书中重绘图不相互替代。
- 178 个定位拆成 218 项，P4 共 173，P2 共 6，P3 共 9，PX 共 30。P4 可只指有文献这样记载，不保证作者判断为唯一解释。两轮合计 231 个不重复定位，独立意见的切分不同于初审，不能据此计算全书错误率。SBX 是试做别名，不替代正式编号。表中条目的顺序是页、行、拆分序号，未保留中性派发表的随机排列。
- [分级](../../research/science/F-714757a6e3ac.md)、[复算要求](../../research/science/F-393be330371a.md) 与 [锁定要求](../../research/science/F-17304411b8f4.md) 沿用首轮。E1 为推导，E2 为专业教学资料，E3 为厂文，E4 为有条件的检测报告，E5 为玩家或间接材料，EX 为证据不足。多来源共用一个前缀时，逗号后各键继承该前缀。与协调者同模型环境，可能有共同误差，仍需合资格专家审定。
- 重点反证为同一网页两种本体重量、旧版与新版膨胀系数、有效输出宽与名义画幅、几何一致而边缘照度不同，以及论坛目录有入口但不唯一指向一台镜子。没有提交书稿修改、开单、发出询证或对外发布。

## 核算方法

执行 `python -B tools/verify_b_extra.py`。脚本只读 S00，不调用首轮或初审代码。CPython 3.14.9，标准库双精度，退出码 0。输出 JSON 可按页行末六位查回。使用 `Get-FileHash -Algorithm SHA256 -LiteralPath review/independent/B-extra.csv,tools/verify_b_extra.py` 检查原始字节。版本控制改变换行会改变哈希。

- X 采用空气、无穷远物、给定波长和未截光有效入瞳。沿像方为正，实验报告相对符号照录。长度以 m 为基准，mm、μm、nm 对应 10⁻³、10⁻⁶、10⁻⁹ m。波长及波前误差统一单位，角秒换算乘 648000/π。圆瞳首暗环取 1.22λ/D，几何模糊直径取 |Δz|/N。首零精确系数和相位推导见 [首轮复算](B-lock.md)。温差算例用自由线膨胀，各向不均匀和约束另计。薄片式由 Φᵢ,d=(nᵢ,d−1)Kᵢ 与 Vᵢ=(nᵢ,d−1)/(nᵢ,F−nᵢ,C) 得 F−C 焦度差 Φᵢ,d/Vᵢ。取两片差之和为零，消去一片，再乘部分色散 Pᵢ,gF 得 g−F 剩余焦度。固定负片只固定 V₂。脚本对方程残差要求 ≤10⁻¹²。
- XF 以 f 和像宽 w 同为 mm，求 2atan(w/2f)，w 依次取 36、24、44、33 和 0.00376。最后一项换角秒。以半个印刷末位加 10⁻¹² 为浮点核对阈值，16 行 80 个单元格均在范围内。模板选用原行的名义焦距，不保证所有型号的交付规格。手算例 624 mm 给水平约 3.30° 和 1.24″/px。
- XS 将推导用指数近似 exp[−(2πσ/λ)²] 和原值并列。A16 红光到货一例 σ=41 nm，λ=635 nm，算得 0.848249，较原栏低 0.037751。该偏差不能作为判退阈值。26 个实验表行按所在栏逐项核波长与 S，另有 RMS、PV 的核这两项。含正文和附录重复出现的行。A12 §2、§3 不并，A14 原栏与各色最佳焦点分列，A15 不混入 35% 瞳，A16 保留其 99% PTV 说明及对准、处理方式差异。仪器输出不等于本次重现。

## 来源键

访问日期 2026-12-26。A10、A12、A14、A15、A16 的 PDF 路径、日期、异常、哈希和读取流程同 [首轮原件记录](B-lock.md)。本次又查 A12 p4–5、7、11–12、15–17，A14 p4–5、8、11、14，A15 p5–6、9、12，A16 p1、5–7、10、13、17，A10 p12。V100、V120、P100、P125、T180、T70、C115、C155、MTF 也沿用首轮键。C155 只见论坛转述，三张证书图及处理项待核。OH 指 [S-A 原件记录](A-review.md) 中的 OHARA 24-01 索引和 25-04 单页。

下表给出另查的资料。网络页面和论坛有的只读到相关段落、索引或检索摘录。表中页码是查对入口，不能据此宣称核过所有图像、历史版本或完整实验链。仅记录事实与定位，未保留第三方原件、图像或其使用授权。报告图像复用、厂商声明有效期和装机个案仍需编辑另核。

| 键及原件入口 | 本次取用的范围 |
|---|---|
| [TIE](https://media.schott.com/api/public/content/aaa572afd854434fb7b3faa4bc46103f?v=c0f4fa52#page=3) | SCHOTT TIE-29 折射率、阿贝数和相对部分色散 |
| [SCH](https://media.schott.com/api/public/content/b37dbd8fa7e64662b2d0ae523ae56238?download=true&v=97f67105#page=23) | SCHOTT 光学玻璃，均匀性与退火，目录 p23 附近 |
| [ABR](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/how-aberrations-affect-machine-vision-lenses) | Edmund Optics 像散和场曲说明 |
| [RON](https://photonics.creol.ucf.edu/wp-content/uploads/sites/4/2019/06/Metrology_of_Optical_Systems_2015.pdf#page=77) | OP-TEC 2015 版，镜面与光栅几何，图 2-8 附近 |
| [WY](https://wp.optics.arizona.edu/jcwyant/wp-content/uploads/sites/13/2016/08/03-BasicAberrations_and_Optical_Testing.pdf#page=50) | Wyant 与 Creath，波前方差与 Strehl 的小相位展开 |
| [SNR](https://camera.hamamatsu.com/eu/en/learn/technical_information/thechnical_guide/calculating_snr.html) | Hamamatsu，信号与光子噪声方差 |
| [CAR](https://buffaloastronomy.com/wp-content/uploads/spectrum/SpectrumV5I6_NovDec2003.pdf) | Lawrence Carlino，2003 年 11–12 月会刊 PDF 第 1 页，火星段 |
| [TOM](https://www.cloudynights.com/documents/ed80f.pdf) | Tom Trusock，2004 年 2 月评测 p6，见过三支及深入使用两支 |
| [PENT](https://hpn.hatenablog.com/entry/2024/08/27/190611) | 2024-08-27 日文回顾，100EDUF 规格，非 EDHF 处方 |
| [J102](https://astrobackyard.com/explore-scientific-ed102/) | Jones，ED102 CF，M42 与面纱 |
| [ATD](https://www.cloudynights.com/forums/topic/873307-dpac-test-of-an-astro-tech-at125edl/) | Scott in NC，2023-04-23 的 AT125EDL 报告与归属说法 |
| [AT125](https://astronomics.com/collections/astro-tech/products/astro-tech-at125edl-refractor-ota-fcd-100-and-lanthanum-f-7-8-doublet) | Astronomics，AT125EDL 规格和 0.95 承诺 |
| [AT130](https://astronomics.com/products/astro-tech-at130-edt-f-7-ed-triplet-ota) | Astronomics，AT130EDT 规格及 M63 与 M92 的分代 |
| [PLO](https://test.universetoday.com/articles/the-sky-watcher-az4-102-refractor-telescope-how-sweet-it-is) | Plotner，2009-09-30，Suzhou Synta 设备段 |
| [CFF](https://www.cloudynights.com/forums/topic/902635-dpac-and-star-test-cff-185-f68/) | Jeff B，2023-12-08，SN009、热态和 133 LPI |
| [SW1](https://www.cloudynights.com/forums/topic/874851-dpac-test-sw150ed/) | Jeff B，第一支 SW150ED 的目镜接口与激光对中 |
| [SW2](https://www.cloudynights.com/forums/topic/875910-dpac-test-sw150ed-sample-no2/) | Jeff B，第二支 SW150ED 和热态记录 |
| [SWQC](https://www.cloudynights.com/forums/topic/639369-evostar-150ed-is-now-available/) | 2018-11-08 的厂商公告，Evostar 150ED 包装 |
| [T130](https://www.sky-rover.com/showproject.asp?ProdNum=315) | 130 GPS F7 v2023，注意宽板一段的型号异文 |
| [GPA](https://www.teleskop-express.de/en/sky-rover-209/sd-apo-color-free-2-element-apo-objective-287/sky-rover-102-gpa-planetary-telescope-102-mm-f-11-sd-apo-with-2-5-rap-focuser-and-optics-test-19965) | Teleskop-Express，102 GPA F11 销售规格 |
| [IDX](https://www.cloudynights.com/forums/topic/868125-double-pass-ronchi-testing-aka-dpac-repository-of-tests-performed-on-refractors/) | 双程 Ronchi 目录首帖，2026-06-11 标 135 条，未重数全表 |
| [TMB](https://www.cloudynights.com/forums/topic/845245-tmb-apo-130mm-1200-f923-lzos-test-report-2006/) | 130/1200 的报告讨论，另有 Vine 评测，均仅作候选 |
| [ALPHA](https://app.astrobin.com/forum/topic/194143) | Alpha Zhang，2025-09-25，设备墙 Rig B |
| [JOE18](https://www.cloudynights.com/forums/topic/908975-askar-185mm-f7-first-impression-including-dpac-results/page/18/) | Askar 185 讨论 p18，定性欠校正及球色差 |
| [JOE25](https://www.cloudynights.com/forums/topic/908975-askar-185mm-f7-first-impression-including-dpac-results/page/25/) | 同主题 p25，2025-02-25 第 622 帖，退款转述 |
| [DEN](https://www.cloudynights.com/forums/topic/954640-askar-185mm-apo-refractor-5-startests-and-ronchi-test/) | 2025-02-13 汇集星测和 Ronchi 的主题 |
| [SAL](https://www.binomania.it/recensione-askar-185/) | Salimbeni，焦外欠校正和白光人工星光栅 |
| [ASK185](https://www.sharpstar-optics.com/Products_1/93.html) | Askar 185APO 介绍及参数表 |
| [ASK203](https://www.sharpstar-optics.com/Products_1/203APO.html) | Askar 203APO 同页介绍及参数表并读 |
| [FSQ](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FSQ-106ED_instruction_manual_EN.pdf#page=7) | 高桥 FSQ-106ED 说明书 p7 减焦镜 |
| [ES](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484#page=15) | Sky-Watcher Esprit 150ED V2 说明书，经销商托管，p14–15 规格和脚注 |
| [EDX](https://www.skywatcher.com/product/esprit-150edx/) | Sky-Watcher 150EDX 厂页，前代光学说明 |
| [CAT](https://support.williamoptics.com/products/cat-51-wifd) | Cat 51 WIFD 厂商支持页，接驳建议 |
| [R61](https://www.cloudynights.com/articles/astro-gear-today/reviews/telescopes1701492819/big-performance-in-a-small-package-review-of-the-sharpstar-61mm-edph-ii-r4558/) | 61EDPH II 同一评测的原组和换组 |
| [S61](https://www.sightron.co.jp/news/61edph3.html) | Sightron 61EDPH III 和两种附件发布 |
| [AQN](https://www.sharpstar-optics.com/news/3366-6-6.html) | 锐星发布索引，2025-11-21 |
| [AQ](https://www.sharpstar-optics.com/Products_1/SQA130.html) | SQA130 厂页，格式规格和接驳范围 |
| [J130](https://astrobackyard.com/askar-sqa130-review/) | Jones，SQA130 评测中的厂方示例、价格、拍摄与裁剪 |
| [DAM](https://thetelescopeman.com/reviews/askar-sqa130/) | Damon Scotting，SQA130 测试、下载条件及未测试范围 |
| [TU](https://www.sky-rover.com/shownew.asp?hqId=787) | 2015-02-03 厂站转载 tiantian99 调焦过程 |
| [M51](https://www.cloudynights.com/forums/topic/1001011-m51-375-hours-lrhagb-first-light-with-sky-rover-155-gps/) | M51 混合系统摄影者记录 |
| [Z294](https://i.zwoastro.com/zwo-website/manuals/ASI294_Manual_EN_V2.2.pdf#page=5) | ZWO ASI294 手册 V2.2 p5，名义分辨率和像元 |
| [HOU](https://www.astrocn.com/beta/1769.html) | Hou Yi，2014-06-19，第一代 70SA |
| [TA](https://www.sky-rover.com/shownew.asp?hqId=783) | 2014-07-31 70SA 两相机测试索引 |
| [CAN](https://www.cla.canon.com/en/p/eos-6d) | Canon EOS 6D，规格和图像传感器介绍 |
| [Q8](https://www.manualsdir.com/manuals/627678/qhyccd-qhy8l.html?page=20) | QHY8L 手册镜像 p20，像素数和尺寸，非厂站原档 |
| [TREP](https://bbs.imufu.cn/thread-379932-1-1.html) | 振旺与天虎，2016-08-04 15:31 和 17:58 记录 |
| [T110](https://skyroveroptics.com/products/110-saw-f-4-8-specialist-astrograph-widefield-telescope) | 110SAW 两群配合与使用警告 |
| [T68](https://skyroveroptics.com/products/68-saw-f-3-9-specialist-astrograph-widefield-telescope) | 68SAW 使用警告 |
| [T180V](https://www.cloudynights.com/forums/topic/1004573-sky-rover-180saw-announced/page/2/) | Sky Rover Optics，7 月 10 日第 34 帖，180SAW 目视特例 |
| [WO181](https://support.williamoptics.com/products/pleiades-181) | William Optics，2026-08-20 支持页，规格和部件段 |
| [TII](https://bbs.imufu.cn/thread-382222-1-1.html) | 天虎 70SA II，2016-09-28，初步校准、光学片数和售价 |
| [TIV](https://bbs.imufu.cn/thread-800699-1-1.html) | 天虎 70SA V4，2021-01-10 发布及关于 V3 的回复 |
| [TC](https://bbs.imufu.cn/thread-818014-1-1.html) | 天虎 2023-02-20 关于取消随镜报告的通知，仅核标题，正文是图片 |
| [CAA](https://bbs.imufu.cn/thread-809517-1-1.html) | 天虎 2021-10-27，2.5 英寸像场旋转器与 70SA 的限制 |

补充入口为 [Vine 的 TMB 130/1200](https://www.scopeviews.co.uk/TMB130F9.htm)、[2004 年四镜评测 p11](https://www.cloudynights.com/documents/80mm.pdf#page=11)、[天虎官网通知索引](https://www.sky-rover.com/index.asp) 与 [AP 110GTX 027 的论坛原帖](https://www.cloudynights.com/topic/879888-dpac-indoor-star-test-and-visual-evaluations-ap-110gtx-sn-027/)。论坛链接在不同读本可能失效。TII 的参数图、TC 的公告内图、早期 70SA 图库原片均未据此复原。

## 声明

```yaml
task_id: "S-B supplemental review, second draft"
model: "GPT-6, build unknown"
agent_client: "Codex desktop, version unknown"
research_date: "2026-12-26"
scope_and_level: "unrated pilot, no editorial appointment"
web_access: true
pdf_access: "Selected tests, manual passages and contemporary reviews"
image_or_ocr: "First-pass lab report figures reused. No book figures or OCR."
code_execution: "CPython 3.14.9, CPython 3.12.16 and pypdf 6.21.4"
primary_sources_checked: [A10, A12, A14, A15, A16, CAR, TOM, IDX, TII, J130, DAM, JOE25, CAT]
unverified_sources: "See PX rows, particularly draft figures, C155, vintage catalogs and unavailable attachments"
evidence_and_result_links: ["B-extra.csv", "../../tools/verify_b_extra.py"]
limitations_and_conflicts: ["First-pass issue ledger and S-A materials already seen", "Shared model family", "No known commercial interest", "No editorial approval"]
checks: "178 source locations, 218 judgments, 80 field entries, 26 lab rows, 17 unverified draft graphic locations"
independent_review: pending
```
