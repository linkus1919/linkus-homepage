"""Public sponsor history; counts and lists share one curated source."""
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / 'src/sponsors.json').read_text())


def sponsor_section(c, compact=False):
    e, a = c['e'], c['a']
    brands = DATA['brands']
    count = len(brands)
    rows = DATA['featured'] if compact else brands
    title = '함께해 온 기업·브랜드' if compact else '활동을 응원해 준 기업·브랜드'
    description = '후원과 협찬으로 더 풍성한 활동을 함께 만들었습니다'
    wall = '<ul class="sponsor-wall" aria-label="'+('대표 후원·협찬 이력' if compact else '역대 후원·협찬 전체 명단')+'">'+''.join('<li data-sponsor-name="'+e(name)+'">'+e(name)+'</li>' for name in rows)+'</ul>'
    if compact:
        actions = a('더보기', '/network/#sponsors', 'button white')
        detail = '<p class="sponsor-caption">대표 기업·브랜드 · 기수별 후원·협찬 이력 기준</p>'
    else:
        actions = a('후원·협찬 제안하기', '/contact/', 'button white')
        date = DATA['as_of'].replace('-', '.')
        detail = '<div class="sponsor-footnote"><p>'+e(DATA['basis'])+'</p><p>프로그램 지원 이력: '+e(' · '.join(DATA['support_programs']))+' · 기업·브랜드 수와 별도</p><span>'+e(date)+' 확인 기준</span></div>'
    return '<section class="section sponsor-section'+(' sponsor-compact' if compact else '')+'" id="sponsors" aria-labelledby="sponsors-title"><div class="shell"><div class="sponsor-intro"><div><span class="eyebrow">역대 후원·협찬</span><h2 id="sponsors-title">'+title+'</h2><p>'+description+'</p></div><div class="sponsor-count"><strong>'+str(count)+'</strong><span>개 기업·브랜드</span></div></div>'+wall+detail+'<div class="sponsor-actions">'+actions+'</div></div></section>'
