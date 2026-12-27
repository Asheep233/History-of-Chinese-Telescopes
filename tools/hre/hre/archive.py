"""Offline content-addressed storage and bounded import. No archive extraction."""
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import zipfile

MAX_FILE = 16 * 1024 * 1024
MAX_TOTAL = 64 * 1024 * 1024
MAX_ENTRIES = 1000
MAX_RATIO = 200


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class BlobStore:
    def __init__(self, root: Path):
        self.root = Path(root)

    def _path(self, sha: str) -> Path:
        if not re.fullmatch(r"[a-f0-9]{64}", sha):
            raise ValueError("invalid SHA-256")
        p = self.root / sha[:2] / sha
        if any(x.is_symlink() for x in (self.root, p.parent, p)):
            raise ValueError("symlink in blob path")
        return p

    def get(self, sha: str) -> bytes:
        p = self._path(sha)
        with p.open("rb") as fp:
            data = fp.read(MAX_FILE + 1)
        if len(data) > MAX_FILE or digest(data) != sha:
            raise ValueError(f"corrupt blob: {sha}")
        return data

    def put(self, data: bytes) -> str:
        if len(data) > MAX_FILE:
            raise ValueError("blob too large")
        sha = digest(data)
        p = self._path(sha)
        if p.exists():
            self.get(sha)
            return sha
        p.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".blob-", dir=p.parent)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, p)
        finally:
            Path(tmp).unlink(missing_ok=True)
        return sha


def _name(name: str) -> str:
    parts = name.rstrip("/").split("/")
    if "\\" in name or ":" in name or any(
        not p or p in {".", ".."} or p.rstrip(" .") != p or
        any(ord(c) < 32 for c in p) or
        p.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL",
                                     *(f"{x}{n}" for x in ("COM","LPT") for n in range(1, 10))}
        for p in parts
    ):
        raise ValueError(f"unsafe ZIP member: {name!r}")
    return PurePosixPath(*parts).as_posix()


def import_local(path: Path, store: BlobStore, *, dry_run: bool = False) -> list[dict]:
    """Plan/hash all input before writing; keep absolute file occurrence and ZIP member.

    ZIP is not extracted, nested archives are retained only as bytes, and all formats
    other than ZIP are byte-preserved, not structurally interpreted.
    """
    path = Path(path)
    if path.is_symlink() or not (path.is_file() or path.is_dir()):
        raise ValueError("input must be a file or directory, not a symlink")
    root = path.resolve()
    paths = []
    if root.is_dir():
        for folder, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = sorted(d for d in dirs if not (Path(folder) / d).is_symlink()
                             and (Path(folder) / d).resolve() != store.root.resolve())
            for name in sorted(files):
                p = Path(folder) / name
                if not p.is_symlink() and p.is_file():
                    paths.append(p)
                    if len(paths) > MAX_ENTRIES:
                        raise ValueError("too many input files")
    else:
        paths.append(root)

    staged = []
    total = 0

    def add(fp, source, size, **meta):
        nonlocal total
        if size > MAX_FILE or total + size > MAX_TOTAL or len(staged) >= MAX_ENTRIES:
            raise ValueError("import byte or entry budget exceeded")
        data = fp.read(size + 1)
        if len(data) != size:
            raise ValueError("truncated or changed input")
        total += size
        staged.append((dict(source=source, size=size, sha=digest(data), **meta), data))

    for p in paths:
        if p.suffix.lower() != ".zip":
            with p.open("rb") as fp:
                add(fp, str(p), os.fstat(fp.fileno()).st_size, kind="file")
            continue
        if p.stat().st_size > MAX_TOTAL:
            raise ValueError("ZIP container exceeds budget")
        with zipfile.ZipFile(p) as z:
            items = z.infolist()
            if len(items) > MAX_ENTRIES - len(staged):
                raise ValueError("ZIP entry budget exceeded")
            seen = set()
            plan = []
            planned_bytes = total
            for item in items:
                name = _name(item.orig_filename)
                key = name.casefold()
                mode = stat.S_IFMT(item.external_attr >> 16)
                if key in seen or mode not in {0, stat.S_IFREG, stat.S_IFDIR} or item.flag_bits & 1:
                    raise ValueError("duplicate, special, or encrypted ZIP member")
                seen.add(key)
                if item.is_dir():
                    continue
                if (item.file_size > MAX_FILE or item.file_size > max(1,item.compress_size)*MAX_RATIO
                        or item.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}):
                    raise ValueError("ZIP member exceeds safety policy")
                planned_bytes += item.file_size
                if planned_bytes > MAX_TOTAL:
                    raise ValueError("ZIP expansion exceeds budget")
                plan.append((item, name))
            for item, name in plan:
                with z.open(item) as fp:
                    add(fp, f"{p}!/{name}", item.file_size, kind="zip_member",
                        archive=str(p), member=name)
    if not dry_run:
        for rec, data in staged:
            store.put(data)
    return [rec for rec, _ in staged]
