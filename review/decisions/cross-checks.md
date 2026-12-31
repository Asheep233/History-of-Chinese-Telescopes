# 72 处交集，先核哪四处？

[逐项判据与反例](cross-tests.csv) · [原交叉表](cross-review.csv) · [初次保留的 20 处](cross-addendum.md) · [P1 选择](priority-options.md) · [导出程序](../../tools/check_cross_decisions.py)

**BASE-06　2026-12-27。** 专业审读的准备材料。暂缺 [S-C 分派与交付处置](../S-C.md)，旧意见没有覆盖后来拟的句子。以下四处另有八个问题在逐段复核后仍保留。先核能改变意见的材料，勿因一项已有出处就合并放行整段。

|二稿定位|仍保留的问题|分开处理的理由|
|---|---|---|
|[80.4](second-pass.md#b2-p080-l004)|0019、0021|直径差幅度的数值可复现，径向间隙还要交代同心与接触条件。防止搬运后错位没有要求镜片在所有温度下零间隙。见[首触计算](../calculations/cross-focus.md)。|
|[81.1](second-pass.md#b2-p081-l001)|0027、0085、0087、0088|重装与热适应、退罩动作与冷却效果、钢座与接触压力、旧值与旧版文件分别核。下节只补最后一项的数值条件。|
|[82.3](second-pass.md#b2-p082-l003)|0036|两支样品的调焦组件、通光孔和长度不同。下文分开核激光落点与全照明视场。仅凭 [OBS-009](../screening/science-extra.csv) 不能确定是哪一处光阑限制了视场。|
|[99.2](second-pass.md#b2-p099-l002)|0130|[180 EDT 目录第 2 页](https://www.astro-physics.info/products/telescopes/180edt/180edt.pdf#page=2)能核波段和百分比。[三份合册与七点读图](../calculations/edt.md)支持焦距分母的解释。若按 1620 mm 折算，小于 0.01% 对应小于 162 μm。参考色和取差规则未定。|

**计数按层分开。** 在 55 处 BD、16 处 AB 和 1 处 ABD，共查 112 个 A 复算键、161 条 B 命题与 87 条 D 命题。初次命题意见中 27 条保留，分布在 20 处。58 个 REV 另计，28 个两轮同意，20 个保留转同意，2 个退回转同意，6 个两轮保留，2 个同意转保留。最后两项是 0087 与 0130。原证据含 EX 的 6 条命题落在 81.1、99.2、112.3 和 139.3。证据性质、阅读进度、命题意见与段落是否可用是四个问题。

四段 P1 落在交集内，另两段 41.8、95.2 仍在[六段清单](priority.md)。41 处交集有 59 个当前试读改动，另 31 处按二稿送读。98.15 末与 99.1 首拼成“空气间隔方案”，109.1 末与 109.2 首合读 UV/IR Cut。程序保留原有定位，不把续行当成新主语。

## 81.1　同样降 20 K，起温有多大影响？

[原算例](../calculations/S01-T.md)沿用 −30 至 +70 ℃ 平均值。[仓内 S-FPL53 单页](../../originals/research/F-437b17d797bc.pdf)右侧还列每 10 K 一档的系数。由 [OHARA 下载页](https://www.ohara-inc.co.jp/en/product/catalog/)另取[英文合集第 40 页](https://www.ohara-inc.co.jp/wp-content/uploads/2022/02/eall_20260529.pdf#page=40)，核到同一组数。合集文件名带 20260529，该页下端仍印 **25-04**，不能当成一轮新测量。

只替换玻璃系数。玻璃和铝孔仍按同一名义直径 150 mm，铝取每开尔文 23 ppm。下表各项为自由收缩量或间隙减少量的**幅度**。按一阶应变加和，系数为各档表列数乘 $10^{-7}/\mathrm K$，玻璃直径缩量为 $150000\sum_i \alpha_i |\Delta T_i|$ 微米。

|温区取法|玻璃系数表列数|玻璃缩量 μm|铝孔缩量 μm|同心未接触时单边减少 μm|
|---|---:|---:|---:|---:|
|原算例，用宽温区平均值|143|42.90|69.00|13.05|
|从 20 降至 0 ℃|142、140|42.30|69.00|13.35|
|从 40 降至 20 ℃|146、144|43.50|69.00|12.75|

温降相同，后两行单边结果仍相差 0.60 μm。两行是对照算例，未另给铝的分档系数或实镜温度。建议保留二稿试读的 13.05 μm 并明说采用宽温区平均值。最后一行与 2023-05 和 24-01 的宽温区算例碰巧相等，不能据数字相等判定引用版本。

**REV-0023、REV-0088 补证。** 已按[原网址索引](https://archive.org/wayback/available?url=oharacorp.com/wp-content/uploads/datasheets/esfpl53.pdf&timestamp=20241101)取回 24-01 的 [S-FPL53 单页](https://web.archive.org/web/20240526100816if_/https://oharacorp.com/wp-content/uploads/datasheets/esfpl53.pdf)。两次快照内容相同。−30 至 +70 ℃ 的栏值 145 支持旧例的 25.5 μm。图 86 的 14.3 则与 25-04 相符。见[图面与五份单页核对方法](../calculations/S01-T.md#ohara)。[逐段意见](second-pass.md)中“尚未取回”记录的是当时的证据状态。此处补的是版本依据，实际镜座性能和编辑取舍仍待审。

<a id="rev-0085"></a>
## 81.1 · REV-0085　同一天测两支镜，哪一支提到约 20 分钟？

> 复核范围　独立复核确认两支镜的时序区别。续帖第 26、33 楼未独立核实。

建议沿用 [OBS-006](../screening/science-extra.csv) 的“据收录的2023年12月8日发帖”，删去[二稿第 81 页](../../originals/draft-2.pdf#page=81)把这一天当成测试日的说法。Jeff B 在 [CFF 首楼](https://web.archive.org/web/20250516144648/https://www.cloudynights.com/topic/902635-dpac-and-star-test-cff-185-f68/#entry13117836)说，Paul 带来 CFF 185 f/6.8 **009 号**和 AP 110GTX。[第 20 楼](https://web.archive.org/web/20250516144648/https://www.cloudynights.com/topic/902635-dpac-and-star-test-cff-185-f68/#entry13121985)明说同日星测，先 CFF，后 AP。另一篇 [AP 首楼](https://web.archive.org/web/20250516143334/https://www.cloudynights.com/topic/902175-dpac-test-and-star-test-ap-110gtx-second-sample/#entry13109388)早在 12 月 4 日就写到 Paul 周六带两支镜来测，点名 AP **013 号**，暂未点名另一支。两帖合读支持测试早于 12 月 8 日。确切日历日仍留空。

|次序|据原作者能确定的时间及对象|
|---|---|
|室内上台|[AP 第 2 楼](https://web.archive.org/web/20250516143334/https://www.cloudynights.com/topic/902175-dpac-test-and-star-test-ap-110gtx-second-sample/#entry13109501)的约两小时是 AP 上台前的估计，期间还测了另一支镜。CFF 首楼只说退罩后等了一会儿再上台。|
|CFF 户外星测|CFF 第 20 楼把户外准备的一个多小时与星测的约一小时分开。前一段包括给 AP 做双程自准直及对准 CFF 与人工星。星测初期仍见轻微筒内气流。人与镜筒的照片拍于测试之后。|
|AP 户外星测|[AP 第 10 楼](https://web.archive.org/web/20250516143334/https://www.cloudynights.com/topic/902175-dpac-test-and-star-test-ap-110gtx-second-sample/#entry13111379)也记地下室约 66 °F、室外 52 至 55 °F，退罩在外放了一个多小时。星测约 45 分钟。作者判断测到约 20 分钟时已冷却，所指是 AP 013 号。|

两篇都是同一人的记录。没有 CFF 物镜的连续测温或同一支镜保留遮光罩的对照。[第 26 楼](https://www.cloudynights.com/forums/topic/902635-dpac-and-star-test-cff-185-f68/page/2/#findComment-13123059)转引第 20 楼，[第 33 楼](https://www.cloudynights.com/forums/topic/902635-dpac-and-star-test-cff-185-f68/page/2/#findComment-13126014)另用 015 号与 009 号比图，均未提供这组对照。若有同镜两种罩位、相近初温及同一判稳标准下的测温和星像记录，再估计退罩的影响。

2026-12-27 核 [CFF185 存档](../../research/cases/forum-versions.csv)及 [D110-02](claims.md) 的 [AP 原页回放](https://web.archive.org/web/20250516143334id_/https://www.cloudynights.com/topic/902175-dpac-test-and-star-test-ap-110gtx-second-sample/)（195582 字节，SHA-256 `362c89f072367910cb094885f2fbd161dcaca13979c8273404de566388582204`）。楼号与评论号对读，发帖日按 UTC。第 26、33 楼据论坛现页。待独立复核。

## 81.1 与 82.3　三个样品怎样分开读？

2026-12-27 重核[二稿第 161 页第 11 至 13 行](../../originals/draft-2.pdf#page=161)的三处论坛记录。两篇 SW 主题直取返回 403。已从[三份存档](../../research/cases/forum-versions.csv)复看正文、发言时间和楼序。未据此核齐原始试验数据、完整编辑史或拍摄环境。沿用[试读 OBS-006、007、009](../screening/science-extra.csv)，旧建议及两轮意见仍按原版保存。

|实物与位置|作者记述|还不能确定什么|
|---|---|---|
|[SW1 第一支 SW150ED](https://www.cloudynights.com/forums/topic/874851-dpac-test-sw150ed/)，2023-05-05 第 3、8 楼|第 3 楼用物镜端的中心孔和 Glatter 激光器看装夹，落点可居中，也可偏约 3 至 4 mm。另谈配两英寸天顶镜时的通光，提到调焦管或主镜筒的光阑。第 8 楼改谈用准直盖看通光，轴上能用足口径，全照明场估计也只有约 3 至 4 mm。|两处数字没有换算关系。光斑落点受夹持影响，不能据此量出物镜偏心。轴上能看全口径也不保证离轴全照明。|
|[SW2 第二支 SW150ED](https://www.cloudynights.com/forums/topic/875910-dpac-test-sw150ed-sample-no2/)，2023-05-14 首楼编辑版|这支配两英寸 MoonLite。作者把全照明场较大归于调焦座少了内部遮光环，也说组件比原装座加过渡件短。另记螺纹错扣，装正镜座后像散随即消失。其后星测看见的少量彗差过了一段时间才消退。|同一台镜子的前后次序只适用于重装和随后的星测。没有同筒换座平场，也没有在固定镜座姿态下同步记录镜温，不能把两种像差都归于热适应。|
|[CFF 185 f/6.8，009 号](https://www.cloudynights.com/forums/topic/902635-dpac-and-star-test-cff-185-f68/)，2023-12-08 开头、光栅说明，12-10 户外星测续帖|退罩越过物镜座，双程自准直用每英寸 133 线光栅。续帖给出地下室约 66 °F、户外约 52 至 55 °F，退罩后在外放了一个多小时，期间还在测另一台镜子和对准人工星。正式星测另用约一小时。|空气温度约 19 ℃ 与 11 至 13 ℃，没有物镜的连续测温或留罩对照。准备和正式星测时间不能相加当成冷却常数。发帖日期不替代试验日期。|

**按评论号复读。** [SW1 第 3 楼](https://web.archive.org/web/20250516142824/https://www.cloudynights.com/topic/874851-dpac-test-sw150ed/#entry12674671)与[第 8 楼](https://web.archive.org/web/20250516142824/https://www.cloudynights.com/topic/874851-dpac-test-sw150ed/#entry12674920)两处 3 至 4 mm 分别指激光落点和全照明场。[SW2 首楼](https://web.archive.org/web/20250516141645/https://www.cloudynights.com/topic/875910-dpac-test-sw150ed-sample-no2/#entry12691494)机器时间为 2023-05-14 04:46 UTC，回放页的当地显示为 5 月 13 日深夜。第 10 楼又提及第二支彗差的消退。[CFF 第 3 楼](https://web.archive.org/web/20250516144648/https://www.cloudynights.com/topic/902635-dpac-and-star-test-cff-185-f68/#entry13117908)说明光栅，[第 20 楼](https://web.archive.org/web/20250516144648/https://www.cloudynights.com/topic/902635-dpac-and-star-test-cff-185-f68/#entry13121985)记人工星和两段时间。可按[版本核法](../../research/cases/L02-batches.md#versions)对回。没有把发帖日改记为实验日。

<a id="rev-0036"></a>
### 82.3 · REV-0036　激光对准的“中心”在哪里？

> 复核范围　第 31、35、50 楼的转罩方法、时间及转引关系仍属整理者记录，独立复核仅确认首帖页与附件。

建议把 [OBS-009](../screening/science-extra.csv) 的“光斑有时居中，有时偏离物镜中心约3至4毫米”限定为“**按 Jeff B 的估计，装夹和紧固方式不同，激光有时对准物镜端遮罩的中心孔，有时偏离约 3 至 4 毫米。**”这个数描述落点，只据作者自述。未改试读表及二稿。

[SW1 第 25 楼](https://web.archive.org/web/20250516142824/https://www.cloudynights.com/topic/874851-dpac-test-sw150ed/#entry12678123)追问怎样找中心。[第 31 楼](https://www.cloudynights.com/forums/topic/874851-dpac-test-sw150ed/page/2/#findComment-12678716)引用该问，Jeff B 说遮罩靠物镜压圈内缘的摩擦固定。他会转动遮罩，检查孔相对激光是否移动，若有移动就重做。续帖于 2023-05-07 19:02:28 UTC 发表，19:04:14 编辑。第 35、50 楼转引同一答复。这里说的是制罩和检查方法，未给这支镜每次转动的读数。即便孔位随转动保持不变，仍缺压圈中心与光轴的独立标定。

|SW1 原帖附件|能核到什么|不能据此量什么|
|---|---|---|
|第 3 楼 [激光](https://www.cloudynights.com/uploads/monthly_05_2023/post-21633-0-23559100-1683303078.jpg)与[台架](https://www.cloudynights.com/uploads/monthly_05_2023/post-21633-0-48349100-1683303088.jpg)|同一张照片里有两个亮点。作者描述光束穿孔并由双程自准直平面镜反射。|两点间距不能当成两次装夹的位移，也不能从台架照片读出载荷、仰角和调焦管伸出量。|
|第 8 楼 [通光](https://www.cloudynights.com/uploads/monthly_05_2023/post-21633-0-60793600-1683311954.jpg)|换上准直盖检查通光。此处约 3 至 4 mm 是作者对全照明视场的另一个估计。|单个视点没有离轴照度序列，不能据图反算渐晕百分比。|
|第 31 楼 [制罩工具](https://www.cloudynights.com/uploads/monthly_05_2023/post-21633-0-19950700-1683486144.jpg)|可见圆规、直尺和画圆的纸。|工具照没有给出中心孔的定位误差。|

2026-12-27 查阅。第 3、8、25 楼据 SW1 存档，第 31、35、50 楼据论坛现页，附件只链接。SW2 首楼描述的是另一支装有 MoonLite 的镜子。若要归因，仍需固定载荷、仰角及伸出量的重复装夹记录和轴线基准，或同一镜筒等光程换座的平场对照。下例只说明通光解释不唯一。

**English**　The author checks the mask by rotating it in the retaining ring. The two spots in one photo do not measure reclamping displacement. Neither the laser offset nor the separate field estimate establishes objective decentring.

**怎样区分两种通光解释？** 设理想薄物镜焦距 $f$、口径 $D$，光阑半径 $a$，光阑在焦前 $z$，且 $0<z<f$。假定同轴、无其他孔径限制。焦面像高 $h$ 的一束光在光阑面上半径为 $Dz/(2f)$，束心距轴为 $|h|(1-z/f)$。两者之和不超过 $a$ 才能全通。取 $D=100$、$f=1000$，以下全用毫米。

|光阑半径|距焦面|轴上光束半径|全照明场直径|
|---:|---:|---:|---:|
|15|250|12.5|6.67|
|20|250|12.5|20|
|15|125|6.25|20|

从第一行出发，单独放宽孔径或单独移动光阑都能得到同一个较大的视场。这个反例没有使用 SW150ED 的处方。若要分辨两种解释，需在同一镜筒固定合焦位置、过渡件、天顶镜和传感器，分别记录各光阑内径与位置，逐项变化，用同光源、同曝光的线性平场比较离轴照度。另把激光器绕接口转动并重复装夹，在两处截面记录光斑，才有依据分开横移和指向变化。

**人工星尺度另算。** CFF 续帖还写约 252 英尺外的 50 μm 人工星。若只取裸孔，距离为 76.8096 m，角直径约 0.134″。取 550 nm 和 185 mm 口径，第一暗环半径约 0.748″，裸孔约占该半径的 18%，占直径的 9%。原帖另提光源端有巴罗镜，未给完整共轭距离。这个裸孔算例只说明“约一成”须交代分母，不用来反算实测光斑。

## 两个可以推翻过强判断的算例

- **83.3**　假设三片的边际合格率均为 $p$。至少一片失败的概率至多为 $3(1-p)$，三片都合格的概率上界为 $p$。当三种失败互斥或完全重合，分别达到本例的下界和上界。$p=0.9$ 时为 0.7 到 0.9，$p=0.7$ 时为 0.1 到 0.7。在独立假设下按乘积算出 0.729 与 0.343。没有工厂统计，不能从这些假设反推实际合格率。
- **107.10**　假设原星像不变、光子到达率不变，且拖线匀速、方向固定。沿该方向的位置相当于原坐标加上独立均匀偏移。令轨迹长为 $L$，偏移在 $[-L/2,L/2]$ 上的方差为 $L^2/12$。曝光加倍，这一项变成四倍。总方差还含原星像的方差，不能据此宣称半高宽也按固定倍数变化。与[同帧穿焦的反例](../calculations/focus-map.md)合读。

## 112.8　返厂和照片能否接成同一次验证？

[振旺与天虎的引用关系](../../research/cases/L07-use.md)显示，8 月 5 日的致谢和 8 月 4 日厂方回复下的点评对应同一楼。可核的是校好和拟寄回的说法。另以[三组开光图](../../research/cases/L07-379932.md)对读 112.7 和 140.6，星点间的尺度与 350 mm 及 3.8 μm 的标称推算接近。这批图没有返修后的配对样本，读数不用于判定维修质量或故障原因。两条命题暂维持分列，待专业审定。

## 交给各组复核

```sh
python -B -X utf8 tools/check_cross_decisions.py
python -B -X utf8 tools/check_cross_decisions.py --out ../cross-reading
python -B -X utf8 tools/check_cross_decisions.py --check-copy ../cross-reading/review.csv
```

第二条新建仓库外目录。`index.html` 可离线查每段的原文、试读、联读、命题依据和复算项。`review.csv` 每行有定位和审读内容摘要。可按组另存副本，在“审读组与范围”至“S-C处置依据”七栏填写可核实的内容，未查到的留空。请勿在公开件中填写私人联系方式。第三条容许重排，逐项查其余栏是否仍能对上本版 72 条，报告有输入的行数。它无法核实内容、身份或授权，也不把填写视为批准。摘要覆盖展示的文字与判据，外部网页和 PDF 字节另核。

可另传 `--ohara 路径` 验证所读合集的 SHA-256，`5a2eb0ab029ce46399cfb577e66b541100356cda60c802dad6c5eb09dde8c213`。表格按图面读数。未转载外部图表，未评级，无已知厂商利益关系。

**English** · The offline review copy traces 72 intersections to 112 calculations and 248 claims. Eight of 58 issue decisions retain objections at four locations. The recovered 24-01 sheet confirms the earlier coefficient. The three sample histories distinguish laser displacement from field size, reassembly from cooling and setup time from measured temperatures. The 180 EDT plot supports the order of magnitude only. Review fields remain blank.
