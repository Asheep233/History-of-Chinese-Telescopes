"""Serial ESA intake. No redirects or retries."""
import json
import time
from datetime import datetime, timezone
from urllib import request
from .archive import BlobStore
from .astronomy_probe import AGENT, FEEDS, ROBOT_LIMIT, FEED_LIMIT, robots_rule
from .http_probe import NoRedirect, _result

URL = FEEDS[1][1]
ROBOTS = 'https://esahubble.org/robots.txt'


def acquire(root, target=URL):
    if target not in (URL, "https://esahubble.org/images/heic2607d/"):
        raise ValueError("policy_denied")
    root.mkdir(parents=True, exist_ok=True)
    blobs = BlobStore(root/'objects')
    opener = request.build_opener(NoRedirect())
    with (root/'active.lock').open('x') as lock:
        try:
            for url in (ROBOTS, target):
                row, raw = _result(url, opener, [], allowed_urls={url},
                                   body_limit=ROBOT_LIMIT if url == ROBOTS else FEED_LIMIT, agent=AGENT)
                row.update(utc=datetime.now(timezone.utc).isoformat(), final=url if raw else None)
                if raw and row.get('status') == 200:
                    row['blob'] = blobs.put(raw)
                with (root/'events.jsonl').open('a', encoding='utf8') as f:
                    print(json.dumps(row), file=f)
                if not raw or row.get('status') != 200:
                    raise ValueError(row)
                if url == ROBOTS:
                    ok, delay = robots_rule(raw, target)
                    if not ok or delay > 60 or row['content_type'] != 'text/plain':
                        raise ValueError('policy_denied')
                    time.sleep(max(delay, 5))
                elif target == URL and row['content_type'] != 'application/json':
                    raise ValueError('invalid_content')
            return row['blob']
        finally:
            lock.close()
            (root/'active.lock').unlink()
