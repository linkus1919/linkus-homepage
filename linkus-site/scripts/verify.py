"""Check generated routes, assets, evidence links and approved metric values."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from collections import Counter
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
DATA = json.loads((ROOT / 'src/content.json').read_text())


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.assets, self.counts = [], [], [], []
        self.visible = []
        self.protected = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style'):
            self.protected += 1
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag in ('img', 'script') and a.get('src'):
            self.assets.append(a['src'])
        if tag == 'link' and a.get('rel') in ('stylesheet', 'icon', 'preload'):
            self.assets.append(a['href'])
        if 'data-count' in a:
            self.counts.append(int(a['data-count']))

    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.protected -= 1

    def handle_data(self, text):
        if not self.protected:
            self.visible.append(text)


pages = {p: Page(p.read_text()) for p in DIST.rglob('*.html')}
errors = []
for path, page in pages.items():
    duplicate = [k for k, v in Counter(page.ids).items() if v > 1]
    if duplicate:
        errors.append([str(path.relative_to(DIST)), 'duplicate_ids', duplicate])
    for src in page.assets + page.links:
        u = urlsplit(src)
        if u.scheme or u.netloc:
            continue
        target = DIST / unquote(u.path).lstrip('/') if u.path.startswith('/') else path.parent / unquote(u.path)
        if not u.path:
            target = path
        if target.is_dir():
            target = target / 'index.html'
        if not target.exists():
            errors.append([str(path.relative_to(DIST)), 'missing_target', src])
        elif u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append([str(path.relative_to(DIST)), 'missing_anchor', src])
    text = ' '.join(page.visible)
    if re.search(r'\b(?:1,263|1,242|1,188|2,073)\b', text):
        errors.append([str(path.relative_to(DIST)), 'stale_metric'])
    if re.search(r'\d+\s*(?:개|곳)\s*더\s*보기', text):
        errors.append([str(path.relative_to(DIST)), 'numbered_more_label'])

expected = [1232, 901, 659, 947]
for route in ('index.html', 'network/index.html'):
    if pages[DIST / route].counts != expected:
        errors.append([route, 'metric_mismatch', pages[DIST / route].counts])

blocked = {'4902', '5013', '5000', '4511', '4513', '5141', '5162'}
for item in DATA['interviews'] + DATA['research'] + DATA['projects'] + DATA['lectures'] + DATA['programs']:
    if not item.get('sources'):
        errors.append([item['slug'], 'no_sources'])
    for src in item.get('sources', []):
        if not re.match(r'https://cafe\.naver\.com/f-e/cafes/28434924/articles/\d+$', src['url']):
            errors.append([item['slug'], 'source_url_format', src['url']])
    article_text = json.dumps({k: item.get(k) for k in ('title', 'summary', 'sections', 'takeaway', 'note')}, ensure_ascii=False)
    if re.search(r'01[016789][ -]?\d{3,4}[ -]?\d{4}|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', article_text):
        errors.append([item['slug'], 'contact_information'])
for item in DATA['interviews']:
    if str(item.get('source_record')) in blocked:
        errors.append([item['slug'], 'publication_hold'])

cohorts = Counter(x['cohort'] for x in DATA['interviews'])
for cohort in range(1, 21):
    if cohorts[f'{cohort}기'] < 3:
        errors.append([str(cohort), 'insufficient_cohort_coverage'])

js = subprocess.run(['node', '--check', str(ROOT / 'src/site.js')], capture_output=True, text=True)
if js.returncode:
    errors.append(['site.js', 'syntax', js.stderr])

program_cohorts = Counter(x['cohort'] for x in DATA['programs'])
for cohort in range(1, 21):
    if not 3 <= program_cohorts[f'{cohort}기'] <= 5:
        errors.append([str(cohort), 'program_coverage_outside_requested_range'])
for key in ('industry', 'roles'):
    if sum(x['count'] for x in DATA['network_breakdown'][key]) != 242:
        errors.append([key, 'network_population_mismatch'])
for x in DATA['network_breakdown']['companies']:
    if x['count'] != x['current'] + x['historyOnly']:
        errors.append([x['label'], 'company_total_mismatch'])
external = DATA['network_external']
if len(external['companies']) != external['company_count'] or external['company_count'] != 411:
    errors.append(['external_directory', 'company_count_mismatch'])
if len({x['label'] for x in external['companies']}) != len(external['companies']):
    errors.append(['external_directory', 'duplicate_company'])
for x in external['companies']:
    if x['count'] != x['current'] + x['historyOnly'] or not 1 <= x['count'] <= 659:
        errors.append([x['label'], 'external_company_total_mismatch'])
for route in ('network/index.html', 'join/ob/index.html'):
    html = (DIST/route).read_text()
    if 'class="employer-feature"' in html:
        errors.append([route, 'obsolete_large_company_cards'])
    if any(marker in html for marker in ('class="network-profession-summary"', 'class="network-scope-professions"', 'data-company-records')):
        errors.append([route, 'obsolete_separate_or_collapsed_experience_sections'])
    for scope in ('alumni', 'external'):
        if f'id="network-tab-{scope}"' not in html or f'id="network-panel-{scope}"' not in html:
            errors.append([route, 'missing_network_scope', scope])
        items = re.search(rf'<ul[^>]*id="employer-list-{scope}"[^>]*>(.*?)</ul>', html, re.S)
        if not items or not all(f'data-kind="{kind}"' in items[1] for kind in ('company', 'profession')):
            errors.append([route, 'missing_unified_experience_items', scope])
    if re.search(r'(?:LU|RV)-\d{5,}', html):
        errors.append([route, 'private_management_identifier'])
yb_text = ' '.join(pages[DIST/'join/yb/index.html'].visible)
for required in ('2026.12.28', '2027.01.12', '기획운영', '경영지원', '브랜드홍보', '대외협력', '01.23', '03.06'):
    if required not in yb_text:
        errors.append(['recruitment', 'missing_confirmed_fact', required])
if '1월 말' in yb_text:
    errors.append(['recruitment', 'stale_date'])
from PIL import Image
for file in (DIST/'assets').iterdir():
    if file.suffix in ('.webp', '.jpg', '.jpeg', '.png'):
        try:
            with Image.open(file) as img:
                img.verify()
        except Exception:
            errors.append([str(file), 'invalid_image'])

cover_collections = ('interviews', 'research', 'projects', 'lectures', 'programs', 'stories')
cover_items = [x for key in cover_collections for x in DATA[key]]
generated_items = [x for x in cover_items if x.get('image_tile')]
cover_cells = []
for item in cover_items:
    image_path = item.get('image', '')
    if not image_path or not (DIST / image_path.lstrip('/')).is_file():
        errors.append([item['slug'], 'missing_post_image'])
    if not item.get('image_alt'):
        errors.append([item['slug'], 'missing_image_description'])
    if item.get('image_tile'):
        t = item['image_tile']
        cover_cells.append((t['sheet'], t['index']))
        if not 0 <= t['index'] <= 8 or item.get('image_label') != 'AI 주제 이미지':
            errors.append([item['slug'], 'invalid_generated_cover'])
if len(set(cover_cells)) != len(cover_cells):
    errors.append(['covers', 'duplicate_cover_cells'])
if len(cover_items) != 211 or len(generated_items) != 166:
    errors.append(['covers', 'unexpected_post_coverage', len(cover_items), len(generated_items)])
css = (DIST/'app.css').read_text()
for src in re.findall(r'url\([\'\"]?(/assets/[^)\'\"]+)', css):
    if not (DIST/src.lstrip('/')).is_file():
        errors.append(['app.css', 'missing_cover_asset', src])
for key in cover_collections:
    if key == 'stories':
        html = (DIST/'stories/index.html').read_text()
        expected_covers = [x for x in DATA[key] if x.get('image_tile')]
        for item in expected_covers:
            tile = item['image_tile']
            if f'data-cover="{tile["sheet"]}:{tile["index"]}"' not in html:
                errors.append([key, item['slug'], 'unrendered_story_cover'])
    else:
        for item in DATA[key]:
            if not item.get('image_tile'):
                continue
            t = item['image_tile']
            marker = f'data-cover="{t["sheet"]}:{t["index"]}"'
            for route in (f'{key}/index.html', f'{key}/{item["slug"]}/index.html'):
                if marker not in (DIST/route).read_text():
                    errors.append([route, 'unrendered_cover'])

standalone = ROOT.parent / '링커스_홈페이지_운영준비본_v0.16.html'
standalone_page = Page(standalone.read_text())
local_assets = [s for s in standalone_page.assets if not urlsplit(s).scheme]
if local_assets:
    errors.append(['standalone', 'non_embedded_assets', local_assets[:10]])
if re.search(r'url\([\'\"]?/assets/', standalone.read_text()):
    errors.append(['standalone', 'non_embedded_background_asset'])

report = {
    'version': DATA['version'], 'checked_date': '2026-12-29',
    'generated_html_files_including_404': len(pages),
    'interviews': len(DATA['interviews']), 'research': len(DATA['research']),
    'projects': len(DATA['projects']), 'lectures': len(DATA['lectures']), 'programs': len(DATA['programs']),
    'program_cohort_coverage': dict(program_cohorts),
    'research_record_types': dict(Counter(x.get('record_type') for x in DATA['research'])),
    'cohort_coverage': dict(sorted(cohorts.items(), key=lambda x: int(x[0][:-1]))),
    'metric_values': expected,
    'post_images': {'total': len(cover_items), 'new_topic_images': len(generated_items), 'existing_images_preserved': len(cover_items)-len(generated_items), 'unique_new_covers': len(set(cover_cells))},
    'checks': ['internal_routes_and_anchors', 'asset_files', 'unique_ids', 'approved_metrics', 'evidence_links', 'publication_holds', 'contact_information_pattern', 'javascript_syntax', 'standalone_embedded_assets'],
    'errors': errors,
    'limits': ['원문 링크는 카페 로그인·등급에 따라 열람 범위가 달라집니다', '실제 구글폼 제출과 linkus.ai.kr 운영 사이트 교체는 실행하지 않았습니다', '외부 사이트에 연결된 이후의 권한·응답은 해당 서비스에 따릅니다'],
}
(ROOT / 'docs/verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(bool(errors))
