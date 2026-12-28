"""Check the actual Pages artifact with Python's standard library only."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import re
import xml.etree.ElementTree as ET
import argparse

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--dist', type=Path, default=ROOT / 'dist')
parser.add_argument('--base-url', default='https://linkus.ai.kr')
parser.add_argument('--report', type=Path, default=ROOT / 'docs/deploy-check.json')
args = parser.parse_args()
DIST = args.dist.resolve()
DOMAIN = args.base_url.rstrip('/')
BASE_PATH = urlsplit(DOMAIN).path.rstrip('/')
HOSTNAME = urlsplit(DOMAIN).hostname
errors = []


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.targets, self.canonical = [], [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and a.get('href'):
            self.targets.append(a['href'])
        if tag in ('img', 'script', 'source') and a.get('src'):
            self.targets.append(a['src'])
        if tag == 'link' and a.get('href'):
            if a.get('rel') in ('stylesheet', 'icon', 'preload', 'apple-touch-icon'):
                self.targets.append(a['href'])
            if a.get('rel') == 'canonical':
                self.canonical.append(a['href'])
        if tag == 'meta' and (a.get('property') == 'og:image' or a.get('name') == 'twitter:image'):
            if not a.get('content', '').startswith(DOMAIN + '/'):
                errors.append('Share image must use the actual Pages address')
            self.targets.append(a.get('content', ''))


pages = {p.resolve(): Page(p.read_text(encoding='utf-8')) for p in DIST.rglob('*.html')}


def check_target(origin, href):
    u = urlsplit(href)
    if u.scheme or u.netloc:
        if (u.scheme, u.netloc) != (urlsplit(DOMAIN).scheme, urlsplit(DOMAIN).netloc):
            return
    path = unquote(u.path)
    if path.startswith('/') and BASE_PATH:
        if path == BASE_PATH or path.startswith(BASE_PATH + '/'):
            path = path[len(BASE_PATH):] or '/'
        else:
            errors.append(f'{origin.relative_to(DIST)}: path outside Pages base: {href}')
            return
    target = DIST / path.lstrip('/') if path.startswith('/') else origin.parent / path
    if not path:
        target = origin
    target = target.resolve()
    if not target.is_relative_to(DIST.resolve()):
        errors.append(f'{origin.relative_to(DIST)}: path outside dist: {href}')
        return
    if target.is_dir():
        target /= 'index.html'
    if not target.is_file():
        errors.append(f'{origin.relative_to(DIST)}: missing file: {href}')
    elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
        errors.append(f'{origin.relative_to(DIST)}: missing anchor: {href}')


for path, page in pages.items():
    if any(count > 1 for count in Counter(page.ids).values()):
        errors.append(f'{path.relative_to(DIST)}: duplicate IDs')
    for href in page.targets:
        check_target(path, href)
    relative = path.relative_to(DIST).as_posix()
    expected_path = '/' if relative == 'index.html' else '/' + relative.removesuffix('index.html')
    if page.canonical != [DOMAIN + expected_path]:
        errors.append(f'{relative}: incorrect canonical URL')

for path in DIST.rglob('*.css'):
    for raw in re.findall(r'url\(([^)]+)\)', path.read_text(encoding='utf-8')):
        check_target(path, raw.strip().strip('"\''))

required = ('index.html', '404.html', 'app.css', 'app.js', '.nojekyll',
            'robots.txt', 'sitemap.xml', 'assets/Pretendard-LICENSE.txt')
for name in required:
    if not (DIST / name).is_file():
        errors.append(f'missing required file: {name}')
if HOSTNAME.endswith('.github.io'):
    if (DIST / 'CNAME').exists():
        errors.append('Preview must not contain a custom-domain CNAME')
elif not (DIST / 'CNAME').is_file() or (DIST / 'CNAME').read_text().strip() != HOSTNAME:
    errors.append('CNAME does not match the custom domain')
if f'Sitemap: {DOMAIN}/sitemap.xml' not in (DIST / 'robots.txt').read_text():
    errors.append('robots.txt sitemap does not match the production domain')

routes = json.loads((ROOT / 'docs/page-map.json').read_text())
sitemap = ET.parse(DIST / 'sitemap.xml')
urls = [element.text for element in sitemap.findall('.//{*}loc')]
if len(urls) != len(set(urls)) or set(urls) != {DOMAIN + route for route in routes}:
    errors.append('sitemap does not match the generated page map')
for route in routes:
    check_target(DIST / 'index.html', BASE_PATH + route)
if len(pages) != len(routes) + 1:
    errors.append('HTML count differs from page map plus 404')

disallowed = re.compile(r'libfile_|appgprj_|github_pat_|gh[pousr]_[A-Za-z0-9]{20,}|'
                        r'BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|'
                        r'/workspace/|/mnt/data/|https?://(?:localhost|127\.0\.0\.1)')
allowed_suffixes = {'.html', '.css', '.js', '.xml', '.txt', '.png', '.jpg', '.jpeg', '.webp', '.woff2', '.svg'}
files = [p for p in DIST.rglob('*') if p.is_file()]
for path in DIST.rglob('*'):
    if path.is_symlink():
        errors.append(f'symlink in artifact: {path.relative_to(DIST)}')
for path in files:
    if path.name not in ('CNAME', '.nojekyll') and path.suffix.lower() not in allowed_suffixes:
        errors.append(f'unexpected file in artifact: {path.relative_to(DIST)}')
    if path.suffix in ('.html', '.css', '.js', '.txt', '.xml'):
        if disallowed.search(path.read_text(encoding='utf-8')):
            errors.append(f'private reference or development URL: {path.relative_to(DIST)}')

report = {
    'domain': DOMAIN,
    'html_pages_including_404': len(pages),
    'sitemap_urls': len(urls),
    'files': len(files),
    'bytes': sum(p.stat().st_size for p in files),
    'checks': ['local_links_and_anchors', 'css_and_html_assets', 'canonical_urls',
               'sitemap', 'domain', 'artifact_file_types', 'private_reference_patterns'],
    'errors': errors,
    'limits': ['Does not test external-service logins, forms, DNS, TLS or a real GitHub Actions deployment'],
}
args.report.parent.mkdir(parents=True, exist_ok=True)
args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(bool(errors))
