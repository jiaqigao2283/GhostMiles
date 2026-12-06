/* Exercise local geographic rendering in an actual Chromium or Firefox browser. */
const assert = require('node:assert/strict');
const path = require('node:path');
const playwright = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const base = process.env.GHOSTMILES_BASE_URL || 'http://127.0.0.1:8766';
const engine = process.env.GHOSTMILES_BROWSER || 'chromium';
const screenshots = process.env.GHOSTMILES_SCREENSHOTS || path.join('data/derived/map-upgrade', engine);

async function assertBasemap(page, id, mode = 'detailed') {
  const selector = '#' + id + '[data-basemap="' + mode + '"]';
  await page.locator(selector).waitFor();
  const count = Number(await page.locator(selector).getAttribute('data-street-paths'));
  assert.ok(count >= (mode === 'detailed' ? 5000 : 100));
  await page.locator(selector + ' canvas').waitFor();
  const painted = await page.locator(selector + ' canvas').evaluate(canvas => {
    const data = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
    for (let i = 3; i < data.length; i += 4) if (data[i] > 50) return true;
    return false;
  });
  assert.equal(painted, true);
  return page.locator(selector);
}

async function main() {
  const browser = await playwright[engine].launch({executablePath: process.env.BROWSER_BINARY || process.env.CHROME_BINARY});
  try {
    const context = await browser.newContext({viewport:{width:1440,height:1000}});
    const page = await context.newPage();
    const pageErrors = [], outside = [];
    page.on('pageerror', error => pageErrors.push(error.stack || String(error)));
    await context.route('**/*', route => {
      if (route.request().url().startsWith(base+'/')) return route.continue();
      outside.push(route.request().url());
      return route.abort();
    });
    const screenshot = (name, id) => page.locator('#'+id+'-frame').screenshot({path:path.join(screenshots,name+'.png')});
    await page.goto(base+'/#overview');
    const overview = await assertBasemap(page,'overview-map');
    await overview.getByText('UCLA',{exact:true}).first().waitFor();
    await overview.getByRole('link',{name:/TIGER/}).waitFor();
    await overview.scrollIntoViewIfNeeded();
    const rect = await overview.boundingBox();
    const streetPane = overview.locator('.leaflet-map-pane');
    const offset = () => streetPane.evaluate(node => node.style.transform || node.style.left);
    const beforePan = await offset();
    await page.mouse.move(rect.x+rect.width*.6,rect.y+rect.height*.48);
    await page.mouse.down();
    await page.mouse.move(rect.x+rect.width*.6+42,rect.y+rect.height*.48+24,{steps:8});
    await page.mouse.up();
    assert.notEqual(await offset(),beforePan);
    await overview.getByRole('button',{name:'Zoom in'}).click();
    await page.locator('#overview-map-frame').getByRole('button',{name:'Fit modeled zones'}).click();
    await page.locator('#overview-map-frame').getByRole('button',{name:'Reset view'}).click();
    await screenshot('command-center-map','overview-map');

    await page.goto(base+'/#simulation');
    await assertBasemap(page,'preview-map');
    await page.getByText('Advanced settings',{exact:true}).click();
    await page.locator('[name=hours]').selectOption('12');
    await page.locator('[name=policy]').selectOption('ive2');
    await page.getByRole('button',{name:'Run simulation',exact:true}).click();
    await assertBasemap(page,'fleet-map');
    assert.equal(await page.locator('#fleet-map .geo-vehicle').count(),12);
    const transforms = () => page.locator('#fleet-map .geo-vehicle').evaluateAll(nodes=>nodes.map(n=>n.style.transform));
    const still = await transforms();
    await page.locator('#scrub').focus();
    for(let i=0;i<14;i++)await page.keyboard.press('PageUp');
    assert.notDeepEqual(await transforms(),still);
    const hit = await page.locator('#fleet-map .geo-vehicle').evaluateAll(nodes =>
      nodes.find(node => {
        const r=node.getBoundingClientRect();
        return node.title!=='Vehicle 0'&&node.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
      })?.title);
    assert.ok(hit,'A vehicle marker should be clickable on the map');
    await page.locator('#fleet-map .geo-vehicle[title="'+hit+'"]').click();
    assert.match(await page.locator('#vehicle-state').innerText(),new RegExp('^'+hit+' '));
    await page.locator('#vehicle').selectOption({index:2});
    assert.match(await page.locator('#vehicle-state').innerText(),/Vehicle 2/);
    await page.locator('#follow-vehicle').check();
    await page.getByRole('button',{name:'Play',exact:true}).click();
    await page.getByRole('button',{name:'Pause',exact:true}).click();
    await page.locator('#follow-vehicle').uncheck();
    const jid = await page.locator('#sim-job .mono').innerText();
    const job = await (await page.request.get(base+'/api/v1/jobs/'+jid)).json();
    const receipt = await (await page.request.get(base+'/api/v1/receipts/'+job.report.receipt)).json();
    const seek = time => page.locator('#scrub').evaluate((input,t)=>{
      input.value=String(t);
      input.dispatchEvent(new Event('input',{bubbles:true}));
    },time);
    for(const [purpose,style] of [['passenger','passenger'],['cargo','delivery']]){
      const leg=receipt.output.legs.find(row=>row.purpose===purpose);
      assert.ok(leg,'12-hour IVE fixture should contain '+purpose+' movement');
      await page.locator('#vehicle').selectOption(String(leg.vehicle));
      await seek(leg.depart+1);
      assert.equal(await page.locator('#fleet-map .geo-vehicle.selected.'+style).count(),1);
      assert.ok((await page.locator('#fleet-map path[stroke-dasharray="6 6"]').getAttribute('d')).length>8);
    }
    await page.getByRole('button',{name:'Reset',exact:true}).click();
    assert.equal(await page.locator('#sim-clock').innerText(),'00:00:00');
    await page.locator('#scrub').focus();
    for(let i=0;i<8;i++)await page.keyboard.press('PageUp');
    await screenshot('fleet-simulation-map','fleet-map');

    await page.goto(base+'/#idle');
    const idle=await assertBasemap(page,'idle-map');
    await idle.getByRole('button',{name:'Inspect Westwood Village'}).focus();
    await page.keyboard.press('Enter');
    assert.equal(await page.locator('#idle-zone').inputValue(),'village');
    await page.getByRole('cell',{name:'Mean offer value',exact:true}).waitFor();
    for(const layer of ['mean_risk','survival','support','mean_value']){
      await page.locator('#idle-layer').selectOption(layer);
      assert.match(await page.locator('#idle-legend').innerText(),/unavailable/);
    }
    await screenshot('idle-value-lab-map','idle-map');
    const dark=await idle.evaluate(node=>getComputedStyle(node).backgroundColor);
    await page.locator('#appearance').click();
    const light=await idle.evaluate(node=>getComputedStyle(node).backgroundColor);
    assert.notEqual(light,dark);
    await screenshot('idle-value-lab-light','idle-map');
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await screenshot('idle-value-lab-mobile','idle-map');
    assert.deepEqual(outside,[]);
    assert.deepEqual(pageErrors,[]);

    const fallback = await browser.newContext({viewport:{width:1440,height:1000}});
    await fallback.route('**/api/v1/geography/west-la',route=>route.abort('connectionfailed'));
    await fallback.route('**/editorial/atlas-streets.json',route=>route.abort('connectionfailed'));
    await fallback.route('**/api/v1/idle',route=>route.abort('connectionfailed'));
    const offline = await fallback.newPage();
    await offline.goto(base+'/#overview');
    await assertBasemap(offline,'overview-map','fallback');
    await offline.getByText('Street detail unavailable · showing local major roads',{exact:true}).waitFor();
    await offline.locator('#overview-map-frame').screenshot({path:path.join(screenshots,'street-fallback.png')});
    console.log('PASS',engine,'three local maps, map controls, vehicle playback, IVE layers, themes, mobile, blocked-detail fallback and zero external requests');
  } finally {
    await browser.close();
  }
}
main().catch(error=>{console.error(error);process.exitCode=1});
