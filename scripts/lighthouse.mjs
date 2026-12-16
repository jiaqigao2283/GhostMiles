// Local-only audit. Reports stay on disk; no LHCI or report upload is used.
import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import lighthouse from 'lighthouse';
import {chromium} from 'playwright';
const require=createRequire(import.meta.url);
const lhRequire=createRequire(require.resolve('lighthouse'));
const {launch}=await import(pathToFileURL(lhRequire.resolve('chrome-launcher')).href);
const base=process.env.GHOSTMILES_URL||'http://127.0.0.1:8766';
if(!['127.0.0.1','localhost'].includes(new URL(base).hostname))throw Error('Audits must use the local GhostMiles server.');
const phase=process.env.GHOSTMILES_AUDIT_PHASE||'final';
if(!/^[a-z0-9-]+$/i.test(phase))throw Error('Invalid report phase.');
const directory=path.resolve('reports/lighthouse',phase);
await fs.mkdir(directory,{recursive:true});
const results=[];
for(const page of ['overview','data'])for(const device of ['mobile','desktop']){
  const chrome=await launch({chromePath:process.env.GHOSTMILES_CHROME||chromium.executablePath(),chromeFlags:['--headless=new','--no-first-run','--disable-extensions']});
  try{
    const result=await lighthouse(base+'/#'+page,{port:chrome.port,output:['json','html'],logLevel:'error',onlyCategories:['performance','accessibility','best-practices','seo']},
      device==='desktop'?{extends:'lighthouse:default',settings:{formFactor:'desktop',screenEmulation:{mobile:false,width:1440,height:1000,deviceScaleFactor:1,disabled:false},throttling:{rttMs:40,throughputKbps:10240,cpuSlowdownMultiplier:1,requestLatencyMs:0,downloadThroughputKbps:0,uploadThroughputKbps:0}}}:undefined);
    if(result.lhr.runtimeError)throw Error(JSON.stringify(result.lhr.runtimeError));
    for(const [index,extension] of ['json','html'].entries())await fs.writeFile(path.join(directory,`${page}-${device}.${extension}`),result.report[index]);
    const summary={page,device,version:result.lhr.lighthouseVersion,scores:Object.fromEntries(Object.entries(result.lhr.categories).map(([key,value])=>[key,Math.round(value.score*100)])),issues:Object.entries(result.lhr.audits).filter(([,audit])=>audit.score!==null&&audit.score<1&&audit.scoreDisplayMode!=='informative').map(([id,audit])=>({id,title:audit.title,score:audit.score,display:audit.displayValue}))};
    results.push(summary);console.log(JSON.stringify(summary));
  }finally{await chrome.kill()}
}
await fs.writeFile(path.join(directory,'summary.json'),JSON.stringify(results,null,2)+'\n');
