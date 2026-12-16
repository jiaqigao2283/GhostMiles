import {api,esc,num,pct,signed,table} from './workspace.js';
import {saveJSON} from './research.js';
import {analyticalChart,periodLabel,compact} from './analysis-charts.js';

const labels={completed_trips:'Completed trips',total_miles:'Total vehicle miles',empty_miles:'Empty miles',occupied_miles:'Passenger-occupied miles',empty_share:'Empty mileage share',empty_per_trip:'Empty miles per completed trip'};
const metricKeys=Object.keys(labels);
const totals=metricKeys.slice(0,4);
const format=(key,value)=>key==='empty_share'?pct(value,2):num(value,key==='completed_trips'?0:2);
const unit=key=>key==='completed_trips'?'trips':key==='empty_share'?'%':key==='empty_per_trip'?'miles / completed trip':'miles';
const option=(value,label,selected,disabled=false)=>`<option value="${esc(value)}" ${value===selected?'selected':''} ${disabled?'disabled':''}>${esc(label)}</option>`;
const control=(id,label,options)=>`<label for="${id}">${label}<select id="${id}">${options}</select></label>`;
const options=(keys,selected)=>keys.map(key=>option(key,labels[key],selected)).join('');
const source='https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting';

export async function analysisDashboard(body,disposers){
  body.className='analysis-page';
  body.innerHTML=`<header class="analysis-heading"><div><p class="analysis-kicker">Waymo · California deployment</p><h1>Data Analysis</h1><p>Service growth and the miles between passengers.</p></div><a id="analysis-download" class="analysis-download" href="/api/v1/analysis.csv">Download data ↓</a></header>
    <div id="analysis-error" role="alert"></div><div id="analysis-workspace" aria-busy="true"><p>Loading the reporting series…</p></div>`;
  const workspace=body.querySelector('#analysis-workspace'),error=body.querySelector('#analysis-error');
  let data=await api('/analysis');
  if(!body.isConnected)return;
  let grain='month',start=data.available_months[0],end=data.available_months.at(-1),selected=data.series.at(-1).period;
  let trendMetric='completed_trips',trendScale='total',composition='absolute',growthX='completed_trips',growthY='empty_share',showFit=true;
  let charts=[],request=0,comparisonRequest=0,comparison=null,disposed=false;
  const monthList=data.available_months,quarterList=data.available_quarters;
  const comparisonRange={a_start:monthList[0],a_end:monthList[2],b_start:monthList.at(-3),b_end:monthList.at(-1)};
  let comparisonMode='daily',comparisonMetric='empty_share';
  function disconnect(){charts.forEach(chart=>chart.dispose());charts=[]}
  disposers.push(()=>{disposed=true;disconnect()});
  const find=id=>body.querySelector('#'+id);
  const selectOptions=(list,value,disable)=>list.map(p=>option(p,periodLabel(p),value,disable?.(p))).join('');
  function filterMarkup(){
    const periods=grain==='month'?monthList:quarterList;
    const first=grain==='month'?start:start.slice(0,4)+'Q'+Math.ceil(Number(start.slice(-2))/3);
    const last=grain==='month'?end:end.slice(0,4)+'Q'+Math.ceil(Number(end.slice(-2))/3);
    return `<div class="analysis-filters"><div class="analysis-segmented" role="group" aria-label="Reporting grain"><button data-grain="month" aria-pressed="${grain==='month'}">Monthly</button><button data-grain="quarter" aria-pressed="${grain==='quarter'}">Quarterly</button></div>
      ${control('analysis-start','From',selectOptions(periods,first,p=>p>last))}${control('analysis-end','To',selectOptions(periods,last,p=>p<first))}
      <button id="analysis-reset" class="analysis-text-button">Reset</button><span class="analysis-range">${data.series.length} ${grain==='month'?'monthly':'quarterly'} observation${data.series.length===1?'':'s'}</span></div>`;
  }
  function setRange(first,last){
    if(grain==='month'){start=first;end=last;return}
    start=first.slice(0,4)+'-'+String((Number(first.at(-1))-1)*3+1).padStart(2,'0');
    end=last.slice(0,4)+'-'+String(Number(last.at(-1))*3).padStart(2,'0');
  }
  function paint(){
    disconnect();
    workspace.innerHTML=filterMarkup()+`<div class="analysis-metrics" aria-label="Key metrics">${metricKeys.map(key=>{
      const value=data.summary[key];
      const display=key==='empty_share'?pct(value,2):key==='empty_per_trip'?num(value,2):value>=1e6?num(value/1e6,2)+'M':compact(value);
      return `<div><span>${labels[key]}</span><strong title="${format(key,value)} ${unit(key)}">${display}</strong><small>${key==='empty_share'?'of vehicle miles':unit(key)}</small></div>`;
    }).join('')}</div>
    <section class="analysis-section"><div class="analysis-section-head"><div><h2>Historical Trends</h2><p>Service growth and passenger-empty travel over time.</p></div><div class="analysis-controls">${control('analysis-trend-metric','Metric',options(metricKeys,trendMetric))}${control('analysis-trend-scale','Measure',option('total','Period totals',trendScale)+option('daily','Daily averages',trendScale))}</div></div><div id="analysis-trend" class="analysis-chart"></div><div class="analysis-selection"><span>Selected period</span><select id="analysis-selected" aria-label="Selected reporting period">${selectOptions(data.series.map(r=>r.period),selected)}</select><span>Hover to preview · click to lock</span></div></section>
    <section class="analysis-section"><div class="analysis-section-head"><div><h2>Mileage Composition</h2><p>How does the balance of driving stages change over time?</p></div>${control('analysis-composition-mode','View',option('absolute','Absolute miles',composition)+option('share','Percentage of mileage',composition))}</div><div class="analysis-legend"><span><i class="stage-0"></i>Before accepting a ride</span><span><i class="stage-1"></i>Driving to pickup</span><span><i class="stage-2"></i>With a passenger</span></div><div id="analysis-composition" class="analysis-chart"></div></section>
    <section class="analysis-section"><div class="analysis-section-head"><div><h2>Growth vs. Efficiency</h2><p>How do completed trips relate to empty travel?</p></div><button id="analysis-fit-export" class="analysis-text-button">Export analysis ↓</button></div>
      <div class="analysis-growth-layout"><div><div class="analysis-controls">${control('analysis-growth-x','Service growth',option('completed_trips','Completed trips',growthX)+option('trips_per_day','Completed trips per day',growthX))}${control('analysis-growth-y','Efficiency',options(['empty_share','empty_per_trip'],growthY))}<label class="analysis-checkbox"><input id="analysis-show-fit" type="checkbox" ${showFit?'checked':''}>Regression line</label></div><div id="analysis-growth" class="analysis-chart"></div><p class="analysis-axis-label" id="analysis-growth-axis"></p></div><aside><div id="analysis-fit-statistics"></div><p>Each point represents one ${grain==='month'?'month':'quarter'}, not an individual trip. These are descriptive associations. Time trends, reporting coverage and shared denominators can influence the relationship.</p></aside></div></section>
    <section class="analysis-section"><div class="analysis-section-head"><div><h2>Period Comparison</h2><p>Compare independent windows with duration and coverage in view.</p></div><button id="analysis-compare-export" class="analysis-text-button">Export comparison ↓</button></div>
      <div class="analysis-comparison-controls"><fieldset><legend>Window A</legend>${control('analysis-a-start','From',selectOptions(monthList,comparisonRange.a_start))}${control('analysis-a-end','To',selectOptions(monthList,comparisonRange.a_end))}</fieldset><fieldset><legend>Window B</legend>${control('analysis-b-start','From',selectOptions(monthList,comparisonRange.b_start))}${control('analysis-b-end','To',selectOptions(monthList,comparisonRange.b_end))}</fieldset>${control('analysis-comparison-mode','Compare totals as',option('daily','Daily averages',comparisonMode)+option('total','Window totals',comparisonMode))}</div><div id="analysis-comparison" aria-live="polite"></div></section>
    <details class="analysis-methods"><summary>Data &amp; Methodology <span>Sources, definitions and reproducible calculations</span></summary><div class="analysis-method-grid"><div><h3>Sources &amp; coverage</h3><p>Waymo driverless deployment reports submitted to the CPUC, ${periodLabel(monthList[0])}–${periodLabel(monthList.at(-1))}. Completed rides reconcile with fulfilled trip records. Mileage comes from monthly operational totals.</p><a href="${source}">Original CPUC releases ↗</a> · <a href="/api/v1/provenance">Pinned source manifest</a><p>Current selection contains ${data.summary.month_count} reported month${data.summary.month_count===1?'':'s'} and ${data.summary.calendar_days} calendar days. Reported tract-month rows describe filing coverage, not trip demand or accepted service locations.</p><h3>Cleaning &amp; processing</h3><p>The Python pipeline reads original ZIP files, validates source fingerprints and schemas, distinguishes redacted, blank and missing fields, and stores exact integer centimiles in SQLite. No missing values are imputed. Ratios are calculated after summing their numerators and denominators.</p><h3>Reproduce this view</h3><code>python -m ghostmiles.dashboard --grain ${grain} --start ${start} --end ${end}</code><div class="analysis-downloads"><a href="${downloadURL()}">Filtered CSV ↓</a><a href="/api/v1/analysis.csv">Full monthly CSV ↓</a></div></div><div><h3>Metric definitions</h3><dl class="analysis-definitions"><dt>Completed trips</dt><dd>Reported completed rides, excluding unfulfilled requests.</dd><dt>Total vehicle miles</dt><dd>Before-acceptance + pickup + passenger-occupied miles.</dd><dt>Empty miles</dt><dd>Before-acceptance + pickup miles.</dd><dt>Passenger-occupied miles</dt><dd>Driving from passenger pickup to drop-off.</dd><dt>Empty mileage share</dt><dd>Empty miles ÷ total vehicle miles.</dd><dt>Empty miles per completed trip</dt><dd>Empty miles ÷ completed trips.</dd></dl><h3>Statistical methods &amp; limitations</h3><p>Pearson correlation and ordinary least squares with an intercept use complete reporting observations at the chosen grain. R² is the squared Pearson correlation. Fits require at least three observations with variation in both variables. Daily averages divide totals by reporting calendar days.</p><p>The series is observational and ordered in time. Correlation does not establish causation. Geographic reporting coverage changes over time. Empty mileage includes necessary pickup and pre-acceptance travel, and is not a direct measure of avoidable waste.</p></div></div><details class="analysis-data-table"><summary>Inspect selected observations and reporting coverage</summary>${table(['Period','Completed trips','Total miles','Empty miles','Empty share','Counties','Tract-month rows'],data.series.map(r=>[periodLabel(r.period),num(r.completed_trips),num(r.total_miles,2),num(r.empty_miles,2),pct(r.empty_share,2),r.counties.map(c=>data.county_names[c]||c).join(', '),num(r.reported_tract_months)]))}</details></details>`;
    find('analysis-download').href=downloadURL();
    bindFilters();buildCharts();bindComparison();
    workspace.setAttribute('aria-busy','false');
  }
  function downloadURL(){return '/api/v1/analysis.csv?'+new URLSearchParams({grain,start,end})}
  function bindFilters(){
    for(const button of workspace.querySelectorAll('[data-grain]'))button.onclick=()=>{
      const next=button.dataset.grain;if(next===grain)return;
      grain=next;
      if(grain==='quarter'){
        const first=start.slice(0,4)+'Q'+Math.ceil(Number(start.slice(-2))/3),last=end.slice(0,4)+'Q'+Math.ceil(Number(end.slice(-2))/3);
        setRange(first,last);
      }
      refresh();
    };
    find('analysis-start').onchange=()=>{setRange(find('analysis-start').value,find('analysis-end').value);refresh()};
    find('analysis-end').onchange=()=>{setRange(find('analysis-start').value,find('analysis-end').value);refresh()};
    find('analysis-reset').onclick=()=>{grain='month';start=monthList[0];end=monthList.at(-1);selected=null;refresh()};
  }
  async function refresh(){
    const current=++request;error.textContent='';workspace.setAttribute('aria-busy','true');
    workspace.inert=true;
    try{
      const result=await api('/analysis?'+new URLSearchParams({grain,start,end}));
      if(disposed||current!==request)return;
      data=result;
      if(!data.series.some(row=>row.period===selected))selected=data.series.at(-1).period;
      paint();
    }catch(e){if(!disposed&&current===request){error.textContent=e.message;workspace.setAttribute('aria-busy','false')}}
    finally{if(current===request)workspace.inert=false}
  }
  function buildCharts(){
    const choose=period=>{selected=period;find('analysis-selected').value=period;charts.forEach(chart=>chart.draw())};
    const shared={rows:data.series,getSelected:()=>selected,onSelect:choose};
    charts.push(analyticalChart(find('analysis-trend'),{...shared,kind:'trend',getOptions:()=>{
      const daily=trendScale==='daily'&&totals.includes(trendMetric);
      const value=row=>row[trendMetric]/(daily?row.calendar_days:1);
      return {value,zero:totals.includes(trendMetric),label:labels[trendMetric]+(daily?' per day':''),formatTick:v=>trendMetric==='empty_share'?pct(v,0):compact(v),describe:row=>periodLabel(row.period)+' · '+(daily&&trendMetric==='completed_trips'?num(value(row),2):format(trendMetric,value(row)))+(trendMetric==='empty_share'?'':' '+unit(trendMetric))+(daily?' / day':'')};
    }}));
    charts.push(analyticalChart(find('analysis-composition'),{...shared,kind:'composition',getOptions:()=>({percent:composition==='share',zero:true,value:r=>r.total_miles,label:'Mileage composition by reporting period',formatTick:v=>composition==='share'?pct(v,0):compact(v),describe:row=>periodLabel(row.period)+' · '+['pre_request_miles','pickup_miles','occupied_miles'].map((key,i)=>['Before acceptance','Pickup','With passenger'][i]+' '+(composition==='share'?pct(row[key]/row.total_miles,2):num(row[key],2)+' miles')).join(' · ')})}));
    charts.push(analyticalChart(find('analysis-growth'),{...shared,kind:'scatter',getOptions:()=>({x:growthX,value:r=>r[growthY],fit:data.regressions[growthX][growthY],showFit,label:labels[growthY]+' versus '+(growthX==='completed_trips'?'completed trips':'completed trips per day'),formatTick:v=>growthY==='empty_share'?pct(v,0):num(v,1),describe:row=>periodLabel(row.period)+' · '+num(row[growthX],growthX==='completed_trips'?0:2)+(growthX==='completed_trips'?' trips':' trips / day')+' · '+format(growthY,row[growthY])+(growthY==='empty_share'?'':' '+unit(growthY))})}));
    find('analysis-selected').onchange=e=>choose(e.target.value);
    find('analysis-trend-metric').onchange=e=>{trendMetric=e.target.value;updateTrend();charts[0].draw()};
    find('analysis-trend-scale').onchange=e=>{trendScale=e.target.value;charts[0].draw()};
    find('analysis-composition-mode').onchange=e=>{composition=e.target.value;charts[1].draw()};
    find('analysis-growth-x').onchange=e=>{growthX=e.target.value;paintFit();charts[2].draw()};
    find('analysis-growth-y').onchange=e=>{growthY=e.target.value;paintFit();charts[2].draw()};
    find('analysis-show-fit').onchange=e=>{showFit=e.target.checked;charts[2].draw()};
    find('analysis-fit-export').onclick=()=>saveJSON('ghostmiles-growth-efficiency.json',{query:data.query,fit:data.regressions[growthX][growthY],method:'Descriptive OLS with intercept and Pearson correlation. Reporting-period observations.'});
    updateTrend();paintFit();
  }
  function updateTrend(){find('analysis-trend-scale').disabled=!totals.includes(trendMetric)}
  function paintFit(){
    const fit=data.regressions[growthX][growthY];
    find('analysis-fit-statistics').innerHTML=`<dl><div><dt>Pearson r</dt><dd>${num(fit.r,3)}</dd></div><div><dt>R²</dt><dd>${num(fit.r2,3)}</dd></div><div><dt>Observations</dt><dd>${fit.n}</dd></div></dl><p>${fit.reason?esc(fit.reason):'OLS with intercept · '+fit.excluded+' excluded observations.'}</p>`;
    find('analysis-growth-axis').textContent=(growthX==='completed_trips'?'Completed trips':'Completed trips per day')+' →  '+labels[growthY]+' ('+unit(growthY)+')';
  }
  function bindComparison(){
    for(const key of ['a_start','a_end','b_start','b_end']){
      const id='analysis-'+key.replace('_','-');
      find(id).onchange=e=>{comparisonRange[key]=e.target.value;compare()};
    }
    find('analysis-comparison-mode').onchange=e=>{comparisonMode=e.target.value;paintComparison()};
    find('analysis-compare-export').onclick=()=>{
      if(!comparison)return;
      const records=comparisonRows().map(r=>({...r,mode:comparisonMode,...comparisonRange,a_days:comparison[0].summary.calendar_days,b_days:comparison[1].summary.calendar_days}));
      downloadCSV('ghostmiles-period-comparison.csv',records);
    };
    compare();
  }
  async function compare(){
    const current=++comparisonRequest,out=find('analysis-comparison');comparison=null;find('analysis-compare-export').disabled=true;
    if(comparisonRange.a_start>comparisonRange.a_end||comparisonRange.b_start>comparisonRange.b_end){out.textContent='Choose an ordered range for each window.';return}
    out.textContent='Loading comparison…';
    try{
      const result=await Promise.all(['a','b'].map(key=>api('/analysis?'+new URLSearchParams({start:comparisonRange[key+'_start'],end:comparisonRange[key+'_end']}))));
      if(disposed||current!==comparisonRequest||!out.isConnected)return;
      comparison=result;find('analysis-compare-export').disabled=false;paintComparison();
    }catch(e){if(!disposed&&current===comparisonRequest)out.textContent=e.message}
  }
  function comparisonRows(){return metricKeys.map(key=>{
    const values=comparison.map(d=>d.summary[key]/(comparisonMode==='daily'&&totals.includes(key)?d.summary.calendar_days:1));
    return {metric:key,a:values[0],b:values[1],difference:values[1]-values[0],relative:values[0]?values[1]/values[0]-1:null};
  })}
  function paintComparison(){
    if(!comparison)return;
    const compareFormat=(key,value)=>comparisonMode==='daily'&&key==='completed_trips'?num(value,2):format(key,value);
    const rows=comparisonRows(),chosen=rows.find(r=>r.metric===comparisonMetric),max=comparisonMetric==='empty_share'?1:Math.max(chosen.a,chosen.b,Number.EPSILON);
    find('analysis-comparison').innerHTML=`<div class="analysis-window-notes">${comparison.map((d,i)=>`<p><strong>Window ${i?'B':'A'}</strong> ${periodLabel(d.query.start)}–${periodLabel(d.query.end)}<span>${d.summary.month_count} month${d.summary.month_count===1?'':'s'} · ${d.summary.calendar_days} days · ${d.summary.counties.length} reported counties · ${num(d.summary.reported_tract_months)} tract-month rows</span></p>`).join('')}</div>
    <div class="analysis-compare-plot">${control('analysis-comparison-metric','Metric',options(metricKeys,comparisonMetric))}${['a','b'].map((key,i)=>`<div class="analysis-compare-bar"><span>Window ${i?'B':'A'}</span><div class="analysis-bar-track"><div class="analysis-bar-fill ${key}" data-width="${100*chosen[key]/max}"></div></div><strong>${compareFormat(comparisonMetric,chosen[key])}${comparisonMetric==='empty_share'?'':' '+unit(comparisonMetric)}${comparisonMode==='daily'&&totals.includes(comparisonMetric)?' / day':''}</strong></div>`).join('')}</div>
    ${table(['Metric',comparisonMode==='daily'?'A · per day¹':'A · total',comparisonMode==='daily'?'B · per day¹':'B · total','Difference B − A','Relative change'],rows.map(row=>[labels[row.metric],compareFormat(row.metric,row.a),compareFormat(row.metric,row.b),row.metric==='empty_share'?signed(100*row.difference,2)+' pp':signed(row.difference,2),row.relative==null?'—':pct(row.relative,2)]))}
    <p class="analysis-footnote">${comparisonMode==='daily'?'¹ Trip and mileage totals are divided by calendar days. Ratios use each window’s summed numerators and denominators.':'Window totals depend on reporting duration. Switch to daily averages to compare different lengths.'} Coverage may differ between windows; reported tracts do not measure where trips were accepted.</p>`;
    for(const bar of find('analysis-comparison').querySelectorAll('[data-width]'))bar.style.width=bar.dataset.width+'%';
    find('analysis-comparison-metric').onchange=e=>{comparisonMetric=e.target.value;paintComparison()};
  }
  paint();
}

function downloadCSV(filename,rows){
  const keys=Object.keys(rows[0]),quote=value=>'"'+String(value??'').replaceAll('"','""')+'"';
  const csv=[keys,...rows.map(row=>keys.map(key=>row[key]))].map(row=>row.map(quote).join(',')).join('\r\n');
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
  const anchor=document.createElement('a');anchor.href=url;anchor.download=filename;anchor.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
