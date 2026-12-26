# 39 处未列改句的命题，哪几处需要改？

[第 77 页系数与第 97 页后续证据](cross-addendum.md) · [逐处补查表](claims-followup.csv) · [七项科学补句](../screening/claims-science.csv) · [八项史实补句](../screening/claims-history.csv) · [11 幅图的读数和原件](../figures/readings.md) · [前次逐项判断](bd-scope.csv)

[第一轮未决索引](remaining.md)里，39 处、79 个原命题有保留或退回意见，尚未涉及试读或撤回。2026 年 12 月 26 日按定位补查，建议沿用 21 处，另有 2 处须保留解释条件，14 处改写，2 处应更正早前的复核意见。跨段另改 94.3 对图 94 的指代，故提案共 15 条。与上一轮的 235 处试读不重叠。

涉及的 79 个命题保留各自的初判。以下补查用过前轮材料，属于提交者补证，不新增独立票，也不替编辑裁定。原证据编号可按[命题表](bd-scope.csv)或[证据缺口](evidence-gaps.csv)查回。脚本 `python -X utf8 tools/check_claim_notes.py --show FH-008` 示范按提案预览，也可换成 S00 定位或原命题号。

## 先纠正两处复核意见

1. 第 77 页举例用 2.44λN，按这个系数算，F9 的第一暗环直径为 12.078 μm。正文写 12.1 对，若留两位才需写 12.08。不能把[初审证据](../../research/science/F-ad793676b02d.csv) EVDS04-0034 中的末位差异算到正文头上。
2. [第 97 页表头](../../originals/draft-2.pdf#page=97)下面先列天虎 155 和 180，下一页另起表头再列 Askar 185 和 203。按波长 550 nm、圆孔瑞利角 1.22λ/D，依次约为 0.89、0.77、0.75、0.68 角秒。[原证据](../../research/science/F-ad793676b02d.csv) EVDS04-0086 用 155、180 对得上本页。B 追加试核跳过了这两行，建议撤销其退回理由。保留原判记录，实物成像和重量另看各自条件。

另把 S00 全部合行中以“看。”或“可。”结尾的五例与 PDF 对读。16.4 的“放大查看”和 34.12 的“取得许可”语义完整。7.2、12.3、105.5 的尾句在页面上也不完整，对应 FS-001、FS-002、FH-002。新句是建议改法，未按想象复原作者底稿。

## 样品、目录和原帖

[D 组 03a 初版](../../research/topics/F-78afe70059f0.csv)、[续版](../../research/topics/F-e900725e4fb4.csv)和[后收的 48 行表](../../research/topics/F-4e1f163a48b4.csv)都有四个相同的入口。前三表的重复不算三份独立证据。附录第 133 页各行仍留七栏，改动限于第四栏“条件”。

| 记录 | 能核到的对应关系 | 不能据此推断 |
|---|---|---|
| D100-01 | [Scope Views，100ED DS-Pro](https://www.scopeviews.co.uk/SW100EDPro.htm) 的 Star Test 分开焦内外与正焦，标的与第 17 页对得上 | 不与 Orion 或另一台 100ED 的 DPAC 图合并 |
| D130-01 | [Scope Views，LZOS 130/1200](https://www.scopeviews.co.uk/TMB130F9.htm) 的 Star Test 有焦内外环评价 | 星测描述未给波前数值，镜号不明 |
| D92-01 | 03a 只给[目录](https://www.cloudynights.com/forums/topic/868125-double-pass-ronchi-testing-aka-dpac-repository-of-tests-performed-on-refractors/)和 2023-02-20。按收录文字，该日期对应 Jeff B，另有 2019、2025 年两位作者的条目 | 目录链接不能保证每条都是不同实物 |
| D110-02 | [03c 最终表](../../research/topics/F-8401fe55075b.csv)的 D22、[Jeff B 的第二台](https://www.cloudynights.com/forums/topic/902175-dpac-test-and-star-test-ap-110gtx-second-sample/)均指 013。2023 年 12 月 4 日首帖有编辑标记，文内另指向[此前的 027](https://www.cloudynights.com/forums/topic/879888-dpac-indoor-star-test-and-visual-evaluations-ap-110gtx-sn-027/) | 未取得原始帧，不补定量像质 |

[185 的五份汇集](https://www.cloudynights.com/forums/topic/954640-askar-185mm-apo-refractor-5-startests-and-ronchi-test/)还可按 #13 之后逐帖读。Denis 说第一台在途中，下一帖追问光源、离焦量、线密度和单程或双程。发言中举例的线密度不可当作实际测试值。另一宗[退款叙述](https://www.cloudynights.com/forums/topic/908975-askar-185mm-f7-first-impression-including-dpac-results/page/25/)不能与 Joe G 的镜子互换。以上 Cloudy Nights 原楼以公开检索所收录的文字为限，未查全部修订和附件。

## 两次换件发生在什么时候

[日本上市说明](https://www.creators-station.jp/news/20200820-7)写 2020 年 8 月 7 日，指 II 和 F4.5 减焦镜。后文的两条经历须分开。

- [Alan Dyer 的评测](https://www.cloudynights.com/articles/astro-gear-today/reviews/telescopes1701492819/big-performance-in-a-small-package-review-of-the-sharpstar-61mm-edph-ii-r4558/?tab=comments)在 2022 年 6 月 1 日发表。收录正文写他先测原配镜组，又试了厂家免费提供的替代件。发表日不能当作换件日。
- [另一位镜主的 TS 61EDPH II 记录](https://sites.google.com/view/kdierick-astrophoto/equipment/ts-61edph-ii-review)在 Return to Seller 和 Got new Lens Cel 两段写明，2021 年 10 月仍在保修期，联系卖家后经过六个多月才拿回换过前组的器材。作者以昴星团图说改善，未核维修工单和同条件原片。零售品牌和样本均单列。
- [2023 年 4 月 7 日的 III 发布帖](https://www.cloudynights.com/forums/topic/871050-new-releasesharpstar-61edphiii/)与[日方的附件说明](https://www.sightron.co.jp/news/61edph3.html)另记。不能把产品换代归因于其中一位用户的反馈。

**其余对读入口**　21.8 用 [Pudenz 记述和年刊索引](../independent/pass1.md)，保留第一处温度符号待查。108.6 按[EM31 第二次测试](https://istarshooter.com/zh/articles/43)区分两种时长，下一位用户的 M45 另见 [SC-115 补证](../independent/visual-result.md)。115.6 对读 [Pleiades 181 零件清单](https://support.williamoptics.com/products/pleiades-181)第 3、9 项及 [180SAW 厂商回帖](https://www.cloudynights.com/forums/topic/1004573-sky-rover-180saw-announced/)，不据手柄归厂。

**English**　The addendum traces 79 reserved or returned claims. Two proposed corrections concern earlier reviewer reasoning, including the repeated table header on pages 97–98. The original records remain intact. All 15 new readings await independent and editorial review.
