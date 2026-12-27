"""Local Invision page adapter, based on two sampled public DOM structures."""
from dataclasses import dataclass, field
from html.parser import HTMLParser
import re
from urllib.parse import urljoin, urlsplit
from .parse import _decode, canonical_url

_VOID = set("area base br col embed hr img input link meta param source track wbr".split())
_IGNORE = {"script", "style", "template", "noscript", "nav"}
_BLOCK = {"p", "div", "article", "ul", "ol", "li", "pre", "br", "blockquote", "tr"}


@dataclass
class Node:
    tag: str
    attrs: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def walk(self, excluded=frozenset()):
        if self.tag in excluded:
            return
        yield self
        for child in self.children:
            if isinstance(child, Node):
                yield from child.walk(excluded)

    def text(self, excluded=frozenset()):
        if self.tag in excluded:
            return ""
        bits = [item.text(excluded) if isinstance(item, Node) else item for item in self.children]
        body = "".join(bits)
        return " " + body + " " if self.tag in _BLOCK else body


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        item = Node(tag, {k:v or "" for k,v in attrs})
        self.stack[-1].children.append(item)
        if tag not in _VOID:
            self.stack.append(item)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def _compact(text):
    return " ".join(text.split())


def _date(nodes):
    return next((n.attrs["datetime"] for n in nodes if n.tag == "time" and n.attrs.get("datetime")), None)


def extract_posts(raw: bytes, page_url: str) -> list[dict]:
    """Return post candidates; missing fields are None, and quotes stay separate."""
    url = canonical_url(page_url)
    raw_text, _ = _decode(raw, None)
    parser = Tree()
    parser.feed(raw_text); parser.close()
    posts = []
    for outer in parser.root.walk(_IGNORE):
        match = re.fullmatch(r"elComment_(\d+)", outer.attrs.get("id",""))
        if outer.tag != "article" or not match:
            continue
        pid = match.group(1)
        nodes = list(outer.walk(_IGNORE))
        body = next((n for n in nodes if n.attrs.get("data-role") == "commentContent"), None)
        if body is None:
            continue
        excluded = {id(n) for n in body.walk()}
        rest = [n for n in nodes if id(n) not in excluded]
        author_node = next((n for n in rest if "cAuthorPane_author" in n.attrs.get("class","").split()), None)
        if author_node is None:
            author_node = next((a for n in rest if n.tag == "h3" for a in n.walk(_IGNORE)
                                if a.tag=="a" and _compact(a.text())), None)
        author = _compact(author_node.text(_IGNORE)) if author_node else None
        wrap = next((n for n in rest if n.attrs.get("id") == f"comment-{pid}_wrap"), None)
        # Do not mistake membership or quoted times for the posting date. If no
        # wrapper exists, only a time under article header is accepted.
        date = _date(n for n in wrap.walk(_IGNORE) if id(n) not in excluded) if wrap else None
        if not date:
            date = _date(t for h in rest if h.tag=="header" for t in h.walk(_IGNORE | {"aside"})
                         if id(t) not in excluded)
        permalink = None
        for n in rest:
            if n.tag != "a":
                continue
            href = n.attrs.get("href","")
            if re.search(rf"(?:#(?:findComment-|elComment_|comment-)|[?&]comment=){pid}(?!\d)",href):
                candidate = urljoin(url, href)
                try:
                    canonical_url(candidate)
                    if urlsplit(candidate).netloc == urlsplit(url).netloc:
                        permalink = candidate
                        break
                except ValueError:
                    pass
        quotes = [{"author_hint":n.attrs.get("data-ipsquote-username") or None,
                   "cite_hint":n.attrs.get("data-cite") or None,"text":_compact(n.text(_IGNORE))}
                  for n in body.walk(_IGNORE) if n.tag == "blockquote"]
        posts.append(dict(post_id=pid, author=author or None, datetime_raw=date,
                          permalink=permalink, locator=f"#elComment_{pid}",
                          text=_compact(body.text(_IGNORE | {"blockquote","aside"})), quotes=quotes))
    return posts
