"""Chinese-first command line for the offline HRE prototype."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from zipfile import BadZipFile

from .archive import BlobStore, import_local
from .config import load_config
from .inspect_page import inspect_page
from .http_probe import run_probe
from .astronomy_probe import run_feeds, run_forum_sample
from .report import atomic_text, write_report
from .runner import discover, run
from .store import Store

DEMO = Path(__file__).with_name("demo_data") / "config.json"


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="hre", description="HRE 离线原型：所有 URL 都是本地文件的标签，不发起网络请求。")
    p.add_argument("--data-dir", type=Path, default=Path(".hre-data"), help="本地数据库与原件目录")
    p.add_argument("--config", type=Path, default=DEMO, help="离线 JSON 项目配置；默认合成演示")
    cmds = p.add_subparsers(dest="command", required=True)
    for name, desc in (("init", "初始化"), ("discover", "登记种子"), ("status", "显示状态"),
                       ("report", "生成本地报告"), ("retry", "重新排入失败任务"),
                       ("verify", "校验本地 SQLite 和原件")):
        cmds.add_parser(name, help=desc)
    r = cmds.add_parser("run", help="离线发现与保存")
    r.add_argument("--limit", type=int, help="本次最大处理数，受配置上限约束")
    r.add_argument("--hours", type=float, help="最多运行多久；队列清空则提前退出")
    i = cmds.add_parser("import", help="离线归档文件、目录或 ZIP")
    i.add_argument("--path", type=Path, required=True)
    i.add_argument("--dry-run", action="store_true")
    live = cmds.add_parser("probe-http", help="显式运行 httpbin 单线程网络小测")
    live.add_argument("--confirm-live", action="store_true", required=True,
                      help="确认最多 3 次串行 GET，不启动采集")
    astronomy = cmds.add_parser("probe-astronomy", help="串行抓两家官方天文公开 JSON feed，各一页")
    astronomy.add_argument("--confirm-live", action="store_true", required=True,
                           help="确认最多四次串行 GET，不翻页、不下载媒体")
    forum = cmds.add_parser("probe-forum", help="仅检查一页公开 Cloudy Nights 样本，不保留论坛正文")
    forum.add_argument("--confirm-live", action="store_true", required=True)
    probe = cmds.add_parser("inspect-html", help="检查单个本地 HTML 样页，不联网")
    probe.add_argument("--file", required=True, type=Path)
    probe.add_argument("--url", required=True)
    s = cmds.add_parser("search", help="本地标题与正文简单匹配")
    s.add_argument("query")
    return p


def show(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True))


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        # Force valid UTF-8 for redirected reports and Chinese Windows terminals.
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if args.command == "inspect-html":
            show(inspect_page(args.file, args.url))
            return 0
        if args.command == "probe-forum":
            summary = run_forum_sample(args.data_dir.resolve() / "astronomy_probe")
            show(summary)
            return 0 if summary["outcome"] == "parsed" else 2
        if args.command == "probe-astronomy":
            summary = run_feeds(args.data_dir.resolve() / "astronomy_probe")
            show(summary)
            return 0 if any(s["outcome"] == "saved" for s in summary["sites"]) else 2
        if args.command == "probe-http":
            summary = run_probe(args.data_dir.resolve() / "http_probe")
            show(summary)
            return 0 if summary["result"] == "completed" else 2
        config = load_config(args.config)
        folder = args.data_dir.resolve()
        blobs = BlobStore(folder / "blobs")
        if args.command == "import":
            return import_command(args, folder, blobs, config.project)
        db = Store(folder / "hre.sqlite3")
        try:
            return dispatch(args, db, blobs, config, folder)
        finally:
            db.close()
    except (OSError, ValueError, sqlite3.Error, BadZipFile, RuntimeError, NotImplementedError) as exc:
        print(f"操作未完成：{exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("停止领取新任务。未完成租约到期后可重新运行。", file=sys.stderr)
        return 130


def import_command(args, folder, blobs, project):
    origin = args.path.resolve()
    if origin.is_dir() and (origin == folder or folder.is_relative_to(origin) or origin.is_relative_to(folder)):
        raise ValueError("导入目录与运行数据目录不得重叠")
    if origin.is_relative_to(folder):
        raise ValueError("不能将运行数据目录中的工作文件作为导入输入")
    records = sorted(import_local(args.path, blobs, dry_run=args.dry_run),
                     key=lambda r: (r["source"], r["sha"]))
    canonical = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in records)
    manifest = None
    if not args.dry_run:
        tag = hashlib.sha256(canonical.encode()).hexdigest()
        path = folder / "imports" / project / f"{tag}.jsonl"
        atomic_text(path, canonical)
        manifest = path.relative_to(folder).as_posix()
    show({"project": project, "dry_run": args.dry_run, "occurrences": len(records),
          "unique_blobs": len({r["sha"] for r in records}), "manifest": manifest})
    return 0


def dispatch(args, db, blobs, config, folder):
    cmd, project = args.command, config.project
    if cmd == "init":
        show({"project": project, "mode": "offline", "ready": True})
    elif cmd == "discover":
        show({"new_seed_tasks": discover(config, db)})
    elif cmd == "run":
        show(run(config, db, blobs, limit=args.limit, hours=args.hours))
    elif cmd == "status":
        show(db.status(project))
    elif cmd == "retry":
        show({"requeued_failed": db.retry(project)})
    elif cmd == "search":
        query = args.query.strip().casefold()
        if not query:
            raise ValueError("请输入非空检索词")
        show([{"url": p["url"], "sha": p["sha"], "title": p["title"]}
              for p in db.pages(project) if query in (p["title"] + "\n" + p["text"]).casefold()])
    elif cmd == "report":
        out = folder / "reports" / project
        write_report(out, project, db.status(project), db.pages(project))
        atomic_text(out / "LINKS.jsonl", "".join(json.dumps(link, ensure_ascii=False, sort_keys=True) + "\n"
                                                 for link in db.links(project)))
        show({"report": (out / "REPORT.md").relative_to(folder).as_posix()})
    elif cmd == "verify":
        check = db.verify()
        expected = {p["sha"] for p in db.pages(project)}
        imported = folder / "imports" / project
        for index in sorted(imported.glob("*.jsonl")):
            expected.update(json.loads(line)["sha"] for line in index.read_text(encoding="utf-8").splitlines() if line)
        errors = []
        for sha in sorted(expected):
            try:
                blobs.get(sha)
            except (OSError, ValueError):
                errors.append(sha)
        show({"db": check, "project": project, "referenced_blobs": len(expected),
              "missing_or_corrupt": errors})
        return 0 if check["ok"] and not errors else 2
    return 0
