"""Offline HTML text extraction and provenance-preserving link discovery."""
import codecs
import re
from html.parser import HTMLParser
from pathlib import PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit

_TRACK = {'utm_source','utm_medium','utm_campaign','utm_term','utm_content','utm_id','gclid','fbclid'}
_ASSETS = set('.pdf .jpg .jpeg .png .webp .gif .bmp .tif .tiff .zip .rar .7z .doc .docx .xls .xlsx .ppt .pptx'.split())


def canonical_url(url: str) -> str:
    if not url or any(ord(c) <= 32 or ord(c) == 127 or c == '\\' for c in url):
        raise ValueError("invalid URL characters")
    try:
        u = urlsplit(url)
        scheme = u.scheme.lower()
        if scheme not in {'http','https'} or not u.hostname or u.username is not None:
            raise ValueError("requires an HTTP(S) URL without credentials")
        host = u.hostname.encode('idna').decode().lower()
        port = u.port
        authority = f'[{host}]' if ':' in host else host
        if port is not None and port != {'http':80, 'https':443}[scheme]:
            authority += f':{port}'
        # Preserve order, existing escaping, repeated keys and blank fields.
        query = '&'.join(p for p in u.query.split('&') if unquote(p.partition('=')[0]).lower() not in _TRACK)
        return urlunsplit((scheme, authority, u.path or '/', query, ''))
    except (UnicodeError, ValueError) as exc:
        raise ValueError(f"invalid HTTP(S) URL: {url!r}") from exc


def _decode(raw, declared):
    names = []
    if raw.startswith(codecs.BOM_UTF8):
        names.append('utf-8-sig')
    elif raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        names.append('utf-16')
    if declared:
        names.append(declared)
    meta = re.search(rb'<meta\b[^>]*?charset\s*=\s*["\']?([\w.-]+)', raw[:8192], re.I)
    if meta:
        names.append(meta.group(1).decode('ascii'))
    names.extend(('utf-8', 'gb18030'))
    for name in names:
        try:
            name = codecs.lookup(name).name
            return raw.decode(name), name
        except (LookupError, UnicodeError):
            pass
    return raw.decode('utf-8', errors='replace'), 'utf-8'


class _Parser(HTMLParser):
    _skip = {'script','style','nav','noscript','template','head'}
    _block = {'p','div','br','article','section','li','h1','h2','h3','h4','tr','pre','hr','blockquote'}

    def __init__(self, url):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.title = []
        self.output = []
        self.links = []
        self.skip = []
        self.in_title = False
        self.anchor = None

    def _add(self, href, label='', asset=False):
        if not href or href.lstrip().startswith('#'):
            return
        try:
            absolute = urljoin(self.url, href.strip())
            url = canonical_url(absolute)
        except ValueError:
            return
        u = urlsplit(url)
        kind = 'external' if u.netloc != urlsplit(self.url).netloc else 'page'
        if kind != 'external' and (asset or PurePosixPath(u.path).suffix.lower() in _ASSETS):
            kind = 'asset'
        self.links.append(dict(url=url, kind=kind, label=' '.join(label.split()), href_raw=href, fragment=urlsplit(absolute).fragment))

    def _flush_anchor(self):
        if self.anchor:
            href, labels = self.anchor
            self._add(href, ' '.join(labels))
            self.anchor = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.in_title = True
        if tag in self._skip:
            self.skip.append(tag)
        if self.skip:
            return
        if tag in self._block:
            self.output.append('\n')
        if tag == 'blockquote':
            self.output.append('[引用] ')
        if tag == 'a':
            self._flush_anchor()
            self.anchor = (attrs.get('href'), [])
        if tag == 'img':
            self._add(attrs.get('src'), attrs.get('alt') or '', asset=True)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if self.skip:
            if tag in self.skip:
                while self.skip.pop() != tag:
                    pass
            return
        if tag == 'a':
            self._flush_anchor()
        if tag in self._block:
            self.output.append('\n')

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)
        if not self.skip and not self.in_title:
            self.output.append(data)
            if self.anchor:
                self.anchor[1].append(data)


def parse_html(raw: bytes, url: str, *, encoding: str | None = None) -> dict:
    text, used_encoding = _decode(raw, encoding)
    parser = _Parser(canonical_url(url))
    parser.feed(text)
    parser.close()
    parser._flush_anchor()
    lines = (' '.join(line.split()) for line in ''.join(parser.output).splitlines())
    return dict(title=' '.join(''.join(parser.title).split()), text='\n'.join(line for line in lines if line), encoding=used_encoding, links=parser.links)
