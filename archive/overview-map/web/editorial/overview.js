import {overviewAtlas} from './atlas-base.js';
import {geoMarkup, geographicMap} from '../geo-map.js';
import {api, esc, num, pct, problem, signed} from '../workspace.js';

const source = 'https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting';
const commons = 'https://commons.wikimedia.org/wiki/File:';
const shareAlike = 'https://creativecommons.org/licenses/by-sa/4.0/';
const attribution = 'https://creativecommons.org/licenses/by/4.0/';
const photographs = {
  hero: ['A white Waymo Jaguar I-Pace crossing San Francisco’s Fourth Street Bridge.',
    'Fourth Street Bridge, San Francisco, 2025', '9yz', 'Waymo_Jaguar_I-Pace_-_Front_Quarter_View_01.jpg', 'CC BY 4.0', attribution],
  front: ['Front three-quarter view of the sensor-equipped Waymo Jaguar I-Pace at a San Francisco intersection.',
    'Potrero Street, San Francisco, 2025', '9yz', 'Waymo_Jaguar_I-Pace_-_Front_Quarter_View_03.jpg', 'CC BY 4.0', attribution, 1520],
  study: ['Aerial view looking across Westwood and Century City toward the Santa Monica Mountains.',
    'Westwood, Century City and the Santa Monica Mountains, Los Angeles, 2017', 'Dicklyon', 'Westwood,_Century_City,_Santa_Monica_Mountains.jpg', 'CC BY-SA 4.0', shareAlike, 1520],
};

function photograph(id, wide = false) {
  const [alt,place,,,,,width]=photographs[id];
  const path='/editorial/media/'+id;
  const image=id==='hero'?'src="/editorial/media/hero-quarter-01.jpg"':
    `src="${path}.webp" srcset="${path}-small.webp 760w, ${path}.webp ${width}w"`;
  return `<figure class="editorial-photo ${wide?'lead-image':''}">
    <img ${image}
         sizes="${wide?'(max-width: 760px) 94vw, 60vw':'(max-width: 760px) 92vw, 48vw'}"
         alt="${esc(alt)}" ${wide?'fetchpriority="high"':'loading="lazy"'} decoding="async">
    <figcaption>${esc(place)}. <a href="#credit-${id}" data-photo-credit aria-label="Photo credit for ${esc(place)}">Credit</a></figcaption>
  </figure>`;
}

export const overviewTitle='What should a robotaxi do when it has no passenger?';
const month = key => new Intl.DateTimeFormat('en-US',{month:'short',year:'numeric',timeZone:'UTC'})
  .format(new Date(key+'-01T00:00:00Z'));
const millions = (value,digits=1) => num(value/1e6,digits)+' million';
const changeDate = '2025-09';

function breakdown(target, data) {
  const {summary,series}=data.history;
  const sum=key=>series.reduce((total,row)=>total+row[key],0);
  const parts=[
    ['Before accepting','Miles driven before accepting a trip',sum('pre_request_miles'),'before'],
    ['Driving to pickup','After accepting, before the passenger boards',sum('pickup_miles'),'pickup'],
    ['With a passenger','From pickup to drop-off',sum('occupied_miles'),'occupied'],
  ];
  const swatches=parts.map(([title,,value,cls])=>{
    return `<div class="mileage-part ${cls}" title="${title}: ${num(value,2)} miles"></div>`;
  }).join('');
  target.innerHTML=`<div class="mileage-lead"><strong>${pct(summary.empty_share,2)}</strong><span>of reported vehicle miles<br>were passenger-empty</span></div>
    <div class="mileage-bar" role="img" aria-label="Reported vehicle mileage split across three service phases">${swatches}</div>
    <dl>${parts.map(([title,definition,value,cls])=>`<div><dt><i class="${cls}"></i>${title}<small>${definition}</small></dt><dd><strong>${pct(value/summary.total_miles,2)}</strong><small>${millions(value)} mi</small></dd></div>`).join('')}</dl>
    <figcaption>${millions(summary.total_miles)} vehicle miles, ${month(data.history.query.start)}–${month(data.history.query.end)}.
    First two categories sum to ${millions(summary.empty_miles)} passenger-empty miles.
    <a href="${source}">Waymo deployment reports via CPUC</a>.</figcaption>`;
  // CSP permits CSSOM property writes, while it blocks inline style attributes.
  for(const [i,part] of [...target.querySelectorAll('.mileage-part')].entries()){
    part.style.flexGrow=String(parts[i][2]/summary.total_miles);
  }
}

function historyFigure(target, series) {
  const views={
    empty_share: {title:'Passenger-empty share', formatted:v=>pct(v,2), tick:v=>pct(v,0), min:.35,max:.55,unit:'Share of vehicle miles'},
    empty_miles: {title:'Passenger-empty miles', formatted:v=>num(v,2)+' mi', tick:v=>num(v/1e6,1)+'M',min:0,max:0,unit:'Vehicle miles'},
  };
  let key='empty_share', index=series.length-1, hovering=false;
  const canvas=target.querySelector('#trends'), range=target.querySelector('#trend-month'), readout=target.querySelector('output');
  const toggles=[...target.querySelectorAll('[data-trend]')];
  range.max=series.length-1;range.value=index;
  function plot() {
    if(!target.isConnected)return;
    const view=views[key], row=series[index];
    const w=Math.max(280,Math.round(canvas.clientWidth)),h=w<=600?238:276;
    const left=53,right=18,top=22,bottom=34;
    const max=Math.max(view.max,...series.map(row=>row[key]));
    const ceiling=key==='empty_miles'?Math.ceil(max/1e6)*1e6:Math.ceil(max*20)/20;
    const x=i=>left+(w-left-right)*i/Math.max(1,series.length-1);
    const y=value=>h-bottom-(h-top-bottom)*(value-view.min)/(ceiling-view.min);
    canvas.setAttribute('viewBox',`0 0 ${w} ${h}`);
    canvas.setAttribute('height',h);
    canvas.setAttribute('aria-label',view.title+' by report month, '+view.unit);
    const guides=Array.from({length:5},(_,i)=>{
      const v=view.min+(ceiling-view.min)*i/4;
      return `<line class="trend-grid" x1="${left}" y1="${y(v)}" x2="${w-right}" y2="${y(v)}"/>
        <text x="${left-8}" y="${y(v)+4}" text-anchor="end">${view.tick(v)}</text>`;
    }).join('');
    const ticks=[0,6,12,series.length-1].filter((n,i,a)=>n<series.length&&a.indexOf(n)===i);
    const points=series.map((r,i)=>`<circle cx="${x(i)}" cy="${y(r[key])}" r="${i===index?4.5:2.4}" class="${i===index?'trend-point selected':'trend-point'}"/>`).join('');
    const label=month(row.period)+' · '+view.formatted(row[key]);
    const tooltipWidth=166;
    const tooltipX=Math.min(w-tooltipWidth-4,Math.max(4,x(index)-tooltipWidth/2));
    const pointY=y(row[key]);
    const tooltipY=pointY<top+40?pointY+10:pointY-34;
    const tooltip=hovering?`<g class="trend-tooltip" aria-hidden="true">
      <rect x="${tooltipX}" y="${tooltipY}" width="${tooltipWidth}" height="24" rx="4"/>
      <text x="${tooltipX+tooltipWidth/2}" y="${tooltipY+16}" text-anchor="middle">${esc(label)}</text>
    </g>`:'';
    canvas.innerHTML=guides+`<polyline class="trend-line" points="${series.map((r,i)=>x(i)+','+y(r[key])).join(' ')}"/>
      <line class="trend-crosshair" x1="${x(index)}" x2="${x(index)}" y1="${top}" y2="${h-bottom}"/>`+points+
      ticks.map(i=>`<text x="${x(i)}" y="${h-10}" text-anchor="${i===0?'start':i===series.length-1?'end':'middle'}">${month(series[i].period)}</text>`).join('')+tooltip;
    readout.textContent=label;
    range.setAttribute('aria-valuetext',readout.textContent);
  }
  const choose=i=>{index=i;range.value=i;plot()};
  range.oninput=()=>{hovering=false;choose(Number(range.value))};
  canvas.onpointermove=event=>{
    const bounds=canvas.getBoundingClientRect();
    const position=(event.clientX-bounds.left-53)/(bounds.width-71);
    const next=Math.max(0,Math.min(series.length-1,Math.round(position*(series.length-1))));
    if(!hovering||next!==index){
      hovering=true;
      choose(next);
    }
  };
  canvas.onpointerleave=()=>{hovering=false;plot()};
  toggles.forEach(button=>button.onclick=()=>{
    key=button.dataset.trend;
    toggles.forEach(control=>control.setAttribute('aria-pressed',String(button===control)));
    plot();
  });
  const resize=new ResizeObserver(plot);
  resize.observe(canvas);
  plot();
  return ()=>resize.disconnect();
}

export async function editorialOverview(body, disposers) {
  body.innerHTML=`<article class="research-article">
    <header class="research-hero">
      <div class="research-hero-copy">
        <h1>${overviewTitle}</h1><p class="research-deck">An investigation into Waymo’s empty miles and fleet efficiency.</p>
      </div>${photograph('hero',true)}
    </header>
    <section class="article-section evidence-section" aria-labelledby="miles-heading">
      <div class="chapter-grid">
        <div class="chapter-copy"><h2 id="miles-heading">The miles between passengers</h2>
        <p>Driving before accepting a request and driving to meet the rider both count as passenger-empty mileage. Pickup is part of providing the ride. The empty share measures travel without passengers. Only some of those miles may be avoidable.</p>
        <p id="reported-cohort"></p></div>
        <figure id="mileage-evidence" class="evidence-figure"></figure>
      </div>
    </section>
    <section class="article-section" aria-labelledby="history-heading">
      <div class="trends-editorial">
        <div class="chapter-copy"><h2 id="history-heading">What the data reveals</h2>
          <p id="trend-observation"></p><p>The share fell as empty mileage rose. The filings show how both changed over time. They cannot establish the cause.</p>
          <a class="editorial-link" href="#data">Explore Data Analysis <span aria-hidden="true">↗</span></a>
        </div>
        <figure class="evidence-figure trend-figure"><h3>Empty mileage over time</h3>
          <div class="trend-options"><button type="button" data-trend="empty_share" aria-pressed="true">Share</button><button type="button" data-trend="empty_miles" aria-pressed="false">Miles</button></div>
          <svg id="trends" role="img"></svg><output aria-live="off"></output>
          <label class="trend-slider" for="trend-month">Explore by month<input type="range" id="trend-month" min="0" step="1"></label>
          <figcaption>Monthly Waymo deployment reports via <a href="${source}">CPUC</a>. Empty mileage combines pre-acceptance and pickup driving.</figcaption>
        </figure>
        <figure class="editorial-photo">
          <img src="/editorial/media/waymo-interior.jpg" alt="Front seats and dashboard of Waymo’s autonomous Jaguar I-Pace." loading="lazy" decoding="async">
          <figcaption><a href="https://waymo.com/media-resources/">Source: Waymo</a></figcaption>
        </figure>
      </div>
    </section>
    <section class="article-section" aria-labelledby="scope-heading">
      <div class="chapter-grid scope-intro"><div class="chapter-copy">
        <h2 id="scope-heading">5 Miles Around UCLA</h2><dl id="scope-metrics" class="scope-metrics"></dl>
        <p id="scope-statement">The circle is a geographic reference and includes some ocean. CPUC figures describe reported operations across a separate California geography.</p>
        </div>${photograph('study')}</div>
      <figure class="scope-figure">${geoMarkup('overview-map','UCLA reference boundary and real West Los Angeles streets',{footer:false})}</figure>
    </section>
    <footer class="article-section author-section overview-footer"><h2>GhostMiles</h2>
      <p>An independent research project on robotaxi efficiency.</p>
      <div class="overview-disclosures">
        <details id="photo-credits"><summary>Photo Credits</summary>
          <ul>${Object.entries(photographs).map(([id,[alt,place,author,file,license,licenseUrl]])=>
            `<li id="credit-${id}" tabindex="-1"><a href="${commons+encodeURIComponent(file)}">${esc(alt.slice(0,-1))}</a> · ${esc(author)} · <a href="${licenseUrl}">${license}</a>. ${id==='hero'?'Original JPEG shown in full.':'Resized and encoded as WebP; display cropped.'}</li>`).join('')}
            <li>Jaguar I-Pace interior · <a href="https://waymo.com/media-resources/">Source: Waymo</a>. Used for local educational preview. Public redistribution permission remains unconfirmed.</li>
          </ul>
        </details>
        <details><summary>Research Notes</summary>
          <p>Sources include <a href="${source}">Waymo filings published by the CPUC</a> and <a href="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html">U.S. Census TIGER/Line geography</a>. The filings are aggregate observations. They do not reveal individual routes.</p>
          <p>GhostMiles is independent of UCLA and Waymo. AI tools assisted software development and documentation.</p>
        </details>
      </div>
      <small>© 2026 GhostMiles</small>
    </footer>
  </article>`;
  for(const link of body.querySelectorAll('[data-photo-credit]')){
    link.addEventListener('click',event=>{
      event.preventDefault();
      body.querySelector('#photo-credits').open=true;
      const credit=body.querySelector(link.getAttribute('href'));
      credit.focus({preventScroll:true});
      credit.scrollIntoView({block:'nearest'});
    });
  }
  const evidenceTask=api('/overview').then(data=>{
    if(!body.isConnected)return;
    const {series,summary}=data.history;
    body.querySelector('#reported-cohort').textContent=`The public files contain ${millions(data.filed_trip_records,2)} trip records, including ${millions(summary.completed_trips,2)} completed trips over ${data.history.month_count} reporting months.`;
    breakdown(body.querySelector('#mileage-evidence'),data);
    disposers.push(historyFigure(body.querySelector('.trend-figure'),series));
    const start=series[0],end=series.find(row=>row.period===changeDate);
    if(start&&end&&end.period>start.period){
      body.querySelector('#trend-observation').textContent=`From ${month(start.period)} to ${month(end.period)}, the passenger-empty share fell from ${pct(start.empty_share,2)} to ${pct(end.empty_share,2)}. Over those same months, passenger-empty mileage rose from ${millions(start.empty_miles,2)} to ${millions(end.empty_miles,2)} miles.`;
    }
  }).catch(error=>{if(body.isConnected)problem(body.querySelector('#mileage-evidence'),error)});
  const scopeTask=fetch('/editorial/scope.json').then(response=>{
    if(!response.ok)throw Error('The study geometry could not be loaded.');
    return response.json();
  }).then(scope=>{
    if(!body.isConnected)return;
    body.querySelector('#scope-metrics').innerHTML=`
      <div><dt>Reference radius</dt><dd>${num(scope.radius_miles)} miles</dd></div>
      <div><dt>Geometric area</dt><dd>${num(scope.theoretical_area_sq_miles,1)} mi²</dd></div>`;
    const view=geographicMap(body.querySelector('#overview-map'),[],{reference:scope, atlas:{...overviewAtlas,relief:'/editorial/atlas-relief.webp'}});
    disposers.push(()=>view.dispose());
  }).catch(error=>{if(body.isConnected)problem(body.querySelector('#overview-map'),error)});
  await Promise.all([evidenceTask,scopeTask]);
}
