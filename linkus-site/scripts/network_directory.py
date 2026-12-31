"""Show employers and professional experience together, without ranking people by employer size."""

FEATURED = {
    'alumni': ['삼성전자','현대자동차','SK하이닉스','기업 대표·사업가','LG전자','변리사','CJ올리브영','삼정KPMG','감정평가사','우리은행','하나은행','토스'],
    'external': ['기업 대표·사업가','삼성전자','SK하이닉스','네이버','현대자동차','LG전자','회계사','아모레퍼시픽','CJ ENM','한국전력공사','SBS','감정평가사'],
}

def network_hero(c):
    a = c['a']
    return '''<section class="network-hero"><div class="shell">
      <span class="eyebrow light">LINKUS NETWORK · SINCE 2016</span>
      <div class="network-hero-head"><div><h1>20기 동안 쌓아온<br>사람과 경험의 연결</h1>
      <p>관심 있는 일을 먼저 해본 사람에게 묻고,<br>다음 도전을 함께할 동료를 만납니다</p></div>
      <div class="network-hero-action">'''+a('나도 함께하기','/join/ob/','button')+'''</div></div>
      <nav class="brand-network-links" aria-label="링커스의 두 네트워크">'''+a('YB · Talent Network','/join/yb/','')+'''<span aria-hidden="true">↔</span>'''+a('OB · Professional Network','/join/ob/','')+'''</nav>
      <div class="network-scale">'''+c['stats']()+'''</div>
      </div></section>'''

def experience_items(c, scope):
    data = c['DATA']
    companies = data['network_breakdown']['companies'] if scope == 'alumni' else data['network_external']['companies']
    items = [dict(x,kind='company') for x in companies]
    for x in data['professional_network']['categories']:
        if x[scope]:
            items.append({'label':x['label'],'count':x[scope],'kind':'profession',
                          'aliases':['대표','사업가','CEO','창업','사업 운영'] if x['key']=='business' else [x['label']]})
    priority = {name:i for i,name in enumerate(FEATURED[scope])}
    items.sort(key=lambda x:(priority.get(x['label'],len(priority)), -x['count'], x['label']))
    assert len({x['label'] for x in items}) == len(items)
    return [dict(x,rank=i) for i,x in enumerate(items)]

def company_panel(c, compact=False):
    data, e, a = c['DATA'], c['e'], c['a']
    scopes = [('alumni','수료 동문',data['network_breakdown']['company_basis']),
              ('external','외부 멘토',data['network_external']['basis'])]
    tabs = '<div class="network-tabs" role="tablist" aria-label="네트워크 대상">'+''.join(
        f'<button type="button" role="tab" id="network-tab-{key}" data-network-tab="{key}" aria-selected="{str(i==0).lower()}" aria-controls="network-panel-{key}" tabindex="{0 if i==0 else -1}">{label}</button>'
        for i,(key,label,_) in enumerate(scopes))+'</div>'
    panels = ''
    for i,(key,label,basis) in enumerate(scopes):
        items = experience_items(c,key)
        rows = ''.join(f'''<li class="employer-row" data-employer data-kind="{x['kind']}" data-rank="{x['rank']}" data-name="{e(x['label'])}" data-people="{x['count']}" data-search="{e(' '.join([x['label']]+x.get('aliases',[])))}">
          <span class="employer-name">{e(x['label'])}</span><span class="employer-row-count">{x['count']}<small>명</small></span></li>''' for x in items)
        directory = f'''<div class="employer-directory" data-employer-directory data-scope="{key}" data-limit="12">
          <div class="employer-controls"><label class="employer-search"><span class="sr-only">{label} 기업·경력 검색</span><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></svg><input data-employer-search type="search" placeholder="기업명·직업명으로 검색" autocomplete="off" aria-controls="employer-list-{key}"></label>
          <label class="employer-sort"><span class="sr-only">{label} 경력 정렬</span><select data-employer-sort aria-label="{label} 경력 정렬" aria-controls="employer-list-{key}"><option value="featured">대표 경력 먼저</option><option value="count">인원 많은 순</option><option value="name">가나다순</option></select><svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="m5 7 5 5 5-5"/></svg></label></div>
          <ul class="employer-list" id="employer-list-{key}" aria-label="{label}의 소속·경력 기록">{rows}</ul>
          <p class="employer-results" data-employer-results role="status" aria-live="polite">{len(items)}개 항목</p>
          <div class="employer-empty" data-employer-empty hidden><p>일치하는 기록이 없습니다</p><button type="button" class="button" data-employer-reset>전체 목록 보기</button></div>
          <button type="button" class="button employer-more" data-employer-more hidden>더보기</button>
          <noscript><p class="data-caption">전체 목록이 표시됩니다 · 검색과 정렬은 JavaScript가 켜진 브라우저에서 이용할 수 있습니다</p></noscript>
          </div>'''
        panels += f'''<section id="network-panel-{key}" class="network-tab-panel" role="tabpanel" aria-labelledby="network-tab-{key}" tabindex="0"{' hidden' if i else ''}>{directory}
          <p class="employer-disclaimer">{label}의 현재·이전 소속·경력 기록 · 같은 사람이 여러 항목에 포함될 수 있습니다</p>
          <details class="employer-basis"><summary>기록과 집계 기준</summary><p>{e(basis)}</p><p>기업명과 직업·사업 경력을 함께 보여주는 목록입니다 · 기업·기관 수에 직업 항목을 더하지 않습니다 · 기업의 공식 제휴나 추천을 뜻하지 않습니다</p><p>동문과 외부 멘토에 같은 기업이 포함될 수 있고, 한 사람의 이직·사업·전문직 경력이 여러 항목에 포함될 수 있어 항목별 인원을 더하지 않습니다 · 현재 재직이나 연락 가능 여부와는 별도입니다</p><p>{e(data['professional_network']['business_basis'])} · 대표 경력은 화면에서 먼저 소개하는 편집 순서이며, 우열을 뜻하지 않습니다</p></details></section>'''
    invite = '' if compact else '<div class="employer-invite"><div><h3>당신의 다음 경험도 함께 나눠주세요</h3><p>새로운 일터, 새로운 도전, 나누고 싶은 현장의 이야기</p></div>'+a('OB·멘토로 함께하기','/join/ob/','button dark')+'</div>'
    return '<div class="employer-component" id="alumni-workplaces" data-network-component>'+tabs+panels+invite+'</div>'
