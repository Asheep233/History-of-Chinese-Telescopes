"""Reviewed sources only. A link never grants access."""
import re
from urllib.parse import urlsplit,urljoin,parse_qs
from bs4 import BeautifulSoup
from .industry_fetch import TARGETS

PDF_URL='https://www.firstlightoptics.com/user/reviews/sky_at_night_evostar_72ed_review.pdf'
REGISTRY={
    'www.firstlightoptics.com':('pdf',re.escape(urlsplit(PDF_URL).path),()),
    'www.sharpstar-optics.com':('manufacturer',r'/Products_1/[A-Za-z0-9_-]{1,48}\.html',()),
    'urbanastrophotography.com':('review',re.escape(urlsplit(TARGETS['urban']).path),()),
    'www.astroshop.eu':('dealer',r'/telescopes/askar-[a-z0-9-]{1,120}/p,[0-9]{1,8}',('affiliate_id',)),
    'www.highpointscientific.com':('dealer',r'/askar-[a-z0-9-]{1,140}',('rfsn',)),
}
ALIASES=('Askar','阿斯卡','阿斯卡折射镜','折射镜','Refraktor','Askar Refraktor','refractor','Askar refractor')


def normalize(query):
    value=' '.join(query.strip().split())
    for alias in sorted(ALIASES,key=len,reverse=True):
        value=re.sub('^'+re.escape(alias)+r'[\s-]*','',value,flags=re.I)
        value=re.sub(r'[\s-]*'+re.escape(alias)+'$','',value,flags=re.I)
    return re.sub(r'^(FRA)[ -](?=\d)',r'\1',value,flags=re.I).upper()


def allowed(url):
    try:
        u=urlsplit(url)
        return (u.netloc in REGISTRY and url=='https://'+u.netloc+u.path
                and bool(re.fullmatch(REGISTRY[u.netloc][1],u.path)))
    except ValueError:
        return False


def crosslinks(parent,raw,model):
    if parent!=TARGETS['urban']:
        return
    soup=BeautifulSoup(raw.decode('utf8'),'html.parser')
    for i,a in enumerate(soup.select('a[href]')):
        try:
            u=urlsplit(urljoin(parent,a['href']))
            if u.netloc not in REGISTRY or REGISTRY[u.netloc][0]!='dealer':
                continue
            if set(parse_qs(u.query,keep_blank_values=True))-set(REGISTRY[u.netloc][2]):
                continue
            direct=u._replace(query='',fragment='').geturl()
            if allowed(direct) and re.search(r'\b'+re.escape(model)+r'\b',u.path,re.I):
                yield i,a.get_text(' ',strip=True),direct
        except ValueError:
            continue


def search_rows(db,query):
    model=normalize(query)
    if not re.fullmatch(r'FRA\d{3}(?:PRO|C)?|107PHQ|72ED',model):
        raise ValueError('invalid search model')
    return db.execute('SELECT ident,origin,description FROM model_index WHERE model_index MATCH ? ORDER BY ident',
                      ('model:"'+model+'"',)).fetchall()

