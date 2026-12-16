// Browser integration checks. Uses an existing Playwright installation via NODE_PATH.
// Start the local site first. GHOSTMILES_URL and GHOSTMILES_CHROME are optional.
const assert=require('node:assert/strict');
const engines=require('playwright');
const engine=process.env.GHOSTMILES_BROWSER||'chromium';
if(!['chromium','firefox','webkit'].includes(engine))throw Error('Unknown browser engine');
const base=process.env.GHOSTMILES_URL||'http://127.0.0.1:8766';
const number=(value,digits=0)=>value.toLocaleString('en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits});
const label=period=>period.includes('Q')?'Q'+period.at(-1)+' '+period.slice(0,4):new Intl.DateTimeFormat('en-US',{month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(period+'-01T00:00:00Z'));
let browser;
(async()=>{
  browser=await engines[engine].launch({headless:true,...(process.env.GHOSTMILES_CHROME?{executablePath:process.env.GHOSTMILES_CHROME}:{})});
  const page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  const full=await (await page.request.get(base+'/api/v1/analysis')).json();
  await page.goto(base+'/#data');
  const ready=()=>page.locator('#analysis-workspace[aria-busy="false"]').waitFor();
  await ready();
  async function button(selector){await page.locator(selector).click();await ready()}
  async function range(first,last){
    await page.evaluate(({first,last})=>{
      const start=document.querySelector('#analysis-range-start'),end=document.querySelector('#analysis-range-end');
      function input(element,value){element.value=value;element.dispatchEvent(new Event('input',{bubbles:true}))}
      input(start,0);input(end,last);input(start,first);
      start.dispatchEvent(new Event('change',{bubbles:true}));
    },{first,last});
    await ready();
  }
  async function check(grain,first,last){
    const state=await page.evaluate(()=>({
      dates:document.querySelector('#analysis-range-dates').textContent,
      download:document.querySelector('#analysis-download').getAttribute('href'),
      summary:[...document.querySelectorAll('#analysis-metrics strong')].map(e=>e.title),
      stats:[...document.querySelectorAll('#analysis-fit-statistics dd')].map(e=>e.textContent),
      charts:['trend','composition','growth'].map(id=>{
        const chart=document.querySelector('#analysis-'+id),svg=chart.querySelector('svg');
        return {max:Number(svg.getAttribute('aria-valuemax')),index:Number(svg.getAttribute('aria-valuenow')),text:svg.getAttribute('aria-valuetext'),
          points:chart.querySelectorAll('.point').length,bars:chart.querySelectorAll('.stage').length,fit:chart.querySelectorAll('.fit').length,invalid:/NaN|Infinity/.test(svg.innerHTML),inert:chart.closest('section').inert};
      }),
      error:document.querySelector('#analysis-error').textContent
    }));
    const query=new URL(state.download,base).searchParams;
    assert.equal(query.get('grain'),grain);
    const firstMonth=grain==='month'?first:first.slice(0,4)+'-'+String((Number(first.at(-1))-1)*3+1).padStart(2,'0');
    const lastMonth=grain==='month'?last:last.slice(0,4)+'-'+String(Number(last.at(-1))*3).padStart(2,'0');
    assert.equal(query.get('start'),firstMonth);assert.equal(query.get('end'),lastMonth);
    const expected=full.series.filter(row=>row.period>=firstMonth&&row.period<=lastMonth);
    const periods=(grain==='month'?full.available_months:full.available_quarters).filter(period=>period>=first&&period<=last);
    assert.equal(state.dates,first===last?label(first):label(first)+' — '+label(last));
    const sum=key=>expected.reduce((total,row)=>total+row[key],0);
    const summaries=[number(sum('completed_trips'))+' trips',number(sum('total_miles'),2)+' miles',number(sum('empty_miles'),2)+' miles',number(sum('empty_miles')/sum('total_miles')*100,2)+'%'];
    assert.deepEqual(state.summary,summaries);
    assert.equal(state.error,'');assert.equal(state.stats[2],String(periods.length));
    for(const chart of state.charts){
      assert.equal(chart.max,periods.length-1);assert.equal(chart.invalid,false);assert.equal(chart.inert,false);
      assert(chart.index>=0&&chart.index<periods.length);assert(chart.text.startsWith(label(periods[chart.index])));
      assert.equal(chart.index,state.charts[0].index);
    }
    assert.equal(state.charts[0].points,periods.length);assert.equal(state.charts[1].bars,periods.length*3);assert.equal(state.charts[2].points,periods.length);
    assert.equal(state.charts[2].fit,periods.length<3?0:1);
    if(periods.length<3)assert.deepEqual(state.stats.slice(0,2),['—','—']);
  }
  let checked=0;
  for(const grain of ['month','quarter']){
    if(grain==='quarter')await button('button[data-grain="quarter"]');
    const periods=grain==='month'?full.available_months:full.available_quarters;
    const shortcuts=grain==='month'?['All','2025','2026','Last 6M','Last 3M']:['All',...periods];
    assert.deepEqual(await page.locator('[data-preset]').evaluateAll(buttons=>buttons.map(button=>button.dataset.preset)),shortcuts);
    for(const shortcut of shortcuts){
      await button(`[data-preset="${shortcut}"]`);
      const expected=grain==='quarter'?shortcut==='All'?[periods[0],periods.at(-1)]:[shortcut,shortcut]:shortcut==='All'?[periods[0],periods.at(-1)]:shortcut==='2025'?['2025-01','2025-12']:shortcut==='2026'?['2026-01','2026-09']:shortcut==='Last 6M'?['2026-04','2026-09']:['2026-07','2026-09'];
      await check(grain,...expected);assert.equal(await page.locator(`[data-preset="${shortcut}"]`).getAttribute('aria-pressed'),'true');
    }
    for(let first=0;first<periods.length;first++)for(let last=first;last<periods.length;last++){
      await range(first,last);await check(grain,periods[first],periods[last]);
      for(const metric of ['completed_trips','empty_miles','empty_share','empty_per_trip']){
        await page.locator(`[data-trend="${metric}"]`).click();
        await page.locator('#analysis-trend svg').press('End');
        const actual=await page.locator('#analysis-trend svg').getAttribute('aria-valuetext');
        const lastRows=full.series.filter(row=>grain==='month'?row.period===periods[last]:row.period.slice(0,4)+'Q'+Math.ceil(Number(row.period.slice(-2))/3)===periods[last]);
        const sum=key=>lastRows.reduce((total,row)=>total+row[key],0);
        const value=metric==='empty_share'?number(sum('empty_miles')/sum('total_miles')*100,2)+'%':metric==='empty_per_trip'?number(sum('empty_miles')/sum('completed_trips'),2)+' miles / completed trip':number(sum(metric),metric==='completed_trips'?0:2)+(metric==='completed_trips'?' trips':' miles');
        assert.equal(actual,label(periods[last])+' · '+value);
      }
      if(++checked%50===0)console.log(`Verified ${checked} reporting ranges and all four trend metrics.`);
    }
  }
  // A quarter expands to its three months and returns to the same complete quarter.
  for(const quarter of full.available_quarters){
    await button(`[data-preset="${quarter}"]`);await button('button[data-grain="month"]');
    const rows=full.series.filter(row=>row.period.slice(0,4)+'Q'+Math.ceil(Number(row.period.slice(-2))/3)===quarter);
    await check('month',rows[0].period,rows.at(-1).period);
    await button('button[data-grain="quarter"]');await check('quarter',quarter,quarter);
  }
  // Changing month ranges across boundaries expands to complete quarters.
  await button('button[data-grain="month"]');await range(1,4);await button('button[data-grain="quarter"]');await check('quarter','2025Q1','2025Q2');
  // Delay older responses: only the final request may update any panel.
  const pending=[];
  await page.route('**/api/v1/analysis?*',async route=>{
    const response=await route.fetch();
    if(new URL(route.request().url()).searchParams.get('start')==='2025-01'){
      await new Promise(resolve=>pending.push(resolve));
    }
    await route.fulfill({response});
  });
  await page.locator('[data-preset="2025Q1"]').click();
  await page.waitForFunction(()=>document.querySelector('#analysis-workspace').getAttribute('aria-busy')==='true');
  await page.locator('[data-preset="2026Q3"]').click();await ready();await check('quarter','2026Q3','2026Q3');
  while(pending.length)pending.shift()();
  await page.unrouteAll({behavior:'wait'});await check('quarter','2026Q3','2026Q3');
  // Failed requests must restore controls to the same data still shown in all panels.
  await page.route('**/api/v1/analysis?*',route=>route.fulfill({status:500,contentType:'application/json',body:JSON.stringify({error:{message:'Filter recovery test'}})}));
  await button('[data-preset="2025Q2"]');
  assert.equal(await page.locator('#analysis-error').textContent(),'Filter recovery test');
  assert.equal(await page.locator('#analysis-range-dates').textContent(),'Q3 2026');
  assert.match(await page.locator('#analysis-download').getAttribute('href'),/start=2026-07&end=2026-09/);
  assert.equal(await page.locator('#analysis-growth .point').count(),1);
  await page.unrouteAll();
  await button('#analysis-reset');await check('month','2025-01','2026-09');
  // Actual keyboard range adjustments, shortcuts and responsive quarter layouts.
  await button('button[data-grain="quarter"]');await page.locator('#analysis-range-start').press('ArrowRight');await ready();await check('quarter','2025Q2','2026Q3');
  await page.locator('#analysis-range-end').press('ArrowLeft');await ready();await check('quarter','2025Q2','2026Q2');
  for(const width of [1440,390,320]){
    await page.setViewportSize({width,height:1000});
    for(const theme of ['light','dark']){
      await page.evaluate(theme=>document.documentElement.dataset.theme=theme,theme);
      for(const quarter of full.available_quarters){await button(`[data-preset="${quarter}"]`);await check('quarter',quarter,quarter)}
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
    }
  }
  await button('[data-preset="2025Q3"]');await page.locator('#analysis-range-dates').scrollIntoViewIfNeeded();
  if(process.env.GHOSTMILES_SCREENSHOT)await page.screenshot({path:process.env.GHOSTMILES_SCREENSHOT});
  assert.equal((await page.request.get(base+await page.locator('#analysis-download').getAttribute('href'))).status(),200);
  assert.deepEqual(errors,[]);
  console.log(`Passed all ${checked} ranges, monthly and quarter shortcuts, four metrics per range, frequency transitions, delayed responses, failure recovery, keyboard controls, downloads and responsive quarter layouts in both themes.`);
})().catch(error=>{console.error(error);process.exitCode=1}).finally(async()=>{if(browser)await browser.close()});
