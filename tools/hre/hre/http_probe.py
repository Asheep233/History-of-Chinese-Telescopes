"""One-shot, serial public HTTP smoke test. Not a crawler or a generic URL fetcher."""
import hashlib
from pathlib import Path
import time
from urllib import error, request, robotparser

from .archive import BlobStore
from .parse import parse_html
from .report import atomic_text
from .store import Store
import json

ORIGIN = "https://httpbin.org"
ROBOTS = ORIGIN + "/robots.txt"
SAMPLE = ORIGIN + "/html"
AGENT = "HRE-SerialSmoke/0.1 (manual low-volume transport test)"
BODY_LIMIT = 128 * 1024
MIN_INTERVAL = 2.0
PROJECT = "http_transport_smoke"


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _result(url, opener, log, *, allowed_urls=None, body_limit=BODY_LIMIT, agent=AGENT):
    # Only exact known testing URLs, no user-controlled or page-discovered destinations.
    if url not in (allowed_urls if allowed_urls is not None else {ROBOTS, SAMPLE}):
        raise ValueError("仅允许测试服务固定路径")
    row = {"url": url}
    start = time.monotonic()
    response = None
    try:
        response = opener.open(request.Request(url, headers={"User-Agent": agent,
                              "Accept": "text/plain,text/html,application/json", "Accept-Encoding": "identity"}), timeout=8)
        with response:
            row["status"] = response.status
            row["content_type"] = response.headers.get_content_type()
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                row["outcome"] = "unsupported_content_encoding"
                return row, None
            length = response.headers.get("Content-Length")
            if length and length.isdecimal() and int(length) > body_limit:
                row["outcome"] = "body_too_large"
                return row, None
            body = response.read(body_limit + 1)
        if len(body) > body_limit:
            row["outcome"] = "body_too_large"
            return row, None
        row.update(outcome="ok", bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
        return row, body
    except error.HTTPError as exc:
        row.update(status=exc.code, outcome="stopped_http_status")
        if exc.code in {429, 503}:
            row["retry_after"] = exc.headers.get("Retry-After")
        exc.close()
        return row, None
    except (OSError, error.URLError) as exc:
        reason = getattr(exc, "reason", exc)
        row.update(outcome="network_error", error=f"{type(reason).__name__}: {reason}"[:220])
        return row, None
    finally:
        row["elapsed_ms"] = round((time.monotonic()-start)*1000)
        log.append(row)


def _robots_accept(raw):
    # This test only supports simple literal robots rules; complex rules are a stop,
    # not silently interpreted as permission.
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return False, None
    if "<html" in text.lower():
        return False, None
    lines = [line.split("#",1)[0].strip() for line in text.splitlines()]
    rules = [(k.strip().lower(),v.strip()) for line in lines if ":" in line for k,_,v in [line.partition(":")]]
    if not any(k == "user-agent" for k,_ in rules):
        return False, None
    if any(k in {"allow", "disallow"} and ("*" in v or "$" in v) for k,v in rules):
        return False, None
    policy = robotparser.RobotFileParser(ROBOTS)
    policy.parse(lines)
    # Conservative group matching: only literal wildcard or our explicit robot.
    # Keep actual site-wide minimum; unknown noninteger directives stop.
    if any(k == "crawl-delay" and not v.isdecimal() for k,v in rules):
        return False, None
    rate = policy.request_rate(AGENT)
    pause = max(float(policy.crawl_delay(AGENT) or 0), MIN_INTERVAL,
                float(rate.seconds) if rate else 0)  # conservative full window
    return policy.can_fetch(AGENT, SAMPLE), pause


def run_probe(root: Path, *, opener=None, sleep=time.sleep) -> dict:
    """Maximum three sequential requests: robots + up to two identical HTML GETs."""
    wire = opener if opener is not None else request.build_opener(NoRedirect())
    log = []
    summary = {"concurrency":1, "automatic_retries":0, "requests":log, "mode":"httpbin_fixed_transport_test"}
    policy_row, robots = _result(ROBOTS, wire, log)
    if robots is None or policy_row["status"] != 200 or policy_row["content_type"] != "text/plain":
        summary["result"] = "stopped_unverified_robots"
        return _save(root, summary)
    allowed, interval = _robots_accept(robots)
    summary["minimum_interval_seconds"] = interval
    if not allowed or interval > 10:
        summary["result"] = "stopped_policy_or_interval"
        return _save(root, summary)

    shas = []
    blobs = BlobStore(root / "blobs")
    db = None
    try:
        for _ in range(2):
            sleep(interval)
            row, raw = _result(SAMPLE, wire, log)
            if raw is None or row.get("status") != 200 or row.get("content_type") != "text/html":
                break
            parsed = parse_html(raw, SAMPLE)
            if not parsed["text"] or "<html" not in raw[:8192].lower().decode("ascii",errors="ignore"):
                row["outcome"] = "invalid_html"
                break
            sha = blobs.put(raw)
            if db is None:
                db = Store(root / "probe.sqlite3")
            row["new_page_version"] = db.record_page(PROJECT,SAMPLE,sha,parsed["title"],
                                                     parsed["text"],parsed["encoding"],[])
            if blobs.get(sha) != raw:
                raise RuntimeError("原件回读不一致")
            shas.append(sha)
        summary["verified_html_responses"] = len(shas)
        summary["unique_payloads_this_run"] = len(set(shas))
        summary["identical_repeat"] = len(shas) == 2 and shas[0] == shas[1]
        summary["db_versions"] = db.status(PROJECT)["page_versions"] if db else 0
        summary["result"] = "completed" if len(shas) == 2 else "stopped_partial"
    finally:
        if db:
            db.close()
    return _save(root, summary)


def _save(root, summary):
    atomic_text(root / "probe-report.json", json.dumps(summary, ensure_ascii=False, indent=2)+"\n")
    return summary
