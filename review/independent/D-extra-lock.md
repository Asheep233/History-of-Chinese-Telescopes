# S-D 追加复核 · 54 个定位

**锁定时间为 2026-12-26 12:19:29 UTC**。本轮先核第二稿派发文字、相邻段落和可取回的外部资料，执行独立验算，再记录 [83 条分项判断](D-extra.csv) 的文件指纹。此时尚未打开 S-D 历史命题表。随后对读另存，原审和两次独立结果均保持原样。

## 范围与独立性

本轮只回答新增 54 个位置的陈述、物理解释与支持证据能否对应。先前已完成 [91 个位置的盲审](D-lock.md) 并看过相关问题单，还参与了 [S01-T 独立核算](T-review.md)，因此**本轮是追加复核，不能声称全盲**。重复出现的器材、温度算例、原文邻段和旧有异议可能影响关注点。与上一轮位置无交集，不能由此推断内容完全独立，也不能按问题单数代替科学命题数。

- 原文和第二稿定位索引逐字核对 54/54。按厂方标称、历史版本、几何计算、实测推论和证据缺口分别拆分。P4 有 68 项，P2 有 5 项，P3 有 3 项，PX 有 7 项。P4 可能只支持原始图说、条件式或标题归属，不能计作整段或整机通过。
- 编号为 DX 加定位和两位项次。复算号 DX-01 等对应 [独立计算程序](../../tools/recompute_d_extra.py) 中的 24 组输出，数字是本次派发表从 1 起计的顺序。运行 `python tools/recompute_d_extra.py`，结果单位、场景和边界见 CSV。等式检查限相同输入，浮点一致性检查和舍入显示均不代表仪器精度。
- 第二稿只见转录和必要上下文。跨页连读了第 79 至 80 页、第 98 至 99 页等，重核附表表头。未重获的照片、海报、论坛附件、报表和实测保留待核。无主编指派，不发布 Issue，不计正式评分、编辑验收、写回或修订回归。

## 文件指纹

| 对象 | SHA-256 |
| --- | --- |
| 追加判断 [D-extra.csv](D-extra.csv) | `0b49e32cce037828c2ce05498281a254dd5375ce4983e8f557fc6dcb3583b90f` |
| 复算 [recompute_d_extra.py](../../tools/recompute_d_extra.py) | `a2dd84e02fa3198a3fbf3c6ac30aa2e9ae49fa270165b2eee7e5744995387ec7` |
| 本地中性派发表 Dplus.csv | `0ed28a4a94c50cf7e648f02b0aa84eef796532fd2b46899e625e326fd9c14994` |
| [第二稿索引 F-bddb7fee13b6](../../research/science/F-bddb7fee13b6.csv) | `0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89` |
| 先前锁定的 [D-blind.csv](D-blind.csv) | `89cedace01101988912a7ab39888ddb45c5437fbb725980cea885820c7d7e3de` |

## 来源键与核查边界

全部查阅日期为 2026-12-26。E1 指表内给出的基本关系或反例。XT 指上列 S01-T 试算，仅作条件示例。A185、AIR、WO181、SR314、SCH06、SCH22、AT、AT2、FT、ML 沿用 [前次来源键](D-lock.md)。其中 AIR 重开第 1、5、6、7、10、13 页并核对第 1、7 页图面，SHA-256 与上轮相同。WO181、SR314 和 AT 再读产品正文，AT2 旧问答本轮未重新定位。以下键限定到所记的具体页面与资料等级。

| 来源 | 支持范围及限制 |
| --- | --- |
| [X61](https://gb.sharpstar-optics.com/Products_1/54.html)、[X61R](https://gb.sharpstar-optics.com/Products_1/55.html)、[X61F](https://gb.sharpstar-optics.com/Products_1/56.html) | E3，61EDPH III 主镜、专用减焦和平场附件正文 |
| [XFRA](https://www.sharpstar-optics.com/Products_1/FRA400C.html)、[XFRAR](https://www.sharpstar-optics.com/Products_1/FRA400C_Reducer.html) | E3，FRA400C 主镜规格及专用减焦镜说明 |
| [XAPQ](https://de.scribd.com/document/86874349/Jurgen-Pudenz-Zeiss-APQ) | EX，Pudenz 文章德文转载，按 Klimakammer 和 Mai 1989 检索，原刊版面未核 |
| [XEQ](https://www.scopeviews.co.uk/SW120ED.htm)、[XEV](https://www.scopeviews.co.uk/SW120EDEvostar.htm) | E5，Roger Vine 的 Equinox 与 Evostar 两篇，分别核冷却和星测，M42 对应前者 |
| [XTOM](https://www.cloudynights.com/documents/ed80f.pdf#page=6) | E5，Tom Trusock，2004 年 2 月，ED80，PDF 第 6 页掉漆与 Company 7 段 |
| [X155](https://bbs.imufu.cn/thread-798939-1-1.html) | E3，天虎 2020-09-18 13:35 首帖，13:39 编辑，整机与附件 |
| [XAM](https://www.cloudynights.com/forums/topic/997420-stellarvue-ownersany-hard-data-in-green/?comment=14636524&do=findComment) | EX，amoy 转述，检索结果可定位序列及两色，原始测量未核 |
| [X185](https://www.cloudynights.com/forums/topic/954640-askar-185mm-apo-refractor-5-startests-and-ronchi-test/) | EX，denis0007dl 主题可读部分文字，检索页可见在途及条件质疑，附件与所有楼层未核 |
| [XIT](https://www.binomania.it/en/askar-185-review/) | E5，Piergiovanni Salimbeni，Askar 185 APO 星测与 Ronchi 段 |
| [XPRO](https://skyroveroptics.com/blogs/blog/coming-soon-sky-rover-180apo-pro-astronomical-telescope)、[XPROCN](https://bbs.imufu.cn/thread-819824-1-1.html) | E3，天虎 180 APO PRO 英文官网 2023-12-15、中文首帖 2023-11-09，分别核文，不能据后文定最早投产时间 |
| [XCFF](https://cfftelescopes.eu/product/refractor-180-185-mm) | E3，厂方 180 和 185 mm 两款的规格与油隔说明 |
| [XM45](https://istarshooter.com/zh/gallery/34635) | E5，巡星客作品 34635，拍摄说明、设备信息与 31 张列表，不能恢复已裁画面 |
| [XSAW](http://www.sky-rover.com/showproject.asp?ProdNum=355) | E3，现行货号 98699 的 180SAW。下列图片指纹锁定本次版本，文件路径日期不能用作历史预告发布日期 |
| [XFSQ](https://www.scopeviews.co.uk/TakFSQ-85.htm) | E5，Vine 对 FSQ-85 的附件参数与目视星团描述 |
| [X781](http://www.sky-rover.com/showimg.asp?hqId=781)、[X782](http://www.sky-rover.com/showimg.asp?hqId=782) | E5，天虎转载蠕洞及 BG4AHZ 图说，未重算原图星点 |
| [XQHY](https://www.manualsdir.com/manuals/627678/qhyccd-qhy8l.html?page=20) | 手册镜像，第 20 页 QHY8L 第六章，原站版本待核 |
| [X70](https://bbs.imufu.cn/thread-296790-1-1.html) | E3，2014-07-26 至 27 天虎就 70SA 垂直度、法兰测试和补装的厂方说法 |
| [XZWO](https://bbs.imufu.cn/thread-379932-1-1.html) | E5，2016-08-04 振旺天荒坪首帖，另查当天返修答复及次日感谢。只证发言 |
| [XFT](https://www.starlightinstruments.com/faqs/) | E3，厂方 FAQ 的 Crayford 与齿条机构说明 |
| [X6D](https://bbs.imufu.cn/thread-781177-1-1.html) | E5，2019-03-17 首帖、器材补充及 18 日成都巽风回复，未见换机结果 |

XSAW [原图一](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092752855285.jpg) SHA-256 为 `38c47791852886c524b4681eedbf3f941fc24ff500c5479bc2b730ebcd348b1e`，已核参数、拆后组目视、环形提手及接口图。[原图二](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092756075607.jpg) SHA-256 为 `a4e0c30323e302f69b6e894ace69541cc1c90ce0f366d05a884d3e11a10e473f`，只浏览安装说明概况。两图路径标识 20261217，均不回填为 7 月预告。未复制网页图像入库。

## 声明

```yaml
task_id: "S-D / 54 additional locators"
model: "GPT-6"
agent_client: "Codex desktop / version unknown"
research_date: "2026-12-26"
scope_and_level: "unrated pilot / supplementary independent calculations"
web_access: "public, partial"
pdf_access: "public PDF originals and text mirrors, as listed"
image_or_ocr: "rendered AiryLab pages and current vendor graphics, no draft figures"
code_execution: "Python 3.14.9 stdlib, bundled Python 3.12 for source viewing"
primary_sources_checked: "source keys above and D-lock.md"
unverified_sources: "historical posters, selected forum originals, experimental records"
evidence_and_result_links: ["D-extra.csv", "../../tools/recompute_d_extra.py"]
limitations_and_conflicts: ["prior issue comparison", "same platform", "no editor appointment", "no known commercial interests"]
checks: "54 matched independent locations, 83 unique IDs, 24 calculation groups"
independent_review: "unrated reviewer mechanics_review, specialist sign-off pending"
```
