"""Local prototype reports; does not infer historical claims from text."""
import json
from pathlib import Path
import tempfile


def atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=path.parent, prefix=".hre-", delete=False, mode="w", encoding="utf-8"
        ) as f:
            temp_name = f.name
            f.write(text)
        Path(temp_name).replace(path)
    finally:
        if temp_name:
            Path(temp_name).unlink(missing_ok=True)


def write_report(folder: Path, project: str, stats: dict, pages: list[dict]) -> None:
    # JSONL is for internal reuse only. No source text in the Markdown index.
    lines = ["# HRE 离线原型报告", "",
             "本报告是本地处理索引，不判断内容真伪。内置演示全部是合成，不是史料。", "",
             f"- 项目：{project}", f"- 输出页版本：{len(pages)}", "", "## 队列与存储", ""]
    lines.extend(f"- {k}: {v}" for k, v in sorted(stats.items()))
    lines.extend(["", "## 原件定位（URL 与 SHA-256）", ""])
    for p in pages:
        lines.append(f"- `{p['url']}` → `{p['sha']}`")
    atomic_text(folder / "REPORT.md", "\n".join(lines) + "\n")
    atomic_text(folder / "PAGES.jsonl", "".join(json.dumps(p, ensure_ascii=False, sort_keys=True) + "\n" for p in pages))
