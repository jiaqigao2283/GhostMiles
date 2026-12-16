import {tooltipPosition} from '../analysis-charts.js';

import {api, esc, num, pct, problem, signed} from '../workspace.js';

const source = 'https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting';
const commons = 'https://commons.wikimedia.org/wiki/File:';
const attribution = 'https://creativecommons.org/licenses/by/4.0/';
const photographs = {
  hero: ['A white Waymo Jaguar I-Pace crossing San Francisco’s Fourth Street Bridge.',
    'Fourth Street Bridge, San Francisco, 2025', '9yz', 'Waymo_Jaguar_I-Pace_-_Front_Quarter_View_01.jpg', 'CC BY 4.0', attribution],
  front: ['Front three-quarter view of the sensor-equipped Waymo Jaguar I-Pace at a San Francisco intersection.',
    'Potrero Street, San Francisco, 2025', '9yz', 'Waymo_Jaguar_I-Pace_-_Front_Quarter_View_03.jpg', 'CC BY 4.0', attribution, 1520],

};

function photograph(id, wide = false) {
  const [alt,place,,,,,width]=photographs[id];
  const path='/editorial/media/'+id;
  const image=id==='hero'?'src="/editorial/media/hero-quarter-01-1600.webp" srcset="/editorial/media/hero-quarter-01-760.webp 760w, /editorial/media/hero-quarter-01-1600.webp 1600w"':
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
    <dl>${parts.map(([title,definition,value,cls])=>`<div><dt><i class="${cls}"></i>${title}<small>${definition}</small></dt><dd><strong>${pct(value/summary.total_miles,2)}</strong><small>${millions(value)} miles</small></dd></div>`).join('')}</dl>
    <figcaption>Total reported vehicle mileage: ${millions(summary.total_miles)} miles.
    <a href="${source}">Waymo deployment reports via CPUC</a>.</figcaption>`;
  // CSP permits CSSOM property writes, while it blocks inline style attributes.
  for(const [i,part] of [...target.querySelectorAll('.mileage-part')].entries()){
    part.style.flexGrow=String(parts[i][2]/summary.total_miles);
  }
}

function historyFigure(target, series) {
  const views={
    empty_share: {title:'Empty Mileage Rate', formatted:v=>pct(v,2), tick:v=>pct(v,0), min:.35,max:.55,unit:'Percentage of vehicle miles'},
    empty_miles: {title:'Empty Miles', formatted:v=>num(v,2)+' miles', tick:v=>num(v/1e6,1)+'M',min:0,max:0,unit:'Vehicle miles'},
  };
  let key='empty_share', selectedIndex=series.length-1, hoverIndex=null;
  const canvas=target.querySelector('#trends'), range=target.querySelector('#trend-month'), readout=target.querySelector('output');
  const toggles=[...target.querySelectorAll('[data-trend]')];
  range.max=series.length-1;range.value=selectedIndex;
  canvas.setAttribute('role','slider');
  canvas.setAttribute('tabindex','0');
  canvas.setAttribute('aria-valuemin','0');
  canvas.setAttribute('aria-valuemax',String(series.length-1));
  function plot() {
    if(!target.isConnected)return;
    const index=hoverIndex??selectedIndex;
    const view=views[key], row=series[index];
    const w=Math.max(280,Math.round(canvas.clientWidth)),h=w<=600?238:276;
    const left=62,right=18,top=22,bottom=38;
    const max=Math.max(view.max,...series.map(row=>row[key]));
    const ceiling=key==='empty_miles'?Math.ceil(max/1e6)*1e6:Math.ceil(max*20)/20;
    const x=i=>left+(w-left-right)*i/Math.max(1,series.length-1);
    const y=value=>h-bottom-(h-top-bottom)*(value-view.min)/(ceiling-view.min);
    canvas.setAttribute('viewBox',`0 0 ${w} ${h}`);
    canvas.setAttribute('height',h);
    canvas.setAttribute('aria-label',view.title+' by report month. Use arrow keys to select a month, or Home and End for the first and latest month.');
    const guides=Array.from({length:5},(_,i)=>{
      const v=view.min+(ceiling-view.min)*i/4;
      return `<line class="trend-grid" x1="${left}" y1="${y(v)}" x2="${w-right}" y2="${y(v)}"/>
        <text x="${left-8}" y="${y(v)+4}" text-anchor="end">${view.tick(v)}</text>`;
    }).join('');
    const ticks=(w<600?[0,series.length-1]:[0,6,12,series.length-1]).filter((n,i,a)=>n<series.length&&a.indexOf(n)===i);
    const points=series.map((r,i)=>`<circle cx="${x(i)}" cy="${y(r[key])}" r="${i===selectedIndex?4.5:2.4}" class="${i===selectedIndex?'trend-point selected':'trend-point'}"/>`).join('');
    const label=month(row.period)+' · '+view.formatted(row[key]);
    const tooltipWidth=Math.min(300,w-8);
    const tooltipHeight=32;
    const obstacles=series.flatMap((r,i)=>{
      if(!i)return [{x:x(i),y:y(r[key])}];
      return Array.from({length:12},(_,j)=>({x:x(i-1)+(x(i)-x(i-1))*j/11,y:y(series[i-1][key])+(y(r[key])-y(series[i-1][key]))*j/11}));
    });
    const position=tooltipPosition(w,h,tooltipWidth,tooltipHeight,{x:x(index),y:y(row[key])},obstacles,{top:top+4,bottom:h-bottom-4});
    const tooltipX=position.x,tooltipY=position.y;
    const tooltip=hoverIndex!==null?`<g class="trend-tooltip" aria-hidden="true">
      <rect x="${tooltipX}" y="${tooltipY}" width="${tooltipWidth}" height="${tooltipHeight}" rx="4"/>
      <text x="${tooltipX+tooltipWidth/2}" y="${tooltipY+21}" text-anchor="middle">${esc(label)}</text>
    </g>`:'';
    canvas.innerHTML=guides+`<polyline class="trend-line" points="${series.map((r,i)=>x(i)+','+y(r[key])).join(' ')}"/>
      <line class="trend-crosshair" x1="${x(index)}" x2="${x(index)}" y1="${top}" y2="${h-bottom}"/>`+points+
      ticks.map(i=>`<text x="${x(i)}" y="${h-10}" text-anchor="${i===0?'start':i===series.length-1?'end':'middle'}">${month(series[i].period)}</text>`).join('')+tooltip;
    readout.textContent=label;
    const selectedLabel=month(series[selectedIndex].period)+' · '+view.formatted(series[selectedIndex][key]);
    range.setAttribute('aria-valuetext',selectedLabel);
    canvas.setAttribute('aria-valuenow',String(selectedIndex));
    canvas.setAttribute('aria-valuetext',selectedLabel);
  }
  function selectMonth(index){
    selectedIndex=Math.max(0,Math.min(series.length-1,index));
    hoverIndex=null;
    range.value=selectedIndex;
    plot();
  }
  function monthAt(event){
    const bounds=canvas.getBoundingClientRect();
    const width=canvas.viewBox.baseVal.width;
    const position=((event.clientX-bounds.left)*width/bounds.width-62)/(width-80);
    return Math.max(0,Math.min(series.length-1,Math.round(position*(series.length-1))));
  }
  range.oninput=()=>selectMonth(Number(range.value));
  canvas.onpointermove=event=>{
    if(event.pointerType==='touch'||event.buttons)return;
    const next=monthAt(event);
    if(next!==hoverIndex){hoverIndex=next;plot()}
  };
  canvas.onpointerleave=canvas.onpointercancel=()=>{hoverIndex=null;plot()};
  canvas.onpointerup=event=>{if(event.pointerType==='touch')selectMonth(monthAt(event))};
  canvas.onclick=event=>{
    if(event.detail===0&&event.clientX===0)return;
    selectMonth(monthAt(event));
  };
  canvas.onkeydown=event=>{
    const next={ArrowLeft:selectedIndex-1,ArrowDown:selectedIndex-1,
      ArrowRight:selectedIndex+1,ArrowUp:selectedIndex+1,
      Home:0,End:series.length-1,PageDown:selectedIndex-3,PageUp:selectedIndex+3};
    if(Object.hasOwn(next,event.key)){event.preventDefault();selectMonth(next[event.key])}
  };
  toggles.forEach(button=>button.onclick=()=>{
    key=button.dataset.trend;
    hoverIndex=null;
    toggles.forEach(control=>control.setAttribute('aria-pressed',String(button===control)));
    plot();
  });
  let frame=0,observedWidth=canvas.clientWidth;
  const resize=new ResizeObserver(()=>{
    if(canvas.clientWidth===observedWidth)return;
    observedWidth=canvas.clientWidth;
    if(frame)cancelAnimationFrame(frame);
    frame=requestAnimationFrame(()=>{frame=0;plot()});
  });
  resize.observe(canvas);
  plot();
  return ()=>{resize.disconnect();if(frame)cancelAnimationFrame(frame)};
}

export async function editorialOverview(body, disposers) {
  body.innerHTML=`<article class="research-article">
    <header class="research-hero">
      <div class="research-hero-copy">
        <h1>${overviewTitle}</h1><p class="research-deck">A data-driven investigation into Waymo’s empty miles, operational patterns, and fleet efficiency as its robotaxi service expands.</p>
        <p class="research-byline"><span>An independent research project by Jiaqi Gao</span></p>
      </div>${photograph('hero',true)}
    </header>
    <section class="article-section evidence-section" aria-labelledby="miles-heading">
      <div class="chapter-grid">
        <div class="chapter-copy"><h2 id="miles-heading">The miles between passengers</h2>
        <p>Waymo’s passenger-empty mileage includes driving before accepting a ride and traveling to pick up a passenger. While some of these miles are necessary, others may represent opportunities to improve fleet efficiency.</p>
        <p id="reported-cohort"></p><p class="source">Trip counts include only completed rides. Mileage figures are based on Waymo’s California deployment reports submitted to the CPUC.</p></div>
        <figure id="mileage-evidence" class="evidence-figure"></figure>
      </div>
    </section>
    <section class="article-section" aria-labelledby="history-heading">
      <div class="trends-editorial">
        <div class="chapter-copy"><h2 id="history-heading">What the data reveals</h2>
          <p id="trend-observation"></p><p id="recent-observation"></p>
        </div>
        <figure class="evidence-figure trend-figure"><h3>Empty mileage over time</h3>
          <div class="trend-options"><button type="button" data-trend="empty_share" aria-pressed="true">Empty Mileage Rate</button><button type="button" data-trend="empty_miles" aria-pressed="false">Empty Miles</button></div>
          <svg id="trends" role="img"></svg><output aria-live="off"></output>
          <label class="trend-slider" for="trend-month">Explore by month<input type="range" id="trend-month" min="0" step="1"></label>
          <figcaption>Monthly Waymo deployment reports via <a href="${source}">CPUC</a>. Empty mileage combines pre-acceptance and pickup driving.</figcaption>
        </figure>
        <figure class="editorial-photo">
          <img src="/editorial/media/waymo-interior-1440.webp" srcset="/editorial/media/waymo-interior-760.webp 760w, /editorial/media/waymo-interior-1440.webp 1440w" sizes="(max-width: 760px) 92vw, 48vw" alt="Front seats and dashboard of Waymo’s autonomous Jaguar I-Pace." loading="lazy" decoding="async">
          <figcaption><a href="https://waymo.com/media-resources/">Source: Waymo</a></figcaption>
        </figure>
      </div>
    </section>
    <footer class="article-section author-section overview-footer"><h2>GhostMiles</h2>
      <p>An independent research project on robotaxi efficiency.</p>
      <div class="overview-disclosures">
        <details id="photo-credits"><summary>Photo Credits</summary>
          <ul>${Object.entries(photographs).map(([id,[alt,place,author,file,license,licenseUrl]])=>
            `<li id="credit-${id}" tabindex="-1"><a href="${commons+encodeURIComponent(file)}">${esc(alt.slice(0,-1))}</a> · ${esc(author)} · <a href="${licenseUrl}">${license}</a>. ${id==='hero'?'Resized and encoded as WebP; full composition preserved.':'Resized and encoded as WebP; display cropped.'}</li>`).join('')}
            <li>Jaguar I-Pace interior · <a href="https://waymo.com/media-resources/">Source: Waymo</a>. Used for this educational project under Waymo’s media resource terms. Commercial use requires separate permission.</li>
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
    body.querySelector('#reported-cohort').textContent=`The dataset covers ${millions(summary.completed_trips,2)} completed trips across ${data.history.month_count} reporting months, from January 2025 to September 2026.`;
    breakdown(body.querySelector('#mileage-evidence'),data);
    disposers.push(historyFigure(body.querySelector('.trend-figure'),series));
    const start=series[0],end=series.at(-1);
    const recentLow=series.slice(-6).reduce((lowest,row)=>row.empty_share<lowest.empty_share?row:lowest);
    body.querySelector('#recent-observation').textContent=`The decline was not continuous: the empty mileage rate rebounded from ${pct(recentLow.empty_share,2)} in ${month(recentLow.period)} to ${pct(end.empty_share,2)} in ${month(end.period)}. Reported geographic coverage also changed during this period; these aggregate filings cannot establish why the rate changed.`;
    if(start&&end&&end.period>start.period){
      body.querySelector('#trend-observation').textContent=`From ${month(start.period)} to ${month(end.period)}, monthly passenger-empty mileage rose from ${millions(start.empty_miles,2)} to ${millions(end.empty_miles,2)} miles, while its empty mileage rate fell from ${pct(start.empty_share,2)} to ${pct(end.empty_share,2)}. Monthly completed trips grew from ${num(start.completed_trips)} to ${num(end.completed_trips)}.`;
    }
  }).catch(error=>{if(body.isConnected)problem(body.querySelector('#mileage-evidence'),error)});
  await evidenceTask;
}
