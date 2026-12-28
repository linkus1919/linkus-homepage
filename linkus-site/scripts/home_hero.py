"""A photo-led entrance using already published Linkus activity records."""

from branding import logo

SCENES = [
    (3881, '경험을 나누고', '14기 STAY:G · 동문과 멘토가 만난 밤', '62% 64%'),
    (5195, '함께 만들고', '20기 LINK-UP · AI와 함께한 팀 대항전', '62% 67%'),
    (3261, '동료가 되고', '12기 실내 체육대회 · 함께 풀어가는 팀 미션', '61% 65%'),
]


def home_hero(c):
    data, e, a = c['DATA'], c['e'], c['a']
    photos, controls, captions = [], [], []
    for i, (record, label, caption, position) in enumerate(SCENES):
        item = next(x for x in data['programs'] if x['source_record'] == record)
        active = i == 0
        photos.append(f'''<figure id="hero-scene-{i}" class="hero-scene{' is-active' if active else ''}" data-hero-frame="{i}" aria-hidden="{str(not active).lower()}" style="--scene-position:{position}">
          <img src="{e(item['image'])}" alt="{e(item['image_alt'])}" width="1280" height="960" decoding="async" {'fetchpriority="high"' if active else 'loading="lazy"'}></figure>''')
        controls.append(f'''<button type="button" class="hero-scene-button" data-hero-select="{i}" aria-pressed="{str(active).lower()}" aria-controls="hero-scene-{i}">
          <img src="{e(item['image'])}" alt="" width="72" height="48" loading="lazy"><span>{label}</span></button>''')
        captions.append(f'''<a class="hero-scene-credit" data-hero-caption="{i}" href="/programs/{e(item['slug'])}/"{' hidden' if not active else ''}><span>사진 속 이야기</span>{e(caption)}</a>''')
    return '''<section class="home-cinematic" data-home-hero aria-label="링커스 소개">
      <div class="hero-scene-stage">'''+''.join(photos)+'''</div>
      <div class="hero-shade" aria-hidden="true"></div>
      <div class="shell hero-stage">
        <div class="hero-masthead"><span class="hero-signature">'''+logo(inverse=True, width=170)+'''</span><span class="hero-since">CAREER COMMUNITY<br>SINCE 2016</span></div>
        <div class="hero-statement">
          <h1><span>우리가 연결되어</span><span><em>서로의 기회</em>가 되는 곳</span></h1>
          <p class="hero-intro"><span>대학생과 현직자가 함께하는 커리어 커뮤니티, 링커스</span><span>관심 분야의 현직자를 직접 만나 실제 업무와 고민을 듣고,</span><span>AI로 해결책을 만들며 취업·창업에 도전할 경험과 역량을 쌓습니다</span></p>
          <div class="hero-actions">'''+a('링커스 참여하기','/join/','button hero-primary')+a('우리가 만든 결과물','/projects/','button hero-secondary')+'''</div>
        </div>
        <div class="hero-bottom"><div class="hero-scene-nav" role="group" aria-label="링커스 활동 장면 선택">'''+''.join(controls)+'''</div><div class="hero-credits" aria-live="polite">'''+''.join(captions)+'''</div></div>
      </div>
    </section>'''
