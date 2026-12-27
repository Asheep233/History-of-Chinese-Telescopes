# 第一轮多站点适配｜公开页小样本

本轮请明确区分：**浏览器实时 DOM 观察**、**基于已见结构编写的本地合成回归测试**、**程序直接 HTTP 自动获取**。前两种已做；第三种未做。未下载受限内容、未登录、未绕访问限制、未启动定时任务。回归用例不含原帖子正文，也不保存真实网页副本。每站样本 1 页，不推导整个站点或未测试模板。

| 真实样页 | 浏览器观察 | 适配结论与缺口 |
|---|---|---|
| [Cloudy Nights 316956](https://www.cloudynights.com/forums/topic/316956-explore-scientific-127ed-apo-focuser-issues/) | 无需登录，一页 2 楼。主题讨论定位到 #comments；article[id^=elComment_]、h3.cAuthorPane_author、[data-role=commentContent] 命中；帖子 time[datetime] 在 #comment-{ID}_wrap 内，而楼层还含作者注册时间。2 楼均有 #findComment-{ID}。 | Invision 专用本地解析按楼切分、区分作者注册与发帖时间、输出永久链接或可验证定位锚。本页未出现引用，引文隔离在本地夹具验证。 |
| [Stargazers Lounge 49511](https://stargazerslounge.com/topic/49511-meade-127mm-ed-5000-any-good/) | 无需登录，一页 12 楼；每楼有 h3 a 公开作者、[data-role=commentContent]、time[datetime]；观察到 1 处 blockquote.ipsQuote[data-ipsquote] 与 ?do=findComment&comment={ID} 和 #elComment_{ID}。 | 与 Cloudy Nights 可共享 Invision 骨架。原文应限定正文、引文另外存；动态渲染 ID 不能做稳定键。普通 “Archived” 仅为帖子关闭，不能当历史存档。现代码仅在规定的时间容器可靠时给值，其他模板不猜。 |
| [Sky-Watcher USA 产品页](https://www.skywatcherusa.com/products/evostar-80ed) | 独立 #shopify-section-static-product，内有 h1.product-title、规格表和 21 个链接；观察到 .spec-table，未匹配 itemprop=sku。 | 加入产品容器/规格表计数；通用整页会混入菜单、Cookie 层和关联推荐。本轮未实现字段级 SKU 抽取或整站目录发现。 |
| [Wayback 的 APM 回放](https://web.archive.org/web/20130520172917/http://www.apm-telescopes.de/en/product.html?info=3765) | 导航等待曾超时，但当前文档可读。工具条 #wm-ipp-* 与正文分开；正文 #content 中相同 h1 重复两次，没有 main；页面有带回放前缀的链接。 | 快照时间与发布日期独立，原始 URL 须保留 ?info=3765。程序可辨回放时间与双标题，不推断发布日期、不改写存档链接、不跟随回放或访问附件。 |

## 如何本地复测
```powershell
python -m hre inspect-html --file "获得授权的本地样页.html" --url "https://原页面网址"
python -m unittest discover -s tests -v
```
inspect-html 只读最多 4 MiB 的本地文件，输出结构和计数，不输出原帖子正文、不向网页发请求、不入库。Invision 独立函数 extract_posts 将正文/引文分开；常规 run 仍使用离线通用解析器，尚未把结构化楼层接进 SQLite。Discuz 有合成结构测试，**本轮没有实站验证结果**。本地样页探针只作候选识别，不判定授权、不保证覆盖不同页面版本。不要将可公开打开作为允许自动保存或长期访问的依据。
