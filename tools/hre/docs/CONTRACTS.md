# 模块接口速查

| 调用入口 | 输入 | 输出和不变量 |
|---|---|---|
| config.load_config | 离线 JSON 项目配置 | Config；只识别已知字段、项目名和有边界配额 |
| transport.FixtureTransport | Config 明确列出的 .invalid → 相对本地路径 | 只读本地受控字节；无网络 |
| parse.parse_html | bytes、URL、选填编码 | 标题、正文、编码、外链/页面/附件线索；保留 href_raw、fragment |
| archive.BlobStore | bytes／SHA-256 | 内容寻址、原子落地、读取校验 |
| archive.import_local | 本地文件/目录/ZIP 与预算 | 原文件不改；返回可持久化来源记录 |
| store.Store | SQLite 路径 | 项目级队列及租约、页面版本、原始链接关系、原子完成 |
| runner.run | 配置、库与原件库 | 有界调度，解析入库，按白名单与深度发现 |
| report.write_report | 项目状态和页面快照 | 内部 Markdown/JSONL；不下历史判断 |

内部项目数据与源码分开。HTML 解析器不会执行网页内容，导入不解包到外部路径，不导入网页命令。未索引的链接不视为原件，合成验证不等于真实来源验收。
