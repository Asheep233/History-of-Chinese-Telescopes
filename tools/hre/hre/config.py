"""Strict, dependency-free offline project configuration."""
from dataclasses import dataclass
from pathlib import Path
import json
import re


@dataclass(frozen=True)
class Config:
    project: str
    pages: dict[str, str]
    seeds: tuple[str, ...]
    max_depth: int
    max_tasks: int
    max_page_bytes: int
    root: Path


def load_config(file: Path) -> Config:
    file = file.resolve()
    spec = json.loads(file.read_text(encoding="utf-8-sig"))
    if not isinstance(spec, dict):
        raise ValueError("配置必须为 JSON 对象")
    expected = {"project", "mode", "pages", "seeds", "max_depth", "max_tasks", "max_page_bytes"}
    if set(spec) - expected or spec.get("mode") != "offline":
        raise ValueError("只允许已知配置字段及 offline 模式")
    project = spec.get("project")
    if not isinstance(project, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", project):
        raise ValueError("project：须为 1–48 位英数、下划线或连字符")
    pages, seeds = spec.get("pages"), spec.get("seeds")
    if not isinstance(pages, dict) or not pages or not all(isinstance(v, str) and v for v in pages.values()):
        raise ValueError("pages：须明确映射虚构 URL 到本地文件")
    if not isinstance(seeds, list) or not seeds or not all(isinstance(x, str) and x in pages for x in seeds):
        raise ValueError("seeds：须引用 pages 中已有 URL")
    def number(name, default, low, high):
        n = spec.get(name, default)
        if type(n) is not int or not low <= n <= high:
            raise ValueError(f"{name}：须为 {low}–{high} 的整数")
        return n
    return Config(project, pages, tuple(seeds),
                  number("max_depth", 3, 0, 20),
                  number("max_tasks", 30, 1, 10000),
                  number("max_page_bytes", 2000000, 1, 16777216), file.parent)
