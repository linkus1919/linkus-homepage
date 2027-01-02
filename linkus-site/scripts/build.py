from pathlib import Path
from html import escape
from html.parser import HTMLParser
import base64
import argparse
import hashlib
import json
import re
import shutil
from sponsors import sponsor_section, DATA as SPONSORS
from home_hero import home_hero
from channels import floating_channels, source_links, related_media
from story_media import activity_gallery
from branding import logo, write_brand_assets, WORDMARK, MARK, SHARE

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
DATA = json.loads((ROOT / 'src/content.json').read_text())
ASSET_VERSION = hashlib.sha256(
    b''.join(p.read_bytes() for p in sorted((ROOT / 'src').glob('*.css')))
    + (ROOT / 'src/site.js').read_bytes()
).hexdigest()[:12]
CHANNELS = DATA['channels']
PAGES = {}
INVITATION_DESTINATION = 'https://linkus-thanks-2027.higgsfield.app'

def copy_text(value):
    """Remove terminal full stops without changing dates, URLs or decimals."""
    return re.sub(r'(?<!\.)\.(\s*)$', r'\1', str(value))

class VisibleCopy(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self.protected = 0

    def handle_starttag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())
        if tag in {'script', 'style', 'pre', 'code'}:
            self.protected += 1

    def handle_startendtag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.parts.append(f'</{tag}>')
        if tag in {'script', 'style', 'pre', 'code'}:
            self.protected -= 1

    def handle_data(self, data):
        self.parts.append(data if self.protected else copy_text(data))

    def handle_entityref(self, name):
        self.parts.append('&'+name+';')

    def handle_charref(self, name):
        self.parts.append('&#'+name+';')

    def handle_comment(self, data):
        self.parts.append('<!--'+data+'-->')

def clean_copy(markup):
    parser = VisibleCopy()
    parser.feed(markup)
    parser.close()
    return ''.join(parser.parts)

def e(value):
    return escape(str(value), quote=True)

def a(label, href, cls='button', external=False):
    extra = ' target="_blank" rel="noopener noreferrer"' if external else ''
    return f'<a class="{e(cls)}" href="{e(href)}"{extra}>{e(label)}</a>'

def action(key, label):
    url = DATA['forms'].get(key)
    if url:
        approved_yb_link = key == 'yb' and url == 'https://vo.la/bvdAXR1'
        if not approved_yb_link and not re.match(r'^https://(forms\.gle/|docs\.google\.com/forms/)', url):
            raise ValueError('Application URL must be an actual Google Form')
        return a(label, url, 'button primary', True)
    labels = {'yb': '운영진 지원 문의', 'ob': 'OB 등록 문의', 'mentor': '멘토 참여 문의', 'event': '행사 소식 확인하기'}
    return a(labels[key], CHANNELS['kakao'], 'button primary', True)

def newyear_invitation(cls='button primary'):
    event=DATA['newyear_event']
    if event.get('invitation_enabled', False):
        return a('초대장 보기 ↗',event['invitation_url'],cls,True)
    return f'<button type="button" class="{e(cls)} event-invitation-pending" disabled>초대장 준비 중</button>'

MENU = [
    ('소개', 'About Us', [('링커스 소개','/about/'),('걸어온 길','/history/')]),
    ('활동·콘텐츠', 'Link Us', [('현직자 인터뷰','/interviews/'),('연구·인사이트','/research/'),('AI·실무 프로젝트','/projects/'),('전문가 강연','/lectures/'),('기타 프로그램','/programs/')]),
    ('참여·네트워크', 'Join Us', [('참여 소개','/join/'),('YB 모집·지원','/join/yb/'),('OB·멘토 참여','/join/ob/'),('링커스 네트워크','/network/'),('합격수기·활동후기','/stories/')]),
    ('문의·협력', 'Contact Us', [('참여 안내·FAQ','/faq/'),('후원·협찬 이력','/network/#sponsors'),('문의·협력','/contact/'),('공식 채널','/channels/')])
]

def header():
    nav = ''.join('<details class="nav-group"><summary>'+e(en)+'</summary><div class="nav-dropdown"><div class="menu-en">'+e(en+' ('+label+')')+'</div>'+''.join(a(t,p,'nav-link') for t,p in items)+'</div></details>' for label,en,items in MENU)
    return f'''<a class="skip" href="#content">본문으로 이동</a><header class="header"><div class="shell header-inner"><a class="brand" href="/" aria-label="링커스 홈">{logo()}</a><nav id="nav" aria-label="주 메뉴">{nav}</nav>{a('함께하기','/join/','button primary small header-cta')}<button id="mobile-menu" class="icon-button" aria-controls="nav" aria-label="메뉴 열기" aria-expanded="false">메뉴</button></div></header>'''

def footer():
    channels=''.join(a(t,CHANNELS[k],'',True) for t,k in [('네이버 카페','cafe'),('인스타그램','instagram'),('유튜브','youtube'),('카카오톡 채널','kakao')])
    return clean_copy(f'''<footer id="footer"><div class="shell"><div class="foot-top"><div><a class="footer-brand" href="/" aria-label="링커스 홈">{logo(inverse=True, width=180)}</a><p>관심 있는 일을 직접 만나고, 함께 만들어봅니다.<br>2016년부터 이어온 커리어 커뮤니티.</p></div><div><h2>링커스 둘러보기</h2>{a('현직자 인터뷰','/interviews/','')}{a('AI·실무 프로젝트','/projects/','')}{a('참여 소개','/join/','')}{a('문의·협력','/contact/','')}</div><div><h2>링커스 소식 받기</h2>{channels}</div></div><div class="foot-bottom"><span>© LINKUS</span>{a('개인정보 안내','/privacy/','')}<span>나에게 맞는 일을 찾고, 다음 기회를 함께.</span></div></div></footer>''')

def top(title, desc, group='Link Us'):
    return f'<section class="page-top"><div class="shell"><nav class="breadcrumb" aria-label="현재 위치"><a href="/">Home</a><span>{e(group)}</span></nav><h1>{e(title)}</h1><p class="lead">{e(desc)}</p></div></section>'

def section(title, desc, body, cls='', link=None):
    more=a(link[0],link[1],'text-link') if link else ''
    return f'<section class="section {cls}"><div class="shell"><div class="section-head"><div><h2>{title}</h2>{"<p>"+e(desc)+"</p>" if desc else ""}</div>{more}</div>{body}</div></section>'

def tags(values):
    return '<div class="tag-row">'+''.join(f'<span class="pill">{e(x)}</span>' for x in values if x)+'</div>'

def visual(item, compact=False):
    tile = item.get('image_tile')
    if tile:
        # Each topic has its own cell; share the atlas URL once in the stylesheet.
        sheet, index = int(tile['sheet']), int(tile['index'])
        if not 0 <= index < 9:
            raise ValueError('Cover tile must be in a 3 by 3 atlas')
        keyword = '' if compact else '<strong>'+e(item.get('keyword', item['title']))+'</strong>'
        return f'<div class="content-photo generated-cover" data-cover="{sheet}:{index}"><div class="cover-tile cover-sheet-{sheet:02d}" role="img" aria-label="{e(item["image_alt"])}" style="background-position:{(index%3)*50}% {(index//3)*50}%"></div><span class="image-label">{e(item["image_label"])}</span>{keyword}</div>'
    if item.get('image'):
        return f'<div class="content-photo"><img src="{e(item["image"])}" alt="{e(item["image_alt"])}" loading="lazy" decoding="async" width="1672" height="941"><span class="image-label">{e(item.get("image_label","AI 주제 이미지"))}</span><strong>{e(item["keyword"])}</strong></div>'
    if item.get('visual') == 'photo':
        return f'<div class="content-photo"><img src="/assets/hero.webp" alt="노트와 노트북을 놓고 대화하는 손을 표현한 이미지" loading="lazy" width="1672" height="941"><span class="image-label">AI 주제 이미지</span><strong>{e(item["keyword"])}</strong></div>'
    steps = item.get('steps',[])
    flow = '<div class="visual-steps">'+''.join(f'<span>{e(x)}</span>' for x in steps)+'</div>' if steps else ''
    return f'<div class="content-art {e(item.get("visual","blue"))}"><span>{e(item.get("record_type") or item.get("date") or item["cohort"]+" · "+item["category"])}</span><strong>{e(item["keyword"])}</strong>{flow}</div>'

def card(item, collection):
    path=f'/{collection}/{item["slug"]}/'
    search=' '.join([item['title'],item['summary'],item['category'],item['cohort'],item.get('keyword',''),item.get('award','')])
    selection=item.get('selection','')
    badge=f'<span class="selection-badge {"representative" if selection=="대표 사례" else "award"}">{e(selection)}</span>' if selection else ''
    award=f'<p class="card-award">{e(item["award"])}</p>' if item.get('award') and selection else ''
    label=item.get('record_type','')
    return f'''<article class="card" data-card data-category="{e(item['category'])}" data-cohort="{e(item['cohort'])}" data-selection="{e(selection)}" data-search="{e(search)}">{visual(item)}<div class="card-body">{tags([item['cohort'],item['category'] if selection else item.get('award') or item['category']])}{badge}<h3><a href="{path}">{e(item['title'])}</a></h3><p>{e(item['summary'])}</p>{award}<div class="card-foot"><span>{e(item['year'])} 활동 기록{' · '+e(label) if label else ''}</span>{a('이야기 읽기 →',path,'card-link')}</div></div></article>'''

def cards(items, collection):
    return '<div class="cards">'+''.join(card(x,collection) for x in items)+'</div>'

def story(item, compact=False):
    image = visual(dict(item, keyword=item.get('keyword', item['title'])), compact=True) if item.get('image') else ''
    paragraphs = ''.join('<p>'+e(part.strip())+'</p>' for part in item['text'].split('\n') if part.strip())
    career_history = ''
    if item.get('company'):
        cohort = item.get('cohort', '')
        identity = (cohort+' ' if cohort else '')+'OB'
        current = ' · '.join(x for x in [item['company'], item.get('role')] if x)
        previous = item.get('previous_career', [])
        previous_companies = list(dict.fromkeys(career.split(' · ', 1)[0] for career in previous))
        career_history = '<span class="story-previous">(전 '+e(' · '.join(previous_companies))+')</span>' if previous_companies else ''
        kind = 'career'
    else:
        identity = item.get('profile_label', item.get('cohort', '활동 참여자'))
        current = item.get('project') or item.get('category', '활동 후기')
        kind = 'activity'
    profile = '<div class="story-profile"><p class="story-identity">'+e(identity)+'</p><p class="story-current"><span>'+e(current)+'</span>'+career_history+'</p></div>'
    keywords = '<ul class="story-keywords" aria-label="경험 키워드">'+''.join('<li>'+e(word)+'</li>' for word in item.get('keywords', []))+'</ul>' if item.get('keywords') else ''
    excerpt = '<p class="story-excerpt">'+e(item.get('summary', item['text'].split('\n')[0]))+'</p>'
    note = '<div class="story-credit"><span>'+e(item.get('credit_note','이름 비공개'))+'</span></div>'
    media = '<div class="story-detail-media">'+image+'</div>' if image else ''
    references = ''.join('<p>'+a(ref['label']+' ↗', ref['url'], 'text-link', True)+'</p>' for ref in item.get('sources', []))
    references = '<div class="story-text" aria-label="후기 원문과 관련 기록">'+references+'</div>' if references else ''
    reading = a('전문 읽기 →', '/stories/#'+item['slug'], 'text-link story-read') if compact else '<details class="story-full"><summary><span class="story-toggle-open">전문 읽기</span><span class="story-toggle-close">접기</span><span class="story-toggle-icon" aria-hidden="true">+</span></summary><div class="story-text">'+paragraphs+'</div>'+media+references+note+'</details>'
    mode = ' story-card--compact' if compact else ''
    return f'<article class="story-card story-card--text story-card--editorial story-card--{kind}{mode}" id="{e(item["slug"])}" data-story-card tabindex="-1"><div class="story-body">{profile}<h3>{e(item["title"])}</h3>{keywords}{excerpt}{reading}</div></article>'

def stats():
    items=DATA['metrics']
    cells=''
    for item in items:
        number=f'{item["count"]:,}'
        suffix=item.get('suffix','')
        final=number+suffix+item['unit']
        cells+=f'<div class="stat"><span>{e(item["label"])}</span><strong class="metric-value" aria-label="{e(final)}"><span class="counter" data-count="{item["count"]}" aria-hidden="true">{number}</span><span class="metric-suffix" aria-hidden="true">{e(suffix)}</span><small aria-hidden="true">{e(item["unit"])}</small></strong><p>{e(item["short_note"])}</p></div>'
    notes=''.join(f'<li>{e(x)}</li>' for x in DATA['metric_notes'])
    return '<div class="stats" style="--stat-columns:'+str(len(items))+'">'+cells+'</div><details class="metric-basis"><summary>숫자를 집계한 기준 <span>2026.12.28 갱신</span></summary><ul>'+notes+'</ul></details>'

def moments():
    rows=[]
    for platform,label in [('instagram','사진과 카드뉴스로 만나는 활동'),('youtube','영상으로 함께하는 링커스')]:
        items=[x for x in DATA['moments'] if x['platform']==platform]
        cards_html=''
        for item in items:
            image=f'<div class="moment-media {platform}"><img src="{e(item["image"])}" alt="{e(item["image_alt"])}" loading="lazy" decoding="async" width="{item["width"]}" height="{item["height"]}">'
            if platform=='youtube':image+='<span class="play-icon" aria-hidden="true">▶</span><span class="video-duration">'+e(item['duration'])+'</span>'
            image+='</div>'
            cta='영상 보러 가기 ↗' if platform=='youtube' else '게시물 보러 가기 ↗'
            cards_html+=f'<article class="moment-card"><a class="moment-image-link" href="{e(item["url"])}" target="_blank" rel="noopener noreferrer" aria-label="{e(item["title"])} — {platform}에서 새 창으로 보기">{image}</a><div class="moment-body"><span class="platform-tag {platform}">{"YouTube" if platform=="youtube" else "Instagram"} · {e(item["category"])}</span><h3>{e(item["title"])}</h3><p>{e(item["summary"])}</p>{a(cta,item['url'],'text-link',True)}</div></article>'
        rows.append('<div class="moment-group"><h3 class="moment-group-title">'+label+'</h3><div class="moment-grid">'+cards_html+'</div></div>')
    follow='<div class="follow-row"><p>다음 활동 소식도 함께 받아보세요.</p><div class="buttons">'+a('인스타그램 팔로우 ↗',CHANNELS['instagram'],'button',True)+a('유튜브 구독하러 가기 ↗',CHANNELS['youtube'],'button',True)+'</div></div>'
    return section('경험이 쌓이는 현장.','함께한 시간을 사진과 영상으로 만나보세요.',''.join(rows)+follow,'moments-section')

def archive_cta():
    links=[('cafe','카페 원문·자료 ↗'),('instagram','활동 사진 ↗'),('youtube','활동 영상 ↗')]
    buttons=''.join(a(label,CHANNELS[key],'button',True) for key,label in links)
    return '<div class="archive-invite"><div><h2>글로 읽고, 사진과 영상으로 만나보세요</h2><p>보고서와 발표자료는 카페에서 이어볼 수 있어요. 활동 사진은 인스타그램에서, 영상과 멤버들의 이야기는 유튜브에서 만나보세요</p></div><div class="channel-invite-links">'+buttons+a('함께 활동하려면','/join/','button primary')+'</div></div>'

def page(path,title,desc,body):
    PAGES[path]={'title':copy_text(title),'desc':copy_text(desc),'body':clean_copy(body)}

def home_stories():
    groups = [
        ('career-stories', '합격 수기', DATA.get('success_stories', [])[:3]),
        ('activity-stories', '활동 후기', DATA['stories'][:3]),
    ]
    tabs = '<div class="stories-tabs" data-stories-tabs aria-label="후기 종류">'+''.join(
        f'<a href="/stories/#{key}" id="tab-home-{key}" data-stories-tab="home-{key}">{label}</a>'
        for key, label, _ in groups
    )+'</div>'
    panels = []
    for key, label, items in groups:
        contents = '<div class="story-grid">'+''.join(story(item, compact=True) for item in items)+'</div>'
        more = '<div class="stories-more">'+a('더보기', '/stories/#'+key, 'button')+'<button type="button" data-stories-more hidden>더보기</button></div>'
        panels.append(f'<section id="home-{key}" data-stories-panel aria-labelledby="tab-home-{key}">{contents}{more}</section>')
    return '<section class="section" id="stories"><div class="shell"><div class="section-head"><div><h2>함께한 사람들에게<br>무엇이 남았을까요?</h2><p>취업으로 이어진 경험부터 함께 만든 프로젝트까지, OB들의 이야기</p></div></div><div data-stories-component>'+tabs+''.join(panels)+'</div></div></section>'

def build_home():
    event=DATA['newyear_event']
    schedule=f'<time datetime="{e(event["starts_at"])}">{e(event["date_label"].removeprefix("2027년 "))} {e(event["time_label"])}</time>'
    banner=f'<aside class="event-banner"><div class="shell"><strong>2027 신년회 · {schedule}</strong>'+(a('초대장 보기 →','/invite/','') if event.get('invitation_enabled', False) else a('행사 안내 →','/events/newyear/',''))+'</div></aside>'
    hero=home_hero(globals())
    shortcuts=[('현직자 인터뷰','/interviews/'),('직무·산업 연구','/research/'),('AI·실무 프로젝트','/projects/'),('동문·멘토 네트워크','/network/')]
    strip='<nav class="value-strip" aria-label="활동과 네트워크 바로가기"><div class="shell">'+''.join(a(label,href,'value-link') for label,href in shortcuts)+'</div></nav>'
    proof=section('우리가 쌓아온 연결의 기록','2016년부터 20기까지, 궁금한 일을 함께 알아가고 경험을 나눠왔습니다',stats(),'proof-section')
    featured_slugs=['public-service','cohort-20-5147','cohort-19-5012']
    featured_items=[next(x for x in DATA['interviews'] if x['slug']==s) for s in featured_slugs]
    featured=section('현직자에게 묻고,<br>다음 질문을 찾았습니다','1~20기 인터뷰에서 고른 수상작과 대표 사례를 만나보세요',cards(featured_items,'interviews'),'soft',('기수별 인터뷰 보기','/interviews/'))
    projects=section('우리가 직접<br>만든 것들.','20기 AI:Shoot! 수상 프로젝트를 소개합니다.',cards(DATA['projects'][:3],'projects'),'',('프로젝트 더 보기','/projects/'))
    growth='<div class="growth-layout"><div class="growth-copy"><span class="eyebrow">HOW WE WORK</span><h2>궁금한 일을<br>해본 일로 만드는 과정.</h2><p>진로를 처음부터 정해올 필요는 없습니다. 알아보고, 만나보고, 직접 해보며 내 방향을 좁혀갑니다.</p></div><div class="growth-steps">'+''.join(f'<div class="growth-step"><span class="step-icon">{i}</span><div><h3>{t}</h3><p>{d}</p></div></div>' for i,t,d in [('1','궁금한 직무를 조사합니다','직무와 산업의 변화를 살피고, 현직자에게 묻고 싶은 질문을 만듭니다.'),('2','직접 만나 가설을 확인합니다','인터뷰와 실무 피드백을 통해, 내가 생각한 일과 실제 일의 차이를 알아갑니다.'),('3','AI로 해결책을 만들어봅니다','인터뷰에서 찾은 문제를 개인·팀 프로젝트로 풀어보고, 피드백을 받아 개선합니다.')])+'</div></div>'
    journey='<section class="section bluewash"><div class="shell">'+growth+'</div></section>'
    stories=home_stories()
    activities=section('강의실 밖에서도, 함께','기업을 찾아가고, 동문과 만나고, 팀으로 도전합니다',cards([next(x for x in DATA['programs'] if x['source_record']==i) for i in [4012,3881,4386]],'programs'),'soft',('기수별 프로그램 보기','/programs/'))
    join=section('지금 내 자리에서,<br>링커스와 함께.','처음 탐색하는 학생도, 현장의 경험을 나누고 싶은 사람도 만날 수 있습니다.',join_tiles(),'soft')
    page('/','링커스 — 우리가 연결되어 서로의 기회가 되는 곳','현직자 인터뷰, 직무·산업 연구, AI·실무 프로젝트와 동문·멘토 네트워크. 2016년부터 이어온 커리어 커뮤니티 링커스.',banner+hero+proof+strip+featured+projects+journey+moments()+activities+stories+sponsor_section(globals(),compact=True)+join)

def join_tiles():
    return '<div class="join-grid brand-join-grid"><article class="join-tile brand-join-tile"><span class="overline">YB · 대학생·취업 준비생</span><h3 lang="en">Talent Network</h3><p class="brand-join-promise">관심 있는 일을, 직접 해본 경험으로</p><p>현직자에게 실제 업무와 고민을 묻고, AI 프로젝트로 해결책을 만들며 나에게 맞는 진로와 역량을 키웁니다</p>'+a('YB 모집 안내','/join/yb/','button primary')+'</article><article class="join-tile dark brand-join-tile"><span class="overline">OB · 수료자와 함께하는 현직자·멘토</span><h3 lang="en">Professional Network</h3><p class="brand-join-promise">함께 쌓은 경험을, 다음 기회로</p><p>수료 후에도 일과 커리어의 고민을 나누고, 멘토링과 사이드 프로젝트로 서로의 다음 도전을 함께합니다</p>'+a('OB·멘토 참여 안내','/join/ob/','button white')+'</article></div>'

def network_identity(kind):
    name = 'Talent Network' if kind == 'yb' else 'Professional Network'
    label = 'YB' if kind == 'yb' else 'OB'
    return '<div class="network-identity"><span class="network-identity-badge">'+label+'</span><span lang="en">'+name+'</span></div>'

def brand_networks():
    return '''<section class="section brand-networks" id="networks" aria-labelledby="networks-title"><div class="shell">
      <div class="section-head"><div><span class="eyebrow">THE LINKUS NETWORK</span><h2 id="networks-title">하나의 링커스,<br>두 개의 네트워크</h2><p>진로를 탐색하는 시작부터, 각자의 일을 넓혀가는 다음 도전까지<br>우리는 서로의 질문과 경험으로 연결됩니다</p></div></div>
      <div class="brand-network-map">
        <div class="brand-network-root">'''+logo(width=210)+'''<p>우리가 연결되어<br>서로의 기회가 되는 곳</p></div>
        <div class="brand-network-branches">
          <article class="brand-network-node brand-network-node--talent" aria-labelledby="talent-network-title">
            <div class="brand-network-audience"><span>YB</span><p>대학생·취업 준비생</p></div>
            <h3 id="talent-network-title" lang="en">Talent Network</h3>
            <p class="brand-network-promise">관심 있는 일을, 직접 해본 경험으로</p>
            <p class="brand-network-description">관심 분야의 현직자를 만나 실제 업무와 고민을 듣고, AI 프로젝트로 해결책을 만들어봅니다</p>
            <ul class="brand-network-topics" aria-label="Talent Network 활동"><li>직무·산업 탐구</li><li>현직자 인터뷰</li><li>AI·실무 프로젝트</li></ul>
            '''+a('YB 모집 안내 →','/join/yb/','text-link')+'''
          </article>
          <article class="brand-network-node brand-network-node--professional" aria-labelledby="professional-network-title">
            <div class="brand-network-audience"><span>OB</span><p>링커스 활동을 수료한 사람들</p></div>
            <h3 id="professional-network-title" lang="en">Professional Network</h3>
            <p class="brand-network-promise">함께 쌓은 경험을, 다음 기회로</p>
            <p class="brand-network-description">수료 후에도 서로의 일과 고민을 나누며, 멘토링과 프로젝트로 새로운 경험을 함께 쌓습니다</p>
            <ul class="brand-network-topics" aria-label="Professional Network 활동"><li>커리어 교류</li><li>멘토링</li><li>사이드 프로젝트</li></ul>
            '''+a('OB·멘토 참여 안내 →','/join/ob/','text-link')+'''
          </article>
        </div>
        <div class="brand-network-bridge"><span class="brand-network-bridge-label">두 네트워크가 만나는 접점</span><ul><li>현직자 인터뷰</li><li>멘토링</li><li>YB × OB 프로젝트</li></ul></div>
        <p class="brand-network-note">YB 활동을 수료한 뒤에도 OB로 인연을 이어갑니다<br>취업 여부와 관계없이 함께하며, 외부 현직자와 멘토에게도 열려 있습니다</p>
      </div>
    </div></section>'''

def build_about():
    intro=top('나에게 맞는 일은,<br>직접 해보며 찾습니다.'.replace('<br>',' '),'링커스는 관심 있는 일을 직접 탐색하고, 함께 경험을 쌓는 커리어 커뮤니티입니다.','About Us')
    body='<div class="shell page-body"><div class="split"><div><span class="eyebrow">WHY LINKUS</span><h2>무엇을 좋아하고 잘하는지,<br>일의 현장에서 알아갑니다.</h2><p>검색만으로 알기 어려운 일이 있습니다. 관심 업계의 현직자를 만나 질문하고, 팀과 함께 조사하고 만들다 보면 내가 좋아하는 일과 더 잘하고 싶은 일이 구체적으로 보이기 시작합니다.</p><p>링커스는 2016년부터 이 탐색을 함께해왔습니다. 현직자 인터뷰와 직무·산업 연구, 프로젝트와 동문 교류를 이어왔고, 20기에는 AI를 직접 활용하는 개인·팀 프로젝트로 경험을 넓혔습니다.</p></div><div class="manifesto">나에게 맞는 일을 찾고,<br><em>AI·실무 역량</em>을 키워<br>취업·창업 등<br>수익 기회로 연결합니다.</div></div></div>'
    principles='<div class="principles">'+''.join(f'<article class="principle"><h3>{t}</h3><p>{d}</p></article>' for t,d in [('질문할 수 있는 환경','직무가 궁금한 사람이 먼저 질문하고, 경험 있는 사람이 실제 일의 이야기를 나눕니다.'),('해본 일로 남는 활동','조사와 인터뷰를 바탕으로 제안하고 만들어봅니다. 결과뿐 아니라 무엇을 바꿨는지도 남깁니다.'),('수료 이후에도 이어지는 관계','취업을 준비하는 동문, 현업에 있는 동문, 외부 멘토가 서로 다른 관점을 더합니다.')])+'</div>'
    page('/about/','링커스 소개','Talent Network(YB)와 Professional Network(OB)가 연결되는 커리어 커뮤니티 링커스',intro+brand_networks()+body+section('직무 탐구에서 AI 프로젝트까지','20기는 현직자 인터뷰를 바탕으로 개인·팀 AI 프로젝트를 진행했습니다',activity_path()+'<div class="buttons activity-links">'+a('활동 소개 영상 보기 ↗','https://www.youtube.com/watch?v=gClkxai8kw4','button',True)+'</div>','soft',('프로젝트 살펴보기','/projects/'))+section('우리가 함께하는 방식','',principles)+section('지금까지 이어온 연결','',stats(),'soft',('걸어온 길 보기','/history/'))+section('직접 보고, 함께할 방법을 찾아보세요.','',join_tiles()))
    build_history()

def recognition_cards():
    return '<div class="recognition-grid">'+''.join(
        f'<article class="recognition-card"><span class="recognition-years">{e(item["years"])}</span><strong>{e(item["result"])}</strong><h3>{e(item["title"])}</h3></article>'
        for item in DATA['recognitions'])+'</div>'

def activity_path():
    steps=[
        ('01','관심 분야 알아보기','직무와 산업의 변화를 조사하고, 현직자에게 직접 확인할 질문을 준비합니다','직무·산업 연구'),
        ('02','현직자에게 묻기','실제 업무는 어떤지, 무엇이 어렵고 불편한지 듣고 내가 풀어볼 문제를 찾습니다','인터뷰·문제 정의'),
        ('03','AI로 해결책 만들기','조사와 인터뷰를 바탕으로 해결책을 만들고, 피드백을 받아 개선합니다','개인·팀 프로젝트')
    ]
    return '<div class="activity-path">'+''.join(f'<article><span class="path-number">{n}</span><h3>{t}</h3><p>{d}</p><span class="path-output">{out}</span></article>' for n,t,d,out in steps)+'</div>'

def build_history():
    events=[]
    for item in DATA['history']:
        more=a(item['link_label']+' →',item['link'],'text-link') if item.get('link') else ''
        events.append(f'<article><span class="eyebrow">{e(item["date"])}</span><h2>{e(item["title"])}</h2><p>{e(item["description"])}</p>{more}</article>')
    intro=top('2016년부터, 20기까지','현직자를 직접 만나던 질문이 직무 탐구와 프로젝트, 수료 이후의 교류로 이어졌습니다','About Us')
    awards=section('링커스의 선정 이력','',recognition_cards(),'recognition-section')
    timeline=section('우리가 걸어온 길','', '<div class="timeline">'+''.join(events)+'</div>','history-section')
    page('/history/','걸어온 길','2016년부터 이어온 링커스의 활동과 선정 이력',intro+awards+timeline+'<div class="shell history-archive">'+archive_cta()+'</div>')


COLLECTION_INFO={
 'interviews':('현직자 인터뷰','궁금한 직무를, 직접 만나 묻습니다.','현장의 이야기를 듣고 질문을 다듬으며, 내 진로와 프로젝트의 방향을 찾아갑니다.'),
 'projects':('AI·실무 프로젝트','생각에서 끝내지 않고, 직접 만들어봅니다.','AI 프로젝트부터 산학협력까지. 팀이 함께 만든 결과물과 그 과정을 소개합니다.'),
 'research':('연구·인사이트','그 직무에서는 지금, 무슨 일이 일어날까?','링커슈와 JMT9 등 직무·산업 탐구에서 출발한 질문과 배움을 모았습니다.'),
 'lectures':('전문가 강연','현직자의 관점으로, 일을 새롭게 봅니다.','AI·직무·창업·취업 준비까지, 외부 연사와 동문이 나눈 경험을 만납니다.'),
 'programs':('기타 프로그램','같이 해보는 경험이, 다음 도전이 됩니다.','기업탐방, 멘토링, 워크숍과 교류 프로그램을 1~20기 활동 기록으로 만나보세요.')
}

def build_collections():
    subnav='<nav class="subnav" aria-label="활동 콘텐츠">'+''.join(a(info[0],f'/{key}/','') for key,info in COLLECTION_INFO.items())+'</nav>'
    for key,(name,title,desc) in COLLECTION_INFO.items():
        items=DATA[key]
        categories=list(dict.fromkeys(x['category'] for x in items))
        filters='<div class="filters" role="group" aria-label="분야 선택"><button class="filter" type="button" data-filter="전체" aria-pressed="true">전체</button>'+''.join(f'<button class="filter" type="button" data-filter="{e(t)}" aria-pressed="false">{e(t)}</button>' for t in categories)+'</div>' if len(categories)>1 else ''
        cohorts=sorted(set(x['cohort'] for x in items),key=lambda x:int(re.search(r'\d+',x).group()) if re.search(r'\d+',x) else 0,reverse=True)
        selections=list(dict.fromkeys(x.get('selection','') for x in items if x.get('selection')))
        selects='<div class="collection-selects"><div><label for="cohort-filter">기수</label><select id="cohort-filter"><option value="전체">모든 기수</option>'+''.join(f'<option>{e(x)}</option>' for x in cohorts)+'</select></div>'
        if selections:selects+='<div><label for="selection-filter">선정 구분</label><select id="selection-filter"><option value="전체">전체 사례</option>'+''.join(f'<option>{e(x)}</option>' for x in selections)+'</select></div>'
        selects+='</div>'
        legend=''
        if key=='interviews':legend='<details class="selection-guide"><summary>수상작과 대표 사례는 어떻게 골랐나요?</summary><p><strong>인터뷰 발표 수상작</strong>은 컨택 발표 시상 기록을 확인했습니다<br><strong>연구 수상팀 인터뷰</strong>는 JMT9·링커슈 수상팀의 연계 인터뷰입니다<br><strong>대표 사례</strong>는 원문의 질문과 답변을 바탕으로 선정했으며 수상 여부를 뜻하지 않습니다</p><p>활동 당시의 기록을 익명으로 요약했습니다. 원문과 수상 근거는 각 상세 페이지에서 확인할 수 있습니다</p></details>'
        if key=='research':legend='<details class="selection-guide"><summary>연구 보고서와 발표 주제 소개</summary><p><strong>연구 보고서</strong>는 확보한 원문에서 내용을 요약했습니다<br><strong>발표 주제 소개</strong>는 공식 일지에 기록된 발표 범위만 소개합니다</p><p>각 글에 활동 연도와 수상 근거를 함께 표시했습니다</p></details>'
        panel=f'<div class="filter-panel"><div class="collection-controls"><div class="searchbox"><label for="content-search">{e(name)} 검색</label><input id="content-search" type="search" placeholder="관심 있는 주제·키워드" autocomplete="off"></div>{selects}</div>{filters}</div>{legend}<p class="result-caption" id="result-count" aria-live="polite">{len(items)}개의 이야기</p>'
        more='<div class="load-more"><button type="button" class="button" id="load-more" hidden>더보기</button></div>'
        body=top(title,desc)+'<div class="shell page-body" data-collection>'+subnav+panel+cards(items,key)+more+'<div class="empty" id="no-results" hidden><h2>검색 결과가 없습니다.</h2><p>다른 키워드나 기수·분야를 선택해보세요.</p><button type="button" class="button" data-reset>검색 초기화</button></div>'+archive_cta()+'</div>'
        page(f'/{key}/',name,desc,body)
        for item in items:
            path=f'/{key}/{item["slug"]}/'
            article=''.join('<section><h2>'+e(t)+'</h2>'+''.join('<p>'+e(paragraph)+'</p>' for paragraph in p.split('\n\n') if paragraph.strip())+'</section>' for t,p in item['sections'])
            if item.get('takeaway'):article+='<aside class="takeaway"><span>이 활동에서 남은 질문</span><p>'+e(item['takeaway'])+'</p></aside>'
            article+='<p class="source-note">활동 기록 요약 · '+e(item['note'])+'</p>'
            article+=source_links(item,a)+related_media(item,a)
            if item.get('related'):article+='<div class="buttons">'+a('함께 이어진 이야기',item['related'],'button')+'</div>'
            meta=[('활동',item['cohort']),('시기',item.get('date') or item['year']+'년'),('분야',item['category'])]
            if item.get('selection'):meta.append(('선정',item['selection']))
            if item.get('record_type'):meta.append(('자료',item['record_type']))
            if item.get('award'):meta.append(('기록',item['award']))
            aside='<aside class="article-side"><h2>이 활동은</h2><dl class="meta-list">'+''.join(f'<div><dt>{e(t)}</dt><dd>{e(d)}</dd></div>' for t,d in meta)+'</dl><div class="buttons">'+a('목록으로',f'/{key}/','button full')+a('링커스 참여 안내','/join/','button primary full')+'</div></aside>'
            page(path,item['title'],item['summary'],top(item['title'],item['summary'],name)+'<div class="shell page-body"><div class="article-layout"><article class="article-body">'+visual(item)+article+'</article>'+aside+'</div>'+archive_cta()+'</div>')

def build_participation():
    from participation_v08 import build_participation as render
    render(globals())

def build_network():
    from participation_v08 import build_network as render
    render(globals())
    # Append sponsor history without changing the alumni and employer views.
    PAGES['/network/']['body'] += clean_copy(sponsor_section(globals()))

def build_stories():
    groups = [
        ('career-stories', '합격 수기', '다음 기회로 이어진 경험', '취업을 준비하며 겪은 과정과 링커스에서 얻은 경험을 나눕니다', DATA.get('success_stories', [])),
        ('activity-stories', '활동 후기', '함께 활동하며 달라진 것', '진로를 알아가고, 함께 일하고, 새로운 일에 도전한 멤버들의 이야기', DATA['stories']),
    ]
    tabs = '<div class="stories-tabs" data-stories-tabs aria-label="후기 종류">'+''.join(
        f'<a href="/stories/#{key}" id="tab-{key}" data-stories-tab="{key}">{label}</a>' for key,label,_,_,_ in groups
    )+'</div>'
    panels = []
    for key,label,title,description,items in groups:
        contents = '<div class="story-grid two">'+''.join(story(x) for x in items)+'</div>' if items else '<div class="stories-empty"><h3>새로운 합격 수기를 준비하고 있어요</h3><p>동문들이 보내준 이야기를 차례로 소개할게요</p></div>'
        records = ''
        introduction = ''
        if key == 'activity-stories':
            introduction, gallery = activity_gallery(DATA, a)
            records = gallery + source_links({'sources': DATA.get('activity_archives', [])}, a)
        panels.append(f'<section id="{key}" data-stories-panel aria-labelledby="tab-{key}">{introduction}<div class="stories-panel-heading"><h2>{title}</h2><p>{description}</p></div>{contents}<div class="stories-more"><button class="button" type="button" data-stories-more hidden>더보기</button></div>{records}</section>')
    invite='<section class="archive-invite"><div><h2>다음 사람에게 내 경험을 나눠주세요</h2><p>활동하며 배운 점부터 취업을 준비한 과정까지, 짧은 이야기라도 좋아요</p></div>'+a('내 경험 전하기 ↗',CHANNELS['kakao'],'button primary',True)+'</section>'
    body=top('활동 후기와 합격 수기','링커스에서 어떤 경험을 했고, 그 경험은 어디로 이어졌을까요? 함께한 사람들의 이야기입니다','Join Us')+'<div class="shell page-body" data-stories-component>'+tabs+''.join(panels)+invite+'</div>'
    page('/stories/','활동 후기·합격 수기','링커스 멤버들의 활동 후기와 동문들의 합격 수기를 모아 읽어보세요',body)

def build_events():
    event=DATA['newyear_event']
    schedule=f'<time datetime="{e(event["starts_at"])}">{e(event["date_label"])} · {e(event["time_label"])}</time>'
    venue='<p class="event-venue"><strong>장소</strong> · 아일랜드이너프 역삼점</p>'
    invitation=newyear_invitation()
    details='자세한 모임 안내는 초대장에서 확인해주세요' if event.get('invitation_enabled',False) else '초대장과 자세한 참가 안내는 준비가 끝나는 대로 공개합니다'
    body=top('2027 신년회','함께했던 사람들과 안부를 나누고, 새로운 인연을 만나는 자리','Join Us')+'<div class="shell page-body"><section class="featured-event"><div><span class="pill">2027 LINKUS NEW YEAR</span><h2>오랜만의 안부,<br>새로운 만남</h2><p class="event-schedule">'+schedule+'</p>'+venue+'<p>링커스의 새해 첫 만남을 준비하고 있어요<br>'+details+'</p><div class="buttons">'+invitation+a('OB·멘토 참여 안내','/join/ob/','button white')+'</div></div><div class="event-art"><span>LINKUS · NEW YEAR</span><b>다시 만나,<br>이어갑니다</b><span>2027</span></div></section></div>'
    page('/events/newyear/','2027 신년회',f'링커스 2027 신년회 · {event["date_label"]} {event["time_label"]} · 초대장과 모임 안내',body)
    page('/events/','모임·행사','링커스의 모임과 행사 안내',top('활동 밖에서도, 관계는 이어집니다','함께했던 사람을 다시 만나고, 새로운 경험을 나누는 자리입니다','Join Us')+'<div class="shell page-body"><div class="join-tile"><span class="eyebrow">2027 신년회</span><h2>오랜만의 안부, 새로운 만남</h2><p>'+schedule+'</p>'+venue+'<p>'+details+'</p><div class="buttons">'+invitation+a('행사 안내 보기','/events/newyear/','button')+'</div></div></div>')

    page('/invite/','2027 링커스 신년 네트워킹 초대장','2027년 1월 16일 토요일 오후 7시 · 아일랜드이너프 역삼점',top('감사함을 담아, 초대합니다','링커스 신년 네트워킹 초대장으로 연결하고 있어요','Join Us')+'<div class="shell page-body"><p>자동으로 열리지 않으면 아래 버튼을 눌러주세요</p>'+a('초대장 열기 ↗',INVITATION_DESTINATION,'button primary')+'</div>')

FAQ=[
 ('링커스는 어떤 활동을 하나요?','현직자 인터뷰, 직무·산업 연구, AI·실무 프로젝트, 전문가 강연과 교류 활동을 합니다. 기수별 세부 프로그램은 해당 모집 공고에서 안내합니다.'),
 ('Talent Network와 Professional Network는 어떻게 다른가요?','Talent Network는 YB가 직무를 탐색하고 현직자 인터뷰와 AI·실무 프로젝트로 경험을 쌓는 네트워크입니다. Professional Network는 활동을 수료한 OB가 기수를 넘어 교류하고 멘토링·프로젝트를 함께하는 네트워크입니다. 취업 준비 중인 OB도 함께하며, 외부 현직자와 멘토도 참여할 수 있습니다. 두 네트워크는 인터뷰와 멘토링, YB×OB 프로젝트로 연결됩니다'),
 ('아직 진로를 정하지 못했는데 참여할 수 있나요?','링커스는 관심 있는 일을 알아보고 직접 경험하며 진로를 구체화하는 커뮤니티입니다. 어떤 분야가 궁금한지부터 생각해보세요. 21기 지원 자격과 선발 기준은 최종 모집 공고에서 확인할 수 있습니다.'),
 ('개발을 모르거나 비전공자여도 참여할 수 있나요?','20기에는 비전공자도 각자의 수준에 맞춰 AI 프로젝트에 참여했습니다. 개발 경험만큼 관심 분야를 탐구하고 직접 시도하는 과정이 중요합니다. 다음 기수의 지원 자격과 세부 프로그램은 모집 공고에서 확인해주세요.'),
 ('지금 YB로 지원할 수 있나요?','21기 운영진은 2026년 12월 28일부터 2027년 1월 12일까지 모집합니다. 4개 팀에서 20명 내외를 선발하며, 운영진은 1~6월 활동합니다. 일반 멤버는 2월 중 별도 모집 예정입니다. 최신 안내는 YB 모집·지원 페이지에서 확인해주세요.'),
 ('수료했지만 아직 취업 준비 중이어도 OB인가요?','네. OB는 취업 여부가 아니라 링커스 수료 이력에 따른 구분입니다. 현재 상황에 맞게 정보를 업데이트하고 교류에 참여할 수 있습니다.'),
 ('수료자가 아닌 현직자는 어떻게 참여하나요?','OB·멘토 참여 메뉴에서 외부 멘토 경로를 확인해주세요. 인터뷰, 프로젝트 피드백, 강연 등 함께할 수 있는 방식을 운영진과 논의할 수 있습니다.'),
 ('인터뷰에 참여했던 사람은 모두 지금도 멘토인가요?','과거 인터뷰 참여 이력과 현재 멘토 참여는 다릅니다. 홈페이지는 활동 기록과 현재 동문·멘토 네트워크를 구분해 소개합니다.'),
 ('보고서와 발표자료는 어디에서 볼 수 있나요?','링커스 네이버 카페에서 활동 자료를 확인할 수 있습니다. 일부 게시판과 자료는 카페 가입·등급에 따라 접근이 제한될 수 있습니다.'),
 ('활동 일정과 회비는 어디에서 확인하나요?','기수별로 정해지는 내용이므로 최신 모집 공고를 확인해주세요. 이전 기수의 조건이 다음 기수에 그대로 적용되지는 않습니다.')
]

def build_support():
    faq='<div class="faq-list">'+''.join(f'<details><summary>{e(q)}</summary><p>{e(v)}</p></details>' for q,v in FAQ)+'</div>'
    page('/faq/','참여 안내·FAQ','링커스 YB, OB, 외부 멘토의 참여와 활동에 관한 안내.',top('궁금한 점을 먼저 살펴보세요.','모집·참여·활동 자료에 관한 질문을 모았습니다.','Contact Us')+'<div class="shell page-body">'+faq+'<div class="buttons">'+a('더 궁금한 점 문의하기',CHANNELS['kakao'],'button primary',True)+'</div></div>')
    contact='<div class="principles">'+''.join(f'<article class="principle"><h2>{t}</h2><p>{d}</p></article>' for t,d in [('참여·가입 문의','YB 모집, 동문 정보 업데이트, 외부 멘토 참여에 관한 문의를 받습니다.'),('강연·멘토링 협력','현장의 경험을 나누고 싶다면 관심 분야와 가능한 참여 방식을 알려주세요.'),('기업·기관 협력','산학협력 프로젝트, 후원·협찬, 함께 만들고 싶은 프로그램을 제안해주세요.')])+'</div><div class="contact-callout"><h2>링커스 운영진에게 연락하기</h2><p>문의 목적과 함께 간단한 소개를 남겨주시면 내용을 확인하고 안내하겠습니다.</p><div class="buttons">'+a('카카오톡으로 문의 ↗',CHANNELS['kakao'],'button primary',True)+a('인스타그램 방문 ↗',CHANNELS['instagram'],'button',True)+'</div></div>'
    sponsor_intro='<div class="sponsor-contact-link"><div><strong>'+str(len(SPONSORS['brands']))+'개 기업·브랜드가 함께해 온 링커스</strong><p>행사·프로그램 후원과 협찬을 제안해주세요</p></div>'+a('역대 후원·협찬 이력','/network/#sponsors','text-link')+'</div>'
    page('/contact/','문의·협력','링커스 참여, 강연·멘토링, 기업·기관 협력 문의.',top('함께할 방법을 이야기해주세요.','참여 문의부터 프로젝트·강연·후원 협력까지, 공식 채널로 연락해주세요.','Contact Us')+'<div class="shell page-body">'+sponsor_intro+contact+'</div>')
    channeldata=[('cafe','네이버 카페','보고서와 발표자료, 활동 공지'),('instagram','인스타그램','모집 소식과 활동 현장'),('youtube','유튜브','멤버 인터뷰와 활동 영상'),('kakao','카카오톡 채널','참여·협력 문의와 공식 안내')]
    channelcards='<div class="channel-grid">'+''.join(f'<a class="channel" href="{CHANNELS[k]}" target="_blank" rel="noopener noreferrer"><span>LINKUS OFFICIAL ↗</span><h2>{t}</h2><p>{d}</p><strong>{"채널 구독·영상 보기" if k=="youtube" else "팔로우·소식 보기" if k=="instagram" else "채널 열기"}</strong></a>' for k,t,d in channeldata)+'</div>'
    page('/channels/','공식 채널','링커스 네이버 카페, 인스타그램, 유튜브, 카카오톡 공식 채널.',top('링커스의 다음 소식을 만나보세요.','글, 사진, 영상으로 쌓이는 활동 기록. 관심 있는 채널에서 함께해주세요.','Contact Us')+'<div class="shell page-body">'+channelcards+'</div>')
    privacy='<article class="article-body privacy-copy"><h2>홈페이지에서 공개하는 정보</h2><p>활동 소개와 후기는 개인의 이름·연락처 등 식별 정보를 제외한 요약을 중심으로 제공합니다. 연락처와 내부 운영 명단은 공개하지 않습니다.</p><h2>신청·문의할 때의 안내</h2><p>신청은 각 참여·행사 페이지에 연결된 접수처에서, 문의는 링커스의 공식 채널에서 진행합니다. 개인정보를 입력하기 전에 해당 접수처의 수집 항목·이용 목적·보유 기간·동의 안내를 확인해주세요.</p><h2>링크된 외부 서비스</h2><p>네이버 카페, 인스타그램, 유튜브, 카카오톡, 구글폼으로 이동하면 각 서비스의 개인정보 처리방침이 적용됩니다.</p><h2>정정·삭제 요청</h2><p>공개된 활동 소개나 후기에 정정·삭제가 필요한 내용이 있다면 링커스 운영진에게 해당 페이지와 요청 사항을 알려주세요.</p><div class="buttons">'+a('운영진 문의',CHANNELS['kakao'],'button primary',True)+'</div></article>'
    page('/privacy/','개인정보 안내','링커스 홈페이지의 공개 자료와 신청·문의 접수처 안내.',top('개인정보 안내','공개 자료와 신청·문의 시 확인할 내용을 안내합니다.','Contact Us')+'<div class="shell page-body">'+privacy+'</div>')

def html_page(path,data):
    redirect = f'<meta http-equiv="refresh" content="0; url={e(INVITATION_DESTINATION)}">' if path == '/invite/' else ''
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(data['title'])} | LINKUS</title><meta name="description" content="{e(data['desc'])}">{redirect}<meta name="theme-color" content="#002555"><meta property="og:type" content="website"><meta property="og:site_name" content="LINKUS"><meta property="og:title" content="{e(data['title'])}"><meta property="og:description" content="{e(data['desc'])}"><meta property="og:image" content="https://linkus.ai.kr{SHARE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="1200"><meta property="og:image:alt" content="LinkUs 링커스 로고"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://linkus.ai.kr{SHARE}"><meta property="og:url" content="https://linkus.ai.kr{path}"><link rel="canonical" href="https://linkus.ai.kr{path}"><link rel="icon" href="{MARK}" type="image/svg+xml"><link rel="apple-touch-icon" href="{SHARE}"><link rel="stylesheet" href="/app.css?v={ASSET_VERSION}"><script src="/app.js?v={ASSET_VERSION}" defer></script></head><body>{header()}<main id="content" tabindex="-1">{data['body']}</main>{footer()}{floating_channels(CHANNELS)}</body></html>'''

def standalone():
    # The downloadable file must remain readable when a file viewer blocks scripts.
    # All pages and image sources are present in the HTML before any JS executes.
    css=(DIST/'app.css').read_text()
    assets={}
    for p in (DIST/'assets').iterdir():
        mimes={'.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.woff2':'font/woff2','.svg':'image/svg+xml'}
        if p.suffix not in mimes or p.name=='interview-table.png':continue
        mime=mimes[p.suffix]
        assets['/assets/'+p.name]='data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode()
    for src,uri in assets.items():css=css.replace(src,uri).replace(src.lstrip('/'),uri)
    def embed(markup, route='/'):
        markup=re.sub(r'src="(/assets/[^\"]+)"',lambda m:'src="'+assets[m.group(1)]+'"',markup)
        markup=markup.replace('loading="lazy"','loading="eager"')
        def link(m):
            href=m.group(1)
            if href=='#content':
                return m.group(0)
            if href.startswith('/'):
                return 'href="#'+href+'"'
            if href.startswith('#'):
                return 'href="#'+route+href+'"'
            return m.group(0)
        return re.sub(r'href="([^\"]+)"',link,markup)

    routes=[r for r in PAGES if r!='/']+['/']
    anchors=[]; bodies=[]; rules=[]
    for route in routes:
        data=PAGES[route]
        targets=[route]+[route+'#'+x for x in re.findall(r'\bid="([^\"]+)"',data['body'])]
        for target in targets:
            cls='standalone-target' if route!='/' else 'standalone-home-target'
            anchors.append(f'<span class="{cls}" id="{e(target)}" aria-hidden="true"></span>')
            if route!='/':
                rules.append(f'.standalone-target[id="{target}"]:target~.standalone-page[data-route="{route}"]{{display:block}}')
        cls='standalone-page'+(' standalone-home' if route=='/' else '')
        bodies.append(f'<section class="{cls}" data-route="{e(route)}" data-title="{e(data["title"])}" data-description="{e(data["desc"])}">'+embed(data['body'],route)+'</section>')
    fallback=''.join(anchors)+''.join(bodies)
    css+='''
.standalone-target,.standalone-home-target{display:block;height:0;scroll-margin-top:12px}
.standalone-page{display:none}.standalone-home{display:block}
.standalone-target:target~.standalone-home{display:none}
.offline-menu{display:none;margin-left:auto}.offline-menu>summary{cursor:pointer;list-style:none;border:1px solid var(--line);border-radius:9px;padding:12px 18px;font-weight:700;color:var(--ink);background:white}
@media(max-width:760px){.offline-menu{display:block}}
.offline-menu>summary::-webkit-details-marker{display:none}
.offline-menu nav{position:absolute;right:3%;top:100%;background:white;border:1px solid var(--line);border-radius:14px;padding:20px;max-height:70vh;overflow:auto;width:min(360px,94vw);box-shadow:0 12px 30px #122d4320;z-index:100}
.offline-menu h2{font-size:14px;color:#57728a;margin:18px 10px 4px}.offline-menu h2:first-child{margin-top:0}
.offline-menu .nav-link{display:block;padding:9px 10px}
html:not(.has-script) .header{position:relative}
html:not(.has-script) .header-inner{height:auto;min-height:69px;flex-wrap:wrap;padding-top:12px;padding-bottom:12px}
html:not(.has-script) .offline-menu[open]{width:100%;margin-left:0}
html:not(.has-script) .offline-menu[open]>summary{width:max-content;margin-left:auto}
html:not(.has-script) .offline-menu nav{position:static;width:100%;max-height:none;border:0;box-shadow:none;padding:12px 0}
html:not(.has-script) .filter-panel,html:not(.has-script) #result-count,html:not(.has-script) .skip{display:none}
'''+''.join(rules)
    nav=''.join('<h2>'+e(label)+'</h2>'+''.join(a(t,p,'nav-link') for t,p in items) for label,_,items in MENU)
    native_menu='<details class="offline-menu" id="offline-menu"><summary>메뉴</summary><nav aria-label="전체 메뉴">'+nav+'</nav></details>'
    static_header=re.sub(r'<button id="mobile-menu".*?</button>',native_menu,header())
    bootstrap='''
window.LINKUS_PAGES={};window.LINKUS_ASSETS={};
document.querySelectorAll('.standalone-page').forEach(page=>{
  window.LINKUS_PAGES[page.dataset.route]={title:page.dataset.title,desc:page.dataset.description,body:page.innerHTML};
});
document.documentElement.classList.add('has-script');
'''
    script=bootstrap+(DIST/'app.js').read_text()
    home=html_page('/',{'title':PAGES['/']['title'],'desc':PAGES['/']['desc'],'body':fallback})
    home=home.replace(header(),embed(static_header)).replace(footer(),embed(footer()))
    home=home.replace(f'<link rel="stylesheet" href="/app.css?v={ASSET_VERSION}">','<style>'+css+'</style>')
    home=home.replace(f'<script src="/app.js?v={ASSET_VERSION}" defer></script>','')
    home=re.sub(r'<meta property="og:[^>]+>|<meta name="twitter:[^>]+>|<link rel="canonical"[^>]+>|<link rel="icon"[^>]+>|<link rel="apple-touch-icon"[^>]+>','',home)
    home=home.replace('</body>','<template id="font-license">'+e((DIST/'assets/Pretendard-LICENSE.txt').read_text())+'</template><script>'+script+'</script></body>')
    out=ROOT.parent/'링커스_홈페이지_운영준비본_v0.16.html'
    out.write_text(home)
    return out

def main(generate_standalone=True):
    write_brand_assets()
    build_home();build_about();build_collections();build_participation();build_network();build_stories();build_events();build_support()
    css='\n'.join((ROOT/'src'/name).read_text() for name in ('base.css','site.css','participation.css','covers.css','network.css','sponsors.css','home.css','branding.css','channels.css'))
    css=css.replace("url('assets/", "url('/assets/")
    (DIST/'app.css').write_text(css)
    shutil.copyfile(ROOT/'src/site.js',DIST/'app.js')
    old_map=ROOT/'docs/page-map.json'
    if old_map.exists():
        for old_route in json.loads(old_map.read_text()):
            if old_route not in PAGES:
                stale=DIST/old_route.strip('/')/'index.html'
                if stale.exists(): stale.unlink()
    for path,data in PAGES.items():
        out=DIST/path.strip('/')/'index.html'
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(html_page(path,data))
    missing=top('요청한 페이지를 찾을 수 없습니다.','주소가 변경됐거나 삭제된 페이지일 수 있습니다.')+'<div class="shell page-body">'+a('홈으로 이동','/','button primary')+'</div>'
    (DIST/'404.html').write_text(html_page('/404.html',{'title':'페이지를 찾을 수 없습니다','desc':'링커스 홈페이지로 돌아가기','body':clean_copy(missing)}))
    (DIST/'.nojekyll').touch()
    (DIST/'CNAME').write_text('linkus.ai.kr\n')
    (DIST/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://linkus.ai.kr/sitemap.xml\n')
    (DIST/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>https://linkus.ai.kr'+p+'</loc><lastmod>'+DATA['updated']+'</lastmod></url>' for p in PAGES)+'</urlset>')
    (ROOT/'docs/page-map.json').write_text(json.dumps({p:d['title'] for p,d in PAGES.items()},ensure_ascii=False,indent=2))
    out=standalone() if generate_standalone else None
    print(json.dumps({'pages':len(PAGES),'articles':sum(len(DATA[k]) for k in COLLECTION_INFO),'stories':len(DATA['stories']),'standalone':str(out)},ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build the Linkus static website')
    parser.add_argument('--skip-standalone', action='store_true', help='Build only the deployment directory')
    args = parser.parse_args()
    main(generate_standalone=not args.skip_standalone)
