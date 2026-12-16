// Regression checks for observed-range fits and scatter selection. No browser dependencies.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '../web/analysis-charts.js'), 'utf8')
  .replace(/^import .*;\n/, '').replaceAll('export ', '');
const rows = [
  {period:'2025-01', completed_trips:500000, empty_share:.35},
  {period:'2025-02', completed_trips:1000000, empty_share:.40},
  {period:'2025-03', completed_trips:1500000, empty_share:.45},
];
function fixture(observations, fit, kind='scatter') {
  observations=observations.map(row=>({total_miles:1000,pre_request_miles:200,pickup_miles:100,occupied_miles:700,...row}));
  const attributes = {};
  const svg = {
    viewBox:{baseVal:{}},
    setAttribute(key, value) {
      attributes[key] = String(value);
      if (key === 'viewBox') this.viewBox.baseVal.width = Number(value.split(' ')[2]);
    },
    getBoundingClientRect() { return {left:0, top:0, width:800}; },
  };
  const output = {};
  const tooltip = {style:{}, offsetWidth:210, offsetHeight:75};
  const target = {
    isConnected:true, clientWidth:800,
    querySelector(selector) { return {svg, output, '.analysis-tooltip':tooltip}[selector]; },
  };
  const context = {
    Intl, Date, esc:String, num:(value, digits=0)=>value.toFixed(digits),
    ResizeObserver:class { observe() {} disconnect() {} },
  };
  vm.createContext(context);
  vm.runInContext(source, context);
  let selected = observations.at(-1).period;
  let chart;
  chart = context.analyticalChart(target, {
    kind, rows:observations, getSelected:()=>selected,
    onSelect(period) { selected=period; chart.draw(); },
    getOptions:()=>({
      hideReadout:true, zero:kind==='composition', x:'completed_trips', xLabel:'Completed Trips',
      yLabel:'Empty Mileage Rate (%)', label:'Empty Mileage Rate', fit,
      value:row=>row.empty_share, formatTick:String,
      describe:row=>row.period+' '+row.empty_share,
    }),
  });
  return {svg, output, tooltip, attributes, selected:()=>selected, chart};
}

const rendered = fixture(rows, {slope:1e-7, intercept:.3});
const points = [...rendered.svg.innerHTML.matchAll(/<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)" class="point[^\"]*"/g)]
  .map(match=>({x:Number(match[1]), y:Number(match[2]), radius:Number(match[3])}));
const fit = rendered.svg.innerHTML.match(/<line x1="([^"]+)" y1="([^"]+)" x2="([^"]+)" y2="([^"]+)" class="fit"/);
assert(fit, 'Regression line should be drawn for an available fit');
assert.equal(Number(fit[1]), Math.min(...points.map(point=>point.x)));
assert.equal(Number(fit[3]), Math.max(...points.map(point=>point.x)));
assert(points.every(point=>point.radius>=6.2), 'Scatter points should remain visible');
assert.equal(points.at(-1).radius, 8);

rendered.svg.onpointermove({clientX:points[0].x, clientY:points[0].y, pointerType:'mouse', buttons:0});
assert.equal(rendered.output.textContent, '2025-01 0.35');
assert.equal(rendered.selected(), '2025-03', 'Hover must preserve the locked period');
assert.equal(rendered.tooltip.hidden, false);
rendered.svg.onpointermove({clientX:0, clientY:0, pointerType:'mouse', buttons:0});
assert.equal(rendered.tooltip.hidden, true, 'Empty plot space should not preview a distant point');
rendered.svg.onclick({clientX:0, clientY:0, detail:1});
assert.equal(rendered.selected(), '2025-03');
rendered.svg.onclick({clientX:points[0].x, clientY:points[0].y, detail:1, pointerType:'touch'});
assert.equal(rendered.selected(), '2025-01');
rendered.svg.onpointerleave();
assert.equal(rendered.output.textContent, '2025-01 0.35');
rendered.svg.onkeydown({key:'Escape'});
assert.equal(rendered.tooltip.hidden, true);
rendered.svg.onkeydown({key:'End', preventDefault(){}});
assert.equal(rendered.selected(), '2025-03');
assert(!fixture(rows.slice(0,1), {slope:null, intercept:null}).svg.innerHTML.includes('class="fit"'));
console.log('Passed observed-range regression, point visibility, precise hover targeting, touch selection and keyboard checks.');

const helpers={};vm.createContext(helpers);vm.runInContext(source,helpers);
const tightAxis=helpers.observedAxis(550457,1528823,6);
assert(tightAxis.low>400000&&tightAxis.low<550457);
assert(tightAxis.high>1528823&&tightAxis.high<1700000);
assert(tightAxis.ticks.every(value=>value>=tightAxis.low&&value<=tightAxis.high));
const singleAxis=helpers.observedAxis(100,100);
assert(singleAxis.low<100&&singleAxis.high>100);
for(const width of [280,354,800]){
  const point={x:width-25,y:70},boxWidth=Math.min(250,width-24);
  const position=helpers.tooltipPosition(width,300,boxWidth,90,point,[point],{top:34,bottom:246});
  assert(position.x>=4&&position.x+boxWidth<=width-4);
  assert(position.y>=34&&position.y+90<=246,'Tooltip must stay clear of the date axis');
  assert(!(point.x>=position.x-10&&point.x<=position.x+boxWidth+10&&point.y>=position.y-10&&point.y<=position.y+100),'Tooltip should avoid the active point');
}
console.log('Passed observation-based domains and responsive tooltip clearance checks.');

for(const kind of ['trend','composition']){
  const single=fixture(rows.slice(0,1),{slope:null,intercept:null},kind);
  assert(single.svg.innerHTML.includes('text-anchor="middle">Jan 2025</text>'),'A single reporting label should be centered');
  assert(!single.svg.innerHTML.includes('NaN'));
}
console.log('Passed single-period date label alignment.');
