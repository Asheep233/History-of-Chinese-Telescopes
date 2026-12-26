# 同一段调焦行程，对 F5 和 F9 意味着什么？

[逐段意见](../decisions/second-pass.md#b2-p045-l005) · [原先的保留意见](../decisions/bd-scope.csv) · [三项补句](../screening/paired-science.csv) · [S-B 理论基准](../../research/science/F-69273c4c004d.md)

## 45.5 与 99.4　比较离焦量

SC-017 处理镜座尺寸与互换的关系。紧接的另一个判断还需要光学条件。比较的是轴上星点在焦内、焦外怎样变化，先要说清每支镜离自己的参考焦面多远。第 99 页 SC-097 也提到按波数配对。

取空气中无穷远轴上点源，出瞳处于近轴条件，单程、同一波长，光学组件相对位置固定，只移动感光面。设 $N$ 为像方有效焦比，边缘光线半角为 $u$。沿轴向移动 $\Delta z$，扣除与瞳心相同的常量后，瞳边与瞳心之间的离焦光程差绝对值近似为

$$
|W| \simeq |\Delta z|(1-\cos u)
       \simeq |\Delta z|u^2/2
       \simeq |\Delta z|/(8N^2).
$$

第二步作小角展开，最后用 $u\simeq1/(2N)$。除以波长 $\lambda$ 才得到离焦波数。对照 [DEF8 的式 24.2](https://www.telescope-optics.net/defocus1.htm)。方向以各支镜的焦内或焦外标注。

沿用第 77 页的 550 nm 和 50 μm，长度统一用 μm。两支镜移动相同距离和引入相同离焦波数是两种实验。

|焦比|轴向移动|离焦波数的绝对值|几何弥散圆直径 $\lvert\Delta z\rvert/N$|
|---|---:|---:|---:|
|F5|50 μm|0.45455|10.00 μm|
|F9|50 μm|0.14029|5.56 μm|
|F9|162 μm|0.45455|18.00 μm|

第三行的 $162=50(9/5)^2$。与第一行相比，近轴离焦波数相同，焦面上的斑径仍有区别。还要记录通光口径、相对瞳径、遮挡、波段、装夹、温度、取样与最佳焦点的取法。若调焦时移动有光焦度的镜组，须另核出瞳与焦面变化。固定同一轴向位移仍适合考察给定机械误差的影响。

## 77.2　12.07 和 12.08 相差在哪里？

[原审校证据 EVDS04-0034](../../research/science/F-ad793676b02d.csv)给 6.71、12.07 μm，指向理论基准第 2、3、6 节。[后补意见](../decisions/claims.md)依正文 2.44 算出了 12.08。第 5 号输入的 [S-B 原件第 3 节](../../originals/review/F-69273c4c004d.md)写出第一零点 3.831706 和半径系数 1.21967。将后者乘二，恰可重现审校证据的数对。

对均匀、无中心遮挡的圆瞳，单色、无像差、近轴、理想合焦。取直径，不能把半径系数直接代入。以下每列都从未舍入的乘积直接舍入到目标位，不作二次舍入。

|直径系数|F5，μm|F9，μm|各留两位|正文各留一位|
|---|---:|---:|---|---|
|正文 2.44|6.710|12.078|6.71、12.08|6.7、12.1|
|基准 $2\times1.21967$|6.708185|12.074733|6.71、12.07|6.7、12.1|
|$2j_{1,1}/\pi$|6.7081844|12.0747319|6.71、12.07|6.7、12.1|

最后一行从[圆孔振幅](https://farside.ph.utexas.edu/teaching/315/Waveshtml/node98.html)的第一正零点出发。用 [NIST 的贝塞尔函数级数](https://dlmf.nist.gov/10.2.E2)在 3.83 至 3.84 之间二分求 $J_1$ 的零点，核到 $j_{1,1}\simeq3.8317059702$。直径系数约 2.43933978。

**建议保留正文一位小数。** 两位数的差异可以由系数精度解释。原登记没有写出每次计算的具体输入，不能断定初审实际使用了哪一个系数。几何离焦斑与合焦衍射斑只比较尺度。求实际离焦点扩散函数时须把离焦带入瞳相位。

## 80.4 与 80.6　间隔、定心和倾斜

- 片间介质须按具体设计识别。例如 [TEC 140 的销售资料](https://www.baader-planetarium.com/en/telescopes/tec/tec-apo-140-fluorit-apochromat.html)明列油隔三片。气隙厚度只针对有空气层的构型。单片楔角、整片安装倾角和横向偏心是三个不同的量。
- [TRIOPTICS 的定心说明](https://www.trioptics.com/applications/alignment-and-testing-of-optical-components/centration-measurement)说明双球面透镜的球心连线、参考轴和倾斜。补一个几何条件。若一面为平面，另一面的球心为 $C$，平面单位法向为 $\hat n$，则对称轴为 $C+t\hat n$。单给法向不能确定过点。两球心重合时，球面自身不能选出唯一的轴向。两截面上的外圆轴心偏移分别为 $d_1,d_2$，沿同一横向测量、轴向间距 $L$，可用 $(d_2-d_1)/L$ 估计小倾角在该方向的分量。只有一个截面时不能分出平移与倾斜。此处不指定装配公差。

**English** · Equal travel and equal defocus in waves address different comparisons. The two rounded diffraction diameters at F9 follow from different coefficient precisions. Both give 12.1 μm at the manuscript's precision. The proposed wording also distinguishes air gaps from other lens separations and locates a plano-spherical axis using a point and a normal.
