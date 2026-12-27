# 离线实际验证

环境：Linux，Python 3.12.16，SQLite 3.55.0。未联网、未运行 Windows 或 8 小时测试。

| 命令（同一临时数据目录） | 退出 | 观察 |
|---|---:|---|
| `python -m hre init` | 0 | {"mode":"offline","project":"telescope_demo","ready":true} |
| `python -m hre run --limit 1` | 0 | {"attempted":1,"blocked":0,"completed":1,"failed":0,"stale":0} |
| `python -m hre status` | 0 | {"blocked":0,"completed":1,"failed":0,"page_versions":1,"pending":2,"running":0,"skipped":0} |
| `python -m hre run` | 0 | {"attempted":2,"blocked":0,"completed":2,"failed":0,"stale":0} |
| `python -m hre run` | 0 | {"attempted":0,"blocked":0,"completed":0,"failed":0,"stale":0} |
| `python -m hre search ED80` | 0 | {"matching_page_versions":2} |
| `python -m hre report` | 0 | {"report":"reports/telescope_demo/REPORT.md"} |
| `python -m hre verify` | 0 | {"db":{"foreign_key_errors":[],"integrity":["ok"],"ok":true},"missing_or_corrupt":[],"project":"telescope_demo","referenced_blobs":3} |

## 自动化测试

```text
test_directory_import_skips_blob_subtree (test_archive.ArchiveTests.test_directory_import_skips_blob_subtree) ... ok
test_dry_run_dedup_and_integrity (test_archive.ArchiveTests.test_dry_run_dedup_and_integrity) ... ok
test_reject_unsafe_members_before_writes (test_archive.ArchiveTests.test_reject_unsafe_members_before_writes) ... ok
test_reject_zip_symlink_and_ratio (test_archive.ArchiveTests.test_reject_zip_symlink_and_ratio) ... ok
test_import_dry_run_then_save_again (test_integration.Integration.test_import_dry_run_then_save_again) ... ok
test_orphaned_worker_does_not_commit (test_integration.Integration.test_orphaned_worker_does_not_commit) ... ok
test_reject_nonfixture_hostname (test_integration.Integration.test_reject_nonfixture_hostname) ... ok
test_resume_idempotence_and_report (test_integration.Integration.test_resume_idempotence_and_report) ... ok
test_canonical (test_parse.ParseTests.test_canonical) ... ok
test_legacy_and_provenance (test_parse.ParseTests.test_legacy_and_provenance) ... ok
test_utf8_unclosed_anchor (test_parse.ParseTests.test_utf8_unclosed_anchor) ... ok
test_failed_only_retry (test_store.StoreTests.test_failed_only_retry) ... ok
test_leases_reclaim_and_stale_worker (test_store.StoreTests.test_leases_reclaim_and_stale_worker) ... ok
test_versions_links_and_isolation (test_store.StoreTests.test_versions_links_and_isolation) ... ok

----------------------------------------------------------------------
Ran 14 tests in 1.030s

OK
```

## 0.1.0a2：站点结构增量复验

四个真实样页的交互浏览器观察见 SITE_ADAPTATION.md。这里的用例全部在本地运行，不访问公网；样页结构用合成文本。

```text
test_directory_import_skips_blob_subtree (test_archive.ArchiveTests.test_directory_import_skips_blob_subtree) ... ok
test_dry_run_dedup_and_integrity (test_archive.ArchiveTests.test_dry_run_dedup_and_integrity) ... ok
test_reject_unsafe_members_before_writes (test_archive.ArchiveTests.test_reject_unsafe_members_before_writes) ... ok
test_reject_zip_symlink_and_ratio (test_archive.ArchiveTests.test_reject_zip_symlink_and_ratio) ... ok
test_capture_is_not_publication (test_inspect_page.InspectTests.test_capture_is_not_publication) ... ok
test_discuz_candidate (test_inspect_page.InspectTests.test_discuz_candidate) ... ok
test_gate_does_not_pass (test_inspect_page.InspectTests.test_gate_does_not_pass) ... ok
test_invision_post_adapter_date_precedence_and_quote_isolation (test_inspect_page.InspectTests.test_invision_post_adapter_date_precedence_and_quote_isolation) ... ok
test_invision_structural_signals_and_excludes_fake_script (test_inspect_page.InspectTests.test_invision_structural_signals_and_excludes_fake_script) ... ok
test_product_and_archive_content_scope (test_inspect_page.InspectTests.test_product_and_archive_content_scope) ... ok
test_import_dry_run_then_save_again (test_integration.Integration.test_import_dry_run_then_save_again) ... ok
test_orphaned_worker_does_not_commit (test_integration.Integration.test_orphaned_worker_does_not_commit) ... ok
test_reject_nonfixture_hostname (test_integration.Integration.test_reject_nonfixture_hostname) ... ok
test_resume_idempotence_and_report (test_integration.Integration.test_resume_idempotence_and_report) ... ok
test_canonical (test_parse.ParseTests.test_canonical) ... ok
test_legacy_and_provenance (test_parse.ParseTests.test_legacy_and_provenance) ... ok
test_utf8_unclosed_anchor (test_parse.ParseTests.test_utf8_unclosed_anchor) ... ok
test_failed_only_retry (test_store.StoreTests.test_failed_only_retry) ... ok
test_leases_reclaim_and_stale_worker (test_store.StoreTests.test_leases_reclaim_and_stale_worker) ... ok
test_versions_links_and_isolation (test_store.StoreTests.test_versions_links_and_isolation) ... ok

----------------------------------------------------------------------
Ran 20 tests in 1.131s

OK
```
