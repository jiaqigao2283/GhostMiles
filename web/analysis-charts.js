import {esc,num} from './workspace.js';

export const periodLabel=period=>period.includes('Q')?'Q'+period.at(-1)+' '+period.slice(0,4):
  new Intl.DateTimeFormat('en-US',{month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(period+'-01T00:00:00Z'));
export const compact=value=>Math.abs(value)>=1e6?num(value/1e6,1).replace(/\.0$/,'')+'M':Math.abs(value)>=1000?num(value/1000,0)+'k':num(value,Number.isInteger(value)?0:1);
const text=(x,y,label,anchor='start')=>`<text x="${x}" y="${y}" text-anchor="${anchor}">${esc(label)}</text>`;
const line=(x1,y1,x2,y2,cls='grid')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${cls}"/>`;

export function roundedAxis(min,max,count=5){
  const span=max-min||Math.abs(max)*.2||1;
  const raw=span/(count-1),power=10**Math.floor(Math.log10(raw));
  const step=[1,2,2.5,5,10].find(value=>value>=raw/power)*power;
  const low=Math.floor(min/step)*step,high=Math.ceil(max/step)*step;
  const ceiling=high>low?high:low+step;
  return {low,high:ceiling,step,ticks:Array.from({length:Math.round((ceiling-low)/step)+1},(_,i)=>Number((low+i*step).toPrecision(12)))};
}

// Keep rounded ticks within a domain padded from the observed values.
export function observedAxis(min,max,count=5){
  const pad=(max-min)*.08||Math.abs(max)*.08||1;
  const low=min-pad,high=max+pad,axis=roundedAxis(low,high,count);
  return {...axis,low,high,ticks:axis.ticks.filter(value=>value>=low&&value<=high)};
}

// Prefer open chart space, with extra clearance around the active observation.
export function tooltipPosition(width,height,boxWidth,boxHeight,point,obstacles,bounds={top:4,bottom:height-4}){
  const clampX=x=>Math.max(4,Math.min(width-boxWidth-4,x));
  const clampY=y=>Math.max(bounds.top,Math.min(bounds.bottom-boxHeight,y));
  const candidates=[
    [point.x+16,point.y-boxHeight-16],[point.x-boxWidth-16,point.y-boxHeight-16],
    [point.x+16,point.y+16],[point.x-boxWidth-16,point.y+16],
    [4,bounds.top],[width-boxWidth-4,bounds.top],[4,bounds.bottom-boxHeight],[width-boxWidth-4,bounds.bottom-boxHeight]
  ].map(([x,y])=>({x:clampX(x),y:clampY(y)}));
  const score=box=>{
    const covers=(p,pad=10)=>p.x>=box.x-pad&&p.x<=box.x+boxWidth+pad&&p.y>=box.y-pad&&p.y<=box.y+boxHeight+pad;
    return (covers(point,16)?1e8:0)+obstacles.reduce((sum,p)=>sum+(covers(p)?1e5:0),0)+Math.hypot(box.x+boxWidth/2-point.x,box.y+boxHeight/2-point.y);
  };
  return candidates.reduce((best,box)=>score(box)<score(best)?box:best);
}

// The locked reporting period is shared. Hover is local to each chart.
export function analyticalChart(target,{kind,rows,getOptions,getSelected,onSelect}){
  target.innerHTML='<svg tabindex="0" role="slider" aria-valuemin="0"></svg><output aria-live="off"></output><div class="analysis-tooltip" hidden></div>';
  const svg=target.querySelector('svg'),output=target.querySelector('output'),tooltip=target.querySelector('.analysis-tooltip');
  let hover=null,locations=[],reveal=false;
  function draw(){
    if(!target.isConnected)return;
    const options=getOptions(),w=Math.max(280,Math.round(target.clientWidth)),scatter=kind==='scatter';
    const h=scatter?(w<500?360:410):(w<500?290:350);
    const left=scatter?(w<500?78:92):(w<500?60:76),right=22,top=30,bottom=scatter?80:50;
    const pw=w-left-right,ph=h-top-bottom;
    const selected=Math.max(0,rows.findIndex(row=>row.period===getSelected())),index=hover??selected;
    const xIndex=i=>left+pw*(kind==='composition'?(i+.5)/rows.length:rows.length===1?.5:i/(rows.length-1));
    let html='',xValue,xAxis,observedMin,observedMax,obstacles=[];
    if(scatter){
      const values=rows.map(r=>r[options.x]);
      observedMin=Math.min(...values);observedMax=Math.max(...values);
      xAxis=observedAxis(observedMin,observedMax,w<500?4:6);
      xValue=value=>left+pw*(value-xAxis.low)/(xAxis.high-xAxis.low);
    }
    const values=rows.map(row=>kind==='composition'?row.total_miles:options.value(row));
    if(scatter&&options.fit?.slope!=null){values.push(...[observedMin,observedMax].map(v=>options.fit.intercept+options.fit.slope*v))}
    const min=Math.min(...values),max=Math.max(...values),pad=(max-min)*.08||Math.abs(max)*.08||1;
    const axis=scatter?observedAxis(min,max):roundedAxis(options.zero?0:min-pad,options.zero?max:max+pad);
    const y=value=>top+ph-(value-axis.low)/(axis.high-axis.low)*ph;
    for(const value of axis.ticks)html+=line(left,y(value),w-right,y(value))+text(left-9,y(value)+4,options.formatTick(value,axis.step),'end');
    if(scatter){
      for(const value of xAxis.ticks)html+=text(xValue(value),h-bottom+29,Math.abs(value)>=1e6?num(value/1e6,2).replace(/\.?0+$/,'')+'M':compact(value),'middle');
      html+=text(left+pw/2,h-12,options.xLabel,'middle');
      html+=`<text transform="translate(18 ${top+ph/2}) rotate(-90)" text-anchor="middle" class="axis-title">${esc(options.yLabel)}</text>`;
      if(options.fit?.slope!=null)html+=line(xValue(observedMin),y(options.fit.intercept+options.fit.slope*observedMin),xValue(observedMax),y(options.fit.intercept+options.fit.slope*observedMax),'fit');
      locations=rows.map((row,i)=>({x:xValue(row[options.x]),y:y(options.value(row)),i}));
    }else{
      const step=Math.max(1,Math.ceil((rows.length-1)/(w<500?2:5)));
      for(let i=0;i<rows.length;i++)if(i%step===0||i===rows.length-1)html+=text(xIndex(i),h-18,periodLabel(rows[i].period),rows.length===1?'middle':i===0?'start':i===rows.length-1?'end':'middle');
      locations=rows.map((row,i)=>({x:xIndex(i),y:y(options.value(row)),i}));
    }
    if(kind==='composition'){
      html+=`<text x="${left}" y="16" class="axis-title">Miles</text>`;
      const barWidth=Math.min(60,pw/Math.max(rows.length,2)*.74);
      rows.forEach((row,i)=>{
        for(let py=y(row.total_miles);py<=y(0);py+=10)obstacles.push({x:xIndex(i),y:py});
        let base=0;
        ['pre_request_miles','pickup_miles','occupied_miles'].forEach((key,j)=>{
          html+=`<rect x="${xIndex(i)-barWidth/2}" y="${y(base+row[key])}" width="${barWidth}" height="${y(base)-y(base+row[key])}" class="stage stage-${j}"/>`;
          base+=row[key];
        });
      });
      html+=line(xIndex(index),top,xIndex(index),h-bottom,'cursor');
    }else{
      if(kind==='trend')html+=`<polyline class="trend" points="${locations.map(p=>p.x+','+p.y).join(' ')}"/>`;
      html+=locations.map(p=>`<circle cx="${p.x}" cy="${p.y}" r="${p.i===selected?(scatter?8:6):scatter?6.2:3.2}" class="point ${p.i===selected?'selected':''}"/>`).join('');
      const p=locations[index];
      if(hover!==null)html+=line(p.x,top,p.x,h-bottom,'cursor');
      if(hover!==null)html+=`<circle cx="${p.x}" cy="${p.y}" r="${scatter?9.2:7}" class="preview"/>`;
    }
    if(kind!=='composition')obstacles=locations.flatMap((p,i)=>{
      if(scatter||!i)return [p];
      const prev=locations[i-1];
      return Array.from({length:12},(_,j)=>({x:prev.x+(p.x-prev.x)*j/11,y:prev.y+(p.y-prev.y)*j/11}));
    });
    if(scatter&&options.fit?.slope!=null)for(let i=0;i<=30;i++){const v=observedMin+(observedMax-observedMin)*i/30;obstacles.push({x:xValue(v),y:y(options.fit.intercept+options.fit.slope*v)})}
    svg.setAttribute('viewBox',`0 0 ${w} ${h}`);svg.setAttribute('height',h);
    svg.setAttribute('aria-label',options.label+'. Arrow keys select reporting periods. Home and End select the endpoints. Escape dismisses details.');
    svg.setAttribute('aria-valuemax',String(rows.length-1));svg.setAttribute('aria-valuenow',String(selected));
    svg.setAttribute('aria-valuetext',options.describe(rows[selected]));svg.innerHTML=html;
    output.className=options.hideReadout?'analysis-sr-only':'';output.textContent=options.describe(rows[index]);
    tooltip.hidden=hover===null&&!(options.hideReadout&&reveal);tooltip.textContent=options.describe(rows[index]);
    if(!tooltip.hidden){
      const point=locations[index];
      tooltip.style.maxWidth=Math.min(320,w-24)+'px';
      const position=tooltipPosition(w,h,tooltip.offsetWidth,tooltip.offsetHeight,point,obstacles,{top:top+4,bottom:h-bottom-4});
      tooltip.style.left=position.x+'px';tooltip.style.top=position.y+'px';tooltip.style.right='auto';
    }
  }
  function nearest(event){
    const bounds=svg.getBoundingClientRect(),scale=svg.viewBox.baseVal.width/bounds.width;
    const px=(event.clientX-bounds.left)*scale,py=(event.clientY-bounds.top)*scale;
    const closest=locations.reduce((best,p)=>{
      const distance=kind==='scatter'?Math.hypot(p.x-px,p.y-py):Math.abs(p.x-px);
      return distance<best.distance?{index:p.i,distance}:best;
    },{index:0,distance:Infinity});
    return kind==='scatter'&&closest.distance>20*scale?null:closest.index;
  }

  svg.onpointermove=e=>{if(e.pointerType==='touch'||e.buttons)return;hover=nearest(e);draw()};
  svg.onpointerleave=svg.onpointercancel=()=>{hover=null;draw()};
  svg.onpointerup=e=>{
    if(e.pointerType!=='touch')return;
    const index=nearest(e);if(index===null)return;
    hover=null;reveal=true;onSelect(rows[index].period);
  };
  svg.onclick=e=>{
    if(e.detail===0&&e.clientX===0)return;
    const index=nearest(e);if(index===null)return;
    hover=null;reveal=true;onSelect(rows[index].period);
  };
  svg.onkeydown=e=>{
    if(e.key==='Escape'){reveal=false;hover=null;draw();return}
    const i=Math.max(0,rows.findIndex(row=>row.period===getSelected()));
    const next={ArrowLeft:i-1,ArrowDown:i-1,ArrowRight:i+1,ArrowUp:i+1,Home:0,End:rows.length-1};
    if(Object.hasOwn(next,e.key)){e.preventDefault();hover=null;reveal=true;onSelect(rows[Math.max(0,Math.min(rows.length-1,next[e.key]))].period)}
  };
  let frame=0,observedWidth=target.clientWidth;
  const observer=new ResizeObserver(()=>{
    if(target.clientWidth===observedWidth)return;
    observedWidth=target.clientWidth;
    if(frame)cancelAnimationFrame(frame);
    frame=requestAnimationFrame(()=>{frame=0;draw()});
  });observer.observe(target);draw();
  return {draw:()=>{hover=null;draw()},dispose:()=>{observer.disconnect();if(frame)cancelAnimationFrame(frame)}};
}
