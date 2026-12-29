"""Official-channel navigation and content-specific social records."""
from html import escape
from urllib.parse import urlparse

CHANNEL_INFO = [
    ('instagram', '인스타그램', '활동 사진·모집 소식'),
    ('youtube', '유튜브', '활동 영상·멤버 이야기'),
    ('cafe', '네이버 카페', '보고서·발표자료'),
    ('kakao', '카카오톡 채널', '참여·협력 문의'),
]

def icon(key):
    shapes = {
        'instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor" stroke="none"/>',
        'youtube': '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 6 3-6 3Z" fill="currentColor" stroke="none"/>',
        'cafe': '<path d="M4 6h13v7a6.5 6.5 0 0 1-13 0Z"/><path d="M17 7h1a3 3 0 0 1 0 6h-1M3 21h16"/>',
        'kakao': '<path d="M21 11c0 4.4-4 8-9 8a11 11 0 0 1-3-.4L4 21l1.2-5A7.5 7.5 0 0 1 3 11c0-4.4 4-8 9-8s9 3.6 9 8Z"/><path d="M8 11h.01M12 11h.01M16 11h.01" stroke-width="3"/>',
        'channels': '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="18" r="3"/>',
    }
    return '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+shapes[key]+'</svg>'

def floating_channels(channels):
    links = ''.join(
        '<a class="channel-fab-link '+key+'" href="'+escape(channels[key], quote=True)+'" target="_blank" rel="noopener noreferrer"><span class="channel-fab-icon">'+icon(key)+'</span><span><strong>'+label+'</strong><small>'+description+'</small></span><span aria-hidden="true">↗</span><span class="sr-only">새 창으로 열기</span></a>'
        for key, label, description in CHANNEL_INFO
    )
    # Native disclosure keeps all channels available when JavaScript is disabled.
    return '<details class="channel-fab" data-channel-fab><summary aria-controls="official-channel-links" aria-label="공식 채널">'+icon('channels')+'<span>공식 채널</span><span class="channel-fab-close" aria-hidden="true">×</span></summary><nav id="official-channel-links" class="channel-fab-panel" aria-label="링커스 공식 채널"><p>링커스와 계속 연결되세요</p>'+links+'</nav></details>'

def platform(url):
    host = urlparse(url).hostname or ''
    if host in {'youtube.com', 'www.youtube.com', 'youtu.be'}: return 'youtube'
    if host in {'instagram.com', 'www.instagram.com'}: return 'instagram'
    if host in {'cafe.naver.com', 'm.cafe.naver.com'}: return 'cafe'
    return 'other'

def source_links(item, a):
    sources = item.get('sources', [])
    if not sources:
        return ''
    labels = {'cafe': '카페', 'instagram': 'Instagram', 'youtube': 'YouTube', 'other': '원문'}
    links = ''.join(a(labels[platform(x['url'])]+' · '+x['label']+' ↗', x['url'], 'button source-link '+platform(x['url']), True) for x in sources)
    notice = '<p class="source-access">카페 자료는 가입·회원 등급에 따라 열람 범위가 다를 수 있습니다</p>' if any(platform(x['url'])=='cafe' for x in sources) else ''
    return '<section class="article-sources"><h2>원문과 활동 기록</h2><div class="buttons">'+links+'</div>'+notice+'</section>'

def related_media(item, a):
    records = item.get('media', [])
    if not records:
        return ''
    cards = []
    for record in records:
        key = platform(record['url'])
        if key not in {'youtube', 'instagram'}:
            raise ValueError('Related media must be an official YouTube or Instagram post')
        label = 'YouTube' if key=='youtube' else 'Instagram'
        action = '영상 보기' if key=='youtube' else '게시물 보기'
        image = '<img src="'+escape(record['image'], quote=True)+'" alt="" loading="lazy" decoding="async">' if record.get('image') else '<span class="related-media-symbol '+key+'">'+icon(key)+'</span>'
        cards.append('<a class="related-media-card" href="'+escape(record['url'], quote=True)+'" target="_blank" rel="noopener noreferrer">'+image+'<span class="related-media-copy"><span class="platform-tag '+key+'">'+label+'</span><strong>'+escape(record['title'])+'</strong><span>'+escape(record['description'])+'</span><b>'+action+' ↗</b></span></a>')
    return '<section class="related-media"><h2>사진과 영상으로 이어보기</h2><div class="related-media-grid">'+''.join(cards)+'</div></section>'
