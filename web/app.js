import {analysisDashboard} from './analysis.js';
import {linearFit,xyPlot,saveJSON} from './research.js';
import {editorialOverview} from './editorial/overview.js';
import {lineChart} from './charts.js';
import {el,esc,num,pct,money,signed,tag,opt,stat,table,nice,button,api,problem,hero,panel,field,readForm} from './workspace.js';

const main=el('main');
let generation=0, disposers=[];
const selectedOptions=(items,chosen)=>items.map(v=>opt(v,nice(v),chosen)).join('');
const select=(options)=>'<select>'+options+'</select>';
const numberInput=(v,min,max,step=1)=>'<input type="number" value="'+v+'" min="'+min+'" max="'+max+'" step="'+step+'" required>';
const chartLabels={total_miles:'Total vehicle miles',completed_trips:'Completed trips',occupied_miles:'Passenger-occupied miles',empty_miles:'Empty miles',empty_share:'Empty Mileage Rate',empty_per_trip:'Empty miles per completed trip'};
const compact=(v)=>v>=1e6?num(v/1e6,1)+'M':v>=1000?num(v/1000,0)+'k':num(v,0);
const reportSource=(text)=>'<div class="source">'+esc(text)+'</div>';
const link=(url,label,primary=false)=>'<a class="button '+(primary?'primary':'')+'" href="'+esc(url)+'">'+esc(label)+'</a>';
const noData=(message)=>'<p class="empty">'+esc(message)+'</p>';
function loading(target,message='Loading approved research data…'){target.innerHTML=noData(message)}
function clean(){disposers.forEach(f=>f());disposers=[]}
function pageHeader(title,description,actions='',eyebrow=''){main.innerHTML=hero(title,description,actions,eyebrow)+'<div id="body"></div>';return el('body')}
function historyPlot(id,rows,key){
  const last=Math.max(...rows.map(x=>x[key]||0)), defaultStep=last>1e6?1e6:last>1000?100000:1;
  const opts=key==='empty_share'?{key,floor:.35,ceiling:Math.max(.55,Math.ceil(last*20)/20),format:v=>pct(v,0)}:
    {key,step:defaultStep,format:key==='empty_per_trip'?v=>num(v,1):compact};
  lineChart(el(id),rows,opts);
}
async function historical(body){
  body.innerHTML=panel('Historical Trends','Date bounds apply to filed months. Use full quarters for quarterly views.',
    '<form id="history-form" class="toolbar history-controls">'+
    field('Reporting grain','grain',select(opt('month','Monthly','month')+opt('quarter','Quarterly','month')))+
    field('Start month','start','<input type="month" value="2025-01" required>')+field('End month','end','<input type="month" value="2026-09" required>')+
    '<label>Trend metric'+select(Object.entries(chartLabels).map(([k,v])=>opt(k,v,'empty_share')).join('')).replace('<select','<select id="trend-metric"')+'</label>'+
    '<button class="button primary" type="submit">Apply filters</button><a class="button" id="history-download" href="/api/v1/history.csv">Download CSV</a></form>',tag('obs','Observed CPUC'))+
    '<div id="history-content" class="section-gap"></div><div id="mileage-analysis" class="section-gap"></div>'+
    '<div id="statistical-lab" class="section-gap"></div><div id="period-compare" class="section-gap"></div><details id="data-evidence" class="research-details"><summary>Data tables and sources</summary><div id="detailed-history"></div></details>';
  statisticalLab(el('statistical-lab'));
  periodComparison(el('period-compare'));
  const form=el('history-form'),target=el('history-content');let latest;
  function paint(){
    const m=el('trend-metric').value;if(!latest)return;
    target.innerHTML=panel(chartLabels[m],latest.query.start+' to '+latest.query.end,
      '<canvas id="history-chart" class="chart" aria-label="'+esc(chartLabels[m])+' by period"></canvas>'+reportSource(latest.source));
    const evidence=el('detailed-history');
    evidence.innerHTML=table(['Period','Completed','Fleet mi','Occupied mi','Empty mi','Empty mileage rate','Empty mi/trip'],latest.series.map(r=>[r.period,num(r.completed_trips),num(r.total_miles,1),num(r.occupied_miles,1),num(r.empty_miles,1),pct(r.empty_share,2),num(r.empty_per_trip,2)]),'tall')+reportSource(latest.source)+
      '<div class="section-gap">'+panel('Reporting coverage','Reported tract rows by month and county. This does not establish where Waymo accepted trips.',
      '<div id="coverage-map"></div>'+link(latest.county_reference.source,'Census TIGERweb county reference')+
      table(['Month','County','County FIPS','Reported tracts'],latest.coverage_rows.map(r=>[r.month,r.county_name||'Unmapped',r.county_fips,num(r.reported_tracts)]),'tall')+
      '<div class="row section-gap">'+link('/api/v1/provenance','Source manifest')+'</div>',tag('proxy','Reporting footprint'))+'</div>';
    historyPlot('history-chart',latest.series,m);
    coverageMap(el('coverage-map'),latest.county_reference.counties,latest.coverage_rows);
    const cumulative=latest.series.map((r,i)=>{
      const window=latest.series.slice(Math.max(0,i-2),i+1);
      return {...r,change:i?100*(r.empty_miles/latest.series[i-1].empty_miles-1):null,
        rolling_share:window.length===3?window.reduce((sum,d)=>sum+d.empty_miles,0)/window.reduce((sum,d)=>sum+d.total_miles,0):null};
    });
    evidence.insertAdjacentHTML('beforeend',panel('Period movement','Previous-period growth and trailing three-period mileage-weighted empty mileage rate.',
      table(['Period','Absolute empty mileage','Empty mileage growth','Empty mileage rate','Trailing empty mileage rate'],cumulative.map(r=>[
        r.period,num(r.empty_miles,2),r.change==null||!Number.isFinite(r.change)?'—':signed(r.change,2)+'%',pct(r.empty_share,2),pct(r.rolling_share,2)]),'tall')));

    const first=latest.series[0],last=latest.series.at(-1);
    const facts='From '+first.period+' to '+last.period+', recorded empty mileage changed '+signed(last.empty_miles-first.empty_miles,0)+' miles and empty mileage rate changed '+signed(100*(last.empty_share-first.empty_share),2)+' percentage points.';
    target.insertAdjacentHTML('afterbegin','<div class="notice">'+esc(facts)+' These are descriptive changes in filed aggregates.</div>');
    const components=latest.series.reduce((a,r)=>[a[0]+r.empty_miles,a[1]+r.occupied_miles],[0,0]);
    el('mileage-analysis').innerHTML=panel('Mileage Analysis','Observed CPUC · selected reporting range',mileageComposition(components[0],components[1])+table(['Empty-mile component','Miles'],[
      ['Pre-request',num(latest.series.reduce((sum,row)=>sum+row.pre_request_miles,0),2)],
      ['Pickup',num(latest.series.reduce((sum,row)=>sum+row.pickup_miles,0),2)]
    ]));

  }
  async function apply(e){
    e?.preventDefault();loading(target);const q=new URLSearchParams(readForm(form)).toString();
    try{const result=await api('/history?'+q);if(!body.isConnected||q!==new URLSearchParams(readForm(form)).toString())return;latest=result;el('history-download').href='/api/v1/history.csv?'+q;paint()}catch(error){if(body.isConnected){latest=null;problem(target,error)}}
  }
  form.onsubmit=apply;el('trend-metric').onchange=paint;await apply();
}
const pages={
  overview:['Overview','',editorialOverview,''],
  data:['Data Analysis','Explore observed Waymo mileage, trips and reporting coverage.',analysisDashboard,'Observed data'],
};
async function route(){
  clean();const version=++generation;
  const key=location.hash.slice(1).split('/')[0];
  const name=['data','analysis','data-analysis'].includes(key)?'data':'overview',p=pages[name];
  document.querySelectorAll('[data-page]').forEach(a=>{const active=a.dataset.page===name;a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  document.title='GhostMiles · '+p[0];
  document.querySelector('meta[name="description"]').content=p[1]||'An independent, data-driven investigation into Waymo’s empty miles, operational patterns, and fleet efficiency using California deployment reports.';
  main.setAttribute('aria-busy','true');
  main.classList.toggle('publication-main',name==='overview');
  main.classList.toggle('analysis-main',name==='data');
  if(name==='overview'||name==='data')main.innerHTML='<div id="body"></div>';
  const body=(name==='overview'||name==='data')?el('body'):pageHeader(p[0],p[1],'',p[3]);
  loading(body);
  try{if(name==='overview')await editorialOverview(body,disposers);else await analysisDashboard(body,disposers)}
  catch(e){if(body.isConnected)problem(body,e)}
  if(version===generation)main.setAttribute('aria-busy','false');
}
const theme=document.documentElement;
const appearance=el('appearance');
function applyTheme(value){
  theme.dataset.theme=value;
  appearance.textContent=value==='dark'?'Light mode':'Dark mode';
  appearance.setAttribute('aria-label',appearance.textContent+'; toggle appearance');
  appearance.setAttribute('aria-pressed',String(value==='dark'));
  document.querySelectorAll('canvas').forEach(c=>c.dispatchEvent(new Event('ghost-theme')));
}
applyTheme(localStorage.getItem('ghost-editorial-theme')==='dark'?'dark':'light');
appearance.onclick=()=>{
  const value=theme.dataset.theme==='dark'?'light':'dark';
  localStorage.setItem('ghost-editorial-theme',value);
  applyTheme(value);
};
document.querySelector('.skip').addEventListener('click',event=>{
  event.preventDefault();
  main.focus();
  main.scrollIntoView({block:'start'});
});
window.addEventListener('hashchange',route);route();

function mileageComposition(empty,occupied){
  const total=empty+occupied, share=total?empty/total:0;
  const ring=2*Math.PI*42;
  return '<div class="row"><svg width="134" height="134" viewBox="0 0 120 120" role="img" aria-label="'+esc(pct(share,2)+' empty mileage rate')+'">'+
    '<circle cx="60" cy="60" r="42" fill="none" stroke="var(--blue)" stroke-width="14"/>'+
    '<circle cx="60" cy="60" r="42" fill="none" stroke="var(--mint)" stroke-width="14" transform="rotate(-90 60 60)" stroke-dasharray="'+(ring*share)+' '+ring+'"/>'+
    '<text x="60" y="65" text-anchor="middle" fill="var(--text)">'+pct(share,1)+'</text></svg>'+
    '<div class="legend"><span><i></i>Passenger-empty · '+num(empty,1)+' mi</span><span><i class="blue"></i>Occupied · '+num(occupied,1)+' mi</span></div></div>';
}

function statisticalLab(target){
  const variables=Object.keys(chartLabels);
  const options=chosen=>variables.map(id=>opt(id,chartLabels[id],chosen)).join('');
  const fmt=id=>(v,exact=false)=>id==='empty_share'?pct(v,exact?4:1):exact?num(v, id==='completed_trips'?0:4):compact(v);
  const units={total_miles:'mi',completed_trips:'trips',occupied_miles:'mi',empty_miles:'mi',empty_share:'fraction',empty_per_trip:'mi/trip'};
  target.innerHTML=panel('Statistical Research Lab','Observed CPUC · descriptive ordinary least squares',
    '<form id="lab-form" class="research-controls">'+field('X variable','x',select(options('completed_trips')))+
    field('Y variable','y',select(options('empty_share')))+
    field('Aggregation','grain',select(opt('month','Monthly','month')+opt('quarter','Quarterly','month')))+
    field('Start month','start','<input type="month" required value="2025-01">')+
    field('End month','end','<input type="month" required value="2025-09">')+
    '<label>Quick range<select id="lab-quick"><option value="">Custom</option><option value="03">Jan–Mar 2025</option><option value="06">Jan–Jun 2025</option><option value="09" selected>Jan–Sep 2025</option></select></label>'+
    '<button class="button" type="submit">Update analysis</button></form>'+
    '<div id="lab-plot"></div><label><input type="checkbox" id="lab-regression" checked> Show regression line</label>'+
    '<div id="lab-metrics" class="research-grid section-gap"></div><div id="lab-detail"></div>'+
    '<p class="notice">Monthly observations are ordered, potentially dependent and affected by common trends, reporting geography and denominators. The fit is descriptive and cannot establish causation.</p>'+
    button('lab-export','Export paired evidence'),tag('obs','Observed CPUC'));
  const form=el('lab-form');
  let output, request=0;
  function paint(){
    if(!output)return;
    const {x,y,fit}=output, available=Number.isFinite(fit.r);
    const points=fit.points.map(p=>({...p,label:p.label.length===7?new Date(p.label+'-02T12:00:00Z').toLocaleDateString('en-US',{month:'short',year:'2-digit',timeZone:'UTC'}):p.label}));
    const bounds=[Math.min(...points.map(p=>p.x)),Math.max(...points.map(p=>p.x))];
    const series=available&&el('lab-regression').checked?[{kind:'fit',points:bounds.map(x=>({x,y:fit.intercept+fit.slope*x}))}]:[];
    xyPlot(el('lab-plot'),points,{xLabel:chartLabels[x],yLabel:chartLabels[y],xFormat:fmt(x),yFormat:fmt(y),series,showLabels:points.length<=12});
    el('lab-metrics').innerHTML=stat('Correlation (r)',num(fit.r,3),'Pearson')+stat('R²',num(fit.r2,3),'OLS with intercept')+
      stat('Observations',fit.n,fit.excluded+' excluded')+stat('Relationship',available?(fit.r<0?'Negative':fit.r>0?'Positive':'Zero'):'Unavailable','Descriptive');
    const equation=available?'ŷ = '+fit.intercept.toPrecision(5)+' '+signed(fit.slope,9)+' × X. Slope: '+fit.slope.toPrecision(5)+' '+units[y]+' per '+units[x]+'.':fit.reason;
    el('lab-detail').textContent=equation+(fit.n<8?' Small sample.':'');
  }
  async function refresh(event){
    event?.preventDefault();
    const current=++request,{x,y,...query}=readForm(form);
    loading(el('lab-plot'),'Loading aligned observations…');
    try{
      const data=await api('/history?'+new URLSearchParams(query));
      if(current!==request||!target.isConnected)return;
      output={x,y,units:{x:units[x],y:units[y]},query:data.query,source:data.source,fit:linearFit(data.series,x,y)};
      paint();
    }catch(error){
      if(current!==request||!target.isConnected)return;
      output=null;problem(el('lab-plot'),error);el('lab-metrics').replaceChildren();el('lab-detail').textContent='';
    }
  }
  form.onsubmit=refresh;
  form.onchange=e=>{if(e.target.id==='lab-quick'){if(!e.target.value)return;form.elements.start.value='2025-01';form.elements.end.value='2025-'+e.target.value}refresh()};
  el('lab-regression').onchange=paint;
  el('lab-export').onclick=()=>{if(output)saveJSON('ghostmiles-statistical-lab.json',output)};
  refresh();
}

function periodComparison(target){
  const month=(name,value)=>field(name,name.replaceAll(' ','_'),'<input type="month" value="'+value+'" required>');
  target.innerHTML=panel('Period Comparison','Compare independent windows using the same filed mileage definitions.',
    '<form class="research-controls" id="compare-form">'+month('A start','2025-01')+month('A end','2025-03')+
    month('B start','2026-01')+month('B end','2026-03')+'<button class="button" type="submit">Compare periods</button></form>'+
    '<div id="compare-output" class="section-gap"></div>'+button('compare-export','Export period comparison'),tag('obs','Observed CPUC'));
  const form=el('compare-form'), out=el('compare-output');
  let comparison, request=0;
  form.onsubmit=async event=>{
    event?.preventDefault();
    const current=++request;
    const query=readForm(form);
    loading(out,'Loading both reporting windows…');
    comparison=null;
    try{
      const responses=await Promise.all(['A','B'].map(key=>api('/history?'+new URLSearchParams({start:query[key+'_start'],end:query[key+'_end']}))));
      if(!target.isConnected||current!==request)return;
      const summary=responses.map(d=>({...d.summary,month_count:d.month_count,
        occupied_miles:d.series.reduce((sum,row)=>sum+row.occupied_miles,0),
        empty_per_trip:d.summary.completed_trips?d.summary.empty_miles/d.summary.completed_trips:null}));
      const rows=Object.keys(chartLabels).map(key=>{
        const a=summary[0][key],b=summary[1][key];
        return {metric:key,a,b,difference:a==null||b==null?null:b-a,relative:a&&b!=null?(b-a)/a:null};
      });
      comparison={windows:responses.map(d=>({query:d.query,months:d.month_count,source:d.source})),rows};
      out.innerHTML=table(['Metric','Window A','Window B','Difference B − A','Relative change'],rows.map(r=>[
        chartLabels[r.metric],r.metric==='empty_share'?pct(r.a,2):num(r.a,2),r.metric==='empty_share'?pct(r.b,2):num(r.b,2),
        r.difference==null?'—':r.metric==='empty_share'?signed(100*r.difference,2)+' pp':signed(r.difference,2),
        r.relative==null?'—':pct(r.relative,2)]))+
        '<p class="notice">'+summary.map(s=>s.month_count).join(' vs ')+' filed months. Totals depend on the duration and coverage of each window.</p>';
    }catch(error){if(target.isConnected&&current===request)problem(out,error)}
  };
  el('compare-export').onclick=()=>{if(comparison)saveJSON('ghostmiles-period-comparison.json',comparison)};
  form.onsubmit();
}

function coverageMap(target,counties,rows){
  const coverage=Object.fromEntries(Object.keys(counties).map(fips=>[fips,0]));
  rows.forEach(row=>{if(row.county_fips in coverage)coverage[row.county_fips]+=row.reported_tracts});
  const points=Object.entries(counties).map(([fips,c])=>{
    const count=coverage[fips],x=22+(c.longitude+125)*29,y=286-(c.latitude-32)*27;
    const description=c.name+' · '+fips+' · '+num(count)+' reported tract-month rows';
    return '<circle cx="'+x+'" cy="'+y+'" r="'+(count?6:2.5)+'" fill="var(--'+(count?'mint':'soft')+')" tabindex="0" aria-label="'+esc(description)+'"><title>'+esc(description)+'</title></circle>';
  }).join('');
  target.innerHTML='<div class="row"><svg class="coverage-svg" viewBox="0 0 335 297" aria-label="California county internal points with filed tract rows">'+points+'</svg>'+
    '<div><p class="source">California county internal points · Census TIGERweb. Teal indicates at least one reported tract-month row in the selected window.</p>'+
    '<output class="plot-detail">Focus or hover a county point.</output></div></div>';
  for(const p of target.querySelectorAll('circle'))p.onfocus=p.onpointerenter=()=>{target.querySelector('output').textContent=p.getAttribute('aria-label')};
}

function exportCSV(name,rows){
  if(!rows?.length)return;
  const keys=Object.keys(rows[0]), quoted=value=>'"'+String(value??'').replaceAll('"','""')+'"';
  const data=[keys.map(quoted).join(','),...rows.map(row=>keys.map(key=>quoted(row[key])).join(','))].join('\r\n');
  const url=URL.createObjectURL(new Blob([data],{type:'text/csv'}));
  const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
