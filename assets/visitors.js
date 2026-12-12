(() => {
  'use strict';
  // Keep local builds, mirrors and missing pages out of the live statistics.
  const endpoint = document.currentScript.dataset.endpoint;
  if (!endpoint || location.origin !== 'https://giftedlab.scu.edu' || document.body.classList.contains('404')) return;
  const api = new URL(endpoint, location.href);
  const page = document.body.className;
  const widget = document.getElementById('visitors');
  const options = {credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store'};

  function tabKey() {
    const bytes = crypto.getRandomValues(new Uint8Array(16));
    const fresh = Array.from(bytes,n => n.toString(16).padStart(2,'0')).join('');
    try {
      let key = sessionStorage.getItem('gifted-visit-tab');
      if (!/^[0-9a-f]{32}$/.test(key || '')) {
        key = fresh;
        sessionStorage.setItem('gifted-visit-tab',key);
      }
      return key;
    } catch { return fresh; }
  }

  async function countPage() {
    if (navigator.globalPrivacyControl === true || navigator.doNotTrack === '1') return;
    if (document.prerendering) await new Promise(done => document.addEventListener('prerenderingchange',done,{once:true}));
    try {
      await fetch(new URL('visit',api), {...options,method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({page, token:tabKey()}),keepalive:true});
    } catch { /* Reading the website never depends on analytics. */ }
  }
  const links = document.querySelectorAll('[data-visitor-link]');
  function revealLinks() {
    for (const link of links) link.hidden = false;
  }
  async function summary(days) {
    const response = await fetch(new URL('summary?days='+days,api), options);
    if (!response.ok) return null;
    const data = await response.json();
    const valid = data && data.days === days && Array.isArray(data.locations) &&
      [data.visits, data.views, data.countries].every(n=>Number.isSafeInteger(n) && n>=0) &&
      data.locations.every(e=>/^[A-Z]{2}$/.test(e.country) && Number.isSafeInteger(e.visits) && e.visits>0);
    return valid ? data : null;
  }
  const recorded = countPage();
  if (!widget) {
    // Other pages only need to know whether the footer link should be visible.
    if (links.length) recorded.then(()=>fetch(new URL('available',api),options)).then(response=>{
      if (response.status === 204) revealLinks();
    }).catch(()=>{});
    return;
  }
  const get = selector => widget.querySelector(selector);
  const names = new Intl.DisplayNames(['en'],{type:'region'});
  const count = n => n.toLocaleString('en-US');
  const positions = window.GiftedMapPositions;
  const stage = get('.map-stage');
  const pinLayer = get('.map-pins');
  const tip = get('.map-tip');
  const details = get('#visit-details');
  const openButton = get('.visit-expand');
  const mini = get('.visit-mini svg');
  const modal = get('.location-dialog');
  const search = modal.querySelector('input');
  const list = get('.visit-country-list');
  const pins = new Map();
  let report, selected, sequence=0;

  function tipOff() {
    selected = null;
    tip.hidden = true;
    widget.querySelectorAll('.highlight-country').forEach(element=>element.classList.remove('highlight-country'));
  }
  function tipOn(entry, pinned=false) {
    tipOff();
    const pin = pins.get(entry.country);
    if (!pin) return;
    if (pinned) selected = entry;
    pin.classList.add('highlight-country');
    get('.visit-top-list [data-location="'+entry.country+'"]')?.classList.add('highlight-country');
    tip.textContent = names.of(entry.country)+' · '+ count(entry.visits)+(entry.visits === 1 ? ' visit':' visits');
    tip.hidden = false;
    const half = tip.offsetWidth/2;
    const x = Math.max(half,Math.min(stage.clientWidth-half,pin.offsetLeft));
    tip.style.left = x+'px';
    tip.style.top = (pin.offsetTop < 43 ? pin.offsetTop + 15 : pin.offsetTop - tip.offsetHeight - 14)+'px';
  }
  function highlight(el,entry) {
    el.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')tipOn(entry);});
    el.addEventListener('pointerleave',()=>{if(!selected)tipOff();});
    el.addEventListener('focus',()=>tipOn(entry));
    el.addEventListener('blur',tipOff);
    el.addEventListener('click',()=>tipOn(entry,true));
  }
  function drawMap() {
    tipOff();
    pinLayer.replaceChildren();
    mini.replaceChildren();
    pins.clear();
    const max=report.locations[0]?.visits || 1;
    for (const entry of report.locations) {
      const point = positions[entry.country];
      if(!point) continue;
      const dot = document.createElementNS('http://www.w3.org/2000/svg','circle');
      dot.setAttribute('cx',String(point[0]));
      dot.setAttribute('cy',String(point[1]));
      dot.setAttribute('r',String(6.45+11.45*Math.sqrt(entry.visits/max)));
      mini.append(dot);
      const pin = document.createElement('button');
      pin.type='button';
      pin.className='visit-dot';
      pin.setAttribute('aria-label',names.of(entry.country)+', '+count(entry.visits)+(entry.visits===1?' visit':' visits'));
      pin.style.left=(point[0]/8.4)+'%';
      pin.style.top=(point[1]/3.54)+'%';
      pin.style.setProperty('--diameter', (8+17*Math.sqrt(entry.visits/max))+'px');
      highlight(pin,entry);
      pins.set(entry.country,pin);
      pinLayer.append(pin);
    }
  }
  function countryRow(entry, inDialog) {
    const li=document.createElement('li');
    const row = document.createElement('button');
    row.type='button';
    row.dataset.location=entry.country;
    const country=document.createElement('span');
    country.textContent=names.of(entry.country);
    const track=document.createElement('span');
    track.className='country-track';
    track.style.setProperty('--portion',(entry.visits/(report.locations[0]?.visits || 1)*100)+'%');
    const total=document.createElement('span');
    total.textContent=count(entry.visits);
    row.append(country,track,total);
    if(inDialog) {
      row.addEventListener('click',()=>{
        modal.close();
        const pin=pins.get(entry.country);
        if(pin) {
          pin.focus({preventScroll:true});
          if(stage.getBoundingClientRect().top<85 || stage.getBoundingClientRect().bottom>innerHeight) stage.scrollIntoView({block:'center'});
          tipOn(entry,true);
        }
      });
    } else highlight(row,entry);
    if(!pins.has(entry.country)) row.disabled=true;
    li.append(row);
    return li;
  }
  function updateList() {
    const term=search.value.toLowerCase().trim();
    const matches=report.locations.filter(e=>names.of(e.country).toLowerCase().includes(term));
    list.replaceChildren(...matches.map(e=>countryRow(e,true)));
    get('.visit-no-countries').hidden=matches.length>0;
    list.scrollTop=0;
  }
  function show(data) {
    const first = !report;
    report=data;
    get('.visit-range').textContent='Last '+data.days+' days';
    widget.querySelectorAll('[data-total]').forEach(e=>e.textContent=count(data[e.dataset.total]));
    widget.querySelectorAll('[data-period]').forEach(e=>e.setAttribute('aria-pressed',String(Number(e.dataset.period)===data.days)));
    drawMap();
    get('.visit-top-list').replaceChildren(...data.locations.slice(0,5).map(e=>countryRow(e,false)));
    get('.visit-show-all').disabled=!data.locations.length;
    if(!data.locations.length)get('.visit-top-list').textContent='No visits with location data in this period.';
    get('.visit-period-note').textContent='Last '+data.days+' days  ·  '+count(data.countries)+(data.countries===1?' country':' countries');
    if(first) {
      widget.hidden=false;
      revealLinks();
      if(location.hash==='#visitors')requestAnimationFrame(()=>widget.scrollIntoView({block:'end',behavior:'instant'}));
    }
  }
  async function update(days) {
    const id=++sequence;
    try {
      await recorded;
      const data=await summary(days);
      if(id!==sequence || !data || (!report && data.visits === 0))return;
      show(data);
    } catch { /* No API, no widget. The rest of the site remains available. */ }
  }

  openButton.addEventListener('click',()=>{
    details.showModal();
    details.scrollTop=0;
  });
  get('.visit-details-close').addEventListener('click',()=>details.close());
  details.addEventListener('close',tipOff);
  for(const dialog of [details,modal]){
    dialog.addEventListener('click',e=>{
      if(e.target!==dialog)return;
      const bounds=dialog.getBoundingClientRect();
      if(e.clientX<bounds.left || e.clientX>bounds.right || e.clientY<bounds.top || e.clientY>bounds.bottom)dialog.close();
    });
  }
  widget.querySelectorAll('[data-period]').forEach(button=>{
    button.addEventListener('click',()=>update(Number(button.dataset.period)));
  });
  get('.visit-show-all').addEventListener('click',()=>{
    tipOff();
    search.value='';
    updateList();
    modal.showModal();
    search.focus();
  });
  modal.querySelector('.visit-close').addEventListener('click',()=>modal.close());
  search.addEventListener('input',updateList);
  widget.addEventListener('keydown',e=>{if(e.key==='Escape')tipOff();});
  stage.addEventListener('click',e=>{if(!e.target.closest('button'))tipOff();});
  window.addEventListener('resize',tipOff);
  window.addEventListener('pageshow',e=>{if(e.persisted && report)update(report.days);});
  update(30);
})();
