# 逐章补漏　33 个章节和附录，82 批

从[批次表](batches.csv)按批次定位[逐行索引](index.csv)。有新增的批次列明候选号，详见[原文连读与追查依据](candidates.csv)。24 批提出 173 条候选，58 批没有另立候选。这里的候选是供下一位核查者检验的原文陈述，包含尚需补证的命题。既有建议仍以原编号为准，不能把候选数当成发现错误数。

[173 条候选复读结果](assessment.md) · [按候选号查原依据与复读键](candidate-checks.csv)

**2026-12-27 补查**　[八处综合判断的原始出处](attribution.md)补入筛查理由。第 33 页买家本人曾在整串发言中点名 Synta。第 70 页的现行售后分工还保留购买渠道的角色。均待史实及编辑审定。

## 范围和分母

以[逐行覆盖表](../decisions/locations.csv)为准。在 2,318 处中，320 处原已有 B 或 D 命题。另外 1,998 处中有 57 处已列入[逐段复核](../decisions/second-pass.md)。余 1,941 处逐行分派到任务总表原有区间。图号、书目、附录已有专项时只列回查键。

|处置|定位数|读法|
|---|---:|---|
|新增候选首行|173|正文 161 条，表格 12 条。按首行所在批次计一次|
|补充限制|68|20 条标题与封面联查、34 条方法限制、14 条跨行续文。续行沿用首行候选号|
|引用先前工作|1,296|原有图文、目录、价格、计算或逐段复核有可回查记录，不另建命题|
|无独立命题|404|目录、结构标题、表头、过渡话或综合判断随上下文读|

初筛有 192 个候选位置。蔡司重组、南京合资、AT 与 Sharpstar 标题等十处断行形成 14 个续行。另 5 处回接已审段落，见第 26、35、59、88 和 93 页。P032-L010 单字“和”接续题名，不能独立立项。表内数据中的起止行含表头。正文与附录同一笔报价仍沿用一个来源键。

## 从键返回材料

- [正文笔记](prose.csv)逐条注明类别和边界，[标题](headings.csv)只列值得联查的 20 处。S00 指[原文、前后项及坐标](../../research/science/F-bddb7fee13b6.csv)，其本身不能证成历史事件。CN711071、TS102 等补查键见下文。其他外部入口如 E/28、T05-S019、D/D50、A/N19 均查[模块内键](../../research/editorial/F-9975883fea32.csv)。同址转引仍只算一份。
- T01-、T02-、T03-E、T04-E 和 T05-E 事件查[年表底表](../../research/editorial/F-101426e4f440.csv)。K01 至 K18 是[跨牌组](annex.md)，K001 起的三位数是[天虎逐件核对](../independent/catalog-input.csv)。VIS、S7 分别见[目视及摄影复算](../independent/visual-input.csv)与[独立拆题](../independent/seven-first.csv)。
- H01、H02 和 L02 分别查 [ED80](../../research/cases/H01-ed80.md)、[115](../../research/cases/H02-115.csv)、[130](../../research/cases/L02-clone-wars.md)。MW 与 AP 回到 [395](../../research/cases/M01-395.csv) 和 [APM](../../research/cases/APM-sources.csv)。Q 和 PRC 查[价格资料及备选文](prices.md)，S-A、CAL、SP 查[数值范围](../decisions/scopes.md)。图文与署名分别见[逐图](../figures/plates.md)和[书目链接](pdf.md)。参考资料可能只支持本段的一个分句。键与文字同时列出，方便重查。
- 复跑 `python -B tools/check_screening.py` 核章节、范围、分组、首尾、重复和查证键。每批至多 30 处。`--emit index`、`--emit batches`、`--emit candidates` 分别输出三张视图。脚本只验证索引关系。资料是否足以支持一句话，仍需按每行条件和引用对象判断。

## 表格补查

[12 行参数对照](parameters.csv)单列二稿第 92、97、98、141 页。每行保留出处、单位和版本，尤其注意以下差别。

- [72 GPA 经销页](https://www.firstlightoptics.com/sky-rover-telescopes/sky-rover-gpa-72-f6-ed-doublet-refractor-telescope.html)、[TS102 经销页](https://www.teleskop-express.de/en/sky-rover-209/sd-apo-color-free-2-element-apo-objective-287/sky-rover-102-gpa-planetary-telescope-102-mm-f-11-sd-apo-with-2-5-rap-focuser-and-optics-test-19965)、[150 GPA 厂页](https://skyroveroptics.com/products/150mm-f-8-gpa-telescope)分别核参数。后两者合读 K097、K103。中文老站直连未复现的字段限于已存的读图记录，150 的年份用厂方回顾口吻。
- [1993 手册影印件第 46 页](https://www.holgermerlitz.de/A-P_database/Astro-Physics_Brochure_November_1993%28OCR%29.pdf#page=46)价表右上标 11-08-93。已按图核零售价和随件，另对 [180EDT 第二页](https://www.astro-physics.info/products/telescopes/180edt/180edt.pdf#page=2) 与 [206EDF 首页](https://www.astro-physics.info/products/telescopes/206edf/206edf.pdf)。206 的 f/8 与 f/7.9 都有各自版本，不能把表列 4 英寸平场镜误作 4 英寸物镜。另见 [CFF 两款的净报价栏](https://cfftelescopes.eu/product/refractor-180-185-mm)及 [APM 平场镜适配表](https://www.apm-telescopes.net/downloads/manuals/Riccardi%20Flattener%20Info%20March%202016%20%286%29.pdf#page=1)。
- [天虎 2023 年公告](https://bbs.imufu.cn/thread-819824-1-1.html)和[后期展品](https://exhibitors.cioe.cn/jtycn/cp36602.html)分开。三片结构和双 FCD100 并非同时见于此前每份说明。Askar 203 的英文页冲突见[独立读图与厂页](../independent/pass2.md)。
- [Esprit 150ED V2](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484#page=15) 的 PDF 15–16 对应印页 14–15。两组工作距离都从该附件出口平面量到焦平面，脚注给 ±1 mm。表内减焦一项同时出现全画幅字样和 36 mm 无渐晕直径。36 × 24 mm 的对角线约 43.27 mm，直径 36 mm 的同心圆不覆盖四角。保留原表数字和称谓，不承诺边角照度。

## 七处易失去出处的正文

|位置、键|可复核的依据|保留的限制|
|---|---|---|
|43.3 · [ED-AR](https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings)|空气近似 1，裸面正入射反射率 ((1.5−1)/(1.5+1))²=0.04。0.96 的四次和六次幂约 84.93%、78.28%，0.995 的相同两次幂约 98.01%、97.04%|均匀表面、忽略吸收和多次反射，仅算直通。颜色不能反推平均透过率|
|43.4 · [E/28](https://bbs.imufu.cn/thread-788267-1-1.html)|参展介绍内 80 mm f/6 的第 3、4 项提到多级光栏和调焦管消光齿。同页奖品 60ED 的货号 96705 及材料另在第 35 页对读|不能把两款合为一件。对角点通光的检查属作者方法，未核厂方杂光效果|
|55.9 · [AP-BIN](https://www.apm-telescopes.net/en/fernglaser-2)、[AP-OTA](https://www.apm-telescopes.net/en/apm-lzos-apo-refraktor-1301200-37zta)|目录有 APM 自牌与第三方双筒，130/1200 有[带座镜组](https://www.apm-telescopes.net/en/apm-lzos-apo-refraktoren-130-f1200-apochromatische-linse-in-fassung)和整镜条目|当下的商品搭配和 E/82 历史个案分证，不能据此锁定装配者|
|68.6 · [E-S32](https://www.hkastroforum.net/viewtopic.php?f=13&t=1660)、[E-S31](https://www.hkastroforum.net/viewtopic.php?t=6934)|收录页图 9.1(b) 的 M45 例标 XR250、HKT 2005-10-05 04:09、80ED、LN 架、D70。合计 1×600+2×300=1,200 秒。另一主题 2006-06-06 08:32、08:47 附近给出 80/600、齿条调焦及支承导星说法|两页直访均返回 403，限索引正文。相邻样图的地点与署名不能跨图带入。例图时间、开帖时间分开，不识别真实身份或据此判厂|
|76.4 · [IR-GAP](https://irpoyser.co.uk/how-to-build-a-telescope/)|在较大口径消色差双片举例中，边缘三个金属隔片的厚度影响两片间气隙|不外推到胶合、油隔或所有气隙结构。不能据示例恢复轴上处方间距|
|77.8 · [ED-FN](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/lens-iris-aperture-setting/)|有效入瞳口径下，1200/150=8，900/80=11.25|无穷远、近轴条件下解释光锥，筒长另量|
|82.5 · [D/D50 第 22 页](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FC-100DZ_instruction_manual_EN.pdf#page=22)、[D/D55](https://viladrich.astrosurf.com/astro/instrument/UV/UV-transmission.htm)|手册比较 10 mm 未镀膜材料。HR4000 一节列 Vixen Fluorite 55 mm f/8，并限定会聚、发散元件峰值归一化|不能用归一化峰值报整镜绝对透射，也不据曲线指认国产镜片牌号|

第 61、66 页还需联查两条 FRA400 记录。[4 月 14 日商家发布及次日答价](https://www.cloudynights.com/forums/topic/702184-new-askar-fra40056-quintuplet-super-apo-astrograph/)列 995 美元，未见完税订单。[CN711071 于 6 月 5 日的用户讨论](https://www.cloudynights.com/forums/topic/711071-askar-quintuplet-astrograph-b-any-good/)出现商店链接和询问，回帖指回先前公告。[产品页](https://www.sharpstar-optics.com/Products_1/34.html)列 72/400 五片，FRA400 与 FRA400C 不混名。三者能限定已出现公开材料的日期，不能确定首台成交或商标注册日。
