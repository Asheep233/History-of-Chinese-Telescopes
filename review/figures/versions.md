# 第 41–68 图，原网址还提供同一文件吗？

[逐图检索记录](fetch.csv) · [书稿署名与撤图方案](rights.csv) · [附录反查](../screening/bibliography.md) · [原图档案](../../research/images/F-e58566967f92.csv)

2026-12-26 对 109 个图号所指候选档案中**有直接网址的 30 条**逐一复取。第 41–68 图是连续的 28 个商品图、评测图或论坛附件，另两条是图 78 的新闻照片和图 19 的专利 PDF。只核这些已选候选，未扩大到其他品类。

- 图 41–48、51、59–62、65、67、68、78 共 17 件，响应的 SHA-256 与相应 T07 图片一致。图 47 和 48 在同帖，图名差异不能凭镜筒颜色抹去。
- 图 49、50、52–58、63、64、66 共 12 件，与档案所记宽高、格式相同，字节数与摘要均变了。12 个响应都带 `Vary: Accept`，但一致的图 51 也有。内容协商、重新压缩、元数据或替换图件都有可能，不能据此认定原因、画面等价或不同。按原选片和拟印版本分别核图、核权。
- 图 19 的链接指向专利 PDF 第 7 页。393,498 字节的**整份 PDF**与 T07-C012 一致。T07-F0084 是从中选出的 PNG，不能拿 PDF 的摘要代替。

[原件公开后的补核](components.md)对 12 个异版逐一比较了量化表、ICC 配置、解码像素及 PDF 嵌图。本节保留初次取回时的记录。

## 附录外的八个来源页

[附录 10 反查表](../screening/bibliography.csv)中有 86 幅图的来源页，其余 13 幅有网址的图对应以下 8 页。逐页读取正文与 HTML，均有对应原图路径。表内记下当次页面的标题和响应摘要。查找时解开 HTML 转义并比对图址的路径部分，不把相同文件名或缩略图当作相同原件。页面改版后可回查 T07 键与 `rights.csv` 的 `source`。建议在署名页按图号补列来源，同时保留原始题名。

| 图号与候选 | 直接核到的页面 | 使用前复查 |
|---|---|---|
| 49、50 · F0260、0263 | [Astronomics AT102ED](https://astronomics.com/collections/refractors/products/astro-tech-at102ed-4-f-7-ed-refractor-ota) | 确认商品照归属。另核 53、55–58 同站图。 |
| 54 · F0229 | [Sky Rover 115 APO F/7](https://skyroveroptics.com/products/115-apo-f-7-telescope) | 来源映射 C/C-N20。与 149-025 同名，不能拿公司介绍页顶替。 |
| 59、60 · F0241、0242 | [APM 152 f/7.9 独立组件](https://www.apm-telescopes.net/en/apm-doublet-ed-apo-152-f79-optic) | 确认组件和镜座选片，避免与下行摄影镜混用。 |
| 61、62 · F0245、0249 | [APM 152 f/5.9 摄影镜](https://www.apm-telescopes.net/en/apm-doublet-ed-apo-astrograph-152-f59-42mm-25zta) | 另列摄影系统。不能用当代商品页证明早期批次。 |
| 63、64 · F0253、0258 | [Sky-Watcher USA 二手 150DX](https://www.skywatcherusa.com/products/used-evostar-150dx-apo-refractor) | 保留二手页身份，查图片是否为示例图。 |
| 65 · F0334 | [Binomania 对 APM 100 ED APO 45° 的评测](https://www.binomania.it/recensione-del-binocolo-apm-100-ed-apo-45-i-parte-osservazione-terrestre/) | 页内 `wp-image-7118`，图说还指向 Docter Aspectem。保留评测署名，另核摄影者。 |
| 66 · F0235 | [Sky Rover 100 APO BINO](https://skyroveroptics.com/products/sky-rover-100-apo-bino-4590-degree-large-binoculars-astronomical-telescope) | 来源页属于销售方，摄影署名待查。 |
| 67、68 · F0310、0312 | [Teleskop-Spezialisten 108/600](https://www.teleskop-spezialisten.de/shop/Telescope/ED-APO/100-115mm/Omegon-Pro-APO-AP-108-600-Quintuplet-OTA-Apochromatic-Refractor%3A%3A6332.html?language=en) | 页内两张 WebP 分别为 6332_4、6332_6。响应地址将双冒号解码，仍保留原档链接。 |

## 对应网站的说明

以下记录网站如何表述条件，供编辑索取相应证据。不对出版、合理使用或权利归属作法律结论。没有发出授权申请，未发现与本次拟印图片、版本、语言和媒介对应的授权文件。

- **41–46**　[Scope Views 首页](https://www.scopeviews.co.uk/)页脚署 Roger Vine 并保留权利。**47、48** 的[牧夫上传账户](https://bbs.imufu.cn/thread-134782-1-1.html)也不能代替摄影者确认。**78** 见[报道与摄影署名分别核对](README.md)。
- **49、50、53、55–58**　[Astronomics 的 Fine Print](https://astronomics.com/pages/fine-print)给部分原创材料列出附署名的非商业教育用途条件，同时明确厂牌及部分图件另有权利人。产品照是否属其原创、书稿用途是否满足条件均未核定。
- **51、52**　[Explore Scientific 条款第 2 节](https://explorescientific.com/policies/terms-of-service)对复制服务内容提及明示书面许可。核清供应方和图片归属后，向有权人核实书稿使用范围。
- **54、66**　[Sky Rover 商店条款](https://skyroveroptics.com/pages/terms-of-service)只给一般使用条件。**63、64** 的[商店条款入口](https://www.skywatcherusa.com/policies/terms-of-service)与 **67、68** 的[商店说明](https://www.teleskop-spezialisten.de/shop/Legal-Notice:_:4.html)也未提供与本书相符的逐图凭证。
- **59–62**　[APM 声明第 3 节](https://www.apm-telescopes.net/en/imprint)对作者自制内容的跨出版物转载要求明确同意。要先查四张商品图是否为自制、谁可授权。
- **65**　[Binomania 声明](https://www.binomania.it/disclaimer/)与评测页页尾的 `Diritti d'autore` 均涉及文字及摄影，现页保留法定允许的情形。搜索缓存的另一版明提事前书面授权，现页未见同样的形式限定。申请书面凭据是这里建议的留档办法。

## 如何重验

`python -B tools/check_figure_sources.py` 可离线核验候选、尺寸、响应摘要与档案指纹的关系及上述缺项。重新查阅时按 `fetch.csv` 原址以普通 GET、`Accept: */*` 读取，对解开 HTTP 传输编码后的响应体计算 SHA-256，按文件头读宽高。注意页锚不参与 HTTP 请求。两轮取回的字节摘要相同，可能来自同一缓存。附录外八页另作一次页面取证，动态网页的摘要只定位本次读取。未公开原图或页面副本。

若换图、原文件更新、找到实际排版或许可，另记版本并重核图号、正文引用、署名和许可条件。待复核与编辑决定，未写回正文或执行成稿回归。

**English** · Seventeen of 29 directly linked images match the archived bytes. Twelve retain the reported dimensions but have different hashes. One additional URL matches its source PDF. Eight source pages account for 13 figure credits outside the reconstructed bibliography. No publication permission was inferred.
