# 72 处交集，先核哪四处？

[逐项判据与反例](cross-tests.csv) · [原交叉表](cross-review.csv) · [初次保留的 20 处](cross-addendum.md) · [P1 选择](priority-options.md) · [导出程序](../../tools/check_cross_decisions.py)

**BASE-06　2026-12-27。** 专业审读的准备材料。暂缺 [S-C 分派与交付处置](../S-C.md)，旧意见没有覆盖后来拟的句子。以下四处另有八个问题在逐段复核后仍保留。先核能改变意见的材料，勿因一项已有出处就合并放行整段。

|二稿定位|仍保留的问题|分开处理的理由|
|---|---|---|
|[80.4](second-pass.md#b2-p080-l004)|0019、0021|直径差幅度的数值可复现，径向间隙还要交代同心与接触条件。防止搬运后错位没有要求镜片在所有温度下零间隙。见[首触计算](../calculations/cross-focus.md)。|
|[81.1](second-pass.md#b2-p081-l001)|0027、0085、0087、0088|重装与热适应、退罩动作与冷却效果、钢座与接触压力、旧值与旧版文件分别核。下节只补最后一项的数值条件。|
|[82.3](second-pass.md#b2-p082-l003)|0036|调焦座与通光限制一起改变，照明差的来源未隔离。补看 [OBS-009](cross-notes.csv) 仍不能取代相同光阑下的前后测量。|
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

温降相同，后两行单边结果仍相差 0.60 μm。两行是对照算例，未另给铝的分档系数或实镜温度。建议保留二稿试读的 13.05 μm 并明说采用宽温区平均值。最后一行与 2023 年旧值算例碰巧相等，不能据数字相等判定引用版本。

另查 [24-01 旧网址的 2024 年存档索引](https://archive.org/wayback/available?url=oharacorp.com/wp-content/uploads/datasheets/esfpl53.pdf&timestamp=20241101)返回[五月记录](https://web.archive.org/web/20240526100816/https://oharacorp.com/wp-content/uploads/datasheets/esfpl53.pdf)，本次未取回该快照字节。旧网址直读 404。2024 年 [OHARA 更新说明](https://www.ohara-inc.co.jp/en/news/2024/0219/13653/)所列着色、透过率等项目没有补出该版的膨胀系数。保留旧页待核。

## 两个可以推翻过强判断的算例

- **83.3**　假设三片的边际合格率均为 $p$。至少一片失败的概率至多为 $3(1-p)$，三片都合格的概率上界为 $p$。当三种失败互斥或完全重合，分别达到本例的下界和上界。$p=0.9$ 时为 0.7 到 0.9，$p=0.7$ 时为 0.1 到 0.7。在独立假设下按乘积算出 0.729 与 0.343。没有工厂统计，不能从这些假设反推实际合格率。
- **107.10**　假设原星像不变、光子到达率不变，且拖线匀速、方向固定。沿该方向的位置相当于原坐标加上独立均匀偏移。令轨迹长为 $L$，偏移在 $[-L/2,L/2]$ 上的方差为 $L^2/12$。曝光加倍，这一项变成四倍。总方差还含原星像的方差，不能据此宣称半高宽也按固定倍数变化。与[同帧穿焦的反例](../calculations/focus-map.md)合读。

## 交给各组复核

```sh
python -B -X utf8 tools/check_cross_decisions.py
python -B -X utf8 tools/check_cross_decisions.py --out ../cross-reading
python -B -X utf8 tools/check_cross_decisions.py --check-copy ../cross-reading/review.csv
```

第二条新建仓库外目录。`index.html` 可离线查每段的原文、试读、联读、命题依据和复算项。`review.csv` 每行有定位和审读内容摘要。可按组另存副本，在“审读组与范围”至“S-C处置依据”七栏填写可核实的内容，未查到的留空。请勿在公开件中填写私人联系方式。第三条容许重排，逐项查其余栏是否仍能对上本版 72 条，报告有输入的行数。它无法核实内容、身份或授权，也不把填写视为批准。摘要覆盖展示的文字与判据，外部网页和 PDF 字节另核。

可另传 `--ohara 路径` 验证所读合集的 SHA-256，`5a2eb0ab029ce46399cfb577e66b541100356cda60c802dad6c5eb09dde8c213`。表格按图面读数。未转载外部图表，未评级，无已知厂商利益关系。

**English** · The offline review copy traces 72 intersections to 112 calculations and 248 claims. Eight of 58 issue decisions retain objections at four locations. Review fields are blank. Numeric examples distinguish temperature intervals, shared failure modes and motion during exposure. No editorial decision or S-C outcome is inferred.
