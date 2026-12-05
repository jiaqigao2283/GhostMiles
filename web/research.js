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

export function frontier(points) {
  return points.filter(p => !points.some(q => q.x <= p.x && q.y >= p.y && (q.x < p.x || q.y > p.y)))
    .sort((a,b) => a.x - b.x);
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

export function intervalPlot(target, rows, {format=v=>num(v,2), risk=false}={}) {
  if(!rows.length){target.textContent='No comparable intervals for this selection.';return}
  if(risk){
    target.innerHTML=rows.map(row=>{
      const x=v=>5+290*v, y=11;
      const detail=format(row.value)+' · '+row.extra+' ['+format(row.low)+', '+format(row.high)+']';
      return '<div class="risk-row"><div class="row"><strong>'+esc(row.label)+'</strong><small>'+esc(detail)+'</small></div>'+
        '<svg viewBox="0 0 300 22" role="img" aria-label="'+esc(row.label+' '+detail)+'">'+
        '<rect x="5" y="6" width="290" height="10" rx="3" fill="var(--border)"/>'+
        '<rect x="5" y="6" width="'+(290*row.value)+'" height="10" rx="3" fill="'+(row.emphasis?'var(--mint)':'var(--soft)')+'"/>'+
        '<path d="M'+x(row.low)+' 3 V19 M'+x(row.high)+' 3 V19 M'+x(row.low)+' '+y+' H'+x(row.high)+'" fill="none" stroke="var(--text)"/>'+
        '</svg></div>';
    }).join('');
    return;
  }
  const [min,max]=domain([0,...rows.flatMap(row=>[row.low,row.high])]);
  const x=v=>260+(v-min)/(max-min)*375;
  const height=rows.length*29+42;
  let html=rule(x(0),5,x(0),height-28,'axis');
  rows.forEach((row,i)=>{
    const y=17+29*i;
    const detail=row.label+' · '+format(row.value)+' ['+format(row.low)+', '+format(row.high)+']'+(row.extra?' · '+row.extra:'');
    html+=label(4,y+4,row.label.length>34?row.label.slice(0,33)+'…':row.label);
    html+='<g tabindex="0" aria-label="'+esc(detail)+'"><title>'+esc(detail)+'</title>'+rule(x(row.low),y,x(row.high),y,'axis')+rule(x(row.low),y-5,x(row.low),y+5,'axis')+rule(x(row.high),y-5,x(row.high),y+5,'axis')+'<circle class="point" cx="'+x(row.value)+'" cy="'+y+'" r="4"/></g>';
  });
  for(let i=0;i<=4;i++){const v=min+(max-min)*i/4;html+=label(x(v),height-7,format(v),'middle')}
  target.innerHTML='<svg class="chart-svg" viewBox="0 0 650 '+height+'" aria-label="Estimates and intervals">'+html+'</svg><output class="plot-detail">Focus or hover a mark for exact estimates.</output>';
  target.querySelectorAll('g').forEach(node=>{node.onfocus=node.onpointerenter=()=>{target.querySelector('output').textContent=node.getAttribute('aria-label')}});
}

export function saveJSON(name, value) {
  const url=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
