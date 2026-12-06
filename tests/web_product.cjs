/* V1.2 owner-facing routes and evidence presentation. */
const assert = require('node:assert/strict');
const path = require('node:path');
const playwright = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const engine = process.env.GHOSTMILES_BROWSER || 'chromium';
const root = process.env.GHOSTMILES_BASE_URL || 'http://127.0.0.1:8766';
const output = process.env.GHOSTMILES_SCREENSHOTS || path.join('data/derived/v12',engine);

(async()=>{
  const browser=await playwright[engine].launch({executablePath:process.env.BROWSER_BINARY||process.env.CHROME_BINARY});
  try{
    const page=await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];
    page.on('pageerror',error=>errors.push(String(error)));
    await page.goto(root);
    const nav=page.locator('#workspace-nav');
    const names=['Command Center','Data Intelligence','Fleet Simulation','Idle Value Lab'];
    assert.equal(await page.locator('.sidebar nav a').count(),4);
    const visit=async name=>{
      await nav.getByRole('link',{name:new RegExp(name)}).click();
      await page.getByRole('heading',{name,exact:true}).waitFor();
      assert.equal(await nav.locator('[aria-current="page"]').count(),1);
    };
    const take=name=>page.screenshot({path:path.join(output,name+'.png'),fullPage:true,animations:'disabled'});
    await page.locator('#overview-map[data-basemap=detailed]').waitFor();
    await page.getByText('Some of that mileage is necessary for service.',{exact:false}).waitFor();
    await take('command-center');
    await visit(names[1]);
    const sections=['Historical Trends','Mileage Analysis','Statistical Research Lab','Period Comparison'];
    for(const title of sections)await page.getByRole('heading',{name:title,exact:true}).waitFor();
    await page.locator('#lab-plot circle').first().waitFor();
    assert.equal(await page.locator('#lab-plot circle').count(),9);
    await take('data-intelligence');
    await visit(names[2]);
    await page.locator('#preview-map[data-basemap=detailed]').waitFor();
    assert.equal(await page.locator('#sim-form details').getAttribute('open'),null);
    await page.locator('[name=policy]').selectOption('ive2');
    assert.match(await page.locator('#sim-policy-description').innerText(),/risk limits/);
    await take('fleet-simulation');
    await visit(names[3]);
    const tabs=page.getByRole('navigation',{name:'Idle Value Lab sections'});
    assert.equal(await tabs.getByRole('link').count(),4);
    await page.locator('#idle-map[data-basemap=detailed]').waitFor();
    await page.locator('#idle-layer').selectOption('survival');
    assert.match(await page.locator('#idle-legend').innerText(),/Idle survival/);
    await take('idle-value-lab');
    const choose=async label=>{
      const tab=tabs.getByRole('link',{name:label,exact:true});
      await tab.click();
      await page.locator('.section-tabs [aria-current=page]',{hasText:label}).waitFor();
    };
    await choose('Economic Analysis');
    await page.locator('#outside-economics svg').waitFor();
    const source=(await (await page.request.get(root+'/api/v1/idle')).json()).outside.find(
      row=>row.case==='base'&&row.assumed_miles_per_outside_order===5&&row.assumed_fee===10);
    const content=await page.locator('#outside-detail').innerText();
    assert.ok(content.includes(source.mean_system_delta_miles.toFixed(2)));
    assert.ok(content.includes(source.mean_delta_contribution.toFixed(2)));
    assert.equal(await page.locator('#idle-map').isVisible(),false);
    await take('idle-economic-analysis');
    await choose('Passenger Protection');
    await page.getByRole('heading',{name:'Passenger completion',exact:true}).waitFor();
    await page.locator('#bench-risk svg').first().waitFor();
    assert.match(await page.locator('#bench-risk').innerText(),/9\/32/);
    assert.equal(await page.locator('#bench-trade').isVisible(),false);
    await choose('Strategy Comparison');
    await page.locator('#bench-trade svg').waitFor();
    await page.locator('#bench-forest svg').waitFor();
    await page.getByText('Detailed comparison tables',{exact:true}).click();
    await page.getByRole('heading',{name:'Absolute policy outcomes',exact:true}).waitFor();
    await take('idle-strategy-comparison');
    await page.setViewportSize({width:390,height:844});
    await page.locator('#mobile-nav').click();
    assert.equal(await nav.getByRole('link').count(),4);
    await nav.getByRole('link',{name:/Command Center/}).click();
    assert.equal(await page.locator('#mobile-nav').getAttribute('aria-expanded'),'false');
    await page.locator('#overview-map[data-basemap=detailed]').waitFor();
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await take('command-center-mobile');
    assert.deepEqual(errors,[]);
    console.log('PASS '+engine+' four pages and tabs, detailed streets, default settings, published economic/risk values, strategy charts, mobile navigation and screenshots');
  }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
