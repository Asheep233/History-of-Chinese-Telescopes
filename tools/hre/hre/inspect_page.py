"""Read a local sample and report structural signals, never fetch a URL."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit
from .parse import canonical_url, parse_html, _decode
from .invision import extract_posts, Tree

MAX_SAMPLE = 4 * 1024 * 1024


class Signals(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found = Counter()
        self._suppress = None

    def handle_starttag(self, tag, attributes):
        if self._suppress:
            return
        if tag in {"script", "style", "template", "noscript"}:
            self._suppress = tag
            return
        self._count(tag, attributes)

    def handle_endtag(self, tag):
        if tag == self._suppress:
            self._suppress = None

    def handle_startendtag(self, tag, attributes):
        if not self._suppress and tag not in {"script", "style", "template", "noscript"}:
            self._count(tag, attributes)

    def _count(self, tag, attributes):
        a = dict(attributes)
        classes = set((a.get("class") or "").split())
        ident = a.get("id") or ""
        href = a.get("href") or ""
        if tag in {"h1", "article", "main", "table", "dt", "blockquote", "time"}:
            self.found[tag] += 1
        if tag == "time" and a.get("datetime"):
            self.found["machine_time"] += 1
        if tag == "meta" and (a.get("property") == "og:title" or a.get("name") == "description"):
            self.found["product_or_page_meta"] += 1
        if "ipsComment" in classes or "cPost" in classes:
            self.found["invision_post_candidate"] += 1
        if a.get("data-role") == "commentContent" or {"ipsType_richText", "cPost_contentWrap"} & classes:
            self.found["invision_content_candidate"] += 1
        if tag == "blockquote" and ("data-ipsquote" in a or a.get("data-ipsquote-contentcommentid")):
            self.found["invision_quote_candidate"] += 1
        if re.fullmatch(r"(?:elComment_|comment-)\d+", ident):
            self.found["invision_permalink_id"] += 1
        if tag == "a" and re.search(r"(?:#(?:comment-|elComment_|findComment-)|[?&]do=findComment&comment=)\d+", href):
            self.found["invision_permalink_links"] += 1
        if re.fullmatch(r"post_(?:\d+)|postmessage_\d+", ident):
            self.found["discuz_post_or_body"] += 1
        if re.fullmatch(r"postmessage_\d+", ident) or "t_f" in classes:
            self.found["discuz_body_candidate"] += 1
        if ident in {"wm-ipp", "wm-ipp-base"}:
            self.found["wayback_toolbar"] += 1


def inspect_page(path: Path, page_url: str) -> dict:
    url = canonical_url(page_url)
    with path.open("rb") as fp:
        raw = fp.read(MAX_SAMPLE + 1)
    if not raw or len(raw) > MAX_SAMPLE:
        raise ValueError("本地 HTML 样页为空或超出 4 MiB")
    text, _ = _decode(raw, None)
    if not re.search(r"<(?:!doctype\s+html\b|html\b|head\b|title\b|main\b|article\b|body\b)", text[:8192], re.I):
        raise ValueError("无法确认本地输入为 HTML 页面样本")
    struct = Signals()
    struct.feed(text); struct.close()
    parsed = parse_html(raw, url)
    domain = urlsplit(url)
    archive = None
    if domain.hostname == "web.archive.org":
        match = re.match(r"/web/(\d{14})(?:[a-z_]+)?/(https?://.+)", domain.path)
        if match:
            original = match.group(2) + (f"?{domain.query}" if domain.query else "")
            archive = {"capture_stamp_from_url":match.group(1), "original_url_from_replay":original,
                       "content_publication_date":None}
    title = parsed["title"]
    title_lower = title.casefold()
    gate = any(x in title_lower for x in ("just a moment", "access denied", "service unavailable", "forbidden",
                                           "attention required", "登录", "验证", "bad gateway"))
    if gate or len(parsed["text"]) < 30:
        overall = "possible_gate_or_empty"
    elif struct.found["invision_content_candidate"] and (
            struct.found["invision_post_candidate"] or struct.found["invision_permalink_id"]):
        overall = "invision_candidate"
    elif struct.found["discuz_body_candidate"] and struct.found["discuz_post_or_body"]:
        overall = "discuz_candidate"
    else:
        overall = "generic_only"
    structural = None
    html_parser = Tree()
    html_parser.feed(text); html_parser.close()
    tree = list(html_parser.root.walk({"script","style","template","noscript","nav"}))
    product = next((n for n in tree if n.attrs.get("id") == "shopify-section-static-product"),None)
    if product:
        scoped = list(product.walk({"nav","script","style","template","noscript"}))
        structural = {"scope":"shopify-section-static-product",
                      "heading_count":sum(n.tag=="h1" for n in scoped),
                      "spec_table_count":sum(n.tag=="table" and "spec-table" in n.attrs.get("class","").split() for n in scoped)}
    elif archive:
        content = next((n for n in tree if n.attrs.get("id")=="content"), None)
        if content:
            names = [" ".join(n.text().split()) for n in content.walk({"script","nav","style"})
                     if n.tag=="h1" and n.text().strip()]
            structural = {"scope":"content", "heading_count":len(names),
                          "distinct_headings":len(dict.fromkeys(names)), "records_are_unverified":True}
    posts = extract_posts(raw,url) if overall == "invision_candidate" else []
    post_summary = {"posts":len(posts), "with_author":sum(bool(p["author"]) for p in posts),
                    "with_datetime":sum(bool(p["datetime_raw"]) for p in posts),
                    "with_permalink":sum(bool(p["permalink"]) for p in posts),
                    "quote_blocks":sum(len(p["quotes"]) for p in posts)}
    return {"content_scope":structural,"invision_summary":post_summary,"probe_kind":"local_html_only", "automatic_access_permission":"not_assessed",
            "status":overall, "page_url": url,"title":title,"bytes":len(raw),
            "encoding":parsed["encoding"],"text_chars":len(parsed["text"]),
            "links":dict(Counter(row["kind"] for row in parsed["links"])),
            "signals":dict(struct.found), "archive":archive}
