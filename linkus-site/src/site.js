(() => {
  'use strict';
  const one=(selector,root=document)=>root.querySelector(selector);
  const all=(selector,root=document)=>[...root.querySelectorAll(selector)];
  const standalone=Boolean(window.LINKUS_PAGES);
  let currentRoute='';
  let category='전체';
  let visibleLimit=12;
  let counterObserver=null;
  const countFrames=new Set();
  const numberFormat=new Intl.NumberFormat('ko-KR');
  const reducedMotion=window.matchMedia('(prefers-reduced-motion: reduce)');

  function stopCounters(){
    counterObserver?.disconnect();
    countFrames.forEach(id=>cancelAnimationFrame(id));
    countFrames.clear();
  }

  function initCounters(){
    stopCounters();
    const counters=all('[data-count]');
    if(reducedMotion.matches || !('IntersectionObserver' in window)){
      counters.forEach(el=>el.textContent=numberFormat.format(Number(el.dataset.count)));
      return;
    }
    counterObserver=new IntersectionObserver(entries=>{
      entries.forEach(entry=>{
        if(!entry.isIntersecting)return;
        const el=entry.target;
        counterObserver.unobserve(el);
        const target=Number(el.dataset.count);
        const started=performance.now();
        const duration=1500;
        let frameId;
        const tick=now=>{
          countFrames.delete(frameId);
          if(!el.isConnected)return;
          const progress=Math.min((now-started)/duration,1);
          el.textContent=numberFormat.format(Math.round(target*(1-Math.pow(1-progress,3))));
          if(progress<1){frameId=requestAnimationFrame(tick);countFrames.add(frameId);}
          else{el.textContent=numberFormat.format(target);el.dataset.counted='true';}
        };
        frameId=requestAnimationFrame(tick);countFrames.add(frameId);
      });
    },{threshold:0.65});
    counters.forEach(el=>{el.textContent='0';counterObserver.observe(el);});
  }

  reducedMotion.addEventListener('change',()=>initCounters());

  function closeNavigation(){
    all('.nav-group[open]').forEach(el=>el.open=false);
    one('#offline-menu')?.removeAttribute('open');
    one('#nav')?.classList.remove('mobile-open');
    const button=one('#mobile-menu');
    button?.setAttribute('aria-expanded','false');
    button?.setAttribute('aria-label','메뉴 열기');
  }

  function prepareLinks(){
    if(standalone){
      all('a[href^="/"]').forEach(el=>el.setAttribute('href','#'+el.getAttribute('href')));
      all('img[data-asset],img[src^="/assets/"]').forEach(el=>{
        const uri=window.LINKUS_ASSETS[el.getAttribute('data-asset')||el.getAttribute('src')];
        if(uri){el.setAttribute('src',uri);el.removeAttribute('data-asset');}
      });
    }
    all('.nav-link').forEach(el=>{
      const href=el.getAttribute('href').replace(/^#/,'');
      const active=currentRoute===href || (href!=='/' && currentRoute.startsWith(href));
      if(active)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');
    });
  }

  function filterContent(reset=true){
    const root=one('[data-collection]');
    if(!root)return;
    if(reset)visibleLimit=12;
    const query=(one('#content-search',root)?.value||'').trim().toLocaleLowerCase();
    const cohort=one('#cohort-filter',root)?.value||'전체';
    const selection=one('#selection-filter',root)?.value||'전체';
    let count=0;
    let shown=0;
    all('[data-card]',root).forEach(card=>{
      const matches=(category==='전체'||card.dataset.category===category)&&
        (cohort==='전체'||card.dataset.cohort===cohort)&&
        (selection==='전체'||card.dataset.selection===selection)&&card.dataset.search.toLocaleLowerCase().includes(query);
      if(matches)count++;
      card.hidden=!matches||count>visibleLimit;
      if(!card.hidden)shown++;
    });
    one('#result-count',root).textContent=count+'개의 이야기'+(count>shown?' · '+shown+'개 표시':'');
    one('#no-results',root).hidden=count!==0;
    const more=one('#load-more',root);
    if(more){more.hidden=count<=shown;more.textContent='더보기';}
    all('[data-filter]',root).forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.filter===category)));
  }

  function filterEmployerDirectory(root,reset=false){
    if(reset)root.dataset.limit='12';
    const list=one('.employer-list',root);
    const limit=Number(root.dataset.limit||12);
    const normalize=value=>value.normalize('NFKC').toLocaleLowerCase('ko-KR').replace(/[\s·().&-]/g,'');
    const query=normalize(one('[data-employer-search]',root).value.trim());
    const sort=one('[data-employer-sort]',root).value;
    const koreanFirst=name=>/^[가-힣]/.test(name)?0:1;
    const byName=(a,b)=>koreanFirst(a.dataset.name)-koreanFirst(b.dataset.name)||a.dataset.name.localeCompare(b.dataset.name,'ko');
    const rows=all('[data-employer]',root).sort((a,b)=>sort==='featured'?Number(a.dataset.rank)-Number(b.dataset.rank):sort==='count'?(Number(b.dataset.people)-Number(a.dataset.people)||byName(a,b)):byName(a,b));
    let matched=0,visible=0;
    rows.forEach(row=>{
      const match=normalize(row.dataset.search).includes(query);
      if(match)matched++;
      row.hidden=!match||matched>limit;
      if(!row.hidden)visible++;
      list.append(row);
    });
    one('[data-employer-results]',root).textContent=matched+'개 항목 중 '+visible+'개 표시';
    one('[data-employer-empty]',root).hidden=matched!==0;
    const more=one('[data-employer-more]',root);
    more.hidden=matched<=visible;
    more.textContent='더보기';
  }

  function filterEmployers(){
    all('[data-employer-directory]').forEach(root=>filterEmployerDirectory(root));
    const fragment=standalone?location.hash.split('#')[2]:location.hash.slice(1);
    const tab=fragment==='network-panel-external'?one('[data-network-tab="external"]'):null;
    if(tab)selectNetworkTab(tab);
  }

  function selectNetworkTab(tab,focus=false){
    const root=tab.closest('[data-network-component]');
    all('[data-network-tab]',root).forEach(button=>{
      const selected=button===tab;
      button.setAttribute('aria-selected',String(selected));
      button.tabIndex=selected?0:-1;
      one('#'+button.getAttribute('aria-controls'),root).hidden=!selected;
    });
    if(focus)tab.focus();
  }

  function selectStoriesTab(tab,focus=false){
    const root=tab.closest('[data-stories-component]');
    all('[data-stories-tab]',root).forEach(item=>{
      const selected=item===tab;
      item.setAttribute('aria-selected',String(selected));
      item.tabIndex=selected?0:-1;
      one('#'+item.dataset.storiesTab,root).hidden=!selected;
    });
    if(focus)tab.focus();
  }

  function showStories(panel){
    const cards=all('[data-story-card]',panel);
    const limit=Number(panel.dataset.limit||8);
    cards.forEach((card,index)=>card.hidden=index>=limit);
    one('[data-stories-more]',panel).hidden=cards.length<=limit;
  }

  function initStories(){
    const root=one('[data-stories-component]');
    if(!root)return;
    one('[data-stories-tabs]',root).setAttribute('role','tablist');
    const tabs=all('[data-stories-tab]',root);
    tabs.forEach(tab=>{
      tab.setAttribute('role','tab');
      tab.setAttribute('aria-controls',tab.dataset.storiesTab);
    });
    all('[data-stories-panel]',root).forEach(panel=>{
      panel.setAttribute('role','tabpanel');
      panel.tabIndex=0;
      showStories(panel);
    });
    const fragment=standalone?location.hash.split('#')[2]:location.hash.slice(1);
    const target=document.getElementById(fragment||'');
    const panel=target?.closest('[data-stories-panel]');
    if(panel&&target.matches('[data-story-card]')){
      const index=all('[data-story-card]',panel).indexOf(target);
      panel.dataset.limit=String(Math.max(Number(panel.dataset.limit||8),Math.ceil((index+1)/8)*8));
      showStories(panel);
      one('.story-full',target)?.setAttribute('open','');
    }
    selectStoriesTab(tabs.find(tab=>tab.dataset.storiesTab===panel?.id)||tabs[0]);
  }

  function showPage(initial=false){
    if(!standalone){
      currentRoute=location.pathname;
      prepareLinks();
      filterContent();
      filterEmployers();
      initStories();
      initCounters();
      one('[data-home-hero]')?.setAttribute('data-enhanced','');
      return;
    }
    if(location.hash && !location.hash.startsWith('#/'))return;
    const fragment=location.hash.slice(1)||'/';
    const parts=fragment.split('#');
    const route=parts[0].endsWith('/')?parts[0]:parts[0]+'/';
    const data=window.LINKUS_PAGES[route];
    if(!data){
      one('#content').innerHTML='<div class="shell page-body"><h1>페이지를 찾을 수 없습니다</h1><div class="buttons"><a class="button primary" href="#/">홈으로 이동</a></div></div>';
      currentRoute=route;
      return;
    }
    currentRoute=route;
    one('#content').innerHTML=data.body.replace(/src="(\/assets\/[^"]+)"/g,'data-asset="$1"');
    document.title=data.title+' | LINKUS';
    one('meta[name="description"]')?.setAttribute('content',data.desc);
    category='전체';
    closeNavigation();
    prepareLinks();
    filterContent();
    filterEmployers();
    initStories();
    initCounters();
    one('[data-home-hero]')?.setAttribute('data-enhanced','');
    if(parts[1]){
      requestAnimationFrame(()=>document.getElementById(parts[1])?.scrollIntoView());
    }else if(!initial){
      window.scrollTo({top:0,behavior:'instant'});
      one('#content').focus({preventScroll:true});
    }
  }

  const channelFab=one('[data-channel-fab]');
  function closeChannels(restoreFocus=false){
    if(!channelFab?.open)return;
    channelFab.open=false;
    if(restoreFocus)one('summary',channelFab)?.focus();
  }
  channelFab?.addEventListener('toggle',()=>{
    const summary=one('summary',channelFab);
    summary.setAttribute('aria-expanded',String(channelFab.open));
    summary.setAttribute('aria-label',channelFab.open?'공식 채널 닫기':'공식 채널 열기');
  });
  document.addEventListener('click',event=>{
    if(channelFab&&!channelFab.contains(event.target))closeChannels();
  });
  document.addEventListener('focusin',event=>{
    if(channelFab&&!channelFab.contains(event.target))closeChannels();
  });

  document.addEventListener('click',event=>{
    const storiesTab=event.target.closest('[data-stories-tab]');
    if(storiesTab){
      event.preventDefault();selectStoriesTab(storiesTab);
      const fragment=storiesTab.dataset.storiesTab;
      const hash=standalone?'#'+currentRoute+'#'+fragment:'#'+fragment;
      history.replaceState(null,'',hash);
      return;
    }
    const storiesMore=event.target.closest('[data-stories-more]');
    if(storiesMore){
      const panel=storiesMore.closest('[data-stories-panel]');
      const limit=Number(panel.dataset.limit||8);
      panel.dataset.limit=String(limit+8);showStories(panel);
      all('[data-story-card]',panel)[limit]?.focus({preventScroll:true});
      return;
    }
    const sceneButton=event.target.closest('[data-hero-select]');
    if(sceneButton){
      const root=sceneButton.closest('[data-home-hero]');
      const selected=sceneButton.dataset.heroSelect;
      all('[data-hero-select]',root).forEach(button=>button.setAttribute('aria-pressed',String(button===sceneButton)));
      all('[data-hero-frame]',root).forEach(frame=>{
        const active=frame.dataset.heroFrame===selected;
        frame.classList.toggle('is-active',active);
        frame.setAttribute('aria-hidden',String(!active));
      });
      all('[data-hero-caption]',root).forEach(caption=>caption.hidden=caption.dataset.heroCaption!==selected);
      return;
    }
    const networkTab=event.target.closest('[data-network-tab]');
    if(networkTab){selectNetworkTab(networkTab);return;}
    const employerRoot=event.target.closest('[data-employer-directory]');
    if(event.target.closest('[data-employer-reset]')){
      one('[data-employer-search]',employerRoot).value='';one('[data-employer-sort]',employerRoot).value='featured';
      filterEmployerDirectory(employerRoot,true);one('[data-employer-search]',employerRoot).focus();return;
    }
    if(event.target.closest('[data-employer-more]')){
      const before=new Set(all('[data-employer]:not([hidden])',employerRoot));
      employerRoot.dataset.limit=String(Number(employerRoot.dataset.limit||12)+12);
      filterEmployerDirectory(employerRoot);
      const first=all('[data-employer]:not([hidden])',employerRoot).find(row=>!before.has(row));
      if(first){first.tabIndex=-1;first.focus({preventScroll:true});}
      return;
    }
    const mobile=event.target.closest('#mobile-menu');
    if(mobile){
      const open=mobile.getAttribute('aria-expanded')!=='true';
      mobile.setAttribute('aria-expanded',String(open));
      mobile.setAttribute('aria-label',open?'메뉴 닫기':'메뉴 열기');
      one('#nav').classList.toggle('mobile-open',open);
      return;
    }
    const filter=event.target.closest('[data-filter]');
    if(filter){category=filter.dataset.filter;filterContent();return;}
    if(event.target.closest('#load-more')){
      const root=one('[data-collection]');
      const before=new Set(all('[data-card]:not([hidden])',root));
      visibleLimit+=12;filterContent(false);
      const firstNew=all('[data-card]:not([hidden])',root).find(card=>!before.has(card));
      firstNew?.querySelector('h3 a')?.focus({preventScroll:true});
      return;
    }
    if(event.target.closest('[data-reset]')){
      category='전체';one('#content-search').value='';
      if(one('#cohort-filter'))one('#cohort-filter').value='전체';
      if(one('#selection-filter'))one('#selection-filter').value='전체';
      filterContent();one('#content-search').focus();return;
    }
    if(event.target.closest('#nav a'))closeNavigation();
    if(!event.target.closest('.header'))closeNavigation();
  });
  document.addEventListener('input',event=>{if(event.target.id==='content-search')filterContent();if(event.target.matches('[data-employer-search]'))filterEmployerDirectory(event.target.closest('[data-employer-directory]'),true);});
  document.addEventListener('change',event=>{if(['cohort-filter','selection-filter'].includes(event.target.id))filterContent();if(event.target.matches('[data-employer-sort]'))filterEmployerDirectory(event.target.closest('[data-employer-directory]'),true);});
  document.addEventListener('keydown',event=>{
    const storyTab=event.target.closest('[data-stories-tab]');
    if(storyTab&&['ArrowLeft','ArrowRight','Home','End',' '].includes(event.key)){
      const tabs=all('[data-stories-tab]',storyTab.closest('[data-stories-component]'));
      const i=tabs.indexOf(storyTab),last=tabs.length-1;
      const next=event.key==='Home'?0:event.key==='End'?last:event.key===' '?i:(i+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
      event.preventDefault();tabs[next].click();tabs[next].focus();return;
    }
    const tab=event.target.closest('[data-network-tab]');
    if(!tab||!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return;
    const tabs=all('[data-network-tab]',tab.closest('[data-network-component]'));
    const i=tabs.indexOf(tab),last=tabs.length-1;
    const next=event.key==='Home'?0:event.key==='End'?last:(i+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
    event.preventDefault();selectNetworkTab(tabs[next],true);
  });
  document.addEventListener('keydown',event=>{if(event.key==='Escape'){if(channelFab?.open){event.preventDefault();closeChannels(true);return;}const navigationOpen=one('#nav')?.classList.contains('mobile-open')||one('.nav-group[open]');closeNavigation();if(navigationOpen)one('#mobile-menu')?.focus();}});
  all('.nav-group').forEach(group=>group.addEventListener('toggle',()=>{
    if(group.open)all('.nav-group').filter(other=>other!==group).forEach(other=>other.open=false);
  }));
  window.addEventListener('hashchange',()=>showPage(false));
  showPage(true);
})();

// Aggregate events only. Never send the current URL or any form fields.
;(() => {
  if (location.origin !== 'https://linkus.ai.kr') return;
  const count = event => {
    try {
      fetch('https://linkus-thanks-2027.higgsfield.app/api/count/' + event, {
        method: 'POST', credentials: 'omit', referrerPolicy: 'no-referrer', keepalive: true
      }).catch(() => {});
    } catch {}
  };
  if (location.pathname === '/' || location.pathname === '/index.html') {
    count('home');
    try {
      if (!sessionStorage.getItem('linkusHomeSeen')) {
        sessionStorage.setItem('linkusHomeSeen', '1');
        count('home_tab');
      }
    } catch {}
  }
  document.addEventListener('click', e => {
    if (e.target.closest?.('a[href="/invite/"], a[href="/invite"]')) count('invite_click');
  }, true);
})();
