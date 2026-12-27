# S-A · 哪些数值能够从原输入重算

2026-12-26 · 未评级试做 · 第二稿 pp.72–74、100–101、131、141 · [历史交接](../../research/science/F-f09531605679.md) · [复算表](A-cells.csv) · [色散复原](A-spectrum.csv) · [原件与版本](material-sources.csv)

**142 个历史复算值均能重现。** 用表内已经舍入的四个折射率作差，12 个衍生量中有 6 个与原表相差超过显示末位的一半。把三种材料的色散系数直接代入再舍入，12 个折射率和 9 个衍生量全部落在表列精度内。这解释了这 6 处差值。仍待专业人员复核初审取值、图面和书稿表述。此处没有批准改稿。

## 一、定位及处置

| 可复核的问题 | 第二稿位置 | 判断、限制与处置建议 |
|---|---|---|
| [04c 双片](../../research/science/F-3420181568a2.csv)，10 项 | B2-P073-L002–006、L008–011，B2-P074-L002–004 | 保留薄透镜与假想负片条件。图 80 要对原图查片号及符号。绿色焦点的提问与下文紫蓝两线的算例分开，不能把后二者的差写成绿光对公共焦点的偏移。 |
| [05a 材料](../../research/science/F-2d7183dea68d.csv)，8 项 | B2-P072-L011，B2-P131-L003–011 | 各行均与第二稿附录相合，反算的主色散与表值都落在显示精度内。补来源和版本，标明哪些数来自拟合。 |
| [05c 谱线](../../research/science/F-71453348e7c1.csv)，12 项 | B2-P073-L008，B2-P131-L007、008、010、011 | 保留色散式的结果，勿把多列先后舍入产生的差值当作测量误差。OK-4 的波长按转录表另注。 |
| [视场与采样](../../research/science/F-2cc43d2e968f.csv)，112 项 | B2-P100-L008–018，B2-P101-L001–010，B2-P141-L006–023 | 文件名中的“第56页”不适用于第二稿。16 行各 5 个量，正文两位、附录至多四位均通过。另 32 个角点像高校核的是两个共用几何量，正文只各写了一次。不能据此断定实物覆盖中画幅。 |

首轮定位随[底稿索引](../../research/science/F-bddb7fee13b6.csv)。补档后已核[整本 PDF 与 S00 的对应](../screening/pdf.md)，数值适用范围见[BASE-03](../decisions/scopes.md)。检查了型号、顺序、焦距和表内数字，允许型号内空格差异。110SAW 的名义值和 180SAW 的推算值仍带原限定。按打印位数比较时，如有尾零被省略，视场附录统一按四位、正文按两位。材料表按每个原字符串实际给出的位数。例如 95.099 的半单位是 0.0005，不能多加一个零再判断。

## 二、双片与材料

在空气中、同一温度下取相对空气折射率，近轴、薄片紧贴，物在无穷远，沿光向为正。光焦度 $\Phi$ 用 $\mathrm{m}^{-1}$，即屈光度 D。$V$、$P$ 无量纲。球面、无厚度和无间隔只服务于本算例。按原表谱线记号，

$$
V_d=\frac{n_d-1}{n_F-n_C},\qquad P_{g,F}=\frac{n_g-n_F}{n_F-n_C}.
$$

$$
\begin{aligned}
\Phi_1+\Phi_2 &=\Phi, & \frac{\Phi_1}{V_1}+\frac{\Phi_2}{V_2}&=0,\\
\Phi_1&=\frac{\Phi V_1}{V_1-V_2}, &\Phi_2&=-\frac{\Phi V_2}{V_1-V_2},\\
\frac{\Delta\Phi_{g,F}}{\Phi}
&=\frac{\Phi_1P_1/V_1+\Phi_2P_2/V_2}{\Phi}
=\frac{P_1-P_2}{V_1-V_2},&
\Delta f_{g,F}&\simeq-\frac{1}{\Phi}\frac{\Delta\Phi_{g,F}}{\Phi}.
\end{aligned}
$$

最后一步在参考光焦度处对倒数线性化，要求相对变化远小于 1。$V_1=V_2$ 时这组非零总光焦度约束无解。两片 $P$ 相等时该项归零。手算 $\Phi=1$ D，$V_1=94.93$、$V_2=60$、$P_1=0.534$，负片假定为 0.550 或 0.535。以米换算成毫米，得 $1000(0.016)/34.93=+0.458059$ mm 与 $1000(0.001)/34.93=+0.028629$ mm。比值 16 是这两组假设的结果。镜片组合是否存在还要查材料表与处方。

### 从谱线反查数值

波长以 μm 计，沿用输入 0.435835、0.48613、0.58756、0.65627。HOYA 取 [A-HOYA17 的 CD 系数](https://refractiveindex.info/download/data/2017/hoya_2017-04-01.agf)，依次乘 $\lambda^{0,2,-2,-4,-6,-8}$ 后求和开方。[FCD1](https://refractiveindex.info/?shelf=specs&book=HOYA-optical&page=FCD1) 与 [FCD100](https://refractiveindex.info/?shelf=specs&book=HOYA-optical&page=FCD100) 的数据库注记为 293 K。AGF 和数据库转录按同一来源。CaF₂ 用 [Malitson 1963](https://doi.org/10.1364/AO.2.001103) 的[公开系数 A-M63](https://github.com/polyanskiy/refractiveindex.info-database/blob/main/database/data/main/CaF2/nk/Malitson.yml)，按 24 °C 的 $n^2=1+\sum_i A_i\lambda^2/(\lambda^2-B_i^2)$，未核原论文所有环境修正。各自复现输入所用的公式和谱线，未统一空气基准、温度和炉次，不能按最后几位给材料排序。

| 材料 | 表列 $V_d$ | 已舍入谱线重算 | 从系数重算 | 先舍入后超半个末位的字段 |
|---|---:|---:|---:|---|
| FCD1 | 81.6072 | 81.60727475 | 81.60717505 | $V_d$、$n_F-n_C$ |
| FCD100 | 95.099 | 95.09915760 | 95.09900516 | $n_F-n_C$、$P_{g,F}$ |
| CaF₂ | 94.9944 | 94.99448665 | 94.99444576 | $V_d$、$P_{g,F}$ |
| OK-4 | 92.0453 | 92.04526749 | 未用系数 | 无，仍受转录精度限制 |

以 FCD1 为例，两个表值 1.50122765 和 1.49513754 相减得 0.00609011，先用系数计算得到约 0.00609011749，显示为 0.00609012。对接近的量先取整再相减会放大相对误差。下列建议与[图 82 的材料区别](../../research/topics/F-b7ae50bc82d1.md)一起查。

- **S-FPL51**　[A-O23，PDF 26，印页 24](https://oharacorp.com/wp-content/uploads/2023/06/ohara-pocket-catalog-2023-05.pdf#page=26)、[A-O25，PDF 39](https://oharacorp.com/wp-content/uploads/2025/04/all-detailed-data-20250418.pdf#page=39)与[A-O51 单页](https://oharacorp.com/wp-content/uploads/2025/04/esfpl51.pdf)均列 0.5375。A/05 的 2023 年文字引注与 2025 年链接可分开保留。B2-P131-L004 可把“约0.538（按目录五位折射率估）”改为“0.5375（OHARA，2023-05，印页24）”。“约 0.538”可以由目录直接值取整得到。但若全用五位折射率，(1.50451−1.50123)/(1.50123−1.49514) ≈ 0.538588，取三位为 0.539。若只将分母换为目录主色散 0.006095，又得到约 0.538146。应注明计算路径。
- **S-FPL53 和 S-FPL55**　[A-O53](https://oharacorp.com/wp-content/uploads/2025/04/esfpl53.pdf) 与 [A-O55](https://oharacorp.com/wp-content/uploads/2025/04/esfpl55.pdf) 的 $n_d$ 同为 1.43875，$\theta_{g,F}$ 同列 0.5340，主色散分别为 0.004622 和 0.004635。05a 用的是两个版次。2026-12-27 从存档取回 [S-FPL53 的 24-01 原单页](https://web.archive.org/web/20240526100816if_/https://oharacorp.com/wp-content/uploads/datasheets/esfpl53.pdf)，上述三项与 25-04 相同，线膨胀系数有别。另一份 [S-FPL51 的 24-01 单页](https://web.archive.org/web/20240526095159if_/https://oharacorp.com/wp-content/uploads/datasheets/esfpl51.pdf)也直接列出 0.5375。见[图 86 与两版单页逐格对照](S01-T.md#ohara)。
- **H-FK61**　[A-C23，成都光明 2023 年 PDF 第 65 页](https://www.cdgmgd.com/accessory/2023-09-01/client/www.cdgmgd.com/456361a8-7b3f-448a-b759-7e157b6279cc.pdf#page=65)左上型号 H-FK61，右上主色散 0.006090，中栏 $P_{g,F}=0.5379$。建议给 B2-P131-L009 的末列补“0.5379（CDGM，2023）”。勿套用下一页的 H-FK61B 或其他厂商同名牌号。渲染库对该文件报对象引用警告，所核表头及数字已在页面图像中读出。
- **OK-4**　[A-OK，Acuitik 采样表](https://www.acuitik.com/en/materials/ok4lzos.html)写的是 0.4358、0.4861、0.5876、0.6563 μm。四个折射率与旧表一致。未核 LZOS 原目录和环境，保留转录标记。不能按 05c 列头的全部小数位解释这四个波长。

## 三、视场与采样

居中、无畸变、直线投影，边长 $w,h$、像元 $p$、焦距 $f$ 全换为 m。由 $w/2=f\tan(\theta_x/2)$ 得

$$
\theta_x=2\arctan\frac{w}{2f},\qquad
\theta_y=2\arctan\frac{h}{2f},\qquad
s_0=\frac{648000}{\pi}\frac{p}{f},\qquad
r=\frac{\sqrt{w^2+h^2}}{2}.
$$

角度用 rad 算完再换度，轴上微分采样 $s_0$ 用角秒每像素，角点像高 $r$ 以 mm 显示。例取焦距 250 mm 和像元 3.76 μm，$s_0\simeq3.1022$，36×24 mm 的水平全角约 8.2364°。44×33 mm 直角三角形的斜边 55 mm，半径 27.5 mm。没有测量渐晕或像质。脚本以 22 项交错级数复算，参数绝对值最多 0.088，小于 0.1，单次反正切截断误差不超过 $10^{-45}/45$ rad。十进制计算保留 42 位工作精度。正文、附录和原表的取整误差按各自末位的一半检查，边界包含等号。

## 四、复跑和交接

`python tools/recompute_a.py` 从仓库四个输入独立计算，再比对[历史 142 行](../../research/science/F-436284255707.csv)，并检查两张新表。加 `--write` 仅重建这两张新表。CAL-A-001 对应旧表第 2 行，后续同序。输入行号含表头。四份 CSV 恢复 UTF-8 BOM 与 CRLF 后逐件对上[旧清单](../../research/science/F-3402d780a6a9.txt)的完整摘要，未据此声称取得原压缩包。脚本仅用 Python 标准库，复跑版本 3.14.9，无随机项。脚本 LF 版 SHA-256 为 `db8ba35b4f8e5fab29710540e17f681705fbb746ca42891053b72edf844c083e`。

历史复算栏约 12 位有效数，数值实现复现限为 $3\times10^{-16}+6\times10^{-12}|x|$，绝对项按各输出栏单位。薄片原表的浮点尾差另用 $10^{-14}$ 绝对限。显示值比较另行记录。超限字段和系数复算分列，不改档案、未写回、未作正文回归。若原表恢复更多有效位、不同空气定义或新的炉号实测，应重开对应 CAL 行。图 80、81、82 和 96 的原始图面另查。

[独立核算与保留意见](../independent/A-review.md) · [另一套复算程序](../../tools/verify_a_independent.py)。两条路线对 142 个输出和 21 个系数复原值的核对一致。新增的材料版本旁证及温度定义仍需专业审定。

**English** · All 142 archived recomputations reproduce. Evaluating dispersion before rounding resolves six apparent discrepancies. Sixteen model rows match two draft tables. Archived 24-01 sheets corroborate the two dispersion ratios for S-FPL51 and S-FPL53. The material and field calculations do not verify production batches, real image coverage or publication rights.
