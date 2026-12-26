# 七处二稿原文的独立初判

```yaml
task_id: seven-first
model: GPT-6
agent_client: Codex（客户端版本未核）
research_date: 2026-12-26
scope_and_level: 未评级试做，独立拆题与原件复核
web_access: true
pdf_access: 公开原件按页查阅，详见方法
image_or_ocr: 部分图示人工辨读，无 OCR 结论，无转载
code_execution: true
primary_sources_checked: 见独立表每行证据键、链接、章节和版次
unverified_sources: 实际物料单、生产批次、序号切换、原始试验、用户群调查及装机复验缺失
evidence_and_result_links:
  - review/independent/seven-first.csv
  - review/independent/seven-lock.md
limitations_and_conflicts: 同一模型不同任务，既往参与论坛、ED80、115 及 180 案独立查阅，未参与本批旧表裁决，无已知商业利益
checks: 七段与 S00 原文逐段核对，49 个唯一分项，43 个证据键的链接一致，独立复算
independent_review: 本记录是独立意见，不授予专业评级或编辑验收
```

## 锁定点

2026-12-26T14:42:24Z 以 UTC 记录 [初判表](seven-first.csv) 的原始字节摘要。该表按 UTF-8、无 BOM、LF 换行，37,539 字节。SHA-256 为 `a336770baf4d9422da3e5354ac8a7b1e730c338ed597374f0d37bac4f98c5182`。转存后的换行差异须先辨明。此后即使比对发现问题，也只另记补充意见。该时间由本机记录，摘要可验一致性，不能作第三方时间戳或外部签名。

仅以 `python -B tools/check_changes.py --packet gaps` 取得本轮七个定位及其前后项，再按定位核读 [S00 校订底稿的合行文本](../../research/science/F-bddb7fee13b6.csv) 与必要的上下段。第 60 页向前读到本节报价对象，以辨别商家、套餐及年份。七条原文与该 CSV 同 ID 的原文合行逐字相等。中性包 stdout 统一 LF 后的 SHA-256 为 `d54600bf410431e95bb724c0b42c6d419edd873eade0a79226545faf7db41c47`。合行底稿为 981,595 字节，SHA-256 为 `0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89`。后一个摘要只指本仓库的 CSV，不代替原始书稿文件的摘要。

|二稿定位|独立分项|数量|核查问题|
|---|---|---:|---|
|B2-P060-L005|S7-A1 至 A5|5|报价、片数边界及机械配件|
|B2-P080-L004|S7-B1 至 B9|9|镜片加工、装配、温差与检测|
|B2-P043-L002|S7-C1 至 C5|5|场外光源、鬼像和背景|
|B2-P077-L007|S7-D1 至 D9|9|Vine 的单支观察、版本与比较条件|
|B2-P083-L003|S7-E1 至 E7|7|独立事件、账目与样本推断|
|B2-P080-L010|S7-F1 至 F7|7|尺寸、光热变化与相对离焦|
|B2-P046-L003|S7-G1 至 G7|7|AT130EDT 推荐搭配、接口和例外|

## 方法及接触边界

- 承接者为 forum_review。已读仓库接手原则和协作指南。早先独立任务曾涉及 Cloudy Nights 2015 年另一帖、ED80、115 及天虎 180 等近邻资料，包括 0.8× 标称换算及同系列附件。了解相邻问题和研究流程，不声称对主题全无先验。本轮接触过来源目录中的底稿键和文件名。至此未为这七处打开原判断、改文、复核导读、缺口解释、PR 或 Issue，也未见本轮其他复核组结论。
- 初判表内证据键只在本批有效，按竖线顺序逐个对应公开链接。各行均给出查阅日期。未标固定版次的网页指当日可读版本。论坛发帖、网页回述、技术资料元数据及实物批次各有不同。现行商品页只能解释当前标称配置。Cloudy Nights 部分直连受限，采用公开网页工具可读的带楼层正文。只见摘要的论文按摘要使用。没有因技术说明相似就假设厂家实用相同材料或工艺。
- 用公开网页和 PDF 核原件，必要时直接读取公开 HTML 与其中的产品说明。V2 页简略可见文字会截断，兼容性要核公开 HTML 中的产品描述、问答和规格。对照了 Astro-Tech 3.2 英寸手册第 1–2 页、V2 技术单第 1–2 页、V3 技术单第 1 页的页面图示，亦核 Yoder 第 6 页、Daiker 第 4 页。其余引文按各行所列正文、摘要或页码核查。未存档或再发布厂商图片与全文。
- 本次直接读取的 [EDT 手册](https://astronomics.com/cdn/shop/files/AT_EDT_3.2_focuser_manual.pdf?v=921945118189505853)、[V2 技术单](https://astronomics.com/cdn/shop/files/AT80EDT_AT115EDT_AT130EDT_reducer_field_flattener.pdf?v=14592647586041374208) 与 [V3 技术单](https://astronomics.com/cdn/shop/files/AT115EDT_AT130EDT_AT130EDX_V3_reducer_field_flattener_sheet.pdf?v=6826584430077110802) 的 SHA-256 依次为 `e2713af855e593e8155c60deb0cb40780eba6ed0782f30e807d97d3bba3bfc1f`、`a7e40ad1095d10384355b51ae2925205e2b623d8ecff5252cb0ef9234056b08c` 和 `33d3d125ed52a11e988303bb43a5582115191ee0b8444d4b8e5829b2b0cc18db`。
- 用本轮独立的内存脚本按分数核概率，用几何关系、单位换算和线性近似复算口径、光锥、倍率、间隙和收缩。逐项给出公式或可追溯位置。校验七处覆盖、唯一分项、列完整性和证据键与链接的对应。算例只验证给定模型，均未代替光线追迹、测量、成本审计或用户调查。
