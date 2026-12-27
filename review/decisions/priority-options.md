# 六段 P1，哪些改句可以一起看？

[问题号原表](queue.csv) · [原文范围与选图](priority.md) · [各段的逐次意见](second-pass.md) · [试读入口](reading.md) · [复算程序](../../tools/check_priority_evidence.py)

**ED-01 待审建议，2026-12-27。** 本表把问题是否成立、现有改句能否用、仍缺什么分开写。八个问题初次四项同意、四项保留，逐段复读均认可问题。80.10 和 92.14 各有一条跨组转交，不能算两份独立的实物证据。下表是提交者的取舍建议，未签署编辑决定。最终仍须完成 S-C 处置、BASE-06 和新措辞复核。

|二稿与原始判据|建议给编辑的选择|具体理由与止步处|
|---|---|---|
|[17.3](second-pass.md#b2-p017-l003) · [REV-0109，B 首轮保留](../independent/B-claims.csv#L13)|**改写** SC-007，保留合焦释义。|原作者分别谈焦点两侧与合焦像。保留原因是“焦内”可能出自翻译。把滑移见闻和待控条件分开，不能把预紧、仰角写成原作者做过的试验。|
|[41.8](second-pass.md#b2-p041-l008) · [REV-0141，B 首轮保留](../independent/B-claims.csv#L135)|**改写**时以 OPT-002 为底，**驳回**旧 SC-016 的配对写法。|光学量是两列标称焦距。“焦点”若按相对镜尾的位置理解则缺基准。“分别”无先后对象也会配反。由目录不能进一步定代工。|
|[80.10](second-pass.md#b2-p080-l010) · [REV-0022，D 首轮同意](../independent/D-claims.csv#L38) · [REV-0143，B 追加同意](../independent/B-claims.csv#L142)|**采纳** SC-044 的改法，两个问题只替换一次。|两行共指 D-B2-P080-L010-01。没有温度记录，不能确定先后。保留 −161 μm 的镜筒例。另核 REV-0089 的片间距条件。|
|[92.14](second-pass.md#b2-p092-l014) · [REV-0052，D 首轮同意](../independent/D-claims.csv#L97) · [REV-0127，B 追加同意](../independent/B-claims.csv#L78)|**采纳** SC-080 的运动解释，**搁置**对某批随箱鸠尾板的认定。|两行共指 D-B2-P092-L014-02。固定物镜时，普通外调焦器移动后端。另读 SER-001 和下一页 SER-002，不能以更新年份倒推首次上市。|
|[93.8](second-pass.md#b2-p093-l008) · [REV-0053，D 首轮保留](../independent/D-claims.csv#L101)|**采纳** SC-081 对光路与配平的区分，观测转述与 SER-005 合读。|若“后工作距离”指剩余空间，安装附件确有影响。要保留这个实际问题，把裸镜规格另列。不能由出行总重反推一个附件的质量。|
|[95.2](second-pass.md#b2-p095-l002) · [REV-0129，B 首轮保留](../independent/B-claims.csv#L83)|**改写**，先定是否留图。留图用 SC-084 配 SC-085，撤图用 ALT-040、041。|初读未见图，现可核 27.500 是像高。无论留图与否都去掉用尺量版面求像圈的说法。若未获图权，不据本建议保留图件。|

## 两句需再分清归属

- **17.3，涉及 REV-0093。** [Vine 评测](https://www.scopeviews.co.uk/SW100EDPro.htm)的调焦器段记接相机时调焦管曾突然滑出，星测段另谈衍射像。建议试读“接着相机时，Vine 遇到过一次调焦管突然滑出的情况。星测时，焦点两侧的衍射环不完全相同，合焦的艾里斑却很规整。”原段随后仍保留作者的定性估计。另列载荷、仰角、预紧和重装重复性为复测条件。
- **41.8。** [首批公告](https://www.cloudynights.com/forums/topic/94224-megrez-110-doublet-apo/)与 [WO 后来的规格页](https://support.williamoptics.com/products/megrez-110)都列 655。[天虎原参数图](http://www.sky-rover.com/kindeditor/attached/image/20140509/20140509171136953695.jpg)列 770。建议试读“两支镜子的口径都是 110 毫米。Megrez 110 的标称原焦焦距为 655 毫米，天虎 110ED 为 770 毫米，相差 115 毫米。只看这两份规格，不能说两支镜子只是换了涂装。由谁生产，还要另查。”用 110 乘 5.95 得 654.5，勿用已经舍入的焦比反改规格。图 31、32 取舍影响第 42 页起句，另按[跨页记录](priority.md)查。

这两句是比较用的新选项，未覆盖旧提案，也未加入 328 项活动试读。若选用，须按新文字再审，再核字符区间。

## 第 17 页，圆整能否代替峰值读数？

**不能从这一句目视描述填出斯特列尔比。** 先对照 [Schwiegerling，《Optical Specification, Fabrication, and Testing》，印页 102–103，式 (3.15) 与图 3.12](https://wp.optics.arizona.edu/visualopticslab/wp-content/uploads/sites/52/2021/10/Zernike-Fit.pdf#page=16)。这里使用相同入瞳振幅和总通量，以无像差系统理想像点的辐照度为 1，在轴上指定像点比较。另见 [Sasian，OPTI 518 第 8 讲，24 页](https://wp.optics.arizona.edu/jsasian/wp-content/uploads/sites/33/2016/03/OPTI518-Lecture-8-Image-and-aberration-evaluation.pdf#page=24)关于峰值比的说明。实际偏心时，理想像点和全场峰值位置可能不同。

1. 均匀、无中心遮挡的圆瞳，单色标量近似。归一化瞳半径为 $\rho$，令 $u=\rho^2$，面积权重变为 $\mathrm du$。若只有离焦，边到心相差 $a$ 个波长，去掉整体相位后，轴上复振幅是 $\int_0^1 \exp[2\pi i a(u-1/2)]\,\mathrm du$。强度比为 $[\sin(\pi a)/(\pi a)]^2$，在零点按极限取 1。取 $a=\pm1/4$，两侧同为 0.810569，复现图 3.12 的约 0.81。此数对应指定离焦面，重新合焦后能回到 1。
2. **改变瞳面，相同圆对称性也能有不同峰值。** 这是另构的反例。在 $1/4<u<3/4$ 令相位为 $+\pi/4$，其他区域为 $-\pi/4$，两组面积各半。仍加上同样的离焦相位。每组关于 $u=1/2$ 对称，故把本组常相位提出来后，剩余积分都是实数，绝对值各不超过 1/2。两组相位相差直角，轴上强度是这两个实数的平方和，至多 1/2。零离焦时取到 1/2。因瞳面只随半径变，衍射像仍具有圆对称性。
3. 第二例没有声称两幅衍射像的环纹、能量或目视观感完全相同，也没有给 Vine 的样镜设定这种相位。它只说明圆对称这一项不够。真实定量比较须另给波长、焦面约定、采样、归一化及光强数据。

## 第 80 页，冷却的终点不能给出顺序

假定环境突降 10 K，分别用 $\Delta T(t)=-10(1-e^{-t/\tau})$ 表示两个部件的温度变化。忽略部件之间的传热。两条曲线在零时同时开始下降。五分钟时，时间常数为 2、20 分钟的两个部件分别变化 −9.1792、−2.2120 K。互换时间常数，快慢随即对调。若时间常数同为五分钟，则都变化 −6.3212 K。这是反例，未替书中任何样机测过时间常数。如何由各片光焦度与间隔算相对位移，见[两片算例](../calculations/cross-focus.md)。

## 第 92 至 95 页，要核的原件

1. **92.14 的分歧就在同一张图内。** [天虎中文 315](http://www.sky-rover.com/showproject.asp?ProdNum=315)的[参数长图](http://www.sky-rover.com/kindeditor/attached/image/20260626/20260626100799949994.jpg)宽 690、高 12051 像素。自顶端量，约 5811–6130 处介绍 450 mm Losmandy 宽板。8310–9240 处先标 130 GPS、货号 98639，抱箍项又列 Vixen 标准板。提手兼容范围另起一项，不能把提手当作第二块随箱板。
2. [英文产品页](https://skyroveroptics.com/products/130-mm-f-7-gps-telescope)也有两处。[宽板说明图](https://cdn.shopify.com/s/files/1/0661/3873/4829/files/1d.png?v=1774025108)约 5705–5970 处写宽板。[规格图](https://cdn.shopify.com/s/files/1/0661/3873/4829/files/D1_5f2fca69-09bf-4229-968a-f63580139d65.jpg?v=1774025158)约 1620–2572 处列 Vixen，还把最短镜长印为 8000 mm，中文图作约 800 mm。前面的孔位图只给螺孔示意，不能证明出货。两语言版本同源，仍需该批装箱单或同批实物记录。见[先期独立意见](../independent/catalog-result.md)。
3. **93.8。** [视频简介](https://www.bilibili.com/video/BV16A411M7pn/)可追到出行、同伴评价和 17.1 kg。未据此对完整视频作否定判断。目录列约 100 mm 的可拆管，不能抵作所有双目装置的光程。另查[155 GPS 的中英文参数图和附件](../calculations/field-limits.md)与[双目手册定位](priority.md)。
4. **95.2。** [设计图原件](../../originals/images/F-01d4fc7665e6.jpg)所用 180 APO PRO 配 0.8 倍附件。由 $22^2+16.5^2=27.5^2$ 可核角点。图中各格的光斑半径另按微米读。无论是否采用这张图，都要连查第 115 页 SC-117，不能套用到原焦。图权状态见[许可清单](../figures/permissions.md)。

## 复验

```sh
python -B tools/check_priority_evidence.py
python -B tools/check_changes.py --packet p1
```

第一行核问题号、交接关系、表中历史判断和算例。积分另用 16,384 个等面积中点求和。第二行输出不带判断的二稿片段，供另行独立复核。未评级，无已知厂商利益关系。以上程序不替人读来源或授予许可。

**English summary** · Eight priority issues refer to six passages. The options preserve the independent objections, separate the two repeated handoffs, and test the distinction between a visual description and a measured intensity. Source conflicts and all final decisions stay open.
