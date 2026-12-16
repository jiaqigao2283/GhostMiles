// Local-only cross-browser interaction, responsive layout and accessibility checks.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createRequire}=require('node:module');
const playwright=require('playwright');
const lhRequire=createRequire(require.resolve('lighthouse'));
const axe=fs.readFileSync(lhRequire.resolve('axe-core/axe.min.js'),'utf8');
const base=process.env.GHOSTMILES_URL||'http://127.0.0.1:8766';
if(!['localhost','127.0.0.1'].includes(new URL(base).hostname))throw Error('Use the local GhostMiles server.');
const directory=path.resolve('reports/browser');fs.mkdirSync(directory,{recursive:true});
const results=[],failures=[];
(async()=>{
for(const engine of (process.env.GHOSTMILES_BROWSERS||'chromium,firefox,webkit').split(',')){
 const browser=await playwright[engine].launch({headless:true});
 const context=await browser.newContext({viewport:{width:1440,height:1000},hasTouch:true,reducedMotion:'reduce'});
 const page=await context.newPage(),errors=[];
 page.on('pageerror',error=>errors.push(error.message));
 const ready=async name=>{await page.locator('#main[aria-busy="false"]').waitFor();await page.locator(name==='data'?'#analysis-workspace[aria-busy="false"]':'#trends .trend-point').first().waitFor()};
 const visit=async name=>{await page.goto(base+'/#'+name);await ready(name)};
 const theme=async value=>{if(await page.locator('html').getAttribute('data-theme')!==value)await page.getByRole('button',{name:/toggle appearance/i}).click()};
 async function test(name,run){
  try{await run();results.push({engine,test:name,passed:true})}
  catch(error){failures.push({engine,test:name,error:error.message});await page.screenshot({path:path.join(directory,engine+'-'+name.replace(/[^a-z0-9]/gi,'-')+'.png')}).catch(()=>{});console.error(engine,name,error.message)}
 }
 await test('navigation, skip link and appearance persistence',async()=>{
  await visit('overview');await page.locator('.skip').focus();assert.equal(await page.locator(':focus').textContent(),'Skip to research content');await page.keyboard.press('Enter');assert.equal(await page.locator(':focus').getAttribute('id'),'main');
  await page.getByRole('link',{name:'Data Analysis',exact:true}).click();await ready('data');assert.equal(await page.getByRole('link',{name:'Data Analysis',exact:true}).getAttribute('aria-current'),'page');
  await theme('dark');await page.reload();await ready('data');assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');await theme('light');
 });
 for(const name of ['overview','data'])for(const width of [320,390,768,1440])for(const appearance of ['light','dark']){
  await test(`${name} ${width}px ${appearance}`,async()=>{
   await page.setViewportSize({width,height:1000});await visit(name);await theme(appearance);
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,'Page must not overflow horizontally');
   assert.equal(await page.locator('h1').count(),1);
   assert((await page.locator('meta[name="description"]').getAttribute('content')).length>30);
   assert.equal(await page.locator('.analysis-presets[aria-pressed]').count(),0);
   if(width===390||width===1440){
    await page.evaluate(axe);
    const audit=await page.evaluate(()=>axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}}));
    if(audit.violations.length)throw Error(JSON.stringify(audit.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))}))));
   }
  });
 }
 await test('text enlarged to 200 percent',async()=>{
  await page.setViewportSize({width:1280,height:1000});
  for(const name of ['overview','data']){
   await visit(name);await page.evaluate(()=>document.documentElement.style.fontSize='200%');
   try{assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,`${name} must reflow when text is enlarged`)}
   finally{await page.evaluate(()=>document.documentElement.style.fontSize='')}
  }
 });
 await test('Overview hover, click, keyboard and metric lock',async()=>{
  await page.setViewportSize({width:390,height:1000});await visit('overview');
  const chart=page.locator('#trends');await chart.press('Home');assert.equal(await chart.getAttribute('aria-valuenow'),'0');
  await page.getByRole('button',{name:'Empty Miles',exact:true}).click();assert.equal(await chart.getAttribute('aria-valuenow'),'0');
  await chart.press('End');const locked=await chart.getAttribute('aria-valuenow');await page.locator('#trends circle').first().hover({force:true});assert.equal(await chart.getAttribute('aria-valuenow'),locked);assert.equal(await page.locator('#trends .trend-tooltip').count(),1);
  await page.mouse.move(0,0);assert.equal(await page.locator('#trends .trend-tooltip').count(),0);
  await page.locator('#trends circle').first().click({force:true});assert.equal(await chart.getAttribute('aria-valuenow'),'0');
  await page.locator('#trend-month').press('ArrowRight');assert.equal(await chart.getAttribute('aria-valuenow'),'1');
  await page.locator('#trends circle').first().tap({force:true});assert.equal(await chart.getAttribute('aria-valuenow'),'0');
 });
 await test('all analysis charts mouse, touch and keyboard',async()=>{
  await visit('data');
  for(const id of ['analysis-trend','analysis-composition','analysis-growth']){
   const svg=page.locator('#'+id+' svg');await svg.press('End');const locked=await svg.getAttribute('aria-valuenow');
   const first=page.locator('#'+id+(id==='analysis-composition'?' .stage':' .point')).first();await first.hover({force:true});
   assert.equal(await svg.getAttribute('aria-valuenow'),locked);assert.equal(await page.locator('#'+id+' .analysis-tooltip').isVisible(),true);
   const tip=await page.locator('#'+id+' .analysis-tooltip').boundingBox(),bounds=await svg.boundingBox();assert(tip.x>=bounds.x-1&&tip.x+tip.width<=bounds.x+bounds.width+1);
   await first.tap({force:true});assert.equal(await svg.getAttribute('aria-valuenow'),'0');
   for(const chart of ['trend','composition','growth'])assert.equal(await page.locator('#analysis-'+chart+' svg').getAttribute('aria-valuenow'),'0');
   await svg.press('End');await svg.press('ArrowLeft');assert.equal(await svg.getAttribute('aria-valuenow'),String(Number(locked)-1));await svg.press('Escape');
  }
 });
 await test('quarter shortcuts, native range keyboard and download',async()=>{
  await visit('data');await page.locator('[data-grain="quarter"]').click();await ready('data');
  for(const quarter of ['2025Q1','2025Q2','2025Q3','2025Q4','2026Q1','2026Q2','2026Q3']){
   await page.locator(`[data-preset="${quarter}"]`).click();await ready('data');
   assert.equal(await page.locator('#analysis-growth .fit').count(),0);assert.equal(await page.locator('#analysis-trend .point').count(),1);assert.equal(await page.locator('#analysis-composition .stage').count(),3);
  }
  await page.locator('[data-preset="All"]').click();await ready('data');
  await page.locator('#analysis-range-start').press('ArrowRight');await page.locator('#analysis-range-start').press('Tab');await ready('data');assert.equal(await page.locator('#analysis-range-dates').textContent(),'Q2 2025 — Q3 2026');
  const downloading=page.waitForEvent('download');await page.locator('#analysis-download').click();const download=await downloading;assert.equal(download.suggestedFilename(),'ghostmiles-analysis.csv');assert.equal(await download.failure(),null);
 });
 await test('methodology dialog keyboard containment and focus return',async()=>{
  await visit('data');const opener=page.getByRole('link',{name:'Methodology',exact:true});await opener.click();
  const dialog=page.getByRole('dialog');assert.equal(await dialog.isVisible(),true);
  for(let i=0;i<12;i++){await page.keyboard.press('Tab');assert.equal(await page.evaluate(()=>document.activeElement===document.body||document.querySelector('dialog').contains(document.activeElement)),true)}
  await page.keyboard.press('Escape');assert.equal(await dialog.isVisible(),false);assert.equal(await opener.evaluate(e=>e===document.activeElement),true);
 });
 await test('no uncaught application errors',async()=>assert.deepEqual(errors,[]));
 console.log(`${engine} ${browser.version()}: ${results.filter(r=>r.engine===engine).length} passed, ${failures.filter(r=>r.engine===engine).length} failed`);
 await browser.close();
}
fs.writeFileSync(path.join(directory,'quality.json'),JSON.stringify({results,failures},null,2)+'\n');
if(failures.length&&!process.env.GHOSTMILES_ALLOW_FINDINGS)process.exitCode=1;
})().catch(error=>{console.error(error);process.exitCode=1});
