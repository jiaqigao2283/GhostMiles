import {api,esc,num,pct,signed} from './workspace.js';
import {analyticalChart,periodLabel,compact} from './analysis-charts.js';

const labels={completed_trips:'Completed Trips',total_miles:'Total Vehicle Miles',empty_miles:'Empty Miles',occupied_miles:'Passenger-occupied Miles',empty_share:'Empty Mileage Share',empty_per_trip:'Empty Miles per Completed Trip'};
const metrics=Object.keys(labels);
const trendMetrics=['completed_trips','empty_miles','empty_share','empty_per_trip'];
const units={completed_trips:'trips',total_miles:'miles',empty_miles:'miles',occupied_miles:'miles',empty_share:'of vehicle miles',empty_per_trip:'miles / completed trip'};
const format=(key,value)=>key==='empty_share'?pct(value,2):num(value,key==='completed_trips'?0:2);
const quarterOf=month=>month.slice(0,4)+'Q'+Math.ceil(Number(month.slice(-2))/3);
const source='https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting';

export async function analysisDashboard(body,disposers){
  body.className='analysis-page';
  body.innerHTML=`<header class="analysis-heading"><h1>Data Analysis</h1><a id="analysis-download" class="analysis-download" href="/api/v1/analysis.csv">Download data ↓</a></header><div id="analysis-error" role="alert"></div><div id="analysis-workspace" aria-busy="true"><p>Loading the reporting series…</p></div>`;
  let data=await api('/analysis');
  if(!body.isConnected)return;
  const months=data.available_months,quarters=data.available_quarters;
  let grain='month',start=months[0],end=months.at(-1),selected=data.series.at(-1).period;
  let trendMetric='completed_trips',growthY='empty_share',charts=[],request=0,timer,disposed=false;
  const find=id=>body.querySelector('#'+id);
  const workspace=find('analysis-workspace');
  const disconnect=()=>{charts.forEach(chart=>chart.dispose());charts=[]};
  disposers.push(()=>{disposed=true;clearTimeout(timer);disconnect()});
  const toggles=(keys,current,attribute)=>keys.map(key=>`<button ${attribute}="${key}" aria-pressed="${key===current}">${key==='empty_per_trip'&&attribute==='data-growth'?'Empty Miles per Trip':labels[key]}</button>`).join('');
  workspace.innerHTML=`<div class="analysis-filters"><div class="analysis-filter-top"><div class="analysis-segmented" role="group" aria-label="Reporting frequency"><button data-grain="month" aria-pressed="true">Monthly</button><button data-grain="quarter" aria-pressed="false">Quarterly</button></div><div class="analysis-presets" role="group" aria-label="Quick date ranges">${['All','2025','2026','Last 6M','Last 3M'].map(label=>`<button data-preset="${label}" aria-pressed="${label==='All'}">${label}</button>`).join('')}</div><button id="analysis-reset" class="analysis-text-button">Reset</button></div>
    <div class="analysis-range-heading"><output id="analysis-range-dates"></output><span id="analysis-range-count" aria-live="polite"></span></div><div class="analysis-date-slider"><div class="analysis-range-track"></div><div id="analysis-range-fill"></div><input id="analysis-range-start" type="range" min="0" step="1" aria-label="Range start"><input id="analysis-range-end" type="range" min="0" step="1" aria-label="Range end"></div><div class="analysis-range-limits"><span id="analysis-first-date"></span><span id="analysis-last-date"></span></div></div>
    <section class="analysis-metrics" id="analysis-metrics" aria-label="Key Metrics"></section>
    <section class="analysis-section"><div class="analysis-section-head"><h2>Historical Trends</h2></div><div class="analysis-metric-toggles" role="group" aria-label="Historical trend metric">${toggles(trendMetrics,trendMetric,'data-trend')}</div><div id="analysis-trend" class="analysis-chart"></div></section>
    <section class="analysis-section"><div class="analysis-section-head"><h2>Mileage Composition</h2></div><div class="analysis-legend"><span><i class="stage-0"></i>Before accepting a ride</span><span><i class="stage-1"></i>Driving to pickup</span><span><i class="stage-2"></i>With a passenger</span></div><div id="analysis-composition" class="analysis-chart"></div></section>
    <section class="analysis-section"><div class="analysis-section-head"><h2>Growth vs. Efficiency</h2></div><div class="analysis-metric-toggles" role="group" aria-label="Efficiency metric">${toggles(['empty_share','empty_per_trip'],growthY,'data-growth')}</div><div id="analysis-growth" class="analysis-chart"></div><p id="analysis-interpretation" class="analysis-interpretation"></p><details class="analysis-research-details"><summary>Research details</summary><div id="analysis-fit-statistics"></div><p id="analysis-statistical-method"></p></details></section>
    <footer class="analysis-footer"><a href="#data-sources" data-research="sources" aria-haspopup="dialog">Data Sources</a><a href="#methodology" data-research="methodology" aria-haspopup="dialog">Methodology</a></footer>
    <dialog id="analysis-research-dialog" aria-labelledby="analysis-research-title"><div class="analysis-dialog-heading"><h2 id="analysis-research-title"></h2><button id="analysis-dialog-close" aria-label="Close research details">×</button></div><div id="analysis-dialog-content"></div></dialog>`;

  function periodBounds(first,last){
    if(grain==='month'){start=first;end=last;return}
    start=first.slice(0,4)+'-'+String((Number(first.at(-1))-1)*3+1).padStart(2,'0');
    end=last.slice(0,4)+'-'+String(Number(last.at(-1))*3).padStart(2,'0');
  }
  function presetBounds(label){
    let chosen=months;
    if(label==='2025'||label==='2026')chosen=months.filter(m=>m.startsWith(label));
    if(label==='Last 6M')chosen=months.slice(-6);
    if(label==='Last 3M')chosen=months.slice(-3);
    if(grain==='month')return [chosen[0],chosen.at(-1)];
    return [quarterOf(chosen[0]),quarterOf(chosen.at(-1))];
  }
  function updateRange(){
    const periods=grain==='month'?months:quarters;
    const first=grain==='month'?start:quarterOf(start),last=grain==='month'?end:quarterOf(end);
    const low=periods.indexOf(first),high=periods.indexOf(last),max=periods.length-1;
    for(const [id,index] of [['analysis-range-start',low],['analysis-range-end',high]]){
      const input=find(id);input.max=max;input.value=index;input.setAttribute('aria-valuetext',periodLabel(periods[index]));
    }
    find('analysis-range-start').setAttribute('aria-valuemax',String(high));
    find('analysis-range-end').setAttribute('aria-valuemin',String(low));
    find('analysis-range-start').parentElement.classList.toggle('is-collapsed',low===high);
    find('analysis-range-fill').style.left=100*low/Math.max(1,max)+'%';
    find('analysis-range-fill').style.width=100*(high-low)/Math.max(1,max)+'%';
    find('analysis-range-dates').textContent=periodLabel(first)+' — '+periodLabel(last);
    find('analysis-range-count').textContent=(high-low+1)+' '+(grain==='month'?'monthly':'quarterly')+' observation'+(high===low?'':'s');
    find('analysis-first-date').textContent=periodLabel(periods[0]);find('analysis-last-date').textContent=periodLabel(periods.at(-1));
    for(const button of workspace.querySelectorAll('[data-grain]'))button.setAttribute('aria-pressed',String(button.dataset.grain===grain));
    for(const button of workspace.querySelectorAll('[data-preset]')){
      const bounds=presetBounds(button.dataset.preset);button.setAttribute('aria-pressed',String(first===bounds[0]&&last===bounds[1]));
    }
  }
  function rangeInput(which){
    const periods=grain==='month'?months:quarters;
    let low=Number(find('analysis-range-start').value),high=Number(find('analysis-range-end').value);
    if(which==='start')low=Math.min(low,high);else high=Math.max(low,high);
    periodBounds(periods[low],periods[high]);updateRange();scheduleRefresh();
  }
  for(const which of ['start','end']){
    find('analysis-range-'+which).oninput=()=>rangeInput(which);
    find('analysis-range-'+which).onchange=()=>refresh();
  }
  for(const button of workspace.querySelectorAll('[data-grain]'))button.onclick=()=>{
    if(button.dataset.grain===grain)return;
    grain=button.dataset.grain;
    if(grain==='quarter')periodBounds(quarterOf(start),quarterOf(end));
    updateRange();refresh();
  };
  for(const button of workspace.querySelectorAll('[data-preset]'))button.onclick=()=>{periodBounds(...presetBounds(button.dataset.preset));updateRange();refresh()};
  find('analysis-reset').onclick=()=>{grain='month';periodBounds(months[0],months.at(-1));selected=null;updateRange();refresh()};
  for(const button of workspace.querySelectorAll('[data-trend]'))button.onclick=()=>{
    trendMetric=button.dataset.trend;
    for(const control of workspace.querySelectorAll('[data-trend]'))control.setAttribute('aria-pressed',String(control===button));
    charts[0].draw();
  };
  for(const button of workspace.querySelectorAll('[data-growth]'))button.onclick=()=>{
    growthY=button.dataset.growth;
    for(const control of workspace.querySelectorAll('[data-growth]'))control.setAttribute('aria-pressed',String(control===button));
    charts[2].draw();paintFit();
  };
  function scheduleRefresh(){
    clearTimeout(timer);const version=++request;workspace.setAttribute('aria-busy','true');
    timer=setTimeout(()=>load(version),150);
  }
  function refresh(){clearTimeout(timer);workspace.setAttribute('aria-busy','true');return load(++request)}
  async function load(version){
    find('analysis-error').textContent='';
    try{
      const result=await api('/analysis?'+new URLSearchParams({grain,start,end}));
      if(disposed||version!==request)return;
      data=result;
      if(!data.series.some(row=>row.period===selected))selected=data.series.at(-1).period;
      paint();
    }catch(error){if(!disposed&&version===request)find('analysis-error').textContent=error.message}
    finally{if(!disposed&&version===request)workspace.setAttribute('aria-busy','false')}
  }
  function paint(){
    disconnect();
    find('analysis-metrics').innerHTML=metrics.map(key=>{
      const value=data.summary[key],display=key==='empty_share'?pct(value,2):key==='empty_per_trip'?num(value,2):value>=1e6?num(value/1e6,2)+'M':num(value,0);
      return `<div class="${key==='empty_share'||key==='empty_per_trip'?'metric-focus':''}"><span>${labels[key]}</span><strong title="${format(key,value)}${key==='empty_share'?'':' '+units[key]}">${display}</strong><small>${units[key]}</small></div>`;
    }).join('');
    find('analysis-download').href='/api/v1/analysis.csv?'+new URLSearchParams(data.query);
    const choose=period=>{selected=period;charts.forEach(chart=>chart.draw())};
    const shared={rows:data.series,getSelected:()=>selected,onSelect:choose};
    charts.push(analyticalChart(find('analysis-trend'),{...shared,kind:'trend',getOptions:()=>({value:r=>r[trendMetric],zero:['completed_trips','empty_miles'].includes(trendMetric),label:labels[trendMetric],formatTick:(v,step)=>trendMetric==='empty_share'?pct(v,Math.abs(step*100-Math.round(step*100))>1e-7?1:0):trendMetric==='empty_per_trip'?num(v,1):compact(v),describe:r=>periodLabel(r.period)+' · '+format(trendMetric,r[trendMetric])+(trendMetric==='empty_share'?'':' '+units[trendMetric])})}));
    charts.push(analyticalChart(find('analysis-composition'),{...shared,kind:'composition',getOptions:()=>({hideReadout:true,zero:true,value:r=>r.total_miles,label:'Absolute vehicle mileage by driving stage',formatTick:compact,describe:r=>periodLabel(r.period)+'\n'+['pre_request_miles','pickup_miles','occupied_miles'].map((key,i)=>['Before accepting','Driving to pickup','With a passenger'][i]+' · '+num(r[key],2)+' miles').join('\n')})}));
    charts.push(analyticalChart(find('analysis-growth'),{...shared,kind:'scatter',getOptions:()=>({hideReadout:true,x:'completed_trips',xLabel:'Completed trips',yLabel:growthY==='empty_share'?'Empty mileage share (%)':'Empty miles / completed trip',value:r=>r[growthY],fit:data.regressions.completed_trips[growthY],showFit:true,label:labels[growthY]+' versus completed trips',formatTick:(v,step)=>growthY==='empty_share'?pct(v,Math.abs(step*100-Math.round(step*100))>1e-7?1:0):num(v,1),describe:r=>periodLabel(r.period)+'\n'+num(r.completed_trips)+' completed trips\n'+format(growthY,r[growthY])+(growthY==='empty_share'?' empty mileage share':' miles / completed trip')})}));
    paintFit();workspace.setAttribute('aria-busy','false');
  }
  function paintFit(){
    const fit=data.regressions.completed_trips[growthY];
    find('analysis-fit-statistics').innerHTML=`<dl><div><dt>Pearson r</dt><dd>${signed(fit.r,3)}</dd></div><div><dt>R²</dt><dd>${num(fit.r2,3)}</dd></div><div><dt>Observations</dt><dd>${fit.n}</dd></div></dl>`;
    const count=grain==='month'?'monthly':'quarterly';
    find('analysis-statistical-method').textContent=`Each point is one ${count} reporting observation. Python calculates Pearson correlation and ordinary least squares with an intercept, using complete values. R² is squared Pearson r. Fits require at least three observations with variation in both variables. ${fit.excluded} observations excluded. Temporal dependence, coverage changes and shared denominators limit inference.`;
    find('analysis-interpretation').textContent=fit.reason?fit.reason:
      `The fitted relationship between completed trips and ${growthY==='empty_share'?'empty mileage share':'empty miles per completed trip'} slopes ${fit.slope<0?'downward':fit.slope>0?'upward':'neither upward nor downward'}. ${fit.n<8?'The selected sample is small. ':''}Time trends and reporting coverage may influence this descriptive association.`;
  }
  const dialog=find('analysis-research-dialog');
  find('analysis-dialog-close').onclick=()=>dialog.close();
  dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
  for(const link of workspace.querySelectorAll('[data-research]'))link.onclick=e=>{
    e.preventDefault();const sources=link.dataset.research==='sources';
    find('analysis-research-title').textContent=sources?'Data Sources':'Methodology';
    find('analysis-dialog-content').innerHTML=sources?`<p>Waymo’s California driverless deployment reports, ${periodLabel(months[0])}–${periodLabel(months.at(-1))}, published by the CPUC.</p><p>Trip counts include completed rides. Mileage comes from monthly deployment totals and includes pre-acceptance, pickup and passenger-occupied driving.</p><p><a href="${source}">Original CPUC releases ↗</a><br><a href="/api/v1/provenance">Pinned source manifest and file fingerprints</a></p><p>The selected range covers ${data.summary.month_count} reporting months and ${data.summary.calendar_days} calendar days. Reported geographic coverage changes over time.</p><p><a href="/api/v1/analysis.csv?${esc(new URLSearchParams(data.query))}">Download selected data ↓</a> · <a href="/api/v1/analysis.csv">Full monthly CSV ↓</a></p>`:
      `<p>Pandas groups the verified SQLite monthly data by month or complete quarter and sums integer source units before calculating ratios. Original ZIP files, disclosure states and field validation are preserved by the cleaning pipeline. No missing values are imputed.</p><dl class="analysis-definitions"><dt>Completed trips</dt><dd>Completed rides, excluding unfulfilled requests.</dd><dt>Total vehicle miles</dt><dd>Pre-acceptance + pickup + passenger-occupied miles.</dd><dt>Empty miles</dt><dd>Pre-acceptance + pickup miles.</dd><dt>Passenger-occupied miles</dt><dd>Driving from passenger pickup to drop-off.</dd><dt>Empty mileage share</dt><dd>Summed empty miles ÷ summed vehicle miles.</dd><dt>Empty miles per completed trip</dt><dd>Summed empty miles ÷ summed completed trips.</dd></dl><p>Python computes descriptive Pearson correlation and OLS with an intercept. R² is squared Pearson r. Reporting periods are statistical observations, not individual trips. Small samples, temporal dependence, changing coverage and shared denominators limit interpretation. Correlation does not establish causation, and empty travel includes necessary service mileage.</p><details><summary>Reproducibility</summary><p>Install the pinned analysis environment with <code>.venv/bin/python -m pip install -r requirements-analysis.txt</code></p><code>.venv/bin/python -m ghostmiles.dashboard --grain ${data.query.grain} --start ${data.query.start} --end ${data.query.end}</code><p>Schema and cleaning documentation remain in <code>docs/ANALYTICAL_DATABASE.md</code> and <code>docs/DATA_DICTIONARY.md</code>. The previous page, comparison tools and complete research notes are preserved in <code>archive/data-analysis-before-v1-simplification/</code>.</p></details>`;
    dialog.showModal();
  };
  updateRange();paint();
}
