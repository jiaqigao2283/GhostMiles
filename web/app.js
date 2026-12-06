import {linearFit,xyPlot,intervalPlot,frontier,saveJSON} from './research.js';
import {lineChart} from './charts.js';
import {geoMarkup, geographicMap, position} from './geo-map.js';
import {el,esc,num,pct,money,signed,tag,opt,stat,table,nice,button,api,problem,hero,panel,field,readForm,safeMarkdown,watchJob,metricLabels} from './workspace.js';

const main=el('main');
let generation=0, disposers=[];
const policyLabels={stay:'Stay and Wait',cruise:'Random Cruising',demand:'Demand Repositioning',balance:'Supply–Demand Balance',flow:'Minimum-cost Flow',reposition:'Passenger Flow Repositioning',dedicated:'Dedicated Fleet',offpeak:'Fixed Off-peak',greedy:'Greedy Delivery',opportunity:'Opportunity Cost',ive1:'IVE 1.0',ive2:'IVE 2.0'};
const cases=['base','surge','forecast_failure','parcel_surge','charger_failure','slow_roads','handoff_tail','small_fleet','weak_margin','compound'];
const selectedOptions=(items,chosen)=>items.map(v=>opt(v,nice(v),chosen)).join('');
const select=(options)=>'<select>'+options+'</select>';
const numberInput=(v,min,max,step=1)=>'<input type="number" value="'+v+'" min="'+min+'" max="'+max+'" step="'+step+'" required>';
const chartLabels={total_miles:'Total vehicle miles',completed_trips:'Completed trips',occupied_miles:'Passenger-occupied miles',empty_miles:'Empty miles',empty_share:'Empty-mile share',empty_per_trip:'Empty miles per completed trip'};
const metricValue=(k,v)=>k==='served_rate'?pct(v,2):k==='contribution'?money(v):num(v,1);
const badgeSimulation=tag('sim','Synthetic simulation');
const byKey=(rows,key)=>rows.reduce((groups,row)=>{
  const value=key(row);
  (groups[value]??=[]).push(row);
  return groups;
},Object.create(null));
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
function jobLinks(jobs){
  return jobs.length?jobs.map(j=>'<a class="list-row" href="#job/'+esc(j.id)+'"><span>'+esc(j.question)+'<small class="source">'+esc(j.created.slice(0,16).replace('T',' '))+' UTC · '+esc(j.id.slice(0,8))+'</small></span>'+tag(j.status==='completed'?'sim':j.status==='queued'?'proxy':'',j.status)+'</a>').join(''):noData('No local jobs have been recorded.');
}

async function overview(body){
  loading(body);const d=await api('/overview');if(!body.isConnected)return;
  const a=d.history.summary;
  const reportEffects=d.ive_effects.map(r=>{
    const format=v=>r.metric==='served_rate'?signed(v*100,2)+' pp':r.metric==='contribution'?money(v,1):signed(v)+' mi';
    return '<div class="inline-stat"><span>'+esc(metricLabels[r.metric])+'</span><b class="'+(r.metric==='total_miles'?'danger':'')+'">'+esc(format(r.mean))+'</b><small>95% paired interval '+esc(format(r.ci95_low)+' to '+format(r.ci95_high))+'</small></div>';
  }).join('');
  body.innerHTML='<div class="metrics">'+stat('Empty-mile share',pct(a.empty_share,2),'Pickup and pre-acceptance miles')+
    stat('Passenger-empty miles',compact(a.empty_miles),num(a.empty_miles,1)+' filed miles')+
    stat('Completed trips',compact(a.completed_trips),num(a.completed_trips)+' completed driverless trips')+
    stat('Reporting coverage',num(d.history.month_count)+' months',d.history.query.start+' through '+d.history.query.end)+'</div>'+
    '<div class="study-grid">'+panel('West LA study geography','How can idle fleet capacity serve additional demand while preserving passenger service?',
      geoMarkup('overview-map','West Los Angeles streets and research zones')+'<div class="row">'+link('#simulation','Inspect fleet simulation')+link('#idle','Inspect Idle Value Lab')+'</div>',tag('proxy','Study zones on TIGER/Line'))+
      panel('Mileage composition',num(a.total_miles,1)+' total reported vehicle miles',mileageComposition(a.empty_miles,a.total_miles-a.empty_miles)+
      '<p class="source">Passenger-empty mileage includes pickup and pre-acceptance driving. Some of that mileage is necessary for service.</p>',tag('obs','Observed CPUC'))+'</div>'+
    '<div class="split">'+panel('Operational history','Empty-mile share by reporting month', '<div class="chart-wrap"><canvas id="trends" class="chart" aria-label="Historical empty-mile share"></canvas></div><div class="legend"><span><i></i>Monthly empty-mile share</span></div>'+reportSource(d.history.source),tag('obs','Observed CPUC'))+
    panel('IVE 2.0 vs IVE 1.0','Base case · paired independent simulation days',reportEffects+
      '<div class="notice"><strong>More mileage, uncertain economics.</strong> The contribution interval spans a gain and a loss.</div><a href="#idle/strategy">Review paired benchmarks →</a>',badgeSimulation)+'</div>'+
    panel('Explore the research','Measure the problem, model fleet behavior, and test opportunities for idle capacity.',
      '<div class="row">'+link('#data','Explore historical operations')+link('#simulation','Run a fleet simulation')+link('#idle','Study idle value')+'</div>');
  historyPlot('trends',d.history.series,'empty_share');
  try{const geography=await api('/geography/zones');if(body.isConnected){
    const map=geographicMap(el('overview-map'),geography.zones,{compact:true});
    disposers.push(()=>map.dispose());
  }}catch(error){if(body.isConnected)problem(el('overview-map').parentElement,error)}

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
    evidence.innerHTML=table(['Period','Completed','Fleet mi','Occupied mi','Empty mi','Empty share','Empty mi/trip'],latest.series.map(r=>[r.period,num(r.completed_trips),num(r.total_miles,1),num(r.occupied_miles,1),num(r.empty_miles,1),pct(r.empty_share,2),num(r.empty_per_trip,2)]),'tall')+reportSource(latest.source)+
      '<div class="section-gap">'+panel('Reporting coverage','Reported tract rows by month and county. This does not establish where Waymo accepted trips.',
      '<div id="coverage-map"></div>'+link(latest.county_reference.source,'Census TIGERweb county reference')+
      table(['Month','County','County FIPS','Reported tracts'],latest.coverage_rows.map(r=>[r.month,r.county_name||'Unmapped',r.county_fips,num(r.reported_tracts)]),'tall')+
      '<div class="row section-gap">'+link('#library/data','Data dictionary')+link('/api/v1/provenance','Source manifest')+'</div>',tag('proxy','Reporting footprint'))+'</div>';
    historyPlot('history-chart',latest.series,m);
    coverageMap(el('coverage-map'),latest.county_reference.counties,latest.coverage_rows);
    const cumulative=latest.series.map((r,i)=>{
      const window=latest.series.slice(Math.max(0,i-2),i+1);
      return {...r,change:i?100*(r.empty_miles/latest.series[i-1].empty_miles-1):null,
        rolling_share:window.length===3?window.reduce((sum,d)=>sum+d.empty_miles,0)/window.reduce((sum,d)=>sum+d.total_miles,0):null};
    });
    evidence.insertAdjacentHTML('beforeend',panel('Period movement','Previous-period growth and trailing three-period mileage-weighted empty share.',
      table(['Period','Absolute empty mileage','Empty mileage growth','Empty share','Trailing empty share'],cumulative.map(r=>[
        r.period,num(r.empty_miles,2),r.change==null||!Number.isFinite(r.change)?'—':signed(r.change,2)+'%',pct(r.empty_share,2),pct(r.rolling_share,2)]),'tall')));

    const first=latest.series[0],last=latest.series.at(-1);
    const facts='From '+first.period+' to '+last.period+', recorded empty mileage changed '+signed(last.empty_miles-first.empty_miles,0)+' miles and empty share changed '+signed(100*(last.empty_share-first.empty_share),2)+' percentage points.';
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
async function benchmarkPage(body,mode){
  const integrated=mode==='protection'||mode==='strategy';
  const formatter=(m,v)=>m==='served_rate'?signed(v*100,2)+' pp':m==='contribution'?money(v,2):signed(v,2);
  body.innerHTML=panel('Comparison controls','Baseline and intervals are defined in the frozen experiment outputs.',
    '<div class="toolbar"><label>Published research<select id="bench-phase">'+opt('45','Phase 4.5 · Idle value','45')+opt('3','Phase 3 · Repositioning','45')+'</select></label><label>Condition<select id="bench-case"></select></label><label>Paired metric<select id="bench-metric">'+Object.entries(metricLabels).map(([k,v])=>opt(k,v,'total_miles')).join('')+'</select></label></div>',badgeSimulation)+
    '<div id="bench-output" class="section-gap"></div>';
  if(integrated)body.classList.add('integrated-benchmark',mode);
  let d;
  function paint(){
    const c=el('bench-case').value,m=el('bench-metric').value,target=el('bench-output');
    const group=d.summary.filter(r=>r.case===c);
    const risks=d.risk.filter(r=>r.case===c&&r.completion_tolerance_pp===1);
    const comparisons=d.effects.filter(r=>r.case===c&&r.metric===m);
    const selected=el('bench-policy')?.value;
    target.innerHTML='<div class="study-grid benchmark-figures">'+panel('Fleet Efficiency Trade-off','Lower total fleet miles and higher completion define this two-objective frontier.',
      '<label>Selected policy<select id="bench-policy">'+group.map(r=>opt(r.policy,d.policies[r.policy]||r.policy,selected||'ive2')).join('')+'</select></label><div id="bench-trade"></div>')+
      panel('Passenger Protection Comparison','Breach: completion loss >1 pp or mean pickup-or-timeout increase >30 s versus Stay and Wait · nominal 95% intervals',
      '<div id="bench-risk"></div><p class="source">A zero observed breach rate is not proof of zero risk. The reference is zero by construction.</p>')+'</div>'+
      '<div class="benchmark-contrasts">'+panel('Paired confidence intervals','Per-row reference · nominal 95% paired interval · zero is the no-change line',
      '<label>Reference<select id="bench-reference"><option value="">All published comparators</option>'+[...new Set(comparisons.map(r=>r.reference))].map(k=>opt(k,d.policies[k]||k,'')).join('')+'</select></label>'+
      '<label><input type="checkbox" id="bench-ablation"> Ablations only</label><div id="bench-forest"></div>'+button('bench-export','Export selected benchmark evidence'))+'</div>'+
      (integrated?'<details class="research-details"><summary>Detailed comparison tables</summary>':'')+
      panel('Absolute policy outcomes','Mean across comparable simulation days. Pareto labels use the source phase’s objectives.',
      table(['Policy','Completion','Fleet mi','Fully empty mi','Served wait P95','Packages','Modeled USD','Energy kWh','Pareto'],group.map(r=>[d.policies[r.policy]||r.policy,pct(r.served_rate,2),num(r.total_miles,1),num(r.completely_empty_miles??r.empty_miles,1),num(r.wait_p95_served_s,1),num(r.parcels_delivered,2),money(r.contribution),num(r.traction_kwh,1),r.frontier?'On frontier':'—']))+reportSource(d.source))+
      '<div class="section-gap">'+panel('Paired effects · '+(metricLabels[m]||m),'A nominal interval spanning zero does not establish an advantage.',
        comparisons.length?table(['Policy','Reference','Mean difference','95% lower','95% upper','Days'],comparisons.map(r=>[d.policies[r.policy]||r.policy,d.policies[r.reference]||r.reference,formatter(m,r.mean),formatter(m,r.ci95_low),formatter(m,r.ci95_high),r.n]),'tall'):noData('This metric was not paired in the selected publication.'))+'</div>'+
      (risks.length?'<div class="section-gap">'+panel('Passenger protection','Daily breaches of completion or all-request resolution tolerance',
        table(['Policy','Violations','Rate','95% lower','95% upper'],risks.map(r=>[d.policies[r.policy]||r.policy,r.violations+' / '+r.n,pct(r.rate),pct(r.ci95_low),pct(r.ci95_high)])))+'</div>':'')+(integrated?'</details>':'');
    function trade(){
      const policy=el('bench-policy').value;
      const points=group.filter(r=>Number.isFinite(r.total_miles)&&Number.isFinite(r.served_rate))
        .map(r=>({x:r.total_miles,y:r.served_rate,label:d.policies[r.policy]||r.policy,id:r.policy,highlight:r.policy.startsWith('ive'),selected:r.policy===policy}));
      xyPlot(el('bench-trade'),points,{xLabel:'Fleet miles/day',yLabel:'Passenger completion',xFormat:(v,exact)=>num(v,exact?2:0),yFormat:(v,exact)=>pct(v,exact?3:1),
        series:[{kind:'frontier',points:frontier(points)}],onSelect:p=>{el('bench-policy').value=p.id;trade()}});
    }
    function forest(){
      const reference=el('bench-reference').value, ablation=el('bench-ablation').checked;
      const rows=comparisons.filter(r=>(!reference||r.reference===reference)&&(!ablation||r.policy.startsWith('no_')));
      intervalPlot(el('bench-forest'),rows.map(r=>({label:(d.policies[r.policy]||r.policy)+' / '+(d.policies[r.reference]||r.reference),
        low:r.ci95_low,high:r.ci95_high,value:r.mean,extra:r.n+' paired days'})),{format:v=>formatter(m,v)});
    }
    el('bench-policy').onchange=trade;
    el('bench-reference').onchange=forest;
    el('bench-ablation').onchange=forest;
    el('bench-export').onclick=()=>saveJSON('ghostmiles-benchmark.json',{phase:d.phase,condition:c,metric:m,source:d.source,
      absolute:group,violation_threshold:{completion_loss_pp:1,mean_resolution_increase_seconds:30},risk:risks,
      paired:comparisons.filter(r=>(!el('bench-reference').value||r.reference===el('bench-reference').value)&&
        (!el('bench-ablation').checked||r.policy.startsWith('no_')))});
    if(mode==='protection'){
      const rates=group.filter(r=>Number.isFinite(r.served_rate));
      target.insertAdjacentHTML('afterbegin',panel('Passenger completion','Mean completion across comparable simulated days.',table(['Policy','Completion'],rates.map(r=>[d.policies[r.policy]||r.policy,pct(r.served_rate,2)]))));
    }
    trade();forest();
    intervalPlot(el('bench-risk'),risks.slice().sort((a,b)=>a.rate-b.rate).map(r=>({label:d.policies[r.policy]||r.policy,
      value:r.rate,low:r.ci95_low,high:r.ci95_high,extra:r.violations+'/'+r.n,emphasis:r.policy.startsWith('ive')})),{risk:true,format:v=>pct(v,1)});
  }
  async function load(){
    const phase=el('bench-phase').value;loading(el('bench-output'));
    try{const incoming=await api('/benchmark?phase='+phase);
      if(!body.isConnected||el('bench-phase').value!==phase)return;
      d=incoming;
      const all=[...new Set(d.summary.map(r=>r.case))];
      el('bench-case').innerHTML=selectedOptions(all,d.phase==='45'?'base':'medium');
      const metrics=new Set(d.effects.map(row=>row.metric));
      el('bench-metric').innerHTML=[...metrics].map(k=>opt(k,metricLabels[k]||nice(k),d.phase==='45'?'total_miles':'empty_miles')).join('');
      paint();
    }catch(e){problem(el('bench-output'),e)}
  }
  el('bench-phase').onchange=load;el('bench-case').onchange=paint;el('bench-metric').onchange=paint;await load();
}

async function simulation(body){
  const names=['vehicles','passenger_scale','delivery_scale','battery_kwh','chargers','mile_cost','hours','seed'];
  body.innerHTML='<div class="study-grid reverse">'+panel('Simulation configuration','Run a real local simulation with pinned model settings.',
    '<form id="sim-form"><div class="form-grid">'+field('Operational policy','policy',select(Object.entries(policyLabels).filter(([k])=>k!=='reposition').map(([k,v])=>opt(k,v,'stay')).join('')))+
    field('Fleet size','vehicles',numberInput(12,6,24))+field('Passenger demand multiplier','passenger_scale',numberInput(1,.4,1.8,.1))+
    field('Parcel demand multiplier','delivery_scale',numberInput(1,0,1.8,.1))+'<p id="sim-policy-description" class="source"></p><details class="section-gap"><summary>Advanced settings</summary>'+field('Operating condition','case',select(selectedOptions(cases,'base')))+field('Battery capacity (kWh)','battery_kwh',numberInput(65,45,85))+
    field('Depot charging plugs','chargers',numberInput(2,1,5))+field('Non-energy cost (USD/mi)','mile_cost',numberInput(.38,.10,1.5,.01))+
    field('Demand horizon (hours)','hours',select([6,12,24].map(v=>opt(String(v),v+' hours','24')).join('')))+
    field('Random seed','seed',numberInput(65000,65000,99999))+'</details></div><button class="button primary" id="launch-sim" type="submit">Run simulation</button></form>',badgeSimulation)+
    '<div><div id="sim-job"></div><div id="sim-output">'+
    panel('West LA playback','Start a simulation to inspect its movement and state events.',geoMarkup('preview-map','West Los Angeles streets before simulation'),tag('proxy','Study zones on TIGER/Line'))+'</div></div></div>';
  let previewMap;
  api('/geography/zones').then(data=>{const preview=el('preview-map');if(preview&&body.isConnected){
    previewMap=geographicMap(preview,data.zones);
    disposers.push(()=>previewMap.dispose());
  }}).catch(error=>{const preview=el('preview-map');if(preview&&body.isConnected)problem(preview,error)});
  const form=el('sim-form'), job=el('sim-job'), out=el('sim-output'), start=el('launch-sim');
  const descriptions={
    stay:'Idle vehicles wait for passenger requests.',cruise:'Idle vehicles relocate without a demand forecast.',
    demand:'Idle vehicles move toward predicted demand.',balance:'Balances predicted demand against available vehicles.',
    flow:'Optimizes repositioning using a minimum-cost flow model.',greedy:'Accepts feasible parcel opportunities greedily.',
    offpeak:'Offers parcel capacity during fixed off-peak periods.',dedicated:'Reserves a separate group of vehicles for parcels.',
    opportunity:'Evaluates parcel work using passenger opportunity cost.',
    ive1:'Scores parcel opportunities and preserves a passenger reserve.',
    ive2:'Evaluates waiting, repositioning, charging, and parcel actions under risk limits.',
  };
  const describe=()=>{el('sim-policy-description').textContent=descriptions[form.elements.policy.value]||''};
  form.elements.policy.onchange=describe;
  describe();
  form.onsubmit=async(e)=>{
    e.preventDefault();start.disabled=true;
    try{
      const row=await api('/playback',readForm(form,names));
      await watchJob(row.id,job,async found=>{
        start.disabled=false;
        if(found.status!=='completed')return problem(job,found.report?.error||nice(found.status));
        const r=await api('/receipts/'+found.report.receipt);
        if(!out.isConnected)return;
        previewMap?.dispose();
        out.disposePlayback?.();
        playback(out,r.output,row.id);
      },{compact:true});
    }catch(error){start.disabled=false;problem(job,error)}
  };
}
function clock(time){const s=Math.floor(time);return [Math.floor(s/3600),Math.floor(s/60)%60,s%60].map(x=>String(x).padStart(2,'0')).join(':')}
function playback(target,result,jobId){
  const m=result.metrics;
  target.innerHTML='<div class="metrics">'+stat('Passenger completions',num(m.completed_trips),num(m.requests)+' requests')+
    stat('Fleet miles',num(m.total_miles,1),'Actual simulated legs')+stat('Packages delivered',num(m.parcels_delivered),num(m.parcels_offered)+' offers')+
    stat('Traction energy',num(m.traction_kwh,1)+' kWh','Simulated battery consumption')+'</div>'+
    panel('West LA playback',result.input.policy+' · seed '+result.input.seed+' · Simulated zone-to-zone interpolation over actual streets. Dashed connections do not represent driven routes.',
      geoMarkup('fleet-map','West Los Angeles streets with simulated vehicle movements')+
      '<div class="timeline">'+button('play-toggle','Play',true)+'<label>Simulation time<input id="scrub" aria-label="Simulation time" type="range" min="0" max="'+result.end+'" value="0"></label><output id="sim-clock" class="mono">00:00:00</output></div>'+
      '<div class="toolbar section-gap"><label>Playback speed<select id="speed">'+[60,300,900].map(x=>opt(String(x),x+'×','300')).join('')+'</select></label><label>Vehicle<select id="vehicle">'+result.initial.map(v=>opt(String(v.id),'Vehicle '+v.id,'0')).join('')+'</select></label>'+
      button('reset-time','Reset')+button('step-time','Step 60 s')+'<label><input type="checkbox" id="follow-vehicle"> Follow selected vehicle</label>'+
      link('/api/v1/jobs/'+jobId+'/report.json','Manifest')+'</div>'+
      '<div class="legend"><span><i></i>Idle</span><span><i class="blue"></i>Passenger service</span><span><i class="amber"></i>Parcel activity</span><span><i class="violet"></i>To charger</span><span><i class="neutral"></i>Parking / repositioning</span></div><div id="vehicle-state" class="notice" aria-live="polite"></div>',tag('proxy','Zone geometry'))+
    '<div class="section-gap">'+panel('Vehicle event inspection','Verified state transitions for the selected vehicle','<div id="vehicle-events"></div>')+'</div>';
  const range=el('scrub'),display=el('sim-clock'),vehicle=el('vehicle'),note=el('vehicle-state');
  const purposeColor={pickup:'passenger',passenger:'passenger',parcel_pickup:'delivery',
    cargo:'delivery',cargo_return:'delivery',charger:'charging',parking:'reposition',reposition:'reposition'};
  const stationaryColor={pickup_service:'passenger',dropoff_service:'passenger',occupied:'passenger',
    parcel_loading:'delivery',parcel_unloading:'delivery',return_handoff:'delivery',parcel_done:'delivery',
    charger_queue:'charging',charging:'charging'};
  let t=0,playing=false,timer=0,last=0,lastLabel='',lastFollow=0;
  const legs=byKey(result.legs,x=>x.vehicle),trans=byKey(result.transitions,x=>x[1]);
  const zoneFor=Object.fromEntries(result.zones.map(z=>[z.id,z]));
  function location(v){
    const ls=legs[v.id]||[];let prior;
    for(const leg of ls){
      if(t>=leg.depart&&t<leg.arrive)return {leg,a:leg.origin,b:leg.destination,f:(t-leg.depart)/(leg.arrive-leg.depart)};
      if(leg.arrive<=t)prior=leg;else break;
    }
    return {a:prior?.destination||v.zone};
  }
  const stateAt=v=>((trans[v.id]||[]).findLast(row=>row[0]<=t)?.[3]||'parked');
  const view=geographicMap(el('fleet-map'),result.zones);
  const {L,map,simulation:layer}=view;
  const vehicles=result.initial.map((v,index)=>{
    const yaw=index*2.39996,offset=[Math.round(11*Math.cos(yaw)),Math.round(11*Math.sin(yaw))];
    const marker=L.marker(position(zoneFor[v.zone]),{title:'Vehicle '+v.id,alt:'Vehicle '+v.id,keyboard:true,zIndexOffset:200,icon:L.divIcon({className:'geo-vehicle idle'})}).addTo(layer);
    marker.bindTooltip('Vehicle '+v.id,{direction:'top',className:'geo-popup'});
    marker.on('click',()=>{vehicle.value=String(v.id);states()});
    return {v,marker,offset,style:null};
  });
  const active=L.polyline([],{color:'#75cfff',dashArray:'6 6',weight:2,interactive:false}).addTo(layer);
  const destination=L.circleMarker(position(result.zones[0]),{radius:0,color:'#75cfff',fill:false,weight:2}).addTo(layer);
  destination.bindTooltip('Active leg destination',{className:'geo-popup'});
  const events=L.layerGroup().addTo(layer);
  let eventKey='';
  function moveVehicles(selected){
    for(const row of vehicles){
      const {v,marker,offset}=row,loc=location(v),a=position(zoneFor[loc.a]);
      const b=loc.leg?position(zoneFor[loc.b]):a;
      const point=loc.leg?a.map((n,i)=>n+(b[i]-n)*loc.f):a;
      const state=stateAt(v);
      const kind=loc.leg?purposeColor[loc.leg.purpose]:stationaryColor[state]||'idle';
      const chosen=v.id===selected,style=kind+' '+chosen+' '+Boolean(loc.leg);
      if(style!==row.style){
        const shift=loc.leg?[0,0]:offset;
        marker.setIcon(L.divIcon({className:'geo-vehicle '+kind+(chosen?' selected':''),html:'<span aria-hidden="true"></span>',
          iconSize:[18,18],iconAnchor:[9-shift[0],9-shift[1]]}));
        row.style=style;
      }
      marker.setLatLng(point);
      if(!chosen)continue;
      if(loc.leg){
        active.setLatLngs([a,b]);destination.setLatLng(b).setRadius(8);
      }else{
        active.setLatLngs([]);destination.setRadius(0);
      }
      if(el('follow-vehicle').checked&&performance.now()-lastFollow>120){
        lastFollow=performance.now();map.panInside(point,{padding:[65,65],animate:false});
      }
    }
    const recent=(legs[selected]||[]).flatMap(leg=>{
      if(leg.purpose==='passenger')return [
        [leg.depart,leg.origin,'Passenger pickup','passenger'],[leg.arrive,leg.destination,'Passenger drop-off arrival','passenger']];
      if(leg.purpose==='cargo')return [
        [leg.depart,leg.origin,'Parcel collected','delivery'],[leg.arrive,leg.destination,'Parcel destination arrival','delivery']];
      return [];
    }).filter(([time])=>time<=t&&time+720>=t);
    const key=JSON.stringify([selected,recent]);
    if(key!==eventKey){
      eventKey=key;events.clearLayers();
      for(const [time,zone,label,kind] of recent){
        L.circleMarker(position(zoneFor[zone]),{radius:6,color:kind==='passenger'?'#7cc8fb':'#f0b060',weight:2,fill:false})
          .bindTooltip(label+' · '+clock(time),{className:'geo-popup'}).addTo(events);
      }
    }
  }
  function show(){
    range.value=String(Math.floor(t));display.textContent=clock(t);moveVehicles(Number(vehicle.value));
    const id=Number(vehicle.value),states=trans[id]||[],v=result.initial.find(v=>v.id===id),pos=location(v),s=states.filter(r=>r[0]<=t).at(-1)?.[3]||'parked';
    const spent=(legs[id]||[]).filter(leg=>leg.arrive<=t).reduce((sum,leg)=>sum+leg.energy_kwh,0);
    const label='Vehicle '+id+' · '+nice(s)+' · Initial battery '+num(v.soc_kwh,1)+' kWh · Completed-leg traction '+num(spent,2)+' kWh · '+(pos.leg?(zoneFor[pos.a].name+' → '+zoneFor[pos.b].name):zoneFor[pos.a].name);
    if(label!==lastLabel){note.textContent=label;lastLabel=label}
  }
  function frame(now){
    if(!playing||!target.isConnected)return;
    if(last)t=Math.min(result.end,t+(now-last)/1000*Number(el('speed').value));
    last=now;show();
    if(t>=result.end){playing=false;el('play-toggle').textContent='Play';return}
    timer=requestAnimationFrame(frame);
  }
  el('play-toggle').onclick=()=>{if(t>=result.end)t=0;playing=!playing;last=0;el('play-toggle').textContent=playing?'Pause':'Play';if(playing)timer=requestAnimationFrame(frame);else cancelAnimationFrame(timer)};
  range.oninput=()=>{t=Number(range.value);show()};
  el('step-time').onclick=()=>{t=Math.min(t+60,result.end);show()};
  el('reset-time').onclick=()=>{playing=false;cancelAnimationFrame(timer);el('play-toggle').textContent='Play';t=0;show()};
  function states(){el('vehicle-events').innerHTML=table(['Time','Previous','Next'],(trans[vehicle.value]||[]).map(r=>[clock(r[0]),nice(r[2]),nice(r[3])]),'tall');show()}
  vehicle.onchange=states;states();
  target.disposePlayback=()=>{playing=false;cancelAnimationFrame(timer);view.dispose()};
  disposers.push(target.disposePlayback);
}
async function idleLab(body,initial){
  const sections={opportunity:'Opportunity Map',economics:'Economic Analysis',protection:'Passenger Protection',strategy:'Strategy Comparison'};
  const mode=Object.hasOwn(sections,initial)?initial:'opportunity';
  body.innerHTML='<nav class="section-tabs" aria-label="Idle Value Lab sections">'+Object.entries(sections).map(([id,label])=>
    '<a class="button" href="#idle/'+id+'"'+(mode===id?' aria-current="page"':'')+'>'+label+'</a>').join('')+'</nav>'+
    '<div id="idle-workspace"></div>';
  const workspace=el('idle-workspace');
  if(mode==='protection'||mode==='strategy')return benchmarkPage(workspace,mode);
  const d=await api('/idle');if(!workspace.isConnected)return;
  workspace.classList.add('idle-workspace',mode);
  workspace.innerHTML='<div class="split">'+panel('Idle Value Map','Published opportunity quotes grouped by merchant zone and offer window.',
    '<div class="toolbar"><label>Policy study<select id="idle-version">'+opt('v1','IVE 1.0','v2')+opt('v2','IVE 2.0','v2')+'</select></label><label>Window start<select id="idle-hour"></select></label>'+
    '<label>Zone<select id="idle-zone"></select></label><label>Map layer<select id="idle-layer"><option value="mean_value">Economic opportunity</option><option value="mean_risk">Shortage risk</option><option value="survival">Idle survival</option><option value="support">Feasible support</option></select></label>'+'</div>'+geoMarkup('idle-map','West Los Angeles streets with Idle Value research overlays')+'<p id="idle-legend" class="source"></p>'+reportSource('Research zone centers · frozen simulation estimates'),tag('proxy','Proxy geography'))+
    panel('Opportunity detail','Conditional quote metrics, not merchant demand or policy deployment evidence.',
    '<div id="idle-detail"></div><div class="notice">Values are modeled USD. An estimate may be unobserved, infeasible or selected from only a few synthetic days.</div>',badgeSimulation)+'</div>'+
    '<div class="split equal">'+panel('Revenue & distance sensitivity','Fixed-policy outside-carrier substitution assumptions.',
      '<div class="toolbar"><label>Outside miles/order<input type="range" id="outside-mi" value="5"></label><label>Outside fee/order<input type="range" id="outside-fee" value="10"></label></div><div id="outside-detail" class="section-gap"></div><div id="outside-distance"></div><div id="outside-economics"></div>')+
    '<details class="research-details"><summary>Inspect decision trace</summary>'+panel('Decision trace','Frozen Phase 4.5 IVE 2.0 trace. Scores and risk are forecasts at that decision.',
      '<label>Decision tick<select id="decision-select"></select></label><label>Action family<select id="decision-family"><option value="">All recorded actions</option></select></label>'+
      '<label>Vehicle or reason search<input type="search" id="decision-query"></label><div id="decision-body" class="section-gap"></div>')+'</details></div>';
  let current=[];
  const layer=el('idle-layer');
  const measure=row=>layer.value==='survival'?row?.mean_idle_survival??row?.mean_survival:
    layer.value==='support'?row?.feasible_ticks??row?.quoted:row?.[layer.value];
  let view;
  if(mode==='opportunity'){
    view=geographicMap(el('idle-map'),d.zones,{inspect:zone=>{el('idle-zone').value=zone.id;details()}});
    disposers.push(()=>view.dispose());
  }
  function details(){
    const hour=Number(el('idle-hour').value);
    current=d[el('idle-version').value].filter(r=>r.hour_block===hour);
    const z=current.find(r=>r.merchant_zone===el('idle-zone').value);
    el('idle-detail').innerHTML=z?table(['Metric','Value'],[
      ['Mean offer value',money(z.mean_value,2)],['Modeled shortage risk',pct(z.mean_risk,1)],['Idle survival',pct(z.mean_idle_survival??z.mean_survival,1)],
      ['Value interval',z.value_ci95_low==null?'—':money(z.value_ci95_low,2)+' to '+money(z.value_ci95_high,2)],
      ['Feasible support',num(z.feasible_ticks??z.quoted)],['Quote break-even',money(z.mean_break_even,2)],['Screening outcome',nice(z.screening_label??z.action)]])
      :noData('No published observation for this zone and window.');
    el('idle-legend').textContent=layer.selectedOptions[0].text+' · marker size tracks magnitude · hollow = unavailable · amber = '+(layer.value==='mean_risk'?'modeled shortage risk':'negative estimate');
    const value=z?.mean_value, low=z?.value_ci95_low, high=z?.value_ci95_high;
    if([value,low,high].every(Number.isFinite)){
      const interval=document.createElement('div');el('idle-detail').prepend(interval);
      intervalPlot(interval,[{label:'Mean value · 95% interval',value,low,high}],{format:v=>money(v,2)});
    }
    const magnitude=Math.max(1,...current.map(row=>Math.abs(measure(row)||0)));
    view?.showZones(zone=>{
      const value=measure(current.find(row=>row.merchant_zone===zone.id));
      const available=Number.isFinite(value);
      const format=layer.value==='mean_value'?money(value,2):layer.value==='support'?num(value):pct(value,1);
      return {available,radius:available?7+8*Math.abs(value)/magnitude:5,
        color:layer.value==='mean_risk'||value<0?'var(--geo-risk)':'var(--geo-zone)',
        text:zone.name+' · '+(available?format:'No published estimate')};
    },el('idle-zone').value);
  }
  function hours(){
    const series=d[el('idle-version').value];
    el('idle-hour').innerHTML=[...new Set(series.map(x=>x.hour_block))].sort((a,b)=>a-b).map(h=>opt(String(h),String(h).padStart(2,'0')+':00 – '+String(h+4).padStart(2,'0')+':00','8')).join('');
    details();
  }
  el('idle-zone').innerHTML=d.zones.map(z=>opt(z.id,z.name,'village')).join('');
  el('idle-hour').onchange=details;el('idle-zone').onchange=details;el('idle-version').onchange=hours;layer.onchange=details;hours();
  const sensitivity=d.outside.filter(r=>r.case==='base');
  function sensitivityView(){
    const distances=Array.from(new Map(sensitivity.map(r=>[r.assumed_miles_per_outside_order,r])).values());
    const fees=Array.from(new Map(sensitivity.map(r=>[r.assumed_fee,r])).values());
    if(!distances.length||!fees.length)return;
    const base=distances[0];
    const plots=[
      ['outside-mi','outside-distance',distances,'assumed_miles_per_outside_order','mean_system_delta_miles','Outside miles per order','System change · mi/day',base.break_even_miles_per_displaced_order],
      ['outside-fee','outside-economics',fees,'assumed_fee','mean_delta_contribution','Outside fee · USD/order','Contribution change · USD/day',base.break_even_external_fee],
    ];
    const predictions=[];
    for(const [input,target,rows,key,metric,xLabel,yLabel,threshold] of plots){
      const control=el(input);
      const points=rows.map(row=>({x:row[key],y:row[metric],label:'Published assumption'})).sort((a,b)=>a.x-b.x);
      const lo=points[0],hi=points.at(-1);
      control.min=lo.x;control.max=hi.x;control.step=.05;
      const x=Number(control.value);
      const y=hi.x===lo.x?lo.y:lo.y+(hi.y-lo.y)*(x-lo.x)/(hi.x-lo.x);
      predictions.push(y);
      xyPlot(el(target),[{x,y,label:'Selected',selected:true}],{xLabel,yLabel,xFormat:v=>num(v,2),yFormat:v=>num(v,2),
        series:[{kind:'frontier',points}],zero:true,guides:[threshold]});
    }
    const miles=Number(el('outside-mi').value),fee=Number(el('outside-fee').value);
    el('outside-detail').innerHTML='<div class="research-grid">'+stat('Outside miles/order',num(miles,2),'Break-even '+num(base.break_even_miles_per_displaced_order,2)+' mi/order')+
      stat('Outside USD/order',money(fee,2),'Break-even '+money(base.break_even_external_fee,2)+'/order')+
      stat('Modeled mileage change',signed(predictions[0],2)+' mi/day','Including displaced outside-carrier miles')+
      stat('Modeled contribution change',money(predictions[1],2)+'/day','Under the selected outside-carrier fee')+
      '</div><p class="source">Means are affine in the outside-carrier assumption for fixed Phase 4.5 policy decisions. Reference: Stay and Wait. No optimization is rerun.</p>';
  }
  if(mode==='economics'){
    el('outside-mi').oninput=sensitivityView;el('outside-fee').oninput=sensitivityView;sensitivityView();
    return;
  }
  const all=await api('/decisions');if(!body.isConnected)return;
  const first=all.find(x=>x.selected==='delivery')??all[0];
  el('decision-select').innerHTML=all.map(x=>opt(String(x.index),clock(x.time)+' · '+nice(x.selected),String(first.index))).join('');
  let activeTick, traceRequest=0;
  function traceDetails(){
    const tick=activeTick;
    if(!tick)return;
    const target=el('decision-body'),family=el('decision-family').value,q=el('decision-query').value.trim().toLowerCase();
    const actions=tick.actions.filter(r=>(!family||r.action.kind===family)&&
      (r.action.vehicle+' '+r.rationale+' '+(r.action.destination||'')).toLowerCase().includes(q));
    target.innerHTML='<p class="grid-note">'+esc('Selected '+nice(tick.selected)+' · '+tick.reason)+'</p>'+
      (actions.length?table(['Action','Vehicle','Destination','Physical','Admissible','Gross USD','Direct cost USD','Positioning USD','Future delivery USD','Opportunity cost USD','Net USD','Risk','Idle survival','Decision rationale'],
        actions.map(r=>[nice(r.action.kind),r.action.vehicle??'—',r.action.destination??'—',r.action.physical?'Yes':'No',r.passes?'Yes':'No',money(r.action.gross,2),
          money(r.action.direct_cost,2),money(r.positioning,2),money(r.future_delivery,2),money(r.opportunity,2),money(r.value,2),pct(r.risk),pct(r.action.idle_probability),r.rationale]),'tall'):
        noData('No recorded action matches this selection.'));
  }
  async function getDecision(){
    const target=el('decision-body'), request=++traceRequest;
    loading(target);activeTick=null;
    try{
      const tick=await api('/decisions/'+el('decision-select').value);
      if(!target.isConnected||request!==traceRequest)return;
      activeTick=tick;
      el('decision-family').innerHTML='<option value="">All recorded actions</option>'+[...new Set(tick.actions.map(r=>r.action.kind))].map(v=>opt(v,nice(v),'')).join('');
      traceDetails();
    }catch(e){if(target.isConnected&&request===traceRequest)problem(target,e)}
  }
  el('decision-family').onchange=traceDetails;el('decision-query').oninput=traceDetails;
  el('decision-select').onchange=getDecision;await getDecision();
}
async function researchAgent(body){
  body.innerHTML='<div class="study-grid reverse"><div>'+panel('Research question','Offline rules interpret a bounded vocabulary. Review the proposed study before running it.',
    '<form id="agent-form"><label>Question<textarea name="question" id="agent-question" maxlength="750" required placeholder="Compare IVE 1 and IVE 2 under a demand shock"></textarea></label>'+
    '<div class="toolbar section-gap"><button class="button primary" type="submit">Review plan</button>'+button('example-question','Use example')+'</div></form>',tag('sim','Offline rules v1'))+
    '<div id="agent-plan" class="section-gap"></div></div><div>'+panel('Research workspace','Draft → Plan review → Execution → Report',
      '<div class="row" aria-label="Research views">'+button('show-execution','Execution and evidence')+button('show-report','Research report')+'</div>'+
      '<div id="agent-job" class="section-gap">'+noData('Review and approve a plan to start a real research job.')+'</div><div id="agent-output" class="section-gap"></div>')+'</div></div>';
  el('example-question').onclick=()=>el('agent-question').value='Compare IVE 1 and IVE 2 under a demand shock';
  function stage(report){
    el('agent-job').hidden=report;el('agent-output').hidden=!report;
    el('show-execution').setAttribute('aria-pressed',String(!report));
    el('show-report').setAttribute('aria-pressed',String(report));
  }
  el('show-execution').onclick=()=>stage(false);
  el('show-report').onclick=()=>stage(true);
  stage(false);
  const form=el('agent-form'),target=el('agent-plan');
  form.onsubmit=async e=>{
    e.preventDefault();const payload=readForm(form);loading(target,'Preparing the study plan…');
    try{
      const p=await api('/plan',payload);
      target.innerHTML=panel('Proposed research plan',p.objective,table(['Plan field','Value'],[
        ['Intent',p.intent],['Policies',p.policies.join(', ')||'Filed data'],['Conditions',p.cases.join(', ')||'Reporting period'],
        ['Primary days',p.seeds.length],['Seeds',p.seeds.join(', ')||'Not applicable'],['Metrics',p.metrics.join(', ')],
        ['Evidence inputs',p.required_data.join(', ')],['Checks',p.validation.join(', ')],['Maximum policy-days',p.max_runs],['Stopping rule',p.stopping_rule]])+
        '<div class="notice">'+esc(p.assumptions.join(' '))+'</div>'+button('confirm-agent','Run approved plan',true),tag('sim','Plan · not yet executed'));
      el('confirm-agent').onclick=async()=>{
        el('confirm-agent').disabled=true;
        try{
          const run=await api('/agent',payload);
          stage(false);
          await watchJob(run.id,el('agent-job'),async job=>{await reportView(el('agent-output'),job);stage(true)});
          const activity=el('agent-job').querySelector('#job-activity');
          activity?.click();
        }catch(error){problem(el('agent-output'),error);el('confirm-agent').disabled=false}
      };
    }catch(error){problem(target,error)}
  };
}
async function reportView(target,job){
  const r=job.report;
  if(!r)return;
  if(r.kind&&job.status==='completed'){
    const receipt=await api('/receipts/'+r.receipt);
    if(r.kind==='playback'){playback(target,receipt.output,job.id);return}
    experimentResult(target,receipt,job.id);return;
  }
  if(!r.claims){
    problem(target,r.error||nice(job.status));return;
  }
  target.innerHTML=panel('Research report',r.decision,
    '<div class="toolbar">'+link('/api/v1/jobs/'+job.id+'/report.md','Download Markdown')+link('/api/v1/jobs/'+job.id+'/report.json','Download JSON')+'</div>'+
    (!r.claims.length?'<div class="notice">'+esc(r.decision)+'</div>':'')+
    '<div id="generated-statement" class="section-gap"></div><div id="evidence-output" class="section-gap"></div>',tag('sim',r.provider));
  const paired=r.claims.filter(c=>c.baseline&&c.interval?.every(Number.isFinite));
  if(paired.length){
    const plot=document.createElement('div'), chooser=document.createElement('select'), figure=document.createElement('div');
    chooser.setAttribute('aria-label','Report interval metric');
    chooser.innerHTML=[...new Set(paired.map(c=>c.metric))].map(k=>opt(k,metricLabels[k]||nice(k),'')).join('');
    plot.append(chooser,figure);target.prepend(plot);
    const show=()=>{
      const rows=paired.filter(c=>c.metric===chooser.value);
      intervalPlot(figure,rows.map(c=>({label:c.policy+' / '+c.baseline,value:c.value,low:c.interval[0],high:c.interval[1],extra:c.scope})),
        {format:v=>rows[0].unit.startsWith('fraction')?signed(v*100,2)+' pp':num(v,2)+' '+rows[0].unit});
    };
    chooser.onchange=show;show();
  }
  el('generated-statement').innerHTML=r.claims.length?table(['Scope','Policy / reference','Metric','Estimate','Interval','Evidence'],r.claims.map(c=>[
    nice(c.scope),c.policy?(c.policy+(c.baseline?' / '+c.baseline:'')):'Filed record',metricLabels[c.metric]||nice(c.metric),
    c.unit.startsWith('fraction')?(c.baseline&&c.statistic.includes('difference')?signed(c.value*100,2)+' pp':pct(c.value,2)):num(c.value,3)+' '+c.unit,
    c.interval?c.interval.map(n=>num(n,4)).join(' to '):'—',c.receipt.slice(0,10)]),'tall'):'';
  el('evidence-output').innerHTML='<h3>Evidence receipts</h3>'+r.evidence.map(e=>'<div class="row section-gap">'+tag(e.source.tool==='historical'?'obs':'sim',e.scope)+
    '<a class="mono" href="/api/v1/receipts/'+esc(e.receipt)+'">'+esc(e.receipt)+'</a></div>').join('')+
    '<h3>Conditional recommendations</h3><ul>'+r.recommendations.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>'+
    '<p class="notice">Research conditions, methodology and source fingerprints are in the downloadable report.</p>';
}
function experimentResult(target,receipt,jobId){
  const a=receipt.output.analysis;
  const keys=['served_rate','total_miles','completely_empty_miles','resolution_mean_s','parcels_delivered','contribution','traction_kwh'];
  const tbody=Object.entries(a.means).map(([p,v])=>[policyLabels[p]||p,...keys.map(k=>metricValue(k,v[k]?.mean)),a.pareto.includes(p)?'On frontier':'—']);
  const contrasts=Object.entries(a.paired_effects).flatMap(([p,obj])=>keys.filter(k=>obj[k]).map(k=>[policyLabels[p]||p,metricLabels[k],
    k==='served_rate'?signed(obj[k].mean*100,2)+' pp':signed(obj[k].mean,2),num(obj[k].ci95_low,4),num(obj[k].ci95_high,4),obj[k].n]));
  target.innerHTML=panel('Experiment results','Paired synthetic days · baseline '+(policyLabels[a.baseline]||a.baseline),
    table(['Policy',...keys.map(k=>metricLabels[k]),'Pareto'],tbody)+reportSource('Evidence '+receipt.id)+
    '<div class="toolbar section-gap">'+link('/api/v1/jobs/'+jobId+'/report.json','Manifest JSON')+
      link('/api/v1/jobs/'+jobId+'/report.md','Download report')+link('/api/v1/receipts/'+receipt.id,'Full evidence')+'</div>',badgeSimulation)+
    '<div class="section-gap">'+panel('Paired effects','Signed means and nominal 95% intervals. Completion bounds are fractions.',
      '<label>Interval metric<select id="experiment-metric">'+keys.map(k=>opt(k,metricLabels[k], 'total_miles')).join('')+'</select></label><div id="experiment-forest"></div><div id="experiment-distribution"></div>'+
      (contrasts.length?table(['Policy','Metric','Difference','95% lower','95% upper','Days'],contrasts,'tall'):noData('At least two paired days are required for intervals.')))+'</div>';
  const cfg=receipt.key.arguments;
  if(cfg)target.insertAdjacentHTML('beforeend',panel('Reproduction configuration','Source and implementation hashes are available in the full evidence receipt.',
    table(['Field','Value'],Object.entries(cfg).map(([k,v])=>[nice(k),Array.isArray(v)?v.join(', '):v]))+
    button('experiment-reproduce','Load configuration in Studio')+button('experiment-export','Export per-day CSV')));
  if(cfg){
    el('experiment-reproduce').onclick=()=>{
      sessionStorage.setItem('ghost-study-config',JSON.stringify(cfg));location.hash='experiments/reproduce';
    };
    el('experiment-export').onclick=()=>exportCSV('ghostmiles-paired-days.csv',receipt.output.rows);
  }
  function forest(){
    const key=el('experiment-metric').value;
    const items=Object.entries(a.paired_effects).filter(([,o])=>o[key]?.ci95_low!=null);
    intervalPlot(el('experiment-forest'),items.map(([name,o])=>({label:policyLabels[name]||name,value:o[key].mean,low:o[key].ci95_low,high:o[key].ci95_high,extra:o[key].n+' paired days'})),
      {format:v=>key==='served_rate'?signed(v*100,2)+' pp':num(v,2)});
    const rows=receipt.output.rows||[];
    const baseline=new Map(rows.filter(r=>r.policy===a.baseline).map(r=>[r.seed,r[key]]));
    const points=rows.filter(r=>r.policy!==a.baseline&&Number.isFinite(r[key])&&Number.isFinite(baseline.get(r.seed)))
      .map(r=>({x:r.seed,y:r[key]-baseline.get(r.seed),label:policyLabels[r.policy]||r.policy}));
    xyPlot(el('experiment-distribution'),points,{xLabel:'Paired seed',yLabel:'Difference · '+metricLabels[key],
      xFormat:v=>num(v,0),yFormat:v=>key==='served_rate'?signed(v*100,2)+' pp':num(v,2),zero:true});
  }
  el('experiment-metric').onchange=forest;forest();
}
async function experiments(body,initial){
  if(!body.isConnected)return;
  body.innerHTML='<div class="split equal">'+panel('Paired experiment','The first selected policy is the comparison baseline. Both policies see identical exogenous cohorts.',
    '<form id="studio-form"><div class="form-grid">'+field('Condition','case',select(selectedOptions(cases,'base')))+
    field('Baseline policy','baseline',select(Object.keys(policyLabels).filter(k=>!['cruise','demand','balance','flow'].includes(k)).map(k=>opt(k,policyLabels[k],'stay')).join('')))+
    field('Alternative policy','alternate',select(Object.keys(policyLabels).filter(k=>!['cruise','demand','balance','flow'].includes(k)).map(k=>opt(k,policyLabels[k],'ive2')).join('')))+
    field('Replications','replications',numberInput(8,1,32))+field('First seed','seed',numberInput(65100,65000,99968))+
    field('Fleet size','vehicles',numberInput(12,6,24))+field('Passenger demand multiplier','passenger_scale',numberInput(1,.4,1.8,.1))+
    field('Parcel demand multiplier','delivery_scale',numberInput(1,.4,1.8,.1))+'</div>'+
    '<p class="grid-note" id="studio-budget">16 policy-days · maximum 96 per experiment</p><button class="button primary" type="submit">Run paired experiment</button></form>',badgeSimulation)+
    panel('Experiment registry','Open a durable job to inspect results, evidence or progress.',
      '<div class="research-controls"><label>Search registry<input id="registry-query" type="search" placeholder="Question or ID"></label>'+
      '<label>Status<select id="registry-status"><option value="">All statuses</option>'+['completed','queued','running','canceled','failed','incomplete'].map(v=>opt(v,nice(v),'')).join('')+'</select></label>'+
      '<label>Order<select id="registry-order"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label></div>'+
      '<div class="scroll-pane" id="registry-results"></div><div class="row">'+button('registry-previous','Previous')+button('registry-next','Next')+'</div>')+'</div><div id="studio-job" class="section-gap"></div><div id="studio-output" class="section-gap"></div>';
  let offset=0, generation=0, searchTimer;
  async function renderRegistry(){
    const request=++generation;
    const target=el('registry-results');
    const q=el('registry-query').value.trim(),status=el('registry-status').value,order=el('registry-order').value;
    try{
      const {jobs,has_next}=await api('/jobs/history?'+new URLSearchParams({q,status,order,offset}));
      if(request!==generation||!target.isConnected)return;
      el('registry-next').disabled=!has_next;el('registry-previous').disabled=offset===0;
      target.innerHTML=jobs.map(j=>'<a class="list-row" href="#job/'+esc(j.id)+'"><span>'+esc(j.question)+'<small class="source">'+
        esc(j.created.slice(0,16).replace('T',' '))+' UTC · '+esc(j.id.slice(0,8))+'</small></span>'+tag('sim',j.status)+'</a>').join('')||
        noData('No records match these filters.');
    }catch(error){if(target.isConnected&&request===generation)problem(target,error)}
  }
  function filter(){offset=0;renderRegistry()}
  el('registry-query').oninput=()=>{clearTimeout(searchTimer);searchTimer=setTimeout(filter,180)};
  el('registry-status').onchange=filter;el('registry-order').onchange=filter;
  el('registry-previous').onclick=()=>{offset=Math.max(0,offset-15);renderRegistry()};
  el('registry-next').onclick=()=>{offset+=15;renderRegistry()};
  disposers.push(()=>clearTimeout(searchTimer));
  renderRegistry();
  const form=el('studio-form');
  form.oninput=()=>el('studio-budget').textContent=(Number(form.elements.replications.value)*2)+' policy-days · maximum 96 per experiment';
  if(initial==='reproduce'){
    const raw=sessionStorage.getItem('ghost-study-config');
    if(raw){
      sessionStorage.removeItem('ghost-study-config');
      const config=JSON.parse(raw),seeds=config.seeds||[];
      if(config.policies?.length===2&&seeds.length&&seeds.every((seed,i)=>seed===seeds[0]+i)){
        const values={...config,baseline:config.policies[0],alternate:config.policies[1],replications:seeds.length,seed:seeds[0]};
        Object.entries(values).forEach(([key,value])=>{if(form.elements[key]&&value!=null)form.elements[key].value=value});
        form.oninput();
      }else problem(el('studio-job'),'This study uses a cohort or policy count outside the paired form. Use the manifest to reproduce it.');
    }
  }
  form.onsubmit=async e=>{
    e.preventDefault();const obj=readForm(form,['replications','seed','vehicles','passenger_scale','delivery_scale']);
    if(obj.baseline===obj.alternate)return problem(el('studio-job'),'Choose distinct policies for paired comparison.');
    try{
      const job=await api('/experiment',{case:obj.case,policies:[obj.baseline,obj.alternate],seeds:Array.from({length:obj.replications},(_,i)=>obj.seed+i),
                                         vehicles:obj.vehicles,passenger_scale:obj.passenger_scale,delivery_scale:obj.delivery_scale});
      await watchJob(job.id,el('studio-job'),async found=>{await reportView(el('studio-output'),found);renderRegistry()});
    }catch(e){problem(el('studio-job'),e)}
  };
}
async function libraryPage(body,initial){
  const docs=await api('/library');if(!body.isConnected)return;
  const category=d=>d.id.startsWith('phase')?'Research findings':d.id.startsWith('ive')?'Idle Value Engine':
    d.id.startsWith('learn')?'Learning guides':d.id.startsWith('audit')||['validation','evaluate','reproduce','webreproduce'].includes(d.id)?'Validation & reproduction':
    ['data','provenance'].includes(d.id)?'Data & provenance':d.id==='agent'?'Agent & web':'Simulation & optimization';
  body.innerHTML='<div class="doc-layout">'+panel('Find a document','Approved research corpus',
    '<label>Search by title<input id="library-search" type="search" placeholder="Try IVE, audit, or learning"></label>'+
    '<label>Category<select id="library-category"><option value="">All categories</option>'+[...new Set(docs.map(category))].map(v=>opt(v,v,'')).join('')+'</select></label>'+
    '<div id="library-list" class="library-list scroll-pane section-gap"></div>')+
    panel('Selected document','Original approved Markdown','<div class="row"><a class="button" id="doc-download">Download Markdown</a><span id="doc-source" class="source"></span></div>'+
      '<article id="library-content" class="report-text"></article>')+
    '<div class="doc-outline">'+panel('On this page','','<div id="doc-outline"></div>')+'</div></div>';
  let chosen=docs.some(d=>d.id===initial)?initial:'phase45';
  async function open(id){
    chosen=id;paint();
    const d=await api('/library/'+id);if(!body.isConnected||chosen!==id)return;
    const docPath=new URL(d.path,'https://docs.invalid/');
    const headings=safeMarkdown(el('library-content'),d.markdown,href=>{
      const resolved=new URL(href,docPath);
      const linked=docs.find(item=>'/'+item.path===resolved.pathname);
      return resolved.origin===docPath.origin&&linked?'#library/'+linked.id:undefined;
    });
    history.replaceState(null,'','#library/'+id);
    const download=el('doc-download');
    if(download.href.startsWith('blob:'))URL.revokeObjectURL(download.href);
    const url=URL.createObjectURL(new Blob([d.markdown],{type:'text/markdown'}));
    download.href=url;download.download=d.path.split('/').at(-1);
    disposers.push(()=>URL.revokeObjectURL(url));
    el('doc-source').textContent=d.path;
    el('doc-outline').replaceChildren(...headings.map(heading=>{
      const jump=document.createElement('button');jump.className='button';jump.textContent=heading.textContent;
      jump.onclick=()=>{heading.tabIndex=-1;heading.focus();heading.scrollIntoView({block:'start'})};
      return jump;
    }));
  }
  function paint(){
    const q=el('library-search').value.toLowerCase();
    const target=el('library-list');
    target.innerHTML=docs.filter(d=>d.title.toLowerCase().includes(q)&&(!el('library-category').value||category(d)===el('library-category').value)).map(d=>'<button type="button" class="button '+(d.id===chosen?'active':'')+'" data-doc="'+esc(d.id)+'">'+esc(d.title)+'</button>').join('')||noData('No document matches this filter.');
    target.querySelectorAll('[data-doc]').forEach(b=>b.onclick=()=>open(b.dataset.doc).catch(e=>problem(el('library-content'),e)));
  }
  el('library-search').oninput=paint;el('library-category').onchange=paint;
  await open(chosen);
}
const pages={
  overview:['Command Center','Investigating autonomous vehicle efficiency, fleet optimization, and passenger-first logistics.',overview,'Research workspace'],
  data:['Data Intelligence','Explore published Waymo driverless deployment filings by reporting period.',historical,'Observed data'],
  simulation:['Fleet Simulation','Run operational scenarios and inspect event-level fleet behavior.',simulation,'Scenario modeling'],
  idle:['Idle Value Lab','Examine the economics and risks of putting idle autonomous capacity to work.',idleLab,'Passenger-first logistics'],
  benchmark:['Strategy Benchmark','Compare mileage, passenger service, energy, and contribution under explicit conditions.',benchmarkPage,'Paired policy evidence'],
  agent:['Research Agent','Run bounded local studies with traceable evidence and documented assumptions.',researchAgent,'Offline research tools'],
  experiments:['Experiment Studio','Configure paired scenarios and retrieve reproducible local experiment records.',experiments,'Research controls'],
  library:['Research Library','Browse the research, methods, assumptions, and audits behind GhostMiles.',libraryPage,'Documentation'],
};
async function route(){
  clean();const version=++generation;
  const [key,initial]=location.hash.slice(1).split('/');
  const name=key==='job'?'experiments':pages[key]?key:'overview',p=pages[name];
  document.querySelectorAll('[data-page]').forEach(a=>{const active=a.dataset.page===name;a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  el('breadcrumb').textContent=key==='job'?'Local job':p[0];document.title='GhostMiles · '+p[0];
  main.setAttribute('aria-busy','true');
  const body=pageHeader(key==='job'?'Local job':p[0],key==='job'?'Inspect a durable local research record.':p[1],
    name==='overview'?link('#data','Explore historical data',true):'',name==='overview'?'Autonomous Mobility Intelligence':p[3]);
  loading(body);
  try{
    if(key==='job'){
      body.innerHTML='<div id="retained-job"></div><div class="section-gap" id="retained-output"></div>';
      await watchJob(initial,el('retained-job'),job=>reportView(el('retained-output'),job));
    }else await p[2](body,initial);
  }catch(e){if(body.isConnected)problem(body,e)}
  if(version===generation)main.setAttribute('aria-busy','false');
}
const mobileNav=el('mobile-nav'), sidebar=document.querySelector('.sidebar');
function setMobileMenu(open){sidebar.dataset.open=String(open);mobileNav.setAttribute('aria-expanded',String(open))}
mobileNav.onclick=()=>setMobileMenu(mobileNav.getAttribute('aria-expanded')!=='true');
sidebar.querySelectorAll('nav a').forEach(a=>a.addEventListener('click',()=>setMobileMenu(false)));
sidebar.addEventListener('keydown',e=>{if(e.key==='Escape'){setMobileMenu(false);mobileNav.focus()}});
const theme=document.documentElement;
theme.dataset.theme=localStorage.getItem('ghost-theme')||'dark';
el('appearance').onclick=()=>{theme.dataset.theme=theme.dataset.theme==='dark'?'light':'dark';localStorage.setItem('ghost-theme',theme.dataset.theme);
 document.querySelectorAll('canvas').forEach(c=>c.dispatchEvent(new Event('ghost-theme')));};
document.querySelector('.skip').addEventListener('click',event=>{
  event.preventDefault();
  main.focus();
  main.scrollIntoView({block:'start'});
});
window.addEventListener('hashchange',route);route();

function mileageComposition(empty,occupied){
  const total=empty+occupied, share=total?empty/total:0;
  const ring=2*Math.PI*42;
  return '<div class="row"><svg width="134" height="134" viewBox="0 0 120 120" role="img" aria-label="'+esc(pct(share,2)+' empty-mile share')+'">'+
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
