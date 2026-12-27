# S-B、S-D 原计算表逐行复查

[305 行对照](BD-cells.csv) · [复算程序](../../tools/recompute_archive.py) · [初审 S-B](../../research/science/F-b6c5c7ed4bbd.csv) · [初审 S-D](../../research/science/F-24cda2b3acad.csv) · [独立光学记录](../independent/B-lock.md) · [独立光机记录](../independent/D-lock.md)

**可复现的是表中数值。** 2026-12-26，协调者在初判锁定后另查原报告、重写计算，未运行旧包的脚本。S-B 202 行包括 78 次光学报告同栏核读、24 次焦位核读、4 个三色跨度和 96 个计算值。S-D 103 行重算并换算单位。按各自的印数精度，没有发现超过半个末位的残差。这里含重复引用，同一数据在图和文出现两次仍只是一份观测。条件、证据和断言另查，不能由此宣布书稿无误。

## 最容易漏掉的差别

1. **半末位随原印数走。** [S-B 的 SI 辅表](../../research/science/F-35c86dd6b906.csv)按 15 个不同焦长保存 75 项，再列 16 个其他值。第 100 页两支 450 mm 各要核一次。第 100–101 页的 16×5 格逐字比对 S00。辅表有 15 个值丢失末位零，例如 5.50 被写成 5.5。对应正文 17 格的半末位应为 0.005，原列 0.05。按严值全部通过。受影响者中绝对差最大的是 CALS03-0147，624 mm 的 36 mm 宽度，3.30° 与计算值相差约 0.00461°。对照表筛选“从严”可查。旧表保留原状。
2. **近似约定有别。** B 的圆孔常数 $k=j_{1,1}/\pi$，D 用 1.22。550 nm、f/9 首暗环直径 $2k\lambda N$ 分别约 12.07473、12.078 μm。保留两位小数得到 12.07 与 12.08，一位均为 12.1。初审理由若取 2.44，就不能再把两位结果写成 12.07。p87 的 $\sigma=\lambda/14$ 是长度条件，$S\simeq\exp[-(2\pi\sigma/\lambda)^2]\simeq0.81757$ 是无量纲估计，两量不可连等。
3. **同数不同量。** S-D 第 33–38 行把两个原说法分别反算。0.04% 对应 0.4 μm/mm，4 μm/mm 对应 0.4%。两次换算的结果看似都为 0.4，换到同一单位仍差十倍。保留 p82 的矛盾，量表读数未获。第 84 行的 px 留作像素计数，不能作为长度制的 SI 单位。第 100、101 行只算自由间隙，负值指几何干涉，不代表负游隙可实测。其余边界见 [S01-T](S01-T.md) 及 [S-D 复算](../../tools/recompute_d.py)。
4. **误差正负。** 本表统一用报告值减本次，S-B 辅表的显示差方向相反。按未截断数检验，展示保留 11 位有效数字。数值程序容差只防浮点尾数，显示半格只核舍入，两者都不能当成实测不确定度。S-D 报告列有初审者另算的对照项，未逐项印在正文。

## 复查实验报告

[文献表](../../research/images/F-27bb419bbcd6.csv)的五个 SHA-256 均与本次从 AiryLab 公开路径取回的 PDF 相同。[原有同栏表](../../research/science/F-e59a83a017fa.csv)的 25 行共 75 个 RMS、峰谷及斯特列尔比数值逐一吻合。较早的 C020 页上已用 nm，其余波前图读出 μm 后乘 1000。另重算 25 个指数估计与差值，未由 RMS 倒造测试数据。材料有转载限制，四份页眉标为私人。只作数值与定位核验，不附扫描、图像或附件，任何重绘及出版另核授权。

| 来源和样品 | 波前页，按 PDF 从 1 起 | 最佳焦点表与边界 |
|---|---|---|
| [T07-C020，150/1200](https://airylab.com/contenu/mesures/astro/rapport%202010-44001.pdf#page=4) | 4、6、9 | p12，跨度 910 μm。测量瞳 140 mm，型号中的 150 mm 不能代用。 |
| [T07-C021，80/600](https://airylab.com/contenu/mesures/astro/rapport%202014-20003.pdf#page=4) | 4、5、8、11 | p14，160 μm。保留原栏与最佳焦点两栏。 |
| [T07-C022，Esprit 150](https://airylab.com/contenu/mesures/astro/rapport%202012-03001.pdf#page=4) | 4、7、11、15–17 | p12，10 μm。第 2 节与第 3 节的校正镜条件有别。 |
| [T07-C023，TS 150/1000](https://airylab.com/contenu/mesures/astro/rapport%202016-40002-a.pdf#page=6) | 6、7、10、13 | p17，30 μm。第 7 页的红光明确标调整后，第 10、13 页没有这个限定。 |
| [T07-C039，TSA102](https://airylab.com/contenu/mesures/astro/rapport%202015-47001a.pdf#page=6) | 6、9、12 | 首页表内编号 2015-47001，页眉 2014-20001，保留两者。未混入前四台的三色跨度。 |

各台以自己的 635 nm 为零点，取 635、543、473 nm 三值的最大减最小。不能由三个波长得到连续谱的上下界。C023 p1 的 collimation 为否，p7 明列调整后，应并呈。两栏还跨处理模式，不能把红光三个数改写为三次独立机械操作。脚本中的“对准后WFE”沿用旧键用于找行，复核说明另列。C039 的红、绿波前图现均可读，支持 [REV-0124、0125](../independent/B-comparison.csv) 补齐 p88 并更新旧档的检索时态。

## 复算方法

在仓库根运行 `python -B tools/recompute_archive.py`。脚本按原 ID 和行序重建，不执行表内字符串。可用 `--reports 路径` 在本机另验五个同名文件 `C020.pdf` 至 `C023.pdf` 和 `C039.pdf` 的版本。无 PDF 时仍可比较读数表，程序不做 OCR。`--write` 只重建本目录的 BD-cells.csv。

- 直线投影全角 $2\arctan(w/(2f))$ 转为度，3.76 μm 像素近轴采样 $p/f$ 转为角秒。圆孔分辨角取 $\arcsin(k\lambda/D)$。几何离焦直径取 $|\Delta z|/N$。参见 [S-A](S-A.md) 的独立高精度结果。
- 倾斜取投影全宽 $36\tan(0.05^\circ)$ mm。实体半宽则用 $18\sin(0.05^\circ)$ mm。围绕中心合焦与一端合焦分开。负载用相对转轴的垂直力臂，静力矩 $mgr_\perp$ 与点质量转动惯量 $mr^2$ 分列。
- D 的 [23 项 SI 交叉表](../../research/science/F-f6e06073b67f.csv)同步核验。相似律、独立概率、逐面透过率、单位换算、名义附件距离和两种重量版本只在给定假设内成立。未用计算取代厂家澄清。

**English** · Recomputed or reread all 305 archived rows, including repeated references. All 17 affected display cells pass the tighter rounding test. Report conditions, instrument versions and publication rights still need separate decisions.
