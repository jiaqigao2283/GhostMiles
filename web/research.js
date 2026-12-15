import {esc, num} from './workspace.js';

export function linearFit(rows, xKey, yKey) {
  const points = rows.filter(row => Number.isFinite(row[xKey]) && Number.isFinite(row[yKey]))
    .map(row => ({x: row[xKey], y: row[yKey], label: row.period}));
  const n = points.length;
  const fit = {points, n, excluded: rows.length - n};
  if (n < 3) return {...fit, reason: 'At least three complete observations are required.'};
  const mean = key => points.reduce((sum, point) => sum + point[key], 0) / n;
  const mx = mean('x'), my = mean('y');
  const xx = points.reduce((sum, p) => sum + (p.x - mx) ** 2, 0);
  const yy = points.reduce((sum, p) => sum + (p.y - my) ** 2, 0);
  if (!(xx > 0 && yy > 0)) return {...fit, reason: 'Both variables must vary in the selected sample.'};
  const xy = points.reduce((sum, p) => sum + (p.x - mx) * (p.y - my), 0);
  const r = Math.max(-1, Math.min(1, xy / Math.sqrt(xx * yy)));
  const slope = xy / xx;
  return {...fit, r, r2: r ** 2, slope, intercept: my - slope * mx};
}

function domain(values) {
  const min = Math.min(...values), max = Math.max(...values);
  const pad = (max - min) * .09 || Math.abs(min) * .08 || 1;
  return [min - pad, max + pad];
}

const rule = (x1,y1,x2,y2,klass) => '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" class="'+klass+'"/>';
const label = (x,y,value,anchor='start') => '<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'">'+esc(value)+'</text>';

export function xyPlot(target, points, options) {
  if (!points.length) { target.textContent = 'No complete observations in this view.'; return; }
  const {xLabel, yLabel, xFormat, yFormat, series=[], guides=[], showLabels=false, onSelect} = options;
  const all = [...points, ...series.flatMap(item => item.points)];
  const [lo,hi] = domain(all.map(p=>p.x));
  const [bottom,top] = domain([...all.map(p=>p.y), ...(options.zero ? [0] : [])]);
  const x = v=>78+(v-lo)/(hi-lo)*550;
  const y = v=>268-(v-bottom)/(top-bottom)*218;
  let html = label(78,23,yLabel)+label(350,316,xLabel,'middle');
  for(let i=0;i<=4;i++){
    const a=lo+(hi-lo)*i/4, b=bottom+(top-bottom)*i/4;
    html+=rule(78,y(b),628,y(b),'gridline')+label(69,y(b)+4,yFormat(b),'end')+label(x(a),290,xFormat(a),'middle');
  }
  html+=rule(78,268,628,268,'axis');
  if(options.zero)html+=rule(78,y(0),628,y(0),'axis');
  for(const value of guides)if(Number.isFinite(value)&&value>=lo&&value<=hi)html+=rule(x(value),50,x(value),268,'fit');
  for(const item of series)html+='<polyline points="'+item.points.map(p=>x(p.x)+','+y(p.y)).join(' ')+'" fill="none" class="'+item.kind+'"/>';
  points.forEach((p,i)=>{
    const exact=p.label+' · '+xLabel+' '+xFormat(p.x,true)+' · '+yLabel+' '+yFormat(p.y,true);
    html+='<circle class="mark '+(p.selected?'selected':'point')+'" tabindex="0" data-point="'+i+'" aria-label="'+esc(exact)+'" cx="'+x(p.x)+'" cy="'+y(p.y)+'" r="'+(p.selected?7:5)+'"><title>'+esc(exact)+'</title></circle>';
    if(showLabels||p.selected||p.highlight)html+=label(x(p.x)+(x(p.x)>570?-8:8),y(p.y)-9,p.label,x(p.x)>570?'end':'start');
  });
  target.innerHTML='<svg class="chart-svg" viewBox="0 0 650 325" aria-label="'+esc(yLabel+' versus '+xLabel)+'">'+html+'</svg><output class="plot-detail" aria-live="polite">Focus or hover a point for exact values.</output>';
  const detail=target.querySelector('output');
  target.querySelectorAll('[data-point]').forEach(node=>{
    const inspect=()=>{detail.textContent=node.getAttribute('aria-label')};
    node.onfocus=inspect;node.onpointerenter=inspect;
    if(onSelect){
      node.setAttribute('role','button');
      node.onclick=()=>onSelect(points[Number(node.dataset.point)]);
      node.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();node.click?.();if(!node.click)onSelect(points[Number(node.dataset.point)])}};
    }
  });
}

export function saveJSON(name, value) {
  const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
