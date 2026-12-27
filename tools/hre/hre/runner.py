"""Run a finite, resumable traversal over local HTML fixtures."""
import time
from .archive import BlobStore
from .config import Config
from .parse import canonical_url, parse_html
from .store import Store
from .transport import FixtureTransport


def discover(config: Config, db: Store) -> int:
    FixtureTransport(config)  # validate boundary before adding anything
    return sum(db.enqueue(config.project, canonical_url(seed)) for seed in config.seeds)


def run(config: Config, db: Store, blobs: BlobStore, *, limit=None, hours=None) -> dict:
    transport = FixtureTransport(config)
    if limit is not None and limit <= 0:
        raise ValueError("--limit 必须大于零")
    if hours is not None and not 0 < hours <= 24:
        raise ValueError("--hours 须大于 0 且不超过 24")
    discover(config, db)
    budget = min(config.max_tasks, limit) if limit is not None else config.max_tasks
    deadline = time.monotonic() + hours * 3600 if hours is not None else float("inf")
    result = dict(attempted=0, completed=0, blocked=0, failed=0, stale=0)
    for _ in range(budget):
        if time.monotonic() >= deadline:
            break
        task = db.claim(config.project)
        if task is None:
            break
        result["attempted"] += 1
        outcome = "stale"
        try:
            url = task["url"]
            if url not in transport.paths or task["depth"] > config.max_depth:
                if db.finish(task["id"], task["token"], status="blocked", error="local_policy"):
                    outcome = "blocked"
            else:
                raw = transport.read(url)
                sha = blobs.put(raw)
                parsed = parse_html(raw, url)
                targets = sorted({link["url"] for link in parsed["links"]
                                  if link["kind"] == "page" and link["url"] in transport.paths
                                  and task["depth"] < config.max_depth})
                if db.complete_page(config.project, task, sha, parsed, targets):
                    outcome = "completed"
        except (OSError, ValueError) as exc:
            if db.finish(task["id"], task["token"], status="failed", error=type(exc).__name__):
                outcome = "failed"
        result[outcome] += 1
    return result
