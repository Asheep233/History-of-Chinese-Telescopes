# S-D · 第二稿热学与光机盲审试做 v1.0

**锁定时间 2026-12-26 11:54:18 UTC**。执行者为本次 Codex 协作中的 mechanics_review，未参与原调查或初审。主编未指定正式复核人。本文是未评级试做，待独立审阅与编辑裁定，不计入验收、抽样通过或放行。未提交 GitHub，未改底稿、既有判断或正式流水。

## 范围和顺序

- 2026-12-26 接手，计划当日交付。单项问题是第二稿所列热变形、焦位、接口、装夹和承载判断在各自条件下能否成立。产品版本、市场和测量边界随行记录。没有已知商业利益关系。
- 锁定前只用中性派发表、第二稿定位索引中的对应文字和必要邻文、项目流程规范及公开参考资料。未读初审表、问题单、注释稿或他人脚本输出。项目进展仅取标题，回避泄盲。派发已选择位置，不能检验选取过程的盲性、分层或漏选。
- 逐一确认派发表91段文字与定位索引一致。将同一位置的目录原值、给定输入复算、系统解释、产品效果分别记录。表行回到表头，跨页连接前后文。图题、章节标题及其他专项旁证也保留定位，标题不计作科学证据。
- [独立记录](D-blind.csv)有184个本地编号、91个不同定位。分布为 P0 1、P1 2、P2 11、P3 17、P4 120、PX 33。数量限于本次拆分，不替代全稿命题分母。P0仅针对指定目录版，PX表示另版、原图、原始数据等仍缺。P4中有些只指“厂商确有此说法”。
- 反例优先检查轴位不随管长改变、竖直重力矩为零、无接触、相消焦移、不同肩位、同型号异版以及同型号不同测量边界。任何与锁定表不同的后续意见均应保留两端原判，以新文件记载，不回填盲审文件。

## 文件指纹与复现

SHA256 按文件原始字节计算，仓库文件使用 UTF-8 和 LF。中性派发表为本轮临时 CSV，使用 UTF-8 与 CRLF，仅列定位ID、原文、前项、后项，不纳入仓库。复查时按盲审表中定位ID首次出现顺序回查原文即可，勿把不同序列化方式产生的哈希差认作文字变化。

| 对象 | SHA256 |
| --- | --- |
| 第二稿定位索引 [F-bddb7fee13b6](../../research/science/F-bddb7fee13b6.csv) | `0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89` |
| D.csv 盲发输入 | `a09128dee261bf7433b13b4589471a48ee4fdf52cefc4e386722a047e70bf78d` |
| D-blind.csv 锁定判断 | `89cedace01101988912a7ab39888ddb45c5437fbb725980cea885820c7d7e3de` |
| [recompute_d.py](../../tools/recompute_d.py) 独立复算 | `536186e0bf0490303607cf6cf4bae7c4ed352884a36711a40cd6885f3529a1d3` |
| OH53 | `437b17d797bc5d117ef4b5670abfc3ecaad13f364c86825086058695201bc4b7` |
| OH55 | `c06531f229882c03b367ce83d2abae3de953f78865255794c586fd4613210b4f` |
| SCH22 | `30b5598b780ae2db5d8c55db1ac941a5d634a95e364294773af3a08cb27a0a6f` |
| EM | `c39833d59ba52aed5b69e7b35dd49778a891d3ab21ddf52ecc2a409b0dc0c901` |
| AIR | `10dc0ecf69bc744807705a92123c2875999091cec44a8675fd8ef9a66023ec93` |

运行 `python tools/recompute_d.py`，核对 CAL-D-0001 至 CAL-D-0026。脚本只用标准库，算例为确定性，未设置随机种子。用 `Get-FileHash -Algorithm SHA256 -LiteralPath review/independent/D-blind.csv,tools/recompute_d.py` 核验两份锁定文件。工作表采用临时命名空间 D，避免碰撞主台账的编号。

### 计算约定

1. 长度先转 m，温差用末减初的 K，重量栏照录 kg 质量。光轴向相机为正，径向向外为正。自由均温一阶模型 $\Delta L=L\alpha\Delta T$。小变形下同心、名义同径的直径间隙变化 $\Delta g=D(\alpha_座-\alpha_玻)\Delta T$，单边再除二。初始间隙不可忽略时分别使用两个初直径。未给真实起温时先复算区间平均系数，20 到 0 ℃的分段例单列，不能替换作者输入。
2. 固定参考系中 $\delta=z_焦-z_芯$，故 $\Delta\delta=\Delta z_焦-\Delta z_芯$。小孔径角下边缘相对中心的离焦波差近似 $|z|(1-\cos u)\simeq |z|/(8N^2)$，取 $\tan u=1/(2N)$。四分之一波的单侧尺度为 $2\lambda N^2$，和论坛作者采用的临界区宽度定义分列。几何弥散直径约为 $|z|/N$，不代替实际半高全宽。
3. 同轴负载仰角 $h$，取水平时垂臂为 $L$，$|\tau|=mgL|\cos h|$，$g=9.81$ m/s²。点质量转动惯量 $I=mr^2$ 取到转轴的垂距。角分辨率用无中心遮挡圆瞳、真空波长标称550 nm的近轴近似 $1.22\lambda/D$ 弧度。小像差近似仅按第二稿p84式做敏感性检查。
4. 手算先验样例为100 mm、系数差 $10^{-5}$ 每K、降20 K，直径差变化为 $-0.020$ mm。脚本另检验零温差、等膨胀系数、竖直力矩和差分重算。浮点实现自检在所示单位预设绝对和相对容差均为 $10^{-12}$，只覆盖数十次以内简单双精度运算和近零三角余项。表内末位按所示精度就近舍入。未给仪器不确定度时只记名义差值。
5. 若发现矛盾，先查版次、名义数与实测数、量取截面和附件。举例而言，第81页的14.5输入与OH53的14.3要分列，第79页约43与26 μm可由OH53得到。第80页退火材料所据的2022版页码与上段2006版不同。第96页两厂表的含件差异应对照同名栏目。

## 可追溯来源

统一访问日为2026-12-26。表中链接为定位入口，未授予图文复制权。只记公开文字、原理和读数，未附原图或整份资料。公开页面、不同语种及同一厂方论坛发布按同源处理。E3表示已读厂方相关段或对应页，E4是独立报告，E5为观察者或转载记录，EX仅供追索。专利查公开文本，不裁定法律状态。动态网页未全部留存，复查须核当时版次。天虎旧中文站部分 HTTPS 连接失败，改读公开 HTTP 文字，未作传输真实性背书。厂家宣称与实测分列。

B2 表示上述第二稿定位索引，E1 表示表中可按基本定律直接重推的判断，EX 单独出现表示尚缺足以判断的证据。相邻评论或转载不足以把 EX 提升为原件核验。其余键仅在本试做包内使用。

| 键及原址 | 阅读层级 | 所核位置或待查线索 |
| --- | --- | --- |
| [OH53](https://www.ohara-inc.co.jp/assets/en/product/pdf/esfpl53.pdf) | E3 | OHARA S-FPL53 25-04，p1，Thermal Properties、逐10 K表、相对折射率温度系数和化学物性 |
| [OH55](https://www.ohara-inc.co.jp/assets/en/product/pdf/esfpl55.pdf) | E3 | OHARA S-FPL55 25-04，p1，同列比对，−30 至70 ℃的141及40至50 ℃的145不可混列 |
| [SCH06](https://www.us.schott.com/shop/medias/schott-tie-41-large-optical-glass-blanks-eng.pdf?context=bWFzdGVyfHJvb3R8NDk4MTU2fGFwcGxpY2F0aW9uL3BkZnxoY2MvaDk1Lzg4MTc0MTAxMTM1NjYucGRmfGE2ZmYyNjQyOTAxNTI2ZGJjNGFmZTMyODgzZGYwODllMzc3ZTM2ZGZkOWYzM2RhZjU5M2IxZGMyYzhjNzJhYTI) | E3 | SCHOTT TIE-41，2006-09，p6生产流程，另核pp3–4、10–11与新版的页码差异 |
| [SCH22](https://media.schott.com/api/public/content/982f584171b541b189c3976f897e005a?v=81f700a1) | E3 | SCHOTT TIE-41，2022-12，p3图4应力仿真、p4第2节和pp10–11析晶 |
| [PAT05](https://patents.google.com/patent/CN2658763Y/zh) | 原始专利文本 | CN2658763Y，2003-09-19申请，附图说明、具体实施例和权利要求9、10 |
| [PAT06](https://patents.google.com/patent/CN112731644A/zh) | 原始专利文本 | CN112731644A，2021-01-21申请，2021-04-30公开，摘要与权利要求1。读到公开文本，未核纸本 |
| [V100](https://www.scopeviews.co.uk/SW100EDPro.htm) | E5 | Roger Vine，100ED DS-Pro，技术表、Focuser、Moon与Jupiter段，单一评测者 |
| [ES1](https://explorescientific.com/products/ed127-essential-series-air-spaced-triplet-refractor) | E3 | Explore Scientific 美国站，ED127 Essential产品说明及规格，FCD1和两英寸双速齿条 |
| [ES100](https://explorescientific.com/products/127mm-fcd100-apochromatic-refractor) | E3 | 同厂美国站，FCD100 127 mm，规格与2.5英寸HEX段 |
| [AT](https://astronomics.com/products/astro-tech-at130-edt-f-7-ed-triplet-ota) | E3 | Astronomics AT130EDT主镜页，3.2英寸调焦座及新旧接口说明。以直接取得的商品正文为准，搜索存档版内容较少 |
| [AT2](https://astronomics.com/products/astro-tech-0-8x-reducer-field-flattener-for-astro-tech-at130edt-triplet-apo-refractor) | E3 | 同店0.8×减焦平场镜Version II，兼容性和问答的新座M63×1例外 |
| [EM](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484) | E3 | Sky-Watcher Esprit 150ED英文说明书V2，经Astronomics存本。PDF第3页引言，印刷页14、15即PDF第15、16页规格与脚注 |
| [ESUS](https://www.skywatcherusa.com/products/esprit-150mm-ed-triplet-apo-refractor) | E3 | Sky-Watcher USA旧Esprit 150ED，停产页3.4英寸Helinear及旧转轮说明 |
| [ESXUS](https://www.skywatcherusa.com/products/esprit-150edx) | E3 | Sky-Watcher USA新Esprit 150EDX，产品要点3.4英寸linear rail |
| [EVG](https://www.skywatcher.com/product/evostar-150edx/) | E3 | 全球Evostar 150EDX首段及配置，3英寸标尺管 |
| [ESG](https://www.skywatcher.com/product/esprit-150edx/) | E3 | 全球Esprit 150EDX，F7、FPL53、转轮替换和3英寸标尺管 |
| [FT](https://www.starlightinstruments.com/feather-touch-3500-series-focusers/) | E3 | Starlight Instruments，3500 Series，制动说明和Thread栏 |
| [ML](https://focuser.com/refractorinstall.php) | E3 | MoonLite折射镜安装说明，drawtube pressure段 |
| [FC](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FC-100DZ_instruction_manual_EN.pdf) | E3 | Takahashi FC-100DZ英文册，p13 Preparations与p22 About Fluorite |
| [FSQ](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FSQ-106ED_instruction_manual_EN.pdf) | E3 | Takahashi FSQ-106ED英文册，p6结构与图2，p7减焦镜及后焦。图2只核网页解析，端点值待原图复读 |
| [BORG](https://www.cloudynights.com/forums/topic/665283-deep-dive-temperature-compensation-for-focusing/) | E5 | Cloudy Nights，airscottdenning，2019-06-18首帖及当日编辑，2019-06-19 jhayes_tucson第9帖。只核文字，不重拟合 |
| [AIR](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf) | E4 | AiryLab 2016-40002 FJ，TS 150/1000，p1日期异常、p5条件、pp6–7第3.1及3.2图数。报告标识私有并限制复制，只记读数与定位 |
| [A185](https://gb.sharpstar-optics.com/Products_1/73.html) | E3 | Askar 185APO中文页，产品说明、后段伸缩和规格的重量栏 |
| [A203](https://gb.sharpstar-optics.com/Products_1/203APO.html) | E3 | Askar 203APO中文页，同列对查，区分正文与规格表括注 |
| [AP0](https://www.astro-physics.info/products/producthistory.htm) | E3 | Astro-Physics历史索引，180与206系列，标出两份1993年目录的入口 |
| [AP1](https://www.astro-physics.info/products/telescopes/180edt/180edt.pdf) | E3 | Astro-Physics，180 EDT，p2规格 |
| [AP2](https://www.astro-physics.info/products/telescopes/180edf/180edf.pdf) | E3 | Astro-Physics，180 EDF，1993单页，油隔、镜尾、长度与重量 |
| [AP3](https://www.astro-physics.info/products/telescopes/206edf/206edf.pdf) | E3 | Astro-Physics，206 EDF，1993版p1光学设计与自准直，镜尾兼参历史索引 |
| [CAT2](https://support.williamoptics.com/products/cat-51-ii) | E3 | William Optics Cat 51 II，参数及Helical Focuser |
| [CATW](https://support.williamoptics.com/products/cat-51-wifd) | E3 | 同厂Cat 51 WIFD，250 mm及摄影接驳建议 |
| [WIFD](https://williamoptics.com/pages/wifd) | E3 | 同厂WIFD内部调焦结构说明 |
| [WO181](https://support.williamoptics.com/products/pleiades-181) | E3 | William Optics Pleiades 181，2026-08-20版，规格栏和零件说明第4项 |
| [JONES](https://astrobackyard.com/askar-sqa130-review/) | E5 | Trevor Jones，2026-06-29，SQA130评测的接驳、裁图与APS-C段 |
| [SCOTT](https://thetelescopeman.com/reviews/askar-sqa130/) | E5 | Damon Scotting，2026-04-30，2026-09-24更新版，SQA130器材和九问第2、4、9项 |
| [SR227](http://www.sky-rover.com/showproject.asp?ProdNum=227) | E3 | 天虎2.5英寸通用CAA，配合70SA的限制条款 |
| [SR299](http://www.sky-rover.com/showproject.asp?ProdNum=299) | E3 | 天虎130 APO F7，物镜组介绍 |
| [SR314](http://www.sky-rover.com/showproject.asp?ProdNum=314) | E3 | 天虎155 GPS F8，三抱箍和配重用途 |
| [SR315](http://www.sky-rover.com/showproject.asp?ProdNum=315) | E3 | 天虎130 GPS F7 v2023，钢座、调焦座、法兰及宽板各段，末段型号另记 |
| [SR316](http://www.sky-rover.com/showproject.asp?ProdNum=316) | E3 | 天虎102 GPS F7，物镜与旋转机构介绍 |
| [SR319](http://www.sky-rover.com/showproject.asp?ProdNum=319) | E3 | 天虎80 GPS F6，调焦座与像场旋转器段 |
| [SR330](http://www.sky-rover.com/showproject.asp?ProdNum=330) | E3 | 天虎70 Super Astrograph v4，2023版改动、调焦和附件 |
| [SR787](http://www.sky-rover.com/shownew.asp?hqId=787) | E5 | 2015-02-03天虎转载tiantian99经验，步骤1、3–7及两机比较。未核牧夫原楼 |
| [SR102E](https://skyroveroptics.com/products/102-mm-f-7-gps-telescope) | E3 | Sky Rover 102 GPS，产品正文的三片与升级说明 |
| [SR130E](https://skyroveroptics.com/products/130-mm-f-7-gps-telescope) | E3 | Sky Rover 130 GPS，产品正文的钢座、末端旋转和450 mm宽板 |
| [SAW110](https://skyroveroptics.com/products/110-saw-f-4-8-specialist-astrograph-widefield-telescope) | E3 | Sky Rover 110SAW，Important Usage Notes，前后组不可分用 |
| [V2](https://bbs.imufu.cn/thread-382222-1-1.html) | E3 | 牧夫天虎，2016-09-28首帖，13时35分编辑，第1及3项与价格。参数图未核 |
| [V3P](https://bbs.imufu.cn/thread-698873-1-1.html) | E3 | 牧夫天虎，2017-12-12预览首帖，16时48分编辑，调焦与旋转段 |
| [V3](https://bbs.imufu.cn/thread-765380-1-1.html) | E3 | 牧夫天虎，2018-01-03发售首帖第1至3项、01-04第10楼13时39分。焦面图和规格图未核 |
| [V4](https://bbs.imufu.cn/thread-800699-1-1.html) | E3 | 牧夫天虎，2021-01-10首帖，01-18编辑，第3、4、6至8项及补充。另核01-12第10楼20时35分编辑的校准说明 |
| [V4E](https://skyroveroptics.com/products/70mm-f-5-super-astrograph-v4-telescope) | E3 | Sky Rover 70mm F5 Super Astrograph V4，产品说明、Specifications与价签 |
| [STOW](https://ap-gto.groups.io/g/main/topic/maybe_off_topic_focus_and/100259990) | EX | AP-GTO温度补偿讨论，检索正文有Stowaway和两个位移，原楼未核 |
| [SW1](https://www.cloudynights.com/forums/topic/874851-dpac-test-sw150ed/) | EX | Cloudy Nights SW150ED样本一，检索定位，楼层及图面未核 |
| [SW2](https://www.cloudynights.com/forums/topic/875910-dpac-test-sw150ed-sample-no2/) | EX | Cloudy Nights SW150ED样本二，检索定位，楼层及图面未核 |
| [CFF](https://www.cloudynights.com/forums/topic/902635-dpac-and-star-test-cff-185-f68/) | EX | Cloudy Nights CFF 185 F6.8，检索定位，热状态与样品原文未核 |
| [EV18](https://www.cloudynights.com/forums/topic/614475-sky-watcher-usa-new-product-2018/) | EX | Sky-Watcher USA 2018新品帖，检索正文有两版配置，未重开第6楼 |
| [FTX](https://www.cloudynights.com/forums/topic/764960-focuser-position-drift-or-________/?comment=11012418&do=findComment) | EX | Cloudy Nights 2021-04-06滑移讨论，检索正文有数值，原楼和原读数未核 |
| [SAW](https://www.cloudynights.com/forums/topic/1004573-sky-rover-180saw-announced/page/2/) | EX | Cloudy Nights 180SAW，检索正文有可拆后组和手柄说明，第35楼原文与编辑记录待核 |

## 研究声明与后续责任

```yaml
task_id: "S-D / 第二稿热学及光机盲审试做"
model: "GPT-6"
agent_client: "Codex desktop / version unknown"
research_date: "2026-12-26"
scope_and_level: "unrated / pilot / 91 neutral locators"
web_access: "public sources only / partial"
pdf_access: "external PDFs in memory / draft-two locator text only"
image_or_ocr: "rendered selected external PDF pages / no draft figures or private attachments"
code_execution: "Python 3.14.9 stdlib / PDF reading Python 3.12.14, pypdf 6.21.4, pypdfium2 5.13.0"
primary_sources_checked: "as listed above, with version and measurement limits"
unverified_sources: "EX entries, draft figures, original test data, historical batches"
evidence_and_result_links: ["D-blind.csv", "../../tools/recompute_d.py"]
limitations_and_conflicts: ["not appointed by editor", "not involved in first pass", "same platform as coordinator", "no known commercial conflict"]
checks: "91 text matches / 184 distinct local IDs / 26 calculations run / repository check deferred until unblinding"
independent_review: "pending expert review of this pilot"
```

- 对照、异议处理与补充原件待另表记录。未评分，未正式认领，未代发。专家、维护者及编辑需另行指定，期限待项目负责人确定。
- 编辑验收、实际写回、修订页回归均未进行。复核方法可复用，具体品牌、版次、负载组合与温度结论不可跨样本移植。
