# HRE 0.1.0a10 中文用户手册

Windows 候选版，适用于已注册的折射镜资料和本地可信文件。请先读 [功能与实测矩阵](docs/REPORT-a10.md)。代码包不含私有原件、数据库或已安装依赖。Windows 实测 Python 3.14.5，目标 Python 3.11+。使用 CPU、SQLite FTS5，无需 AI 密钥。支持路径带空格。请用普通账户在可写目录解压。

## 1. 启动

Open a PowerShell terminal in this module (`tools/hre`). Install dependencies with `python -m pip install -r requirements-industry.txt`. `HRE.cmd` displays help without network access. Use a separate private directory outside the repository for every run.

~~~powershell
Set-Location tools/hre # from repository root
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --search 72ED
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --find-text "July 2018"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --search "阿斯卡 FRA 400"
python -B -m unittest discover -s tests
~~~

首条命令接续本地待解析任务并生成审核文件。没有私有库时可先用测试命令验证安装。新项目命令如下，第一步只排队。每个目录代表一个独立项目，禁止另建目录规避停站。

~~~powershell
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/my-project" --historic-pdf
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/my-project" --historic-pdf --live --limit 1
~~~

## 2. 来源与联网

- --historic-pdf 为手工登记的 Evostar 72ED 杂志评测。输入 FRA500 等主题时从 FRA400 厂商目录发现精确型号链接。FRA400 --cross 使用一篇人工登记评测发现经销链接。支持的主题还含 FRA300pro、FRA400C、FRA600 和 107PHQ，覆盖差异见报告。
- 仅核实条款允许后加 --live。该参数消费本项目全部域的就绪队列，每轮最多 1–3 个目标。无重定向，规则和正文串行，域间隔至少 8 秒。HTTP 403、429、登录、验证码及异常响应停止该域。网络失败最早 120 秒后重试一次。结果不明的请求需人工检查。不得自行清除停站状态。--refresh 仅针对有本版请求历史、已完成超过一天的型号目标，--reparse 用本地原件重算。
- flow-review/discovery.jsonl 和 requests.jsonl 分别记录发现与访问。历史 a7 来源还需查看 events.jsonl。正文 HTML 限 4 MB，指定 PDF 限 12 MB。登记模板不是通用网络搜索。
- 本地可信资料导入使用下列命令。文件只作为数据读取，不运行附件。PDF 最多 100 页，不含 OCR，扫描件需另行核对。论坛仅支持 article[data-post-id] 与 .post-body，缺少楼层则留空。附件不自动跟随。旧 hre.fragments 独立导出的文件需通过这里重新导入，才进入统一快照。

~~~powershell
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --import-file pdf "D:\资料\目录.pdf"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --import-file forum "D:\资料\帖子.html"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --import-file attachment "D:\资料\附件.jpg" --parent post:123
~~~

## 3. 复核

私有 objects 存原件，audit.sqlite 存队列、关联、片段及审核历史。flow-review 内的 review.jsonl 是完整候选，TSV 与 MD 用于初筛。agent.jsonl 按断言列出核对任务。pieces.jsonl 是片段元数据清单。按来源、型号、时间、独立性、反证、许可六项在审核备注中逐项记载。对网页用原始字节 [start,end)，对 PDF 用 page 指定从 1 开始的物理页及合并空白后的字符区间，printed 为印刷页。published 是刊期，pdf_creation 是文件元数据，capture_date 指档案快照，event_date 指历史事件，访问时间见请求 UTC。未知保持空值。

~~~powershell
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --check 断言完整ID 0 待补证 审核人 "逐项依据和缺项"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --check 断言完整ID 1 冲突 审核人 "差异" --counter "反证定位"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --stage-links
~~~

版本号按当前 history 长度填写。待审核、待补证、冲突、已复核、公开候审的变更追加记录，旧版本会拒绝。公开候审须先已复核。--stage-links 在 public-candidates 重新生成仅含登记链接与 ID 的本地清单，无发送功能。状态改变后再次生成再复核。审核人自报，目录逻辑分离不等于操作系统访问控制；仅负责人在系统外批准发布，不得分享整个私有目录。

## 4. 备份与恢复

~~~powershell
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/flow10" --backup "$env:USERPROFILE/HRE-private/pool10"
python -B -X utf8 -m hre.flow "$env:USERPROFILE/HRE-private/new-restore" --restore "$env:USERPROFILE/HRE-private/pool10" <snapshot-id>
~~~

停止写入后备份。保留完整 pool10、返回的快照 ID 和此版程序。恢复到不存在的新目录。按哈希复用附件与原件，包含 SQLite 业务表及访问事件；全文索引和审核包可重建。run.jsonl、暂停标记、公开暂存区不复制，运行日志另存。只恢复可信备份，旧版 a9 快照可用此入口加载。

## 5. 有界运行与 8 小时验证

~~~powershell
python -B -X utf8 -m hre.watch "$env:USERPROFILE/HRE-private/flow10" run --duration 28800 --interval 300 --cycles 120 --timeout 90 --free-mb 512
python -B -m hre.watch "$env:USERPROFILE/HRE-private/flow10" pause
python -B -m hre.watch "$env:USERPROFILE/HRE-private/flow10" resume
python -B -m hre.watch "$env:USERPROFILE/HRE-private/flow10" stop
~~~

第一行前台运行，默认零网络预算。其余命令在另一终端按需使用，暂停或停止在当前子进程结束后生效。stop 后用 resume 清除标记并重新启动。需要真实联网验收时，先准备授权且未处理的待办，在第一行追加 --live --requests 4。每轮最多一页，预留两次请求，即使空队列也会消耗预留预算。达到网络上限后继续本地循环。最长 28800 秒、480 轮、20 个预留请求，联网间隔至少 30 秒，单轮最多 300 秒。空闲空间低于阈值或连续三次子进程错误停止。无后台自启、无系统睡眠保护、无内存硬限制。检查 run.jsonl 的起止、超时、失败、每轮结果和 requests.jsonl。时间到可能中止最后一轮，需检查。只有完整实跑后才能判定稳定；零网络长测不代替实际联网长测。

## Public repository boundary

This a10 source snapshot is a research utility, not historical evidence. The runtime archive, database, request logs, full-text excerpts, generated candidate exports and credentials must stay outside the public repository. Only independently checked, rights-reviewed summaries with source links and locators should enter the project research tables through the normal review procedure. The source is a candidate prototype; 8-hour endurance and general historical forum discovery are not validated. No paid AI API is required.
