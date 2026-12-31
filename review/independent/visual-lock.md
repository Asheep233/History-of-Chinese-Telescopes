# S00 目视、光能与采样补核的首次记录

于 2026-12-26T14:50:38Z 对本次意见和脚本取 SHA-256，记录时间为 UTC。文件按工作区字节计，包括换行。任何折行、编码转换都会改变摘要。后续异议和更正只记入另文。

|对象|SHA-256|
|---|---|
|[独立意见](visual-input.csv)|`c6fb5e51ef09f62c682eb8517e63d8dce9aa9a7cfed764e895c5b7cc33e4d66e`|
|[只读验算程序](../../tools/verify_visual.py)|`a4c8203da8f35a01c726fc731e5ea35ff897ddc72835f69c23ba9d9135b43ee7`|
|[S00 中性底本](../../research/science/F-bddb7fee13b6.csv)|`0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89`|

## 取样与判读

只选第二稿 PDF 第4至19、100至109页。237个位置逐页读，覆盖全部103处正文、29处图注、30个表行、27处图内文字及含一倍价格比较的1个小节标题，共190处。其他47个标题或小节标题用于上下文。跨行命题用竖线连接定位。意见共204条，主专题按本次核对对象划分，S01有49、S12有17、S13有35、S14有69、S15有34。史料与价格随相关专题就近记录，未将其归为新增光学定律。

按个人试判有P4共128、P2共55、P3共14、PX共7。P4仅指题列主张在表中条件下有据。P2提示需要关键边界，P3提示术语或表达，PX表示缺充分材料。没有把“暂未查到”写成不存在。对图注仅能判断文字与来源关系，未看书稿图层，不能据此验收图片。底本的“焦内”与in-focus、标称焦比和实配结果、同套器材和换机成片均分开判读。

运行 `python -B tools/verify_visual.py`，Python标准库读取指定页，输出72行。C1校验报价及月份，C2校验焦比、理想光锥、衍射，C3校验有效视场，C4校验倍率、出瞳及JAN，C5为通光与亮度条件，C6为画幅几何，C7校验16条规格行的80个舍入数并给角点尺度，C8给两种噪声对照，C9为校正附件，C10为采样与解算，C11为倾角、诊断和曝光，C12为混合摄影链。数值比较用原始精度再舍入，程序默认断言启用，DER为表中明列的物理推导。名义规格不是样机实测，诊断反例不认定设备有故障。

## 参与及接触声明

- task_id 为 S00-visual-supplement-20261226。model 为 GPT-6，构建号未见。agent_client 为 Codex 桌面会话中的独立子任务，客户端版本未见。research_date 为2026年12月26日。
- scope_and_level 为未定级补核试做，未获主编任命或验收权。此前同一执行者核过S-A视场、材料与S-B光学部分，接触过上一轮相关命题、问题单和计算。本轮在取摘要前仅对读指定页中性底本及公开材料，未读本轮新稿、汇总命题或改动表，也未重开历史批注。不宣称双盲。同一模型和工作区可能存在共同偏差。
- web_access 可用。pdf_access 含公开PDF文字层及高桥原厂手册实页。image_or_ocr 仅以Poppler在内存目读高桥第6至7页，没有对底本执行OCR。原册PDF字节摘要为 `2d38cb73ef76be2499b428f1d715c91eac7410426101a56c6e9bc3459dec0dc2`。若直接读取受限，保留检索段落边界，不以截图文字代原始像元。
- code_execution 可用。primary_sources_checked 见下表，unverified_sources 包括摄影原始帧、出瞳与透射实测、生产和维修记录、部分首发广告、图像映射和部分论坛附件。evidence_and_result_links 见本页及所链接的意见和代码。limitations_and_conflicts 另包括历史作者和经销方可能有利益关系、页面版本与报价可变，未对厂商作整批抽样。
- independent_review 待另人对本次意见复核。本次未改书稿、旧材料及归档判断，不作正式验收。

## 来源键与复查入口

下列入口均于上述日期访问。原页文字指开页或页内定位所读到的相关段落，并不意味着逐行检索整站。检索段落包括搜索工具返回的原页摘录，覆盖可能不全，需在正式采信前重开关键原件。E2指教材、机构或技术资料，E3指厂商或卖家直接陈述，E5指作者评测和自述，EX仅供追索。官方统计另标。强度限于其能支持的具体事实。来源名下的材料不能替代原始测量。表中网页链接不授予图片转载权。

|键|类别|本轮读到的材料|来源|
|---|---|---|---|
|CAR|E5|原页文字|[原会刊第1页，Carlino](https://buffaloastronomy.com/wp-content/uploads/spectrum/SpectrumV5I6_NovDec2003.pdf)|
|FOUR|E5|原页文字|[Trusock四镜横评第3至7页](https://www.cloudynights.com/documents/80mm.pdf)|
|TOM|E5|原页文字|[Trusock单评第4至9页](https://www.cloudynights.com/documents/ed80f.pdf)|
|EV120|E5|检索段落|[Vine长焦普消](https://www.scopeviews.co.uk/SW120Evostar.htm)|
|PIX|E2|检索段落|[圆孔衍射与分辨](https://openstax.org/books/university-physics-volume-3/pages/4-5-circular-apertures-and-resolution)|
|ST102|E5|检索段落|[Vine短焦普消](https://www.scopeviews.co.uk/SW102.htm)|
|TV|E3|检索段落|[原厂规格表含有效视场光阑注](https://www.televue.com/engine/TV3b_page.asp?id=214&plain=TRUE)|
|TVPAN|E3|检索段落|[原厂说明，24与32同27](https://www.televue.com/engine/TV3b_page.asp?ID=22&Tab=EP_EPN-24.0)|
|OHARA|E3|检索段落|[S-FPL53牌号](https://oharacorp.com/glass/s-fpl53/)|
|CA|E3|检索段落|[Canon人工萤石与低色散](https://www.usa.canon.com/pro/rf-lens-world/advantages/technology)|
|OLD999|E5|检索段落|[2006论坛第3页，价格回忆](https://www.cloudynights.com/forums/topic/70619-orion-vaporware/page/3/)|
|MARS|E2|检索段落|[NASA当年季节背景](https://science.nasa.gov/image-detail/hubble-mars-close-approach-2003/)|
|FS78|E5|检索段落|[Vine高桥前置萤石双片](https://www.scopeviews.co.uk/TakFS78.htm)|
|VIX|E3|原页文字|[Vixen日本产品明细](https://www.vixen.co.jp/product/2617_03/)|
|V100|E5|原页文字|[Vine的100ED实测与摄影图注](https://www.scopeviews.co.uk/SW100EDPro.htm)|
|OLD100|E5|检索段落|[2021年BarrySimon615回忆](https://www.cloudynights.com/forums/topic/800036-round-2-orion-ed100-skywatcher-vs-takahashi/)|
|C7SALE|E3|检索段落|[经销商历史页](https://www.company7.com/orion/telescopes/orion100EDf9.html)|
|BRIGHT|E2|检索段落|[Sky＆Telescope延展目标和出瞳](https://skyandtelescope.org/astronomy-resources/astronomy-questions-answers/larger-aperture-or-lower-f-number-in-order-to-make-objects-look-brighter/)|
|D|E2|检索段落|[Morison，衍射与Dawes](https://assets.cambridge.org/97811076/19609/excerpt/9781107619609_excerpt.pdf#page=5)|
|OLD120|E5|检索段落|[2006年7月19日读者](https://www.cloudynights.com/forums/topic/70619-orion-vaporware/)|
|CAN120|E5|检索段落|[2006年7月26日加拿大报价转述](https://www.cloudynights.com/forums/topic/71400-orion-120ed/)|
|V120|E5|原页文字|[Vine的Equinox样本](https://www.scopeviews.co.uk/SW120ED.htm)|
|CIE|E2|检索段落|[视觉光谱加权定义](https://cie.co.at/eilv/730)|
|C80|E5|检索段落|[C80ED历史讨论](https://www.cloudynights.com/forums/topic/76955-orion-80mm-f11-replacement/)|
|S111|E3|检索段落|[美国目录S11100](https://www.skywatcherusa.com/collections/neaf-2025-exclusive-savings/products/evostar-80ed)|
|MAP|E2|检索段落|[Astropy区分投影平面和球面映射](https://docs.astropy.org/en/latest/api/astropy.wcs.utils.proj_plane_pixel_scales.html)|
|RED|E5|检索段落|[Jones比较两代RedCat](https://astrobackyard.com/william-optics-redcat-51/)|
|CAT|E3|检索段落|[WilliamOptics内调焦与接驳](https://support.williamoptics.com/products/cat-51-wifd)|
|R68|E3|检索段落|[天虎68SAW](https://www.sky-rover.com/showproject.asp?ProdNum=335)|
|R70|E3|检索段落|[SkyRover 70SA V4](https://skyroveroptics.com/products/70mm-f-5-super-astrograph-v4-telescope)|
|FRA|E3|原页文字|[锐星FRA400C参数](https://www.sharpstar-optics.com/Products_1/FRA400C.html)|
|FS85|E3|检索段落|[高桥欧洲FSQ85EDX平场附件](https://takahashi-europe.com/catalog/accessories/optical-accessories/field-correctors/fl-101x-flattener-fsq-85ed?lang=en)|
|R90|E3|检索段落|[天虎90SAP标题](https://www.sky-rover.com/showproject.asp?ProdNum=332)|
|R90D|E3|检索段落|[代理商列450](https://astrogear.co.za/product/90sap)|
|R110|E3|检索段落|[天虎110SAW标题](https://www.sky-rover.com/showproject.asp?ProdNum=329)|
|R110D|E3|检索段落|[经销表列528](https://astrogear.co.za/product/110saw)|
|ES100|E3|检索段落|[信达Esprit100及双片平场镜](https://www.skywatcher.com/product/esprit-100-ed-apo-triplet/)|
|J100|E5|检索段落|[Jones评测样机，含借测说明](https://astrobackyard.com/sky-watcher-esprit-100-review/)|
|SQA|E3|原页文字|[SQA130参数及接驳范围](https://www.sharpstar-optics.com/Products_1/SQA130.html)|
|R130|E3|检索段落|[天虎130SAP标题](https://www.sky-rover.com/showproject.asp?ProdNum=328)|
|R130D|E3|检索段落|[经销表列650](https://astrogear.co.za/product/130sap)|
|R155|E3|检索段落|[天虎155GPS标题，勿混同检索页另列的APO PRO](https://www.sky-rover.com/showproject.asp?ProdNum=314)|
|R155F|E3|原页文字|[SkyRover 155GPS减焦附件](https://skyroveroptics.com/products/0-8x-specialist-reducer-for-155gps)|
|M51|E5|检索段落|[oatmeal自述及处理](https://www.cloudynights.com/forums/topic/1001011-m51-375-hours-lrhagb-first-light-with-sky-rover-155-gps/)|
|WO181|E3|检索段落|[WO原厂Pleiades181](https://support.williamoptics.com/products/pleiades-181)|
|R180|E3|检索段落|[天虎目录型号标题，未见实测焦距](https://www.sky-rover.com/index.asp)|
|ES150|E3|原页文字|[经销站保存旧册V2，印刷页8、11、13至15](https://astronomics.com/cdn/shop/files/Esprit_150ED_manual_V2.pdf?v=18080916501684107484)|
|R180P|E3|检索段落|[2023年11月9日天虎账号预告](https://bbs.imufu.cn/thread-819824-1-1.html)|
|D6|E3|检索段落|[Canon 6D规格](https://www.cla.canon.com/en/p/eos-6d)|
|CANON|E3|检索段落|[佳能相机博物馆上市月](https://global.canon/en/c-museum/product/dslr813.html)|
|Z1600|E3|检索段落|[ZWO手册V1.5第6页](https://i.zwoastro.com/zwo-website/manuals/ASI1600_Manual_EN_V1.5.pdf#page=6)|
|VIG|E2|检索段落|[Edmund照明基准](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/sensor-relative-illumination-roll-off-and-vignetting/)|
|ASTIG|E2|检索段落|[Edmund主截面和像散](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/modulation-transfer-function-mtf-and-mtf-curves/)|
|FLAT|E2|检索段落|[Astropy平场处理](https://www.astropy.org/ccd-reduction-and-photometry-guide/v/dev/notebooks/05-03-Calibrating-the-flats.html)|
|SNR|E2|检索段落|[STScI计数与噪声，公式按本案重新推导](https://hst-docs.stsci.edu/cosihb/chapter-7-exposure-time-calculator-etc/7-3-sensitivity-count-rate-and-signal-to-noise)|
|EDXUSA|E3|原页文字|[信达美国尾部结构](https://www.skywatcherusa.com/collections/hohohota-savings-1/products/esprit-150edx)|
|FSV|E5|检索段落|[Vine星场与附件相对量](https://www.scopeviews.co.uk/TakFSQ-85.htm)|
|JM33|E5|检索段落|[Jones另文，M33窄带](https://astrobackyard.com/m33-triangulum-galaxy/)|
|TAK106|E3|原页目读|[高桥PDF标页6、7及图2目读](https://takahashi-europe.com/assets/uploads/INSTRUCTION-MANUALS/FSQ-106ED_instruction_manual_EN.pdf)|
|EDX|E3|检索段落|[信达EDX光学延续性](https://www.skywatcher.com/product/esprit-150edx/)|
|APM|E3|检索段落|[卖家2019套餐与供应陈述](https://www.cloudynights.com/forums/topic/673732-apm-apo-astrograph-4inch-f6-to-6-inch-f6-in-stock/)|
|R61|E3|检索段落|[61EDPH III主镜及减焦](https://www.sharpstar-optics.com/Products_1/72.html)|
|F61|E3|检索段落|[代理商1倍平场镜条目](https://agenaastro.com/catalog/product/view/id/10614/s/sharpstar-full-frame-1x-flattener-for-sharpstar-61edphiii-telescope/)|
|FRA07|E3|检索段落|[FRA400C减焦附件](https://www.sharpstar-optics.com/Products_1/FRA400C_Reducer.html)|
|JP61|E3|检索段落|[日方发售通告转载](https://www.creators-station.jp/news/20200820-7)|
|RE61|E5|原页文字|[2022年6月1日Alan Dyer换镜组](https://www.cloudynights.com/articles/astro-gear-today/reviews/telescopes1701492819/big-performance-in-a-small-package-review-of-the-sharpstar-61mm-edph-ii-r4558/)|
|REFOR|E5|检索段落|[用户论坛第13页换件个案](https://www.cloudynights.com/forums/topic/733747-sharpstar-61-edph-ii-apo-chromatic-abberation/page/13/)|
|JAPAN3|E3|检索段落|[Sightron III与两件附件](https://www.sightron.co.jp/news/61edph3.html)|
|NEWS|E3|检索段落|[厂方新闻索引日期，详情页未打开](https://www.sharpstar-optics.com/news/3366-6-6.html)|
|AT|E3|检索段落|[AT130EDT商品原页](https://astronomics.com/collections/astro-tech/products/astro-tech-at130-edt-f-7-ed-triplet-ota)|
|J130|E5|原页文字|[Jones装机、处理及案例链接](https://astrobackyard.com/askar-sqa130-review/)|
|Z2600|E3|检索段落|[ZWO Air主传感器](https://i.zwoastro.com/wp-content/uploads/2024/08/b7c51bc3ea7be6e26681c44382580e22.pdf#page=9)|
|DAM|E5|原页文字|[Scotting图表、下载声明及FAQ，网页内另查AM7及personal](https://thetelescopeman.com/reviews/askar-sqa130/)|
|Z6200|E3|检索段落|[ZWO全幅规格](https://www.zwoastro.com/product/asi6200/)|
|SA15|E5|检索段落|[天虎转载tiantian99自述](https://www.sky-rover.com/shownew.asp?hqId=787)|
|SA19|E5|检索段落|[署名用户、天虎及成都巽风回复](https://bbs.imufu.cn/thread-781177-1-1.html)|
|PHD|E2|检索段落|[PHD2统计术语，未认定用户用此软件](https://www.openphdguiding.org/man-dev/Glossary.html)|
|GUIDE|E5|检索段落|[巡星客EM31第二次测试](https://istarshooter.com/zh/articles/43)|
|M45|E5|检索段落|[巡星客拍摄日与发布日期分列](https://istarshooter.com/zh/gallery/34635)|
|ZEUS|E3|检索段落|[Zeus 455M Pro手册第4页](https://player-one-astronomy.com/download/Product%20specification%20manual/Zeus%20455M%20PRO%20camera%20Manual.pdf#page=4)|
|Z294|E3|检索段落|[ASI294手册V2.2第5页](https://i.zwoastro.com/zwo-website/manuals/ASI294_Manual_EN_V2.2.pdf#page=5)|
|HS14|E5|检索段落|[牧夫钢钢回帖及楼主点评](https://bbs.imufu.cn/thread-297997-1-1.html)|
|HS10|E5|检索段落|[牧夫eyestar投稿，略去网址内会话参数](https://bbs.imufu.cn/thread-130694-1-1.html)|
|STORE|EX|检索段落|[商店介绍镜像，非原回顾](https://xx.hc23.com/company/188133.html)|
|SALE|E3|检索段落|[白羊星座卖家特价帖](https://bbs.imufu.cn/forum.php?extra=page%3D1&mod=viewthread&tid=154823)|
|Y10|官方|检索段落|[国家统计局2010年公报](https://www.stats.gov.cn/sj/tjgb/ndtjgb/qgndtjgb/202302/t20230206_1901954.html)|
|W10|官方|检索段落|[国家统计局2010平均工资和定义](https://www.stats.gov.cn/sj/zxfb/202303/t20230301_1919259.html)|
|W03|官方|检索段落|[国家统计局2003年公告](https://www.stats.gov.cn/xw/tjxw/tzgg/202302/t20230227_1918852.html)|
