import {overviewAtlas} from './atlas-base.js';
import {api, esc, num, pct, problem, signed} from '../workspace.js';
import {geoMarkup, geographicMap} from '../geo-map.js';

const source = 'https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting';
const commons = 'https://commons.wikimedia.org/wiki/File:';
const cc0 = 'https://creativecommons.org/publicdomain/zero/1.0/';
const shareAlike = 'https://creativecommons.org/licenses/by-sa/4.0/';
const attribution = 'https://creativecommons.org/licenses/by/4.0/';
const photographs = {
  westwood: ['A white Waymo Jaguar I-Pace amid traffic on Westwood Boulevard in Los Angeles.',
    'Temporary cover · Westwood Boulevard, Los Angeles, 2024', 'Alexis Doine', 'Jaguar_I-Pace_(Waymo)_on_Westwood_Boulevard_(2024).jpg', 'CC0', cc0, 1280],
  side: ['Side profile of a white Waymo Jaguar I-Pace traveling along Potrero Street in San Francisco.',
    'Potrero Street, San Francisco, 2025', '9yz', 'Waymo_Jaguar_I-Pace_-_Side_View_01.jpg', 'CC BY 4.0', attribution, 1520],
  front: ['Front three-quarter view of the sensor-equipped Waymo Jaguar I-Pace at a San Francisco intersection.',
    'Potrero Street, San Francisco, 2025', '9yz', 'Waymo_Jaguar_I-Pace_-_Front_Quarter_View_03.jpg', 'CC BY 4.0', attribution, 1520],
  study: ['Aerial view looking across Westwood and Century City toward the Santa Monica Mountains.',
    'Westwood, Century City and the Santa Monica Mountains, Los Angeles, 2017', 'Dicklyon', 'Westwood,_Century_City,_Santa_Monica_Mountains.jpg', 'CC BY-SA 4.0', shareAlike, 1520],
};

function photograph(id, wide = false) {
  const [alt,place,author,file,license,licenseUrl,width]=photographs[id];
  const path='/editorial/media/'+id;
  return `<figure class="editorial-photo ${wide?'lead-image':''}">
    <img src="${path}.webp" srcset="${path}-small.webp 760w, ${path}.webp ${width}w"
         sizes="${wide?'(max-width: 760px) 94vw, 60vw':'(max-width: 760px) 92vw, 48vw'}"
         alt="${esc(alt)}" ${wide?'fetchpriority="high"':'loading="lazy"'} decoding="async">
    <figcaption>${esc(place)}. <a href="${commons+encodeURIComponent(file)}">${esc(author)}</a> ·
      <a href="${licenseUrl}">${license}</a>${id==='westwood'?'':' · resized'}</figcaption>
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
    <dl>${parts.map(([title,definition,value,cls])=>`<div><dt><i class="${cls}"></i>${title}<small>${definition}</small></dt><dd>${millions(value)} mi</dd></div>`).join('')}</dl>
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
  let key='empty_share', index=series.length-1;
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
    const safe=(i,value)=>`<title>${esc(month(series[i].period)+' · '+view.formatted(value))}</title>`;
    const guides=Array.from({length:5},(_,i)=>{
      const v=view.min+(ceiling-view.min)*i/4;
      return `<line class="trend-grid" x1="${left}" y1="${y(v)}" x2="${w-right}" y2="${y(v)}"/>
        <text x="${left-8}" y="${y(v)+4}" text-anchor="end">${view.tick(v)}</text>`;
    }).join('');
    const ticks=[0,6,12,series.length-1].filter((n,i,a)=>n<series.length&&a.indexOf(n)===i);
    const points=series.map((r,i)=>`<circle cx="${x(i)}" cy="${y(r[key])}" r="${i===index?4.5:2.4}" class="${i===index?'trend-point selected':'trend-point'}">${safe(i,r[key])}</circle>`).join('');
    canvas.innerHTML=guides+`<polyline class="trend-line" points="${series.map((r,i)=>x(i)+','+y(r[key])).join(' ')}"/>
      <line class="trend-crosshair" x1="${x(index)}" x2="${x(index)}" y1="${top}" y2="${h-bottom}"/>`+points+
      ticks.map(i=>`<text x="${x(i)}" y="${h-10}" text-anchor="${i===0?'start':i===series.length-1?'end':'middle'}">${month(series[i].period)}</text>`).join('');
    readout.textContent=`${month(row.period)} · ${view.formatted(row[key])}`;
    range.setAttribute('aria-valuetext',readout.textContent);
  }
  const choose=i=>{index=i;range.value=i;plot()};
  range.oninput=()=>choose(Number(range.value));
  canvas.onpointermove=event=>{
    const bounds=canvas.getBoundingClientRect();
    const position=(event.clientX-bounds.left-53)/(bounds.width-71);
    const next=Math.max(0,Math.min(series.length-1,Math.round(position*(series.length-1))));
    if(next!==index)choose(next);
  };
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

function findingsFigure(target,effects) {
  const metrics=[
    ['served_rate','Passenger trip completion', v=>signed(v*100,2)+' pp'],
    ['total_miles','Fleet mileage',v=>signed(v,2)+' mi/day'],
    ['contribution','Modeled contribution',v=>signed(v,2)+' USD/day'],
  ];
  const rows=metrics.map(([id,title,fmt])=>{
    const e=effects.find(row=>row.metric===id);
    if(!e)return '';
    const magnitude=Math.max(Math.abs(e.ci95_low),Math.abs(e.ci95_high))*(id==='served_rate'?100:1);
    const order=10**Math.floor(Math.log10(magnitude));
    const scale=Math.ceil(magnitude/order)*order;
    const bound=scale/(id==='served_rate'?100:1);
    const x=value=>150+130*value/bound;
    const ticks=[-bound,0,bound].map(value=>'<text class="effect-tick" x="'+x(value)+'" y="43" text-anchor="middle">'+
      (value===0?'0':signed(value*(id==='served_rate'?100:1),id==='served_rate'?1:0))+'</text>').join('');
    const unit={served_rate:'percentage points',total_miles:'miles / day',contribution:'USD / day'}[id];
    return `<div class="effect-row"><div><strong>${title}</strong><span>${unit}</span><span>95% paired interval ${fmt(e.ci95_low)} to ${fmt(e.ci95_high)}</span></div>
      <svg viewBox="0 0 300 49" role="img" aria-label="${esc(title+' '+fmt(e.mean)+'; zero centered axis')}">
        <line class="effect-axis" x1="20" x2="280" y1="17" y2="17"/><line class="effect-zero" x1="150" x2="150" y1="3" y2="30"/>
        <line class="effect-range" x1="${x(e.ci95_low)}" x2="${x(e.ci95_high)}" y1="17" y2="17"/><circle class="effect-dot" cx="${x(e.mean)}" cy="17" r="5"/>${ticks}
      </svg><b>${fmt(e.mean)}</b></div>`;
  }).join('');
  target.innerHTML=`<h3>IVE 2.0 compared with IVE 1.0</h3>${rows}<figcaption>Phase 4.5 base case · ${num(effects[0]?.n)} paired simulated days.
    Each row has its own units and scale. The dashed line marks zero. <a href="#library/phase45">Read the experiment report</a>.</figcaption>`;
}

export async function editorialOverview(body, disposers) {
  body.innerHTML=`<article class="research-article">
    <header class="research-hero">
      <div class="research-hero-copy">
        <h1>${overviewTitle}</h1><p class="research-deck">An investigation into Waymo’s empty miles, fleet efficiency, and the potential economic value of idle autonomous vehicles.</p>
        <div class="research-byline"><strong>By Jiaqi Gao</strong><span>December 2026 · Los Angeles, California</span></div>
      </div>${photograph('westwood',true)}
    </header>
    <section class="article-section evidence-section" aria-labelledby="miles-heading">
      <div class="chapter-grid">
        <div class="chapter-copy"><h2 id="miles-heading">The miles between passengers</h2>
        <p>A robotaxi spends part of its day between rides. It can travel before it accepts a request, then drive to meet the next rider. Both count as passenger-empty mileage in the filings. Pickup is part of providing the ride. The share puts a scale on the question of how much travel a different strategy could actually avoid.</p>
        <p id="reported-cohort"></p></div>
        <figure id="mileage-evidence" class="evidence-figure"></figure>
      </div>
    </section>
    <section class="article-section" aria-labelledby="history-heading">
      <div class="trends-editorial">
        <div class="chapter-copy"><h2 id="history-heading">What the data reveals</h2>
          <p id="trend-observation"></p><p>Changes in share and changes in mileage answer different questions. These filings describe what happened over time. They cannot establish why it happened.</p>
          <a class="editorial-link" href="#data">Explore Data Analysis <span aria-hidden="true">↗</span></a>
        </div>
        <figure class="evidence-figure trend-figure"><h3>Empty mileage over time</h3>
          <div class="trend-options"><button type="button" data-trend="empty_share" aria-pressed="true">Share</button><button type="button" data-trend="empty_miles" aria-pressed="false">Miles</button></div>
          <svg id="trends" role="img"></svg><output aria-live="off"></output>
          <label class="trend-slider" for="trend-month">Explore by month<input type="range" id="trend-month" min="0" step="1"></label>
          <figcaption>Monthly Waymo deployment reports via <a href="${source}">CPUC</a>. Empty mileage combines pre-acceptance and pickup driving.</figcaption>
        </figure>
        ${photograph('side')}
      </div>
    </section>
    <section class="article-section chapter-grid" aria-labelledby="test-heading">
      <div class="chapter-copy"><h2 id="test-heading">Testing an alternative</h2>
      <p>When a car has no passenger, it can wait, reposition toward demand, drive to a pickup, recharge, or take on a parcel delivery. The question is whether the extra work can pay for itself while keeping cars available for riders.</p>
      <p>The <strong>Idle Value Engine</strong> evaluates those choices in a simulation. We compare policies on shared synthetic demand and track passenger service, mileage and modeled contribution. The delivery scenarios are research experiments.</p>
      <p>Public filings give us aggregate outcomes. They lack the individual routes and demand needed to replay Waymo’s operations, so the model uses synthetic passenger and parcel requests.</p></div>
      ${photograph('front')}
    </section>
    <section class="article-section" aria-labelledby="scope-heading">
      <div class="chapter-grid scope-intro"><div class="chapter-copy">
        <h2 id="scope-heading">5 Miles Around UCLA</h2><p id="scope-statement"></p>
        <p>The circle includes ocean and land that may be inaccessible to a vehicle. The CPUC figures describe reported California operations across a separate geography.</p>
        <a class="editorial-link" href="#simulation">Explore Simulation <span aria-hidden="true">↗</span></a></div>${photograph('study')}</div>
      <figure class="scope-figure">${geoMarkup('overview-map','UCLA reference boundary, modeled zone centers and real West Los Angeles streets')}
        <figcaption><span class="scope-key radius">5-mile reference boundary</span><span class="scope-key street">Street data coverage</span><span class="scope-key zone">Modeled zone center (optional)</span><span class="scope-key ucla">UCLA anchor</span>
        <span>The reference boundary contains the 10 modeled zone centers. The simulation uses those zones and their modeled connections.</span></figcaption></figure>
    </section>
    <section class="article-section" aria-labelledby="findings-heading">
      <div class="chapter-copy"><h2 id="findings-heading">What we found</h2>
        <p>In the existing West LA model, the second version of the Idle Value Engine completed a greater share of passenger trips and added fleet mileage in the base case. The modeled contribution interval spans a loss and a gain. Better passenger service can come with a mileage cost and uncertain economic returns.</p></div>
      <figure id="overview-effects" class="evidence-figure"></figure>
      <a class="editorial-link" href="#idle/strategy">Explore Findings <span aria-hidden="true">↗</span></a>
    </section>
    <footer class="article-section author-section"><h2>Jiaqi Gao</h2>
      <p>I’m a UCLA student interested in statistics, data science and autonomous mobility. GhostMiles is my independent project to understand what operational data can tell us about robotaxi efficiency, and where simulation can help test a possible change.</p>
      <p>The evidence combines <a href="${source}">CPUC filings</a>, <a href="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html">TIGER/Line street geography</a> and reproducible synthetic experiments. The project is independent of UCLA and Waymo. AI tools assisted software development and documentation.</p>
      <p class="author-links"><a href="#library/routing">Geographic methods</a><a href="#library/sim">Simulation assumptions</a><a href="#library/phase45">Research and limitations</a></p>
    </footer>
  </article>`;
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
    findingsFigure(body.querySelector('#overview-effects'),data.ive_effects);
  }).catch(error=>{if(body.isConnected)problem(body.querySelector('#mileage-evidence'),error)});
  const scopeTask=fetch('/editorial/scope.json').then(response=>{
    if(!response.ok)throw Error('The study geometry could not be loaded.');
    return response.json();
  }).then(scope=>{
    if(!body.isConnected)return;
    const max=Math.max(...scope.zones.map(zone=>zone.distance_miles));
    body.querySelector('#scope-statement').textContent=`A 5-mile radius around the UCLA anchor spans 10 miles across and encloses about ${num(scope.theoretical_area_sq_miles,2)} square miles geometrically. All ${scope.zones.length} existing modeled zone centers lie inside it. The farthest is ${num(max,2)} miles from UCLA. The published simulations use those zones and their routes.`;
    const view=geographicMap(body.querySelector('#overview-map'),scope.zones,{reference:scope, atlas:{...overviewAtlas,relief:'/editorial/atlas-relief.webp'}});
    disposers.push(()=>view.dispose());
  }).catch(error=>{if(body.isConnected)problem(body.querySelector('#overview-map'),error)});
  await Promise.all([evidenceTask,scopeTask]);
}
