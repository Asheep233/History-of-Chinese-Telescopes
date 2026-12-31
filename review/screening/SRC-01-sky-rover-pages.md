# 天虎旧站的产品列表和星点图库从哪里查

[SRC-01 认领](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/issues/35#issuecomment-8179617129) · [18 处逐项表](SRC-01-sky-rover-pages.csv) · [附录 10 原表映射](bibliography.csv) · [离线核对](../../tools/check_src01_sky_rover_pages.py)

2026-12-29 UTC，未评级整理，待他人复核及总编裁定。页.段按二稿 S00，如 61.4 对应 B2-P061-L004。表内「对读定位」列的是可查这项说法的正文和附表，未断言作者逐句作了这些引注。空白表示只核到书目。

**两个读者会遇到的障碍。** [第 150 页](../../originals/draft-2.pdf#page=150)写「天虎中文官网」，实际指向分类已乱码的旧列表。宜给出题名线索并限于索引所见。[第 112 页](../../originals/draft-2.pdf#page=112)原称图库大图未重获。仓库已核过发布图，这里把书中的聚合页、图库和图像记录接起来，便于逐张分辨。

## 旧标题与公司介绍分开引

- **150.3 · T02/C/C-N44**　[旧产品列表](https://www.sky-rover.cn/projectlist.asp?LarCode=%EF%BF%BD%CB%B6%EF%BF%BD-%CB%AB%CD%B2%EF%BF%BD%EF%BF%BD%D4%B6%EF%BF%BD%EF%BF%BD&MidCode=%EF%BF%BD%EF%BF%BD%EF%BF%BD%EF%BF%BD%CF%B5%EF%BF%BD%EF%BF%BD)的同址索引中，页题含昆明裕众光学有限公司，版权行署云南天虎光学科技有限公司，导航中的分类名乱码。建议书目标作「天虎旧产品列表（题含昆明裕众，索引未见署期）」。61.4 采用 #82 的合写稿，以下仅作 CAND-P061-L004 的来源说明，不再另加正文段落：「一处旧产品列表的检索记录中，标题仍有昆明裕众，页脚署云南天虎」。仅作两个名称在此处并见的线索，不推及现站、其他列表、登记变更或权属。
- **149.28 · T02/C/C-N37 · 全书 82**　[公司介绍](https://www.sky-rover.cn/shownew1.asp?id=758)首段有成立年份、品牌和五个系列。建议补具体题名。61.4、65.5 及 124.17（T02-16）可据厂家自述写到 2017 年，8 月 10 日须另列依据。该年也不等于网页署期。

从 PDF 注释原串取 `LarCode` 和 `MidCode` 的值，分别只做一次百分号解码，得到 27 和 20 字节。严格按 UTF-8 解读均能通过，各含六个 U+FFFD，原串中对应十二处 `%EF%BF%BD`。**六份原表的七处网址已含相同字串**，与各自公开表及二稿链接逐字相同。可排除本次 PDF 转写新增这些替换字符。无法由此确定损失环节、原字符数或正确分类，不尝试猜填。也没有证据把 TLS 失败归因于查询串。

|[目录](../../research/catalog.csv)中的文件及公开表|行号含表头|键|
|---|---|---|
|[F-9975883fea32](../../research/editorial/F-9975883fea32.csv)|278、964|C/C-N44、T02/C/C-N44|
|[F-c5e2efb84542](../../research/editorial/F-c5e2efb84542.csv)|43|C-N44|
|[F-79ac4efbab8b](../../research/industry/F-79ac4efbab8b.csv)|9|C/C-N44|
|[F-508f301739e5](../../research/topics/F-508f301739e5.csv)|45|C-N44|
|[F-1ad82b19b64f](../../research/industry/F-1ad82b19b64f.csv)|40|T02 的 C/C-N44|
|[F-0726bd9a1944](../../research/topics/F-0726bd9a1944.csv)|45|C-N44|

前四份原件在 `originals/research/`，后两份在 `originals/handover/`，文件名均为表中编号加 `.csv`。各以目录的原件 SHA-256 核对。七次记录沿用同址，只计一条线索。

## 聚合页有两个入口，四幅大图分属两位作者

155.28 的 [B/R36](https://www.sky-rover.com/shownew.asp?hqId=783) 署 2014-07-31。各图的首发日和摄制日不能照搬聚合页的署期。核对仓库所列 [HTTP 聚合页](http://www.sky-rover.com/shownew.asp?hqId=783)，两个标题链接依次指向下列两页。表中大图栏按网页链接顺序，和[既有 J1 至 J4 定位及文件摘要](../independent/catalog-lock.md#L118-L121)逐个对读。

|书目及图注|HTTP 图库|大图顺序|与 112.4–5 的关系|
|---|---|---|---|
|158.17 · [B/N24](https://www.sky-rover.com/showimg.asp?hqId=781) 蠕洞|[781](http://www.sky-rover.com/showimg.asp?hqId=781)|J1|佳能 6D，图注称未裁全幅、ISO400、5 分钟|
|158.18 · [B/N25](https://www.sky-rover.com/showimg.asp?hqId=782) BG4AHZ|[782](http://www.sky-rover.com/showimg.asp?hqId=782)|J2、J3、J4|QHY8L，M8 与 M20 合计 2 小时，IC 5146 合计 3 小时，另有一幅彗星照|

- 146.1、158.8、158.18、161.1 的题名并不全同，实链均为 782。782 的前两幅星云照均标明单张时长与张数，不能把曝光数移给彗星。J1 对应 `IMG_3126_CANON%206D_70SA_20140729.jpg`，J2 至 J4 依次为 `m20m8.jpg`、`IC5146.jpg`、`2014e2.jpg`。两页均以 `_m.jpg` 缩图链接同名去掉 `_m` 的大图，J1 的路径空格按 `%20` 比对。未靠文件名定拍摄日。
- 沿用[既核结果](../independent/catalog-result.md#L87)、[CAM-002、CAM-003](science-extra.csv)、[HI-021 等联读关系](../decisions/conflicts.csv)及[四幅发布图的区别](../../research/cases/L07-fields.md)。112.5 涉及 J1 至 J3，建议更新为「已查到图库链接的三幅 JPEG 大图，未核原始曝光文件和完整处理记录。」原生像元、发布尺寸与实际读出方式仍须分开。本次逐图核到的是大图链接。781 的 J1（蠕洞）与 782 的 J2、J3、J4（BG4AHZ）均沿用既有文件记录，四幅均未重新下载。J4 为彗星照，不计入 112.5 的三幅。未重测采样，图库链接和文件摘要均不能证明获准转载。
- 155.29 的 [B/R79](https://www.sky-rover.com/shownew.asp?hqId=787)（全书 141）与[另存网址](http://www.sky-rover.com/shownew.asp?hqId=787)同见 2015-02-03 转载及两台机身。107.5（REV-0072）、117.4（REV-0101）和 140.5（HI-038）沿用[已有复核](../independent/pass2-first.csv#L52-L83)。区分 2014 年的 6D 图、2015 年转载的调节个案，后者不能推出全批状态。
- 157.9 的 [B/N19](https://www.sky-rover.com/shownew.asp?hqId=777) 与 159.8 的 [B/N45](https://www.sky-rover.cn/shownew.asp?hqId=777) 分属 .com 和 .cn，索引同题同日，同谈 1.25 英寸专用天顶。只核到 .com 的[早期 HTTP 页](http://www.sky-rover.com/shownew.asp?hqId=777)四幅正文图地址与 [HQ777-1 至 4](../../research/cases/L07-guides.csv#L6-L9)相合。首图路径含 20150715，晚于页面署期 2014-06-13，见[既有图版说明](../../research/cases/L07-guides.md)。无当年快照，不能判两域图片相同或确定修订日。无对应换件段落的明确定位，保留两条书目互见。

## 企业公告能证明哪一天

|书目|可查内容|缺口及建议|
|---|---|---|
|150.12、150.22、153.26、156.6 · [全书 40](https://www.sky-rover.com/shownew.asp?hqId=793)|[产品系列调整说明](http://www.sky-rover.com/shownew.asp?hqId=793)称新厂区当年投产，公告署 2016-06-22，列四种称呼|31.3（CAND-P031-L003）、124.16（T02-15）分列年与公告日。111.10–112.1、112.10 可查当时的分级，不能将此说明扩大到所有摄影镜。114.11 的 70SA II 另引公告。四条书目可互见，只计一份说明。|
|151.11、151.12 · [T02/S10](https://www.sky-rover.com/shownew.asp?hqId=803)、[T02/S11](https://www.sky-rover.com/shownew.asp?hqId=807)|2018-01-15 微博同步发布计划，04-19 称已在五华办公，展品待布置|65.6（CAND-P065-L006）、124.18（T02-17）按公告日期标注。计划执行情况、具体搬入日期、工厂迁址要另核。|
|143.7 · [E/30、原/30](https://www.sky-rover.com/shownew.asp?hqId=821)|2024-05-27 云南天虎署名，预告关闭牧夫的天虎版块|65.6、125.11（T02-21）只列通知日。无法据此定实际下线日。[T02-21 底表](../../research/editorial/F-101426e4f440.csv#L154)原引 C/C-N11（书目 149.26 为 T02/C/C-N11）。此处 .com 只作同号对照，原址分别保留。|

## 取证边界与复查

- 只核二稿附录 10 的天虎 shownew、shownew1、showimg、projectlist，剔除 [#51](https://github.com/Keith-JIANG-SUSTech/History-of-Chinese-Telescopes/pull/51) 已查的 149.26、150.8。18 处对应 12 个不同 HTTPS 地址。08:35:19–31 UTC 用 Python 标准校验请求原址，均在 TLS 阶段遇自签名证书错误 18。无 HTTP 结果，跳转、登录要求、当前内容及长期可达性均待核，不据此判死链。
- 另按检索结果核对完整地址，保留协议、域名、路径和查询串。12 址均有同址索引文字，用页题、署期和特征词比对，抓取时间各异。索引不能代替实时响应或历史快照。只见索引的六址在表中留空「另核旧址」等栏。
- 另从[既有定位](../independent/catalog-lock.md#L61)取六个明文 HTTP 网址，08:39:34–43 UTC 均返回 200，无跳转。以 GB18030 解读标题及正文，表内时间为首次请求起点，字节数与 SHA-256 属此次响应体。08:43:43–47 复查 782、781、783 的链接层级，前两页摘要不变，783 仍为 8139 字节，摘要变为 `bcf94ddcae9c65b0c0a215b8a6ed32cab335bf08bf0d878256135147ca4c6499`。793 的 8871 字节也与[旧记录 SR16h](attribution-sources.csv#L17)等长而摘要不同。含计数等动态字段，仅凭摘要变化无法判定正文变化或原因。HTTP 不能证明来源真实性，也不宜直接替换书稿 HTTPS 链接。
- 这些记录不含站外网页存档。若有可信时期快照、可验证的原始分类参数、原始曝光记录或证书恢复后可读的页面，再查相应差异。其余保留原地址、题名、日期、页段及检索层次，停止追查。
- `python tools/check_src01_sky_rover_pages.py` 核书目、目录原表、定位及旧址交叉关系。加 `--pdf` 查二稿文字覆盖与 18 个链接注释。程序不联网，不能验证历史 HTTP 响应、索引内容、图像或编辑判断。
