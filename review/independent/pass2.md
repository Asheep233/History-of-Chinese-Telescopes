# 第二稿 87 处独立复核

```yaml
task_id: pass2
model: GPT-6
agent_client: Codex（客户端版本未核）
research_date: 2026-12-26
scope_and_level: 未评级试做，逐处核源、读图及复算
web_access: true
pdf_access: 已查第二稿和公开报告、手册、历史目录原件
image_or_ocr: 人工核读相关图表、原图附件、EXIF，未转载
code_execution: true
primary_sources_checked: 初判表逐行列原件、网址、图号或章节、版次
unverified_sources: 隐去的序号、未取的原始波前及星野文件、交易交付、全片内容和全批次检测
evidence_and_result_links:
  - review/independent/pass2-first.csv
  - review/independent/pass2-rows.csv
  - review/independent/pass2.md
limitations_and_conflicts: 曾复核相关题材，见下列接触范围。未参与这一批被审建议的起草，无已知商业利益
checks: 原稿与 S00 逐段核对，87 个唯一定位，独立计算，按来源键校验配对
independent_review: 本记录只给独立核读意见，不能替代编辑验收或品牌实测
```

## 初判锁定

2026-12-26T16:20:52Z（UTC）完成[初判表](pass2-first.csv)的首轮校验。UTF-8 无 BOM，LF 行尾，56,839 字节，原始字节的 SHA-256 为 `04cd691d56cda53e85fa11d39e9c47ea7fda977e4f9330c883b4faa86db2c53a`。后续对照中的修正、分歧和未决项只记在[对照表](pass2-rows.csv)，不回填初判。校对归档副本前请先辨别行尾。

|核对对象|锁定的 SHA-256|
|---|---|
|[第二稿 166 页 PDF](../../originals/draft-2.pdf)|`0a02dc5d524ec6b0323140979d2ffd60be103b33691db2853aab4acf5eae19fc`|
|[S00 正文提取](../../research/science/F-bddb7fee13b6.csv)|`0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89`|
|中性定位清单的原始字节| `1b1851d430137992887b3a9b1cc68efbc03fa483a67c19aecc7c75dbf59c59ae`|

清单顺序可由初判表首列复原。先查第 92 页末段、第 93 页崇明记录、第 95 页图文和第 104 页附近手册对照，随后核余项。87 处覆盖 33 个 PDF 页码。按定位读 S00 和相邻断行，对 PyMuPDF 逐页提取与 S00 的文字同时做 NFKC 归一、去空白及表格竖线，87 处均在所标原页匹配。此项只能查文字落点。另看图片、表头、标题与跨页上下文。标题不独立承载数值，不能把整节每个结论自动挂到标题上。

初判每行的证据键与网址同序，以全角竖线分隔。287 次引用，121 个键，120 个不同目标（含 S00）。六位数字通常为第二稿来源页及行号，如 158027 对应第 158 页第 27 行。编号重复指向同一页时只算一源。`I0` 等为该页直接链接的参数图，`m` 后为牧夫主题号。补充的具名键指表列原件。论坛原图按主题及附件号重定位，动态下载地址不作稳定键。天虎中文页用实际可访问的公开 HTTP 链接。取证截至 2026-12-26 UTC，以页面自列日期为史料日期，文件目录或修改时间不替代首发时间。

## 独立性和既往接触

本轮先按中性清单、原稿和原始资料形成各行判断并锁定，随后才对照固定版建议编号与文字。既往独立核过 70SA 论坛、ED80、天虎 115 和 180，以及另七段和价表，曾在上轮查阅中见到大口径 AP 目录、185/203 续表和 AT130、热漂相邻材料，也已知 180SAW 第 48 楼线索。故不能声称对题材从未接触。此次重开关键资料。曾参与的独立意见和推断不作为佐证，不裁定自己写过的判断。旧七段未列入这 87 处，邻文仅用于理解句意。以原出处重核的结果可以和旧意见不同。同模型的独立任务仍可能共享误读，应留外部实测与人工终审空间。

## 关键原件及复算边界

- [OHARA S-FPL53 单页](https://oharacorp.com/wp-content/uploads/2025/04/esfpl53.pdf)右上表和[德国站数据表](https://www.ohara-gmbh.com/fileadmin/user_upload/export-data/pdf/product_datasheets/S-FPL53_English_.pdf)在 −30 至 70℃ 均给 143×10⁻⁷/K。150 mm 温降 20 K 取整段平均值，按 DαΔT 得 42.9 μm，代入假设铝环 23×10⁻⁶/K 得 69 μm。[TIE-41 旧版](https://wp.optics.arizona.edu/optomech/wp-content/uploads/sites/53/2016/10/tie-41_large_optical_glass_blanks_us.pdf)第 6 页和[2022 年 12 月版](https://media.schott.com/api/public/content/982f584171b541b189c3976f897e005a?v=81f700a1)第 3、4、10–11、14–15 页分别核对，避免把旧版页码套在新版。
- [AiryLab 2014-20003](https://airylab.com/contenu/mesures/astro/rapport%202014-20003.pdf)第 8、11 页各有两种焦点处理。[TSA102 报告](https://airylab.com/contenu/mesures/astro/rapport%202015-47001a.pdf)第 6、9、12 页的波前图均可辨读。对较小像差，以波为单位的 RMS σ 代入 exp[−(2πσ)²] 只核数量级，未以近似值替代厂报。对于第 94 页的两张用户图，0.023 和 0.056 波约得 0.979、0.884。未据斯特列尔比倒推波长或剔除项。
- [FSQ-106ED 手册](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FSQ-106ED_instruction_manual_EN.pdf)与[Esprit 150 ED SL131119](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484)均按 PDF 页核读图线和脚注。专用附件的间距须指定起点。边缘照度估读、几何像场、出厂波前和实拍四角不共用一个合格线。[185APO](https://gb.sharpstar-optics.com/Products_1/73.html)与[203APO](https://gb.sharpstar-optics.com/Products_1/203APO.html)各自正文及参数表的配件列法分开核，不把同页简列当成两种实际称法。
- 550 nm 理想圆孔取 206265×1.22×0.00055/D，D 以 mm 计。几何视场用 2atan(w/2f) 转度，中心角采样用 206.265p/f。第 101 页 7 个焦距、每个 4 个视场角和 1 个采样值共 35 项的两位小数均吻合。第 108 页另用 z=c+ax+by+k(x²+y²) 说明有符号截线和径向像高之别，[Hocus Focus 模型](https://ghilios.github.io/hocus-focus/overview/sensor-model/)可作方法对照。未运行被测设备。
- [180 APO PRO 加 0.8× 的原图](https://cdn.shopify.com/s/files/1/0661/3873/4829/files/180dian.jpg?v=1702546955)与[180SAW 产品参数与点列图](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092752855285.jpg)的 RMS 半径依次均为 1.910、2.153、2.521、2.900、3.047、3.249 μm，GEO 半径均为 4.532、5.416、6.114、6.443、6.548、8.131 μm。图中参考点文字却不同。[目视与摄影说明](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092756075607.jpg)另列镜后接驳和调节。图表相同处不能证明实体同构、测量独立或已交货。
- [6D 图库](http://www.sky-rover.com/showimg.asp?hqId=781)和[QHY8L 图库](http://www.sky-rover.com/showimg.asp?hqId=782)三张链接大图已取到。图库缩图、链接 JPEG 和原始感光文件分开，软件标签和时间仅属文件元数据。[70SA II](https://bbs.imufu.cn/thread-382222-1-1.html)看附件 807703、807711，[V3](https://bbs.imufu.cn/thread-765380-1-1.html)看 851061–851063，[V4](https://bbs.imufu.cn/thread-800699-1-1.html)看 977310 及 2021-01-12 回帖。另查[2023 年盖章通知](https://bbs.imufu.cn/data/attachment/forum/202302/20/140748ph3doggkftnqddfy.jpg)和[现款参数图](http://www.sky-rover.com/kindeditor/attached/image/20260525/20260525161197469746.jpg)。时间线须拆分意向、宣传、实际复测及交付。
- [Carlino 器材评测原刊](https://buffaloastronomy.com/wp-content/uploads/spectrum/SpectrumV5I6_NovDec2003.pdf)第 1、4 页与[Trusock 2004 年文章](https://www.cloudynights.com/documents/ed80f.pdf)第 4 页只承担各自的报价和体验。报价并不证明买家付了同额货款。

## 可达性与限制

部分 Cloudy Nights 讨论（Borg、调焦滑移、SW150ED、CFF、180SAW）、Groups.io 与崇明视频直访有限。对应行根据公开检索收录的原帖正文、论坛楼号、引用或视频简介判读，无法保证完整附件、删改史或影片内容。牧夫、AiryLab、多份手册和制造商参数图另有直接原件，详见各行。图片转贴、同一厂家跨站重发、搜索缓存和同帖引文均不增加独立样本数。既有出厂宣传和买家自述只证其陈述。未复刻付费或受限内容，未获得图片再版授权。

## 锁定后与第 10 号固定提案对照

对照快照为 `9c7c15d3b67e46645bc4927fee09277fa4843755`，协作表原始字节的 SHA-256 为 `24442d07d2628f0dead73bee1bf3a97d0115f1547e67854745f5ea823ef5733d`。采用该快照中的 [科学建议](../decisions/science-changes.csv)、[史实建议](../decisions/history-changes.csv)、[问题表](../issue-register/scientific-issues.csv)及[复核队列](../decisions/queue.csv)。同一定位可有多项，每个编号独立给出意见。问题编号 REV 针对问题和证据缺口，SC、HI 针对具体拟改片段。因此保留一个未决问题，仍可能同意把正文改为只说资料能证实的部分。复核者未参与这些拟改片段的起草。对照旧专题时只依重新读取的原件作判断，没有把既往自己的复核记录算作独立来源。

|类别|同意|保留|退回|共计|
|---|---:|---:|---:|---:|
|问题 REV|79|23|0|102|
|科学建议 SC|74|7|1|82|
|史实建议 HI|22|3|0|25|
|合计|175|33|1|209|

按定位看，67 处所有编号均同意，19 处含保留且无退回，1 处同时有保留和退回。**同意只到所核编号及所列条件。** 表中剩余句子、旧图、著作权、术语风格和专业裁定仍须另审。“保留”也用于方向合理而仅取得收录文字、未重开动态原帖或未见所需原始数据的情况。文本若明确限定为收录时所见，只核这一较窄表述。

### 主要差异和补核原件

1. **旧版玻璃系数可以定位。** [O23 2023 年 5 月手册](https://oharacorp.com/wp-content/uploads/2023/06/ohara-pocket-catalog-2023-05.pdf) PDF 26–27 页对应印页 24–25。第 27 页 S-FPL53 行在 −30 至 70℃ 列 145×10⁻⁷/K，故 43.5、25.5、12.75 μm 有出处。另见二稿图 86 与 25-04 版单页的 143，得到 42.9、26.1、13.05 μm。两项计算各有前提，不再把旧值列为完全无来源。标作 24-01 的独立旧单页仍缺。
2. **设备与日期须细分。** 162010 收录的第 14 楼标 2021-04-06（sperho，带编辑记录），第 19 楼标 04-07（mfarrell）。初判把后者也写成 04-06，此处更正。两组文字的显示日期不能代表实际试验日，仍待直达原帖核查。[V2FAQ Astronomics ATREDT30V2](https://astronomics.com/products/astro-tech-0-8x-reducer-field-flattener-for-astro-tech-at130edt-triplet-apo-refractor)的公开商品说明及问答称新 3.2″ 可接触 M63×1，须区别于 V3 限制和 M92 端口。[DXUS 美国 DX 页面](https://www.skywatcherusa.com/products/evostar-150dx-apo-refractor)与[UK18 2018 年 10 月英刊首测](https://www.firstlightoptics.com/user/Sky-Watcher_Evostar-150ED_review_Sky_at_Night_magazine.pdf)可以旁证各自配置，不能替代 2018 年美方论坛答复的呈现版本。
3. **203 英文页另有同页冲突。** [A203E 203APO](https://www.sharpstar-optics.com/Products_1/203APO.html)介绍列净重 14.9 kg，参数表 OTA 列 18.5 kg。两处总重均 23.5 kg。[A185E 185APO](https://www.sharpstar-optics.com/Products_1/93.html)对应的两个数为 14.9、17.2 kg，与中文页所见一致。两款都应按相同栏位比较。实际称量、勘误和装箱清单留待另查。
4. **70SA 时间线上有较早的同类机制。** [M292901 2014-05-13 厂帖](https://bbs.imufu.cn/thread-292901-1-1.html)原已列旋转尾座，II 参数图 807711 还列像场旋转器。2017 年预览只写后端使用旋转尾座，未说明与 II 是否同一机构。**退回 SC-134 的“增设”**，可写“预览称沿用类 Petzval 结构、缩短调焦行程，镜管后端采用旋转尾座”。[M294397 预订帖](https://bbs.imufu.cn/thread-294397-1-1.html)附件 671995 所列两种零售价与[M295249 6 月 27 日开箱](https://bbs.imufu.cn/thread-295249-1-1.html)的到货陈述分开。[M302451 11 月 21 日首帖和 12 月 1 日第 7 楼](https://bbs.imufu.cn/thread-302451-1-1.html)分别可证厂家自述初校、给首批补发，当年不是所有工作都由用户独自完成。
5. **经验转载与质检公告不能重复计样本。** [M305961 2015-02-02 夜间首帖](https://bbs.imufu.cn/thread-305961-1-1.html)、[M305969 翌日副本及第 3 楼](https://bbs.imufu.cn/thread-305969-1-1.html)和 155029 同述一次调节，官网另链的 305745 是接环帖。[SR819 取消随镜报告的官网页](http://www.sky-rover.com/shownew.asp?hqId=819)与[SR819I 所附通知](http://www.sky-rover.com/kindeditor/attached/image/20230301/20230301151755995599.png)另核到网页日期 2023-03-01 和落款 02-20。两站影像可支持同一份通知的内容，不能证明每一生产批次的执行。
6. **图示和正文需要成组处理。** 第 95 页图 95 的减焦附件标识与原件相合。HI-026 的“图示直径”仍应写清由 27.5 mm 像高换算。第 103 页图 98 A 示肩位和传感器，未画调焦行程两极限。第 107 页 SC-108 的四类需与 SC-110 拆行同时落实。第 108 页图 106 的图内标题和小字亦需同步改。第 112 页 HI-021 未涉及的图库取证状态须另更新。

### 校验与交付边界

2026-12-26T16:33:02Z 复核两表行尾、原始摘要、87 个唯一定位及 PDF 页码。对照表为 UTF-8 无 BOM 与 LF，58,899 字节，SHA-256 为 `b0148f2e938b2c437b5a11e70ab35b552e0762e18386fa0502c8436a6605ac06`。全部 209 个编号逐一匹配协作表的同一定位及顺序，没有缺号或重复。102 个问题表底本定位文字与 S00 相符。107 个拟改原片段逐个在给定定位唯一命中，区间互不重叠。对照表的证据键均可回到初判表或上述补核链接。以上只检验匹配和可定位性，未做书稿写回、提交或写回后回归。专业裁定与编辑验收均未作出。
