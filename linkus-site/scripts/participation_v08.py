"""Public participation pages. Only aggregate DB values enter these views."""

from network_directory import company_panel, network_hero

def breakdown_panel(c):
    d,e=c['DATA']['network_breakdown'],c['e']
    charts=''
    for key,title in [('industry','어떤 분야에서'),('roles','어떤 일을 하나요')]:
        maxval=max(x['count'] for x in d[key])
        rows=''.join(f'<li><div><span>{e(x["label"])}</span><strong>{x["count"]}명</strong></div><div class="bar-track" aria-hidden="true"><span style="width:{x["count"]/maxval*100:.1f}%"></span></div></li>' for x in d[key])
        charts+='<section class="breakdown-chart"><h3>'+title+'</h3><ol>'+rows+'</ol></section>'
    return '<div class="breakdown-grid">'+charts+'</div><details class="metric-basis"><summary>분야·직무 분류 기준 · 242명</summary><p>'+e(d['basis'])+'</p><p>두 표는 같은 242명을 각각 주 소속과 대표 직무로 분류했습니다. 분야와 직무 인원을 서로 더하지 않습니다</p></details>'

def build_participation(c):
    a,top,section,page,tags=[c[k] for k in ['a','top','section','page','tags']]
    action,DATA=c['action'],c['DATA']
    news='<aside class="participation-news"><div class="shell news-card"><div><span class="eyebrow">21기 운영진 모집</span><h2>다음 링커스를 함께 만들 사람을 찾습니다</h2><p>지원 기간 2026.12.28–2027.01.12 · 4개 팀, 20명 내외</p></div><div class="news-actions">'+a('운영진 모집 보기','/join/yb/','button primary')+a('신년회 안내','/events/newyear/','button')+'</div></div></aside>'
    page('/join/','참여 소개 · Talent & Professional Network','Talent Network(YB)와 Professional Network(OB), 지금 내게 맞는 링커스 참여 방법',news+top('지금 내 자리에서, 링커스와 함께','진로를 탐색하는 YB와 기수를 넘어 연결되는 OB · 두 네트워크에서 나에게 맞는 참여 방법을 찾아보세요','Join Us')+section('어떤 네트워크에서 시작할까요?','두 네트워크는 인터뷰, 멘토링, 공동 프로젝트로 이어집니다',c['join_tiles']()+'<div class="brand-join-about">'+a('링커스의 두 네트워크 알아보기 →','/about/#networks','text-link')+'</div>')+section('참여 전에 더 살펴보세요','', '<div class="link-grid">'+a('어떤 사람들이 연결되어 있나요?','/network/','link-tile')+a('먼저 활동한 사람들의 후기','/stories/','link-tile')+a('참여 안내·자주 묻는 질문','/faq/','link-tile')+'</div>','soft'))

    hero='<section class="recruit-hero"><div class="shell">'+c['network_identity']('yb')+tags(['21기 운영진 모집','대학 재학생·휴학생·졸업생','전공 무관'])+'<h1>링커스를 이끈 경험이<br>내 포트폴리오가 됩니다</h1><p class="lead">대학생과 현직자가 만나는 커뮤니티를 직접 운영하고,<br>AI를 활용해 기획·홍보·협업의 결과물을 만들어보세요</p><div class="buttons">'+action('yb','21기 운영진 지원하기')+a('모집 팀과 일정 보기','#recruit-details','button')+'</div><p class="recruit-period">지원 기간 <strong>2026.12.28–2027.01.12</strong></p></div></section>'
    outcomes=[('직접 운영한 경험','세션 기획, 캠페인, 협업 제안, 운영 자동화까지 맡은 업무의 결과와 개선 과정을 남깁니다'),('현직자의 피드백','AI 교육·역량평가를 기획하는 현직자의 코칭과, 다양한 직무 선배의 관점을 만납니다'),('함께 만드는 동료','다른 전공과 강점을 가진 운영진, 프로젝트를 함께할 학생과 동문이 연결됩니다')]
    value='<div class="principles">'+''.join('<article class="principle"><h3>'+t+'</h3><p>'+d+'</p></article>' for t,d in outcomes)+'</div>'
    teams=[
      ('기획운영','인터뷰에서 프로젝트까지, 배움의 흐름을 설계합니다','정규 세션·개인/팀 AI 프로젝트 기획, 운영 기록, AI 판단·검증 질문 설계','세션 기획안 · 운영 기록'),
      ('경영지원','사람과 데이터를 연결해 운영을 더 편하게 만듭니다','예산·지출·출결 관리, 멤버 온보딩, DB 정리와 반복 업무 자동화','운영 체계 · 자동화 전후 기록'),
      ('브랜드홍보','링커스의 경험을 사람들이 보고 싶은 콘텐츠로 만듭니다','홈페이지·SNS 운영, 캠페인 기획, 사진·글·롱폼/숏폼 영상, 성과 분석','콘텐츠 · 캠페인 성과 분석'),
      ('대외협력','현직자와 기업을 만나 함께할 일을 만듭니다','멘토·연사 섭외, 협찬 제안, 기업·기관 협력과 프로젝트 논의','협업 제안서 · 파트너 소통 경험')]
    teamhtml='<div class="team-grid" id="recruit-details">'+''.join('<article class="team-card"><span class="eyebrow">21기 운영진</span><h3>'+t+'</h3><p class="team-mission">'+m+'</p><p>'+w+'</p><div class="team-output">남길 수 있는 결과물<br><strong>'+o+'</strong></div></article>' for t,m,w,o in teams)+'</div><p class="data-caption">4개 팀에서 20명 내외 선발 · 지원 시 1·2지망과 적합성을 함께 고려해 배치</p>'
    dates=[('지원 접수','2026.12.28–2027.01.12'),('서류 결과','01.14'),('대면 면접','01.16–17'),('최종 결과','01.20'),('운영진 OT · 필수 참석','01.23'),('운영진 회의','01.30 · 02.13'),('워크숍','02.20–21'),('21기 전체 OT · 필수 참석','03.06')]
    schedule='<div class="recruit-timeline">'+''.join('<div><span>'+t+'</span><strong>'+d+'</strong></div>' for t,d in dates)+'</div><p class="data-caption">별도 연도가 없는 일정은 2027년 기준 · 세부 운영은 공식 안내에 따라 조정될 수 있습니다</p>'
    eligibility='<div class="join-grid"><article class="join-tile"><h3>이런 분을 기다립니다</h3><ul><li>대학 재학생·휴학생·졸업생 및 취업 준비생</li><li>매주 토요일 서울 활동에 참여할 수 있는 분</li><li>직접 기획하고 실행하며 동료와 피드백을 나누고 싶은 분</li><li>AI를 맡은 업무에 적용해보고 싶은 분</li></ul></article><article class="join-tile dark"><h3>활동 기간</h3><p><strong>2027년 1–6월</strong></p><p>1–2월에는 운영진 준비 활동<br>3–6월에는 21기 정규 활동을 운영합니다</p><p>운영진 OT와 전체 OT는 필수 참석 일정입니다</p></article></div>'
    tf='<div class="recruit-tf"><div><span class="eyebrow">선택 참여 · AI 실무 역량 TF</span><h3>직접 써보고, 더 나은 훈련으로 바꾸기</h3><p>AI 실무 역량 훈련·검증 MVP를 테스트하고 학생의 사용 경험과 피드백을 모으는 활동도 함께할 수 있습니다</p></div>'+a('지난 AI 프로젝트 보기','/projects/','button')+'</div>'
    member='<div class="member-note"><h3>일반 멤버로 참여하고 싶다면</h3><p>21기 멤버 모집은 2027년 2월 중 안내 예정입니다<br>운영진 모집과 지원 경로·일정이 다르니 공식 채널의 멤버 공고를 확인해주세요</p>'+a('공식 모집 소식','/channels/','text-link')+'</div>'
    yb=hero+section('활동이 끝난 뒤, 내게 남는 것','',value)+section('어떤 일을 맡게 되나요?','관심 있는 업무를 직접 해보고 결과를 개선합니다',teamhtml,'soft')+section('지원 대상과 활동 방식','',eligibility)+section('모집부터 첫 활동까지','',schedule,'soft')+section('현직자에게 묻고, AI로 만들어봅니다','21기에서 함께 운영할 활동의 흐름',c['activity_path']()+tf)+section('앞선 기수는 무엇을 만들었을까요?','20기 팀 AI 프로젝트',c['cards'](DATA['projects'][:3],'projects'))+'<div class="shell page-body">'+member+'<div class="recruit-bottom"><h2>다음 링커스를 함께 만들어요</h2>'+action('yb','21기 운영진 지원하기')+'</div></div>'
    page('/join/yb/','Talent Network · 21기 YB 운영진 모집','링커스 Talent Network(YB) · 2026년 12월 28일부터 2027년 1월 12일까지, 21기 운영진 4개 팀 20명 내외 모집',yb)

    obhero='<section class="ob-hero"><div class="shell ob-hero-grid"><div>'+c['network_identity']('ob')+'<h1>내 경험이 누군가의<br>다음 선택이 됩니다</h1><p class="lead">링커스 활동을 수료한 OB가 기수를 넘어 연결되는 곳<br>오랜만에 돌아오는 OB도, 처음 만나는 현직자·멘토도 함께합니다</p><div class="buttons">'+a('수료 동문으로 참여','#alumni','button primary')+a('외부 멘토로 참여','#mentor','button')+'</div></div><figure><img src="/assets/activity-3881.webp" alt="14기 STAY:G 행사에서 함께 모인 YB·OB·멘토" width="1280" height="960"><figcaption>YB·OB·멘토 네트워킹 STAY:G · 2024.01</figcaption></figure></div></section>'
    values='<div class="principles">'+''.join('<article class="principle"><h3>'+t+'</h3><p>'+d+'</p></article>' for t,d in [('비슷한 고민을 가진 동료','서로 다른 회사와 직무의 사람들과 일과 커리어의 고민을 나눕니다'),('내 경험을 나누는 기회','인터뷰, 프로젝트 피드백, 강연 중 가능한 방식으로 학생의 탐색을 돕습니다'),('함께 해볼 다음 일','관심 분야가 맞는 동문과 학생을 만나 프로젝트와 협업의 가능성을 이야기합니다')])+'</div>'
    paths='<div class="join-grid"><section class="join-tile" id="alumni"><span class="overline">수료 동문 · OB</span><h2>링커스에서 함께했던 분이라면</h2><p>취업 준비 중이어도, 이직이나 새로운 도전을 앞두고 있어도 동문입니다</p><ul><li>수료 기수와 현재 정보 업데이트</li><li>동문 모임·커뮤니티 소식</li><li>가능한 범위의 인터뷰·프로젝트 참여</li></ul>'+action('ob','OB 정보 등록·업데이트')+'</section><section class="join-tile dark" id="mentor"><span class="overline">외부 현직자 · 멘토</span><h2>처음 함께하는 분이라면</h2><p>링커스 수료 이력이 없어도 현장의 경험을 나눌 수 있습니다</p><ul><li>직무 인터뷰와 커리어 대화</li><li>학생 프로젝트에 실무 피드백</li><li>관심 주제의 강연·교류 논의</li></ul>'+action('mentor','외부 멘토 참여 신청')+'</section></div><div class="notice">등록 시 멘토·인터뷰 섭외와 커뮤니티 안내에 사용할 정보, 학생의 직접 연락 가능 범위, 보유 기간을 접수 폼에서 확인합니다. 개인 연락처는 홈페이지에 공개하지 않습니다</div>'
    cases=[x for x in DATA['projects'] if x['slug'] in ['project-18-4819','project-17-4530','project-19-5023']]
    ob=obhero+section('한 번의 조언에서, 함께하는 관계로','',values)+section('동문과 멘토가 쌓아온 경험','다양한 일터와 전문 영역에서 이어온 경력을 살펴보세요',company_panel(c,True),'soft')+section('관심 분야가 맞는 사람을 만나보세요','소속 기록이 있는 동문 242명의 분야·직무',breakdown_panel(c))+section('동문과 학생이 함께 만든 경험','17~19기 YB×OB 사이드 프로젝트',c['cards'](cases,'projects'),'soft',('프로젝트 전체 보기','/projects/'))+section('어떤 경로로 참여하시나요?','동문과 외부 현직자의 등록 경로를 구분합니다',paths)+section('다시 만날 시간을 준비합니다','', '<div class="link-grid">'+a('2027 신년회 안내','/events/newyear/','link-tile')+a('누적 네트워크 전체 보기','/network/','link-tile')+'</div>')
    page('/join/ob/','Professional Network · OB·멘토 참여','링커스 Professional Network(OB) · 수료자와 외부 현직자가 함께하는 교류·멘토링·프로젝트',ob)

def build_network(c):
    section,page,top=[c[k] for k in ['section','page','top']]
    page('/network/','링커스 네트워크','수료 동문과 외부 멘토의 소속·경력 기록으로 살펴보는 링커스 네트워크',network_hero(c)+section('어떤 경험을 가진 사람들이 있나요?','함께 활동한 동문과, 현장의 이야기를 나눠준 외부 멘토를 만나보세요',company_panel(c))+section('동문들의 분야와 직무','소속 기록이 있는 수료 동문 242명 기준 · 외부 멘토 분포는 포함하지 않습니다',breakdown_panel(c),'soft')+section('내 경험으로 연결되고 싶다면','',c['join_tiles']()))
