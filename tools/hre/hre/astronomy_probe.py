"""Bounded sequential fetch of two official astronomical metadata feeds."""
import json
import re
import time
from urllib import request
from urllib.parse import urlsplit

from .archive import BlobStore
from .http_probe import NoRedirect, _result
from .report import atomic_text

AGENT = "HRE-AstronomyFeedTest/0.1 (manual serial public feed check)"
BOT = "hre-astronomyfeedtest"
FEEDS = (
    ("ESO", "https://www.eso.org/public/images/d2d/"),
    ("ESA/Hubble", "https://esahubble.org/images/d2d/"),
)
ROBOT_LIMIT = 128 * 1024
FEED_LIMIT = 2 * 1024 * 1024


def robots_rule(raw: bytes, url: str) -> tuple[bool, float]:
    """Small conservative robots reader for known, fixed paths (no query/encoded paths)."""
    lines = raw.decode("utf-8-sig").splitlines()
    groups = []
    agents, directives = [], []
    for line in lines:
        key, sep, value = line.split("#", 1)[0].partition(":")
        if not sep:
            continue
        key, value = key.strip().casefold(), value.strip()
        if key == "user-agent":
            if directives:
                groups.append((agents, directives))
                agents, directives = [], []
            agents.append(value.casefold())
        elif agents and key in {"allow","disallow","crawl-delay","request-rate"}:
            directives.append((key,value))
    if agents:
        groups.append((agents, directives))
    if not groups or b"<html" in raw[:1024].lower():
        return False, 2.0
    # Respect all applicable groups conservatively; a broad group is not used
    # to justify overriding a narrower disallow (nor vice versa).
    path = urlsplit(url).path
    delay = 2.0
    for agents, directives in groups:
        if not any(x == "*" or x and x in BOT for x in agents):
            continue
        matches = []
        for key, val in directives:
            if key == "crawl-delay":
                if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?",val):
                    return False,delay
                delay = max(delay,float(val))
            elif key == "request-rate":
                match = re.fullmatch(r"([0-9]+)/([0-9]+)",val)
                if not match or not int(match[1]):
                    return False,delay
                delay = max(delay,float(match[2]))
            elif val:
                if not val.startswith("/") or len(val)>1024 or "%" in val:
                    # Reject ambiguous policy rather than risk misinterpreting it.
                    return False,delay
                anchored = val.endswith("$")
                stem = val[:-1] if anchored else val
                pattern = "^" + ".*".join(re.escape(part) for part in stem.split("*")) + ("$" if anchored else "")
                if re.search(pattern,path):
                    matches.append((len(stem.replace("*","")),key=="allow"))
        if matches and not max(matches)[1]:
            return False,delay
    return True,delay


def run_feeds(root, *, opener=None, sleep=time.sleep):
    opener = opener if opener is not None else request.build_opener(NoRedirect())
    log, sites = [], []
    blobs = BlobStore(root/"blobs")
    for site, url in FEEDS:
        u = urlsplit(url)
        robots_url = f"https://{u.netloc}/robots.txt"
        if log:
            sleep(2)
        row, rules = _result(robots_url,opener,log,allowed_urls={robots_url},
                             body_limit=ROBOT_LIMIT,agent=AGENT)
        record = {"site":site,"url":url}
        sites.append(record)
        if rules is None or row.get("status") != 200 or row.get("content_type") != "text/plain":
            record["outcome"] = "robots_unverified"
            continue
        try:
            allowed, interval = robots_rule(rules,url)
        except UnicodeDecodeError:
            allowed,interval = False,2.0
        if not allowed or interval > 10:
            record["outcome"] = "stopped_at_policy"
            continue
        sleep(interval)
        row, body = _result(url,opener,log,allowed_urls={url},body_limit=FEED_LIMIT,agent=AGENT)
        if body is None or row.get("status") != 200 or row.get("content_type") != "application/json":
            record["outcome"] = "feed_unverified"
            continue
        try:
            data = json.loads(body)
            items = data.get("Collections") if isinstance(data,dict) else None
            if not isinstance(items,list) or not items or not all(isinstance(x,dict) for x in items):
                raise ValueError("unexpected collections")
        except (ValueError, UnicodeError):
            record["outcome"] = "invalid_feed"
            continue
        sha = blobs.put(body)
        if blobs.get(sha) != body:
            raise RuntimeError("原件读回验证失败")
        record.update(outcome="saved",bytes=len(body),sha256=sha,feed_rows=len(items),
                      rows_with_id=sum(bool(item.get("ID")) for item in items),
                      rows_with_reference_url=sum(bool(item.get("ReferenceURL")) for item in items))
    summary={"concurrency":1,"retries":0,"followed_pagination":False,"downloaded_media":False,
             "requests":log,"sites":sites}
    atomic_text(root/"report.json",json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    return summary

def run_forum_sample(root, *, opener=None, sleep=time.sleep):
    """Opt-in, one public CN topic only. Do not retain forum HTML or member data."""
    from .invision import extract_posts
    from .parse import parse_html

    robots_url = "https://www.cloudynights.com/robots.txt"
    url = "https://www.cloudynights.com/forums/topic/316956-explore-scientific-127ed-apo-focuser-issues/"
    opener = opener if opener is not None else request.build_opener(NoRedirect())
    log = []
    summary = {"concurrency":1,"retries":0,"retained_forum_html":False,"requests":log,"url":url}
    row, rules = _result(robots_url,opener,log,allowed_urls={robots_url},body_limit=ROBOT_LIMIT,agent=AGENT)
    if rules is None or row.get("status")!=200 or row.get("content_type")!="text/plain":
        summary["outcome"] = "robots_unverified"
    else:
        try:
            allowed, interval = robots_rule(rules,url)
        except UnicodeDecodeError:
            allowed, interval = False, 2.0
        if not allowed or interval>10:
            summary["outcome"]="stopped_at_policy"
        else:
            sleep(interval)
            row, body = _result(url,opener,log,allowed_urls={url},body_limit=FEED_LIMIT,agent=AGENT)
            if body is None or row.get("status") != 200 or row.get("content_type")!="text/html":
                summary["outcome"]="forum_unverified"
            else:
                # Only record parser counters, never member names or bodies.
                title = parse_html(body,url)["title"].casefold()
                stop_titles = ("just a moment","access denied","attention required","sign in","login")
                posts = [] if any(word in title for word in stop_titles) else extract_posts(body,url)
                summary.update(outcome="parsed" if posts else "no_verified_post_structure",
                               posts=len(posts), posts_with_body=sum(bool(p["text"]) for p in posts),
                               posts_with_datetime=sum(bool(p["datetime_raw"]) for p in posts))
    atomic_text(root/"forum-report.json",json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    return summary
