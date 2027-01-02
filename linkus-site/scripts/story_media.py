"""A short visual introduction and the remaining official activity archive."""
from html import escape


def activity_gallery(data, link):
    e = lambda value: escape(str(value), quote=True)
    records = []
    seen = set()
    for original in data.get('moments', []) + data.get('activity_media', []):
        if original['url'] in seen:
            continue
        seen.add(original['url'])
        record = dict(original)
        record.setdefault('summary', record.get('description', ''))
        record.setdefault('platform', 'youtube')
        records.append(record)
    selected = data.get('activity_media_featured', [])
    by_url = {record['url']: record for record in records}
    featured = [by_url[url] for url in selected if url in by_url]
    remaining = [record for record in records if record['url'] not in selected]

    def card(record, eager=False):
        platform = record['platform']
        platform_label = 'YouTube' if platform == 'youtube' else 'Instagram'
        category = record.get('category', '')
        label = platform_label + (' · ' + category if category else '')
        if not record.get('image'):
            raise ValueError('An activity media card needs an actual source thumbnail')
        loading = 'eager' if eager else 'lazy'
        visual = '<div class="moment-media ' + platform + '"><img src="' + e(record['image']) + '" alt="' + e(record.get('image_alt', record['title'] + ' 공식 썸네일')) + '" loading="' + loading + '" decoding="async" width="' + str(record.get('width', 480)) + '" height="' + str(record.get('height', 360)) + '">'
        if platform == 'youtube':
            visual += '<span class="play-icon" aria-hidden="true">▶</span>'
            if record.get('duration'):
                visual += '<span class="video-duration">' + e(record['duration']) + '</span>'
        visual += '</div>'
        action = '영상 보러 가기 ↗' if platform == 'youtube' else '게시물 보러 가기 ↗'
        return '<article class="moment-card"><a class="moment-image-link" href="' + e(record['url']) + '" target="_blank" rel="noopener noreferrer" aria-label="' + e(record['title'] + ' — ' + platform_label + '에서 새 창으로 보기') + '">' + visual + '</a><div class="moment-body"><span class="platform-tag ' + platform + '">' + e(label) + '</span><h3>' + e(record['title']) + '</h3><p>' + e(record['summary']) + '</p>' + link(action, record['url'], 'text-link', True) + '</div></article>'

    intro = '<section class="stories-media stories-media--featured" aria-labelledby="stories-media-intro"><div class="stories-media-heading"><div><h2 id="stories-media-intro">사진과 영상으로 만나는 링커스</h2><p>함께한 사람들의 표정과 목소리, 직접 만든 결과를 만나보세요</p></div>' + link('더보기 ↓', '/stories/#activity-media', 'text-link') + '</div><div class="moment-grid stories-media-rail" aria-label="대표 사진과 영상">' + ''.join(card(record, True) for record in featured) + '</div><p class="stories-media-swipe">옆으로 넘겨서 더 살펴보세요 <span aria-hidden="true">→</span></p></section>'
    archive = '<section class="stories-media stories-media--archive" id="activity-media" aria-labelledby="stories-media-archive"><div class="stories-media-heading"><div><h2 id="stories-media-archive">사진과 영상으로 이어보기</h2><p>멤버들의 이야기부터 함께한 하루까지, 더 많은 활동을 만나보세요</p></div></div><div class="moment-grid">' + ''.join(card(record) for record in remaining) + '</div></section>'
    return intro, archive
