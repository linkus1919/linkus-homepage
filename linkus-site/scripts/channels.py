"""Official-channel navigation and content-specific social records."""
from html import escape
from urllib.parse import urlparse

CHANNEL_INFO = [
    ('instagram', '인스타그램'),
    ('youtube', '유튜브'),
    ('cafe', '네이버 카페'),
    ('kakao', '카카오톡 채널'),
]

def icon(key):
    shapes = {
        'instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor" stroke="none"/>',
        'youtube': '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 6 3-6 3Z" fill="currentColor" stroke="none"/>',
        'cafe': '<path d="M4 6h13v7a6.5 6.5 0 0 1-13 0Z"/><path d="M17 7h1a3 3 0 0 1 0 6h-1M3 21h16"/>',
        'kakao': '<path d="M21 11c0 4.4-4 8-9 8a11 11 0 0 1-3-.4L4 21l1.2-5A7.5 7.5 0 0 1 3 11c0-4.4 4-8 9-8s9 3.6 9 8Z"/><path d="M8 11h.01M12 11h.01M16 11h.01" stroke-width="3"/>',
        'channels': '<path d="M10 13a5 5 0 0 0 7.1 0l3-3a5 5 0 0 0-7.1-7.1l-1.7 1.7M14 11a5 5 0 0 0-7.1 0l-3 3a5 5 0 0 0 7.1 7.1l1.7-1.7"/>',
        'close': '<path d="m6 6 12 12M18 6 6 18"/>',
    }
    return '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+shapes[key]+'</svg>'

def channel_icon(key):
    """Service-colour marks for the compact channel menu."""
    shapes = {
        'instagram': '<rect x="6" y="6" width="20" height="20" rx="6" fill="none" stroke="white" stroke-width="2.2"/><circle cx="16" cy="16" r="4.7" fill="none" stroke="white" stroke-width="2.2"/><circle cx="22.4" cy="9.7" r="1.4" fill="white"/>',
        'youtube': '<path d="M28.5 10.1a3.6 3.6 0 0 0-2.5-2.5C23.8 7 16 7 16 7s-7.8 0-10 .6a3.6 3.6 0 0 0-2.5 2.5C3 12.3 3 16 3 16s0 3.7.5 5.9A3.6 3.6 0 0 0 6 24.4C8.2 25 16 25 16 25s7.8 0 10-.6a3.6 3.6 0 0 0 2.5-2.5C29 19.7 29 16 29 16s0-3.7-.5-5.9Z" fill="#ff0033"/><path d="m13.4 11.8 7.2 4.2-7.2 4.2Z" fill="white"/>',
        'cafe': '<path d="M6 8h17v10a7 7 0 0 1-7 7h-3a7 7 0 0 1-7-7Z" fill="white"/><path d="M23 10h1a4 4 0 0 1 0 8h-1" fill="none" stroke="white" stroke-width="2.5"/><path d="M11 12h3l3 5v-5h3v9h-3l-3-5v5h-3Z" fill="#03c75a"/>',
        'kakao': '<path d="M16 5C8.8 5 3 9.4 3 14.8c0 3.4 2.3 6.4 5.8 8.1l-1 4.2a.6.6 0 0 0 .9.6l4.8-3.2c.8.1 1.6.2 2.5.2 7.2 0 13-4.4 13-9.9S23.2 5 16 5Z" fill="#191919"/><path d="M15 11.1a4.2 4.2 0 1 0 0 7.4M18 10.7v8M18 15.1c0-3.1 5-3.1 5 0v3.6" fill="none" stroke="#fee500" stroke-width="1.8" stroke-linecap="round"/>',
    }
    return '<svg viewBox="0 0 32 32" width="32" height="32" aria-hidden="true" focusable="false">'+shapes[key]+'</svg>'


def floating_channels(channels):
    links = ''.join(
        '<a class="channel-fab-link '+key+'" href="'+escape(channels[key], quote=True)+'" target="_blank" rel="noopener noreferrer"><span class="channel-fab-icon">'+channel_icon(key)+'</span><span class="channel-fab-label">'+label+'</span><span class="sr-only">새 창으로 열기</span></a>'
        for key, label in CHANNEL_INFO
    )
    # Native disclosure keeps all channels available when JavaScript is disabled.
    return '<details class="channel-fab" data-channel-fab><summary aria-controls="official-channel-links" aria-label="공식 채널 열기" aria-expanded="false">'+icon('channels')+'<span class="channel-fab-close">'+icon('close')+'</span></summary><nav id="official-channel-links" class="channel-fab-panel" aria-label="링커스 공식 채널">'+links+'</nav></details>'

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
