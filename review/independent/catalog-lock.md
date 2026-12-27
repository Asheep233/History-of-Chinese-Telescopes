# 天虎目录与摄影镜版本独立核对，第一阶段锁定

锁定时刻 2026-12-26 14:51:37 UTC。检索日期为 2026-12-26。表内日期沿用各站页面显示，未作时区平移。首次发帖、末次编辑、规格版次、计划发售、用户自述到货与本次检索分别记录。

## 任务声明

| 字段 | 记录 |
| --- | --- |
| task_id | 天虎目录原证核对，K001–K161 |
| model | GPT-6 |
| agent_client | Codex Desktop 子 Agent，客户端具体构建号未核 |
| research_date | 2026-12-26 |
| scope_and_level | 第二稿第110–118页及第135–140页与天虎有关的型号、结构、时序、用途和量值。未评级协作试做，无主编授权，不占正式验收席位 |
| web_access | 可检索互联网及读取公开网页。部分海外论坛只能读原站检索摘录，部分牧夫图片仅见题名 |
| pdf_access | 本项用中性S00原文与网站资料。未以PDF视觉复核替代正文定位，亦未核图108海报源文件 |
| image_or_ocr | 直接阅厂图局部，按原始像素纵坐标标识，JPEG大小与EXIF由Pillow读取。未用OCR填充不可辨字 |
| code_execution | Python标准库核名录、计数、尺寸和哈希。Pillow用于可选的公开厂图联网复验 |
| primary_sources_checked | 2010目录与回帖、2016系列公告、跨年发售帖、中英文产品页、厂家图库、通知、玩家原发记录。见下方键表 |
| unverified_sources | 旧厂站ED正文、2010补图原图、II和V3论坛参数大图、7月180SAW海报原档、原始拍摄文件、销售与检验原始记录 |
| evidence_and_result_links | [第一阶段CSV](catalog-input.csv) · [独立脚本](../../tools/verify_catalog.py) |
| limitations_and_conflicts | 此前参与S-D独立复核及热漂移复核，已见部分问题单、厂页及180SAW资料，不宣称全盲。没有硬件、用户订单或供应协议。未联系厂商及发帖人 |
| checks | 2010逐行和2022差集、四组系列对应、机械基准、价格与重量拆分、采样、焦距和画幅几何。CSV按证据事件组织，一行可涉及多个定位 |
| independent_review | 先封存本次独立判断，再打开已有史实研究和裁定文件对读。后续异议另记，须由编辑与合适的独立复核人裁定。本记录不作正式通过 |

## 固定输入和复核办法

| 文件 | SHA-256 原始字节 |
| --- | --- |
| F-bddb7fee13b6.csv | 0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89 |
| catalog-input.csv | 9c5f1b830f7c70d6c55dc9c6b6a4e58746aba3609804c78844af204efb49f9ee |
| verify_catalog.py | cd86635f2bb03c4d98c8f2ec77b58b01812626efe8217e09fd9b55a2763feaf3 |

1. 从 [S00](../../research/science/F-bddb7fee13b6.csv) 提取页码在指定范围的209个中性定位。优先检索原首帖、后续回帖、厂页正文、规格图与接驳图，锁定前未打开本轮对读对象。2010按原文小标题逐项登记，ED按口径、焦比和镜管配置拆行。附件计目录列项，目镜系列内各焦距未展开。2022套装与单列价分开。
2. 正文和附录两列只表示相关定位，空白可表示该表未见对应项。图中主张、同一段里的多个版本与帖子证据可以分列，不能用161行或问题单充当全部科学命题数。核对意见指向相应主张，未涉及的句子不因此获得认可。产品表未明示穷尽时，缺项为可补选例，不直接判错。
3. 口径、焦距、行程、像圈及肩位均为毫米，焦比栏为分母，重量为千克。净重和含件重按指定来源拆录，未能拆分的量保留在说明。表中价格列只放人民币，含外币和多价政策的其余数字见说明。焦距按标称、用户转述或推算区分。空值代表无对应记录或本次未厘清，不按零计算。
4. 在仓库根运行 `python tools/verify_catalog.py` 可离线检查锁定字节、定位、目录逐项映射、报价差集与算术。另加 `--images` 可用已安装 Pillow 的解释器联网只读核对下方25个公开厂站文件。图件变更应另留版本，不回改本次锁。脚本不对时序、物料、品牌或用户发言真伪自动裁定。
5. 近轴采样为每弧度角秒数乘像元毫米数再除以焦距，默认原生1×1且未缩放。角点像高按传感器半对角。标称焦比有舍入，焦距推算不作实测。尺寸图按相应机械端面读数，未将调焦行程、螺纹露长或像圈直径拼充工作距离。

## 证据键

以下键仅用于本次独立复核。F后接牧夫主题号，默认首屏，尾缀b指第二页。N和G分别指天虎资讯及图库，P为中文产品号，E加数字为对应英文页的本次索引。定位细节见CSV末列。论坛签名可追改，厂家性能描述、用户体验、回忆及转载区分使用。

### 厂商账号和玩家发言

[F134782](https://bbs.imufu.cn/thread-134782-1-1.html) · [F134782b](https://bbs.imufu.cn/thread-134782-2-1.html) · [F153881](https://bbs.imufu.cn/thread-153881-1-1.html) · [F185419](https://bbs.imufu.cn/thread-185419-1-1.html) · [F190156](https://bbs.imufu.cn/thread-190156-1-1.html) · [F280951](https://bbs.imufu.cn/thread-280951-1-1.html) · [F296790](https://bbs.imufu.cn/thread-296790-1-1.html)

[F300576](https://bbs.imufu.cn/thread-300576-1-1.html) · [F364265](https://bbs.imufu.cn/thread-364265-1-1.html) · [F364986](https://bbs.imufu.cn/thread-364986-1-1.html) · [F368894](https://bbs.imufu.cn/thread-368894-1-1.html) · [F369582](https://bbs.imufu.cn/thread-369582-1-1.html) · [F378466](https://bbs.imufu.cn/thread-378466-1-1.html) · [F379932](https://bbs.imufu.cn/thread-379932-1-1.html)

[F382222](https://bbs.imufu.cn/thread-382222-1-1.html) · [F410999](https://bbs.imufu.cn/thread-410999-1-1.html) · [F416508](https://bbs.imufu.cn/thread-416508-1-1.html) · [F698873](https://bbs.imufu.cn/thread-698873-1-1.html) · [F765380](https://bbs.imufu.cn/thread-765380-1-1.html) · [F765736](https://bbs.imufu.cn/thread-765736-1-1.html) · [F781177](https://bbs.imufu.cn/thread-781177-1-1.html)

[F782213](https://bbs.imufu.cn/thread-782213-1-1.html) · [F784669](https://bbs.imufu.cn/thread-784669-1-1.html) · [F785259](https://bbs.imufu.cn/thread-785259-1-1.html) · [F798939](https://bbs.imufu.cn/thread-798939-1-1.html) · [F800699](https://bbs.imufu.cn/thread-800699-1-1.html) · [F801501](https://bbs.imufu.cn/thread-801501-1-1.html) · [F804323](https://bbs.imufu.cn/thread-804323-1-1.html)

[F804515](https://bbs.imufu.cn/thread-804515-1-1.html) · [F804630](https://bbs.imufu.cn/thread-804630-1-1.html) · [F809198](https://bbs.imufu.cn/thread-809198-1-1.html) · [F810848](https://bbs.imufu.cn/thread-810848-1-1.html) · [F814183](https://bbs.imufu.cn/thread-814183-1-1.html) · [F815103](https://bbs.imufu.cn/thread-815103-1-1.html) · [F817126](https://bbs.imufu.cn/thread-817126-1-1.html)

[F818014](https://bbs.imufu.cn/thread-818014-1-1.html) · [F818052](https://bbs.imufu.cn/thread-818052-1-1.html) · [F818109](https://bbs.imufu.cn/thread-818109-1-1.html) · [F818110](https://bbs.imufu.cn/thread-818110-1-1.html) · [F819203](https://bbs.imufu.cn/thread-819203-1-1.html) · [F819760](https://bbs.imufu.cn/thread-819760-1-1.html) · [F819824](https://bbs.imufu.cn/thread-819824-1-1.html)

[F819834](https://bbs.imufu.cn/thread-819834-1-1.html) · [F820562](https://bbs.imufu.cn/thread-820562-1-1.html) · [F820637](https://bbs.imufu.cn/thread-820637-1-1.html) · [F820638](https://bbs.imufu.cn/thread-820638-1-1.html)

### 天虎官方中文站

[G781](http://www.sky-rover.com/showimg.asp?hqId=781) · [G782](http://www.sky-rover.com/showimg.asp?hqId=782) · [N777](http://www.sky-rover.com/shownew.asp?hqId=777) · [N778](http://www.sky-rover.com/shownew.asp?hqId=778) · [N783](http://www.sky-rover.com/shownew.asp?hqId=783) · [N787](http://www.sky-rover.com/shownew.asp?hqId=787) · [N793](http://www.sky-rover.com/shownew.asp?hqId=793)

[N816](http://www.sky-rover.com/shownew.asp?hqId=816) · [N819](http://www.sky-rover.com/shownew.asp?hqId=819)

[P143](http://www.sky-rover.com/showproject.asp?ProdNum=143) · [P227](http://www.sky-rover.com/showproject.asp?ProdNum=227) · [P299](http://www.sky-rover.com/showproject.asp?ProdNum=299) · [P311](http://www.sky-rover.com/showproject.asp?ProdNum=311) · [P312](http://www.sky-rover.com/showproject.asp?ProdNum=312) · [P313](http://www.sky-rover.com/showproject.asp?ProdNum=313) · [P314](http://www.sky-rover.com/showproject.asp?ProdNum=314)

[P315](http://www.sky-rover.com/showproject.asp?ProdNum=315) · [P318](http://www.sky-rover.com/showproject.asp?ProdNum=318) · [P319](http://www.sky-rover.com/showproject.asp?ProdNum=319) · [P320](http://www.sky-rover.com/showproject.asp?ProdNum=320) · [P323](http://www.sky-rover.com/showproject.asp?ProdNum=323) · [P328](http://www.sky-rover.com/showproject.asp?ProdNum=328) · [P329](http://www.sky-rover.com/showproject.asp?ProdNum=329)

[P330](http://www.sky-rover.com/showproject.asp?ProdNum=330) · [P331](http://www.sky-rover.com/showproject.asp?ProdNum=331) · [P332](http://www.sky-rover.com/showproject.asp?ProdNum=332) · [P333](http://www.sky-rover.com/showproject.asp?ProdNum=333) · [P334](http://www.sky-rover.com/showproject.asp?ProdNum=334) · [P335](http://www.sky-rover.com/showproject.asp?ProdNum=335) · [P337](http://www.sky-rover.com/showproject.asp?ProdNum=337)

[P338](http://www.sky-rover.com/showproject.asp?ProdNum=338) · [P340](http://www.sky-rover.com/showproject.asp?ProdNum=340) · [P341](http://www.sky-rover.com/showproject.asp?ProdNum=341) · [P342](http://www.sky-rover.com/showproject.asp?ProdNum=342) · [P343](http://www.sky-rover.com/showproject.asp?ProdNum=343) · [P352](http://www.sky-rover.com/showproject.asp?ProdNum=352) · [P355](http://www.sky-rover.com/showproject.asp?ProdNum=355)

### 外文厂页与展会

[E12](https://skyroveroptics.com/products/130-mm-f-7-gps-telescope) · [E13](https://skyroveroptics.com/products/155mm-f-8-gps-telescope) · [E15](https://skyroveroptics.com/products/86ma-multipurpose-astrograph-telescope) · [E16](https://skyroveroptics.com/products/106ma-multipurpose-astrograph-telescope) · [E18](https://skyroveroptics.com/products/60mm-f-5-super-astrograph-scope) · [E19](https://skyroveroptics.com/products/70mm-f-5-super-astrograph-v4-telescope) · [E5](https://skyroveroptics.com/products/102-gpa-planetary-telescope)

[E9](https://skyroveroptics.com/products/80-apo-pro-f-6-telescope)

[EN180](https://skyroveroptics.com/blogs/blog/coming-soon-sky-rover-180apo-pro-astronomical-telescope) · [Event24](https://skyroveroptics.com/blogs/blog/a-date-under-the-stars-the-6th-star-party-of-yangtze-river-delta-successfully-concludes) · [Expo25](https://www.sohu.com/a/918868805_121124363) · [WO181](https://support.williamoptics.com/products/pleiades-181)

### 海外讨论与机器资料

[CN75389](https://www.cloudynights.com/forums/topic/75389-kunming-series-8-binoc-ultra-premium-signature/) · [CN175757](https://www.cloudynights.com/forums/topic/175757-new-helios-105-x-70mm-binocular/) · [CN147556](https://www.cloudynights.com/forums/topic/147556-eclipse-asterra-1027ed-refractor/) · [CN148404](https://www.cloudynights.com/forums/topic/148404-orion-100ed-and-102ed/) · [CN193953](https://www.cloudynights.com/forums/topic/193953-achro-refractor/) · [CN210105](https://www.cloudynights.com/forums/topic/210105-astro-professional-apo/) · [CN180a](https://www.cloudynights.com/forums/topic/1004573-sky-rover-180saw-announced/) · [CN180b](https://www.cloudynights.com/forums/topic/1004573-sky-rover-180saw-announced/page/2/)

[OldED](http://www.united-optics.com/products/Telescope/ED_Telescope/102mm_F-7_ED.htm) · [Hou](https://www.astrocn.com/beta/1769.html) · [Canon](https://www.cla.canon.com/en/p/eos-6d) · [CanonCN](https://www.canon.com.cn/supports/download/simsdetail/6200148800.html?channel=4&modelId=90) · [Q8](https://www.manualsdir.com/manuals/627678/qhyccd-qhy8l.html?page=20) · [SingV3](https://www.singastro.org/forum2/viewtopic.php?p=116116)

[Photo55656](https://istarshooter.com/zh/gallery/55656) · [Photo56283](https://istarshooter.com/zh/gallery/56283) · [EAF](https://istarshooter.com/zh/articles/151)

CN175757第3楼已读网页。其他CN帖涉及的具体楼层以原站检索返回文本为据，含180SAW第25、34、35、36、48楼。第48楼取得问答正文，直接打开论坛仍受限，建议正式采用前再留页面快照。OldED为同期论坛引用的旧路径，未当作已读厂页。Q8为第三方托管的厂家手册第20页。SingV3和EAF为原站索引里的个人器材自述。佳能像元及记录尺寸由官方网站核查，图库大图仅核已发布JPEG的文件信息。

## 公开图件字节指纹

I加产品号对应P同号厂页的首张详情长图，I355a、I355b依次为两张。Notice为N819盖章通知。J1对应G781，J2至J4依次为G782的M8/M20、IC5146和彗星。JPEG厂站直链返回经站点分发服务转发，记录解码前文件字节的SHA-256。哈希用于检查后续文件变化，不保证内容真实性或上传时间。

| 图件 | 字节 | 原图像素 | SHA-256 |
| --- | ---: | ---: | --- |
| [I314](http://www.sky-rover.com/kindeditor/attached/image/20260626/20260626101162476247.jpg) | 3150426 | 690×10108 | 7bed41c597e636d2fdaebced785d121a68c1656c285b8d305d7fd1cc26d58a7a |
| [I315](http://www.sky-rover.com/kindeditor/attached/image/20260626/20260626100799949994.jpg) | 3583976 | 690×12051 | 5aaabd0c128bcdf4e128ef52384e180da896042acdb36f159e95ff1e9b38a5c5 |
| [I323](http://www.sky-rover.com/kindeditor/attached/image/20240929/20240929160351785178.jpg) | 4433959 | 690×18427 | 4e0186006368a22acf82ae347cd264893efb7d8f335f16e1c0214299a396c887 |
| [I328](http://www.sky-rover.com/kindeditor/attached/image/20241115/20241115141611521152.jpg) | 4591776 | 690×16598 | b63fa3a525e0ebc6db0f2e2e55bb634d3146160a222aac2d651e24e2614c9c67 |
| [I329](http://www.sky-rover.com/kindeditor/attached/image/20250801/20250801113272687268.jpg) | 3476066 | 690×10697 | 97623a158bce5fec9629d62e4bcfe5e2948a8d943a822397f3f3364b332c42bc |
| [I330](http://www.sky-rover.com/kindeditor/attached/image/20260525/20260525161197469746.jpg) | 3718164 | 690×8786 | c00cc8dfcae40d0c2b59b41f63167fde20acceb7fb11945aca113953a49d0a46 |
| [I331](http://www.sky-rover.com/kindeditor/attached/image/20250115/20250115135720312031.jpg) | 3711063 | 690×12477 | 77500f7cf089296512b223e7b7594ac7d119b0ee9d0762ea00b42ffa25e4f8d1 |
| [I332](http://www.sky-rover.com/kindeditor/attached/image/20250418/20250418164774797479.jpg) | 4888854 | 690×16291 | a40cefddafc5bde719b0077d73f0f2960be75f017f197cbb8e883c80847b4a46 |
| [I333](http://www.sky-rover.com/kindeditor/attached/image/20250326/2025032611160218218.jpg) | 2192006 | 690×9647 | 2483649c776463760e5b52820f17ddbe2881f5196e7e52f17721cb3f2685f2a6 |
| [I334](http://www.sky-rover.com/kindeditor/attached/image/20250409/20250409154476607660.jpg) | 4195411 | 690×17196 | 51b486f1b1759b5f32a08b0098b2a62d2bf14c076a45f2e31c48d3be3e463aa1 |
| [I335](http://www.sky-rover.com/kindeditor/attached/image/20250424/20250424100477347734.jpg) | 4577691 | 690×16771 | 5df8e5eea681f7084cd308ae8f33cea29e8ed5d97b0999c5d830113ff9f295e6 |
| [I337](http://www.sky-rover.com/kindeditor/attached/image/20250627/20250627153558545854.jpg) | 4232568 | 690×17105 | fba0b57bc327e0bd32c60c3f45d9e999b08ce262cd7c4cc7196d37e076b035d4 |
| [I338](http://www.sky-rover.com/kindeditor/attached/image/20250707/20250707145367486748.jpg) | 3311956 | 690×13507 | 5f52927a15e64e4051eef9040741c5f93de525b85241c7790f5ae2cb8a9d74d4 |
| [I340](http://www.sky-rover.com/kindeditor/attached/image/20251030/2025103013260527527.jpg) | 3629549 | 690×14811 | 329aaa93747675d8561383a7f61ddfddfcc90980a480f0506f0c5521639e2932 |
| [I341](http://www.sky-rover.com/kindeditor/attached/image/20251111/20251111144873647364.jpg) | 1821866 | 690×6613 | 0fe697013532a0f09341dea0dadc5529ef5e954fd23a81b1b5ee9a0253d93c20 |
| [I342](http://www.sky-rover.com/kindeditor/attached/image/20260812/20260812151826732673.jpg) | 3556218 | 690×17129 | 501f4419ec0e216d2b651e77f99f18286a11a77f061528df9452f6fba0c9b0a8 |
| [I343](http://www.sky-rover.com/kindeditor/attached/image/20260106/20260106101212781278.jpg) | 2477383 | 690×12395 | 037626bd4261f0c56702fcf94dad9cc7b7f020c1d054f7ea58720cdb1a1f0c49 |
| [I352](http://www.sky-rover.com/kindeditor/attached/image/20260924/20260924141197049704.jpg) | 3452932 | 690×13248 | f6778b66c44b21c66825997f402f127f83277a1978c1d1d075cc1d6be4801f23 |
| [I355a](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092752855285.jpg) | 3092583 | 690×13868 | 38c47791852886c524b4681eedbf3f941fc24ff500c5479bc2b730ebcd348b1e |
| [I355b](http://www.sky-rover.com/kindeditor/attached/image/20261217/20261217092756075607.jpg) | 2905278 | 690×9940 | a4e0c30323e302f69b6e894ace69541cc1c90ce0f366d05a884d3e11a10e473f |
| [Notice](http://www.sky-rover.com/kindeditor/attached/image/20230301/20230301151755995599.png) | 443435 | 690×976 | 427adff58ed3babda821a9adeacbabff545a0ac0266c72e4a95a4de29c5727b3 |
| [J1](http://www.sky-rover.com/kindeditor/attached/image/20140731/IMG_3126_CANON%206D_70SA_20140729.jpg) | 3544485 | 5472×3648 | e7200b1b695776e84e5a4649926e6c4fd59516bd85d0677e62a09a76d7e1f77d |
| [J2](http://www.sky-rover.com/kindeditor/attached/image/20140731/m20m8.jpg) | 2215386 | 2026×1344 | 95e06b25a3d192c79b018f959767d20ca17ada317fa150726ee4171ed0678e90 |
| [J3](http://www.sky-rover.com/kindeditor/attached/image/20140731/IC5146.jpg) | 2499068 | 2026×1344 | 15750e14f708de3306e7426a77f424571905aa70956d95faefafde4890d716bd |
| [J4](http://www.sky-rover.com/kindeditor/attached/image/20140731/2014e2.jpg) | 1015929 | 1013×672 | 35a54c724f0f5378dd7782dc950dda1be0646428f968d10f82ac8760ba49fdaa |

J1的机型字段是Canon EOS 6D，EXIF拍摄时间字段为2014-07-26 04:18:15，快门为301秒，ISO为400。文件名和EXIF日期不合，不指定拍摄日。软件字段显示Photoshop CC，J2至J4为Photoshop CS5，三者未取到机型和拍摄曝光字段。稿件可称已见厂站大图，仍不能以此确认FITS、RAW、bin模式或同尺度成像统计。
