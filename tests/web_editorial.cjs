/* Overview and publication-shell checks. Run at the normal local service URL. */
const assert = require('node:assert/strict');
const playwright = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const engine = process.env.GHOSTMILES_BROWSER || 'chromium';
const base = process.env.GHOSTMILES_BASE_URL || 'http://127.0.0.1:8766';
const output = process.env.GHOSTMILES_SCREENSHOTS || 'data/derived/editorial/' + engine;

(async()=>{
  const browser=await playwright[engine].launch({
    executablePath:process.env.BROWSER_BINARY||process.env.CHROME_BINARY,
    headless:process.env.GHOSTMILES_HEADED!=='1',
  });
  try {
    const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
    const errors=[];
    page.on('pageerror',error=>errors.push(String(error)));
    await page.goto(base);
    const main=page.locator('main');
    const navigation=page.getByRole('navigation',{name:'Research chapters'});
    const title='What should a robotaxi do when it has no passenger?';
    await page.getByRole('heading',{name:title,exact:true}).waitFor();
    assert.equal(await page.locator('html').getAttribute('data-theme'),'light');
    await page.getByText('By Jiaqi Gao',{exact:true}).waitFor();
    for(const heading of ['The miles between passengers','What the data reveals','Testing an alternative','5 Miles Around UCLA','What we found','Jiaqi Gao']){
      await main.getByRole('heading',{name:heading,exact:true}).waitFor();
    }
    await page.locator('#mileage-evidence').getByText('44.60%',{exact:true}).waitFor();
    assert.match(await page.locator('#reported-cohort').innerText(),/23.87 million.*22.69 million/);
    assert.match(await page.locator('#overview-effects').innerText(),/\+71.39 mi\/day/);
    await page.locator('.study-reference-ring').waitFor();
    const overview=page.locator('#overview-map');
    const controls=overview.getByRole('group',{name:'Map layers'});
    const study=controls.getByRole('checkbox',{name:'Study area (5 miles)'});
    const zones=controls.getByRole('checkbox',{name:'Modeled zones (10)'});
    const coverage=controls.getByRole('checkbox',{name:'Street data coverage'});
    assert.ok(await study.isChecked());
    assert.equal(await zones.isChecked(),false);
    assert.equal(await coverage.isChecked(),false);
    await study.uncheck();
    assert.equal(await page.locator('.study-reference-ring').count(),0);
    await study.check();
    await coverage.check();
    await page.locator('.study-street-extent').waitFor();
    await coverage.uncheck();
    await zones.check();
    assert.equal(await overview.locator('path.leaflet-interactive').count(),10);
    await zones.uncheck();
    assert.ok(await overview.locator('.atlas-water').count());
    assert.ok(await overview.locator('.atlas-park').count());
    await overview.locator('.atlas-relief').waitFor();
    assert.ok(await overview.locator('.leaflet-control-scale').isVisible());
    await page.locator('#overview-map[data-basemap=detailed]').waitFor();
    assert.match(await page.locator('#scope-statement').innerText(),/78.54 square miles.*10 existing.*4.33 miles/);
    const chart=page.locator('.trend-figure');
    await chart.getByRole('button',{name:'Miles',exact:true}).click();
    await chart.locator('input').focus();
    await page.keyboard.press('Home');
    assert.match(await chart.locator('output').innerText(),/Jan 2025 · 1,846,988.03 mi/);
    await chart.getByRole('button',{name:'Share',exact:true}).click();
    assert.match(await chart.locator('output').innerText(),/Jan 2025 · 53.05%/);
    await chart.locator('input').press('End');
    const photos=main.locator('.editorial-photo img');
    assert.equal(await photos.count(),4);
    assert.deepEqual(await photos.evaluateAll(imgs=>imgs.map(img=>img.getAttribute('src').split('/').at(-1))),['westwood.webp','side.webp','front.webp','study.webp']);
    for(const img of await photos.all()){
      await img.scrollIntoViewIfNeeded();
      await img.evaluate(node=>node.decode());
      assert.ok(await img.evaluate(node=>node.naturalWidth>0&&node.alt.length>20));
    }
    assert.equal(await main.locator('.editorial-photo figcaption a').count(),8);
    await page.evaluate(()=>document.fonts.ready);
    const take=name=>page.screenshot({path:output+'/'+name+'.png',fullPage:true,animations:'disabled'});
    await page.evaluate(()=>scrollTo(0,0));
    await take('overview-desktop');
    await page.locator('#overview-map-frame').screenshot({path:output+'/atlas.png'});
    await page.locator('.research-hero').screenshot({path:output+'/hero.png'});
    await page.locator('#appearance').click();
    assert.equal(await page.locator('html').getAttribute('data-theme'),'dark');
    await take('overview-dark');
    await page.locator('#overview-map-frame').screenshot({path:output+'/atlas-dark.png'});
    await page.locator('#appearance').click();
    await page.setViewportSize({width:390,height:844});
    await page.evaluate(()=>scrollTo(0,0));
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    for(const name of ['Overview','Data Analysis','Simulation','Findings'])await navigation.getByRole('link',{name,exact:true}).waitFor();
    await page.waitForFunction(()=>{
      const map=document.querySelector('#overview-map').getBoundingClientRect();
      const ring=document.querySelector('.study-reference-ring').getBoundingClientRect();
      return ring.width>100&&ring.left>map.left+5&&ring.right<map.right-5&&
        ring.top>map.top+5&&ring.bottom<map.bottom-5;
    });
    await take('overview-mobile');
    await page.locator('#overview-map-frame').screenshot({path:output+'/atlas-mobile.png'});
    for(const name of ['Data Analysis','Simulation','Findings']){
      await navigation.getByRole('link',{name,exact:true}).click();
      await main.getByRole('heading',{name,exact:true}).waitFor();
    }
    await navigation.getByRole('link',{name:'Overview',exact:true}).click();
    await main.getByRole('heading',{name:title,exact:true}).waitFor();
    assert.deepEqual(errors,[]);
    console.log('PASS '+engine+' editorial layout, licensed photos, CPUC totals, trend controls, geographic overlays, navigation, mobile and themes');
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
