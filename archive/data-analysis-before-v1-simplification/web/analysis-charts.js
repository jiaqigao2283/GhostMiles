import {esc,num} from './workspace.js';

export const periodLabel=period=>period.includes('Q')?'Q'+period.at(-1)+' '+period.slice(0,4):
  new Intl.DateTimeFormat('en-US',{month:'short',year:'numeric',timeZone:'UTC'}).format(new Date(period+'-01T00:00:00Z'));
export const compact=value=>Math.abs(value)>=1e6?num(value/1e6,1)+'M':Math.abs(value)>=1000?num(value/1000,0)+'k':num(value,1);
const text=(x,y,label,anchor='start')=>`<text x="${x}" y="${y}" text-anchor="${anchor}">${esc(label)}</text>`;
const line=(x1,y1,x2,y2,cls='grid')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${cls}"/>`;

// Every chart shares the same locked reporting period. Hover remains local.
export function analyticalChart(target,{kind,rows,getOptions,getSelected,onSelect}){
  target.innerHTML='<svg tabindex="0" role="slider" aria-valuemin="0"></svg><output aria-live="off"></output><div class="analysis-tooltip" hidden></div>';
  const svg=target.querySelector('svg'),output=target.querySelector('output'),tooltip=target.querySelector('.analysis-tooltip');
  let hover=null, locations=[];
  function draw(){
    if(!target.isConnected)return;
    const options=getOptions(),w=Math.max(280,Math.round(target.clientWidth)),h=w<500?255:310;
    const left=w<500?52:66,right=18,top=26,bottom=40;
    const pw=w-left-right,ph=h-top-bottom;
    const selected=Math.max(0,rows.findIndex(row=>row.period===getSelected()));
    const index=hover??selected;
    const xIndex=i=>left+pw*(kind==='composition'?(i+.5)/rows.length:rows.length===1?.5:i/(rows.length-1));
    let html='',yValues=[],xValue,xLo,xHi;
    if(kind==='scatter'){
      const values=rows.map(r=>r[options.x]);
      const low=Math.min(...values),high=Math.max(...values),padding=(high-low)*.08||Math.abs(low)*.08||1;
      xLo=low-padding;xHi=high+padding;
      xValue=value=>left+pw*(value-xLo)/(xHi-xLo);
    }
    if(kind==='composition')yValues=rows.map(r=>options.percent?1:r.total_miles);
    else yValues=rows.map(r=>options.value(r));
    if(kind==='scatter'&&options.fit?.slope!=null&&options.showFit){
      yValues.push(...[xLo,xHi].map(v=>options.fit.intercept+options.fit.slope*v));
    }
    const min=Math.min(...yValues),max=Math.max(...yValues);
    const pad=(max-min)*.15||Math.abs(max)*.1||1;
    const low=options.zero?0:min-pad,high=kind==='composition'&&options.percent?1:max+pad;
    const y=value=>top+ph-(value-low)/(high-low)*ph;
    const format=options.formatTick;
    for(let i=0;i<5;i++){
      const value=low+(high-low)*i/4;
      html+=line(left,y(value),w-right,y(value))+text(left-9,y(value)+4,format(value),'end');
    }
    if(kind==='scatter'){
      for(let i=0;i<4;i++){
        const value=xLo+(xHi-xLo)*i/3;
        html+=text(xValue(value),h-15,compact(value),'middle');
      }
      if(options.fit?.slope!=null&&options.showFit){
        html+=line(xValue(xLo),y(options.fit.intercept+options.fit.slope*xLo),xValue(xHi),y(options.fit.intercept+options.fit.slope*xHi),'fit');
      }
      locations=rows.map((r,i)=>({x:xValue(r[options.x]),y:y(options.value(r)),i}));
    }else{
      const step=Math.max(1,Math.ceil((rows.length-1)/(w<500?2:5)));
      const ticks=rows.map((_,i)=>i).filter(i=>i%step===0||i===rows.length-1);
      for(const i of ticks)html+=text(xIndex(i),h-15,periodLabel(rows[i].period),i===0?'start':i===rows.length-1?'end':'middle');
      locations=rows.map((r,i)=>({x:xIndex(i),y:y(options.value(r)),i}));
    }
    if(kind==='composition'){
      const barWidth=Math.min(38,pw/Math.max(rows.length,2)*.64);
      rows.forEach((row,i)=>{
        let base=0;
        ['pre_request_miles','pickup_miles','occupied_miles'].forEach((key,j)=>{
          const value=options.percent?row[key]/row.total_miles:row[key];
          html+=`<rect x="${xIndex(i)-barWidth/2}" y="${y(base+value)}" width="${barWidth}" height="${y(base)-y(base+value)}" class="stage stage-${j}"/>`;
          base+=value;
        });
      });
      html+=line(xIndex(index),top,xIndex(index),h-bottom,'cursor');
    }else{
      if(kind==='trend')html+=`<polyline class="trend" points="${locations.map(p=>p.x+','+p.y).join(' ')}"/>`;
      html+=locations.map(p=>`<circle cx="${p.x}" cy="${p.y}" r="${p.i===selected?5:kind==='scatter'?4:2.5}" class="point ${p.i===selected?'selected':''}"/>`).join('');
      const point=locations[index];
      html+=line(point.x,top,point.x,h-bottom,'cursor');
      if(hover!==null)html+=`<circle cx="${point.x}" cy="${point.y}" r="6" class="preview"/>`;
    }
    svg.setAttribute('viewBox',`0 0 ${w} ${h}`);
    svg.setAttribute('height',h);
    svg.setAttribute('aria-label',options.label+'. Arrow keys select reporting periods. Home and End select the endpoints.');
    svg.setAttribute('aria-valuemax',String(rows.length-1));
    svg.setAttribute('aria-valuenow',String(selected));
    svg.setAttribute('aria-valuetext',options.describe(rows[selected]));
    svg.innerHTML=html;
    output.textContent=options.describe(rows[index]);
    tooltip.hidden=hover===null;
    tooltip.textContent=options.describe(rows[index]);
  }
  function nearest(event){
    const bounds=svg.getBoundingClientRect();
    const scale=svg.viewBox.baseVal.width/bounds.width;
    const px=(event.clientX-bounds.left)*scale,py=(event.clientY-bounds.top)*scale;
    return locations.reduce((best,p)=>{
      const distance=Math.abs(p.x-px)+(kind==='scatter'?Math.abs(p.y-py):0);
      return distance<best.distance?{index:p.i,distance}:best;
    },{index:0,distance:Infinity}).index;
  }
  svg.onpointermove=event=>{
    if(event.pointerType==='touch'||event.buttons)return;
    hover=nearest(event);draw();
  };
  svg.onpointerleave=svg.onpointercancel=()=>{hover=null;draw()};
  svg.onclick=event=>{if(event.detail===0&&event.clientX===0)return;hover=null;onSelect(rows[nearest(event)].period)};
  svg.onkeydown=event=>{
    const i=Math.max(0,rows.findIndex(row=>row.period===getSelected()));
    const next={ArrowLeft:i-1,ArrowDown:i-1,ArrowRight:i+1,ArrowUp:i+1,Home:0,End:rows.length-1};
    if(Object.hasOwn(next,event.key)){event.preventDefault();hover=null;onSelect(rows[Math.max(0,Math.min(rows.length-1,next[event.key]))].period)}
  };
  const observer=new ResizeObserver(draw);observer.observe(target);draw();
  return {draw:()=>{hover=null;draw()},dispose:()=>observer.disconnect()};
}
