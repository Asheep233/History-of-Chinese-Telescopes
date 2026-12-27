"""Offline allow-list transport. URLs are labels; they never trigger I/O to a network."""
from pathlib import Path
from urllib.parse import urlsplit
from .config import Config
from .parse import canonical_url


class FixtureTransport:
    def __init__(self, config: Config):
        self.config = config
        self.paths: dict[str, Path] = {}
        for url, rel in config.pages.items():
            key = canonical_url(url)
            url_parts = urlsplit(key)
            if not url_parts.hostname or not url_parts.hostname.endswith(".invalid"):
                raise ValueError("离线演示 URL 必须使用保留域 .invalid")
            target = (config.root / rel).resolve()
            if not target.is_relative_to(config.root) or Path(rel).is_absolute():
                raise ValueError("本地数据文件必须在配置目录以内")
            if key in self.paths:
                raise ValueError("配置有重复的规范化地址")
            self.paths[key] = target

    def read(self, url: str) -> bytes:
        target = self.paths.get(canonical_url(url))
        if target is None:
            raise ValueError("地址不在配置的本地映射中")
        with target.open("rb") as f:
            raw = f.read(self.config.max_page_bytes + 1)
        if len(raw) > self.config.max_page_bytes:
            raise ValueError("本地页面超出字节上限")
        return raw
