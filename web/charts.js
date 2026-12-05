export function surface(canvas){
  const rect=canvas.getBoundingClientRect(), ratio=Math.min(devicePixelRatio||1,2);
  if(canvas.width!==Math.round(rect.width*ratio)||canvas.height!==Math.round(rect.height*ratio)){
    canvas.width=Math.round(rect.width*ratio);canvas.height=Math.round(rect.height*ratio);
  }
  const ctx=canvas.getContext('2d');ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,rect.width,rect.height);
  const theme=getComputedStyle(document.documentElement);
  return {ctx,w:rect.width,h:rect.height,c:(k)=>theme.getPropertyValue('--'+k).trim()};
}
const chartObservers=new WeakMap();
export function lineChart(canvas,rows,options){
  if(chartObservers.has(canvas)) chartObservers.get(canvas).disconnect();
  let cursor=null;
  function paint(){
    if(!canvas.isConnected||rows.length===0)return;
    const {ctx,w,h,c}=surface(canvas);
    const left=52,right=12,top=13,bottom=29,pw=w-left-right,ph=h-top-bottom;
    if(pw<=0||ph<=0)return;
    const a=rows.map(r=>Number(r[options.key]));
    const lo=options.floor??0,hi=options.ceiling??Math.ceil(Math.max(...a)/(options.step||1))*(options.step||1);
    const y=v=>top+ph-(v-lo)/(Math.max(hi-lo,.0001))*ph;
    const x=i=>left+pw*(rows.length===1?.5:i/(rows.length-1));
    ctx.font='10px Menlo, monospace';
    ctx.textBaseline='middle';
    for(let n=0;n<=4;n++){
      let v=lo+(hi-lo)*n/4;
      ctx.strokeStyle=c('border');ctx.beginPath();ctx.moveTo(left,y(v));ctx.lineTo(w-right,y(v));ctx.stroke();
      ctx.fillStyle=c('muted');ctx.textAlign='right';ctx.fillText(options.format(v),left-8,y(v));
    }
    const grad=ctx.createLinearGradient(0,top,0,h-bottom);
    grad.addColorStop(0,c('mint')+'2e');grad.addColorStop(1,c('mint')+'00');
    ctx.beginPath();ctx.moveTo(x(0),h-bottom);a.forEach((v,i)=>ctx.lineTo(x(i),y(v)));
    ctx.lineTo(x(a.length-1),h-bottom);ctx.closePath();ctx.fillStyle=grad;ctx.fill();
    ctx.strokeStyle=c('mint');ctx.lineWidth=2;ctx.beginPath();a.forEach((v,i)=>i?ctx.lineTo(x(i),y(v)):ctx.moveTo(x(i),y(v)));ctx.stroke();
    const every=Math.max(1,Math.ceil(rows.length/(w<540?5:8)));
    for(let i=0;i<rows.length;i+=every){
      ctx.fillStyle=c('muted');ctx.textAlign='center';ctx.fillText(rows[i].period.slice(2),x(i),h-11);
    }
    const selected=cursor===null?a.length-1:Math.min(a.length-1,Math.max(0,Math.round((cursor-left)/pw*(a.length-1))));
    const sx=x(selected),sy=y(a[selected]);ctx.fillStyle=c('mint');ctx.beginPath();ctx.arc(sx,sy,4,0,Math.PI*2);ctx.fill();
    if(cursor!==null){
      ctx.lineWidth=1;ctx.strokeStyle=c('soft');ctx.setLineDash([3,4]);ctx.beginPath();ctx.moveTo(sx,top);ctx.lineTo(sx,h-bottom);ctx.stroke();ctx.setLineDash([]);
      const label=rows[selected].period+' · '+options.format(a[selected]),tw=ctx.measureText(label).width+14;
      const tx=Math.min(w-tw-2,Math.max(2,sx-tw/2)),ty=Math.max(0,sy-27);
      ctx.fillStyle=c('raised');ctx.fillRect(tx,ty,tw,20);ctx.fillStyle=c('text');ctx.textAlign='left';ctx.fillText(label,tx+7,ty+10);
    }
  }
  canvas.onpointermove=e=>{cursor=e.offsetX;paint()};canvas.onpointerleave=()=>{cursor=null;paint()};
  const observer=new ResizeObserver(paint);observer.observe(canvas);chartObservers.set(canvas,observer);
  canvas.addEventListener('ghost-theme',paint);paint();
}
export function zoneMap(canvas,zones,draw,onSelect){
  let scale=1,dx=0,dy=0,drag=null,project;
  function paint(){
    if(!canvas.isConnected||!zones.length)return;
    const {ctx,w,h,c}=surface(canvas);
    const xs=zones.map(z=>z.longitude),ys=zones.map(z=>z.latitude);
    const ext={l:Math.min(...xs)-.016,r:Math.max(...xs)+.016,b:Math.min(...ys)-.012,t:Math.max(...ys)+.011};
    const point=z=>[(w*(z.longitude-ext.l)/(ext.r-ext.l)-w/2)*scale+w/2+dx,
                    (h*(ext.t-z.latitude)/(ext.t-ext.b)-h/2)*scale+h/2+dy];
    project=point;
    ctx.fillStyle=c('bg');ctx.fillRect(0,0,w,h);
    ctx.lineWidth=1;ctx.strokeStyle=c('line');
    for(let x=0;x<w;x+=32){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke()}
    for(let y=0;y<h;y+=32){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke()}
    draw({ctx,w,h,c,point,zones});
  }
  canvas.addEventListener('wheel',e=>{e.preventDefault();scale=Math.max(.8,Math.min(3.25,scale*(e.deltaY<0?1.13:.89)));paint()},{passive:false});
  canvas.addEventListener('pointerdown',e=>{drag=[e.clientX-dx,e.clientY-dy,e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)});
  canvas.addEventListener('pointermove',e=>{if(drag){dx=e.clientX-drag[0];dy=e.clientY-drag[1];paint()}});
  canvas.addEventListener('pointerup',e=>{
    if(drag&&project&&onSelect&&Math.hypot(e.clientX-drag[2],e.clientY-drag[3])<5){
      const rect=canvas.getBoundingClientRect();
      const hit=zones.map(zone=>{const [x,y]=project(zone);return {zone,distance:Math.hypot(x-e.clientX+rect.left,y-e.clientY+rect.top)}})
        .sort((a,b)=>a.distance-b.distance)[0];
      if(hit?.distance<18)onSelect(hit.zone);
    }
    drag=null;
  });
  canvas.addEventListener('pointercancel',()=>{drag=null});
  canvas.addEventListener('ghost-theme',paint);
  const observer=new ResizeObserver(paint);observer.observe(canvas);
  paint();
  return {paint,zoom(f){scale=Math.max(.8,Math.min(3.25,scale*f));paint()},reset(){scale=1;dx=0;dy=0;paint()},dispose(){observer.disconnect()}};
}
export function drawZones({ctx,c,point,zones},value=()=>null,appearance={}){
  for(const z of zones){
    const [x,y]=point(z),v=value(z);
    ctx.strokeStyle=v==null?c('border'):v>=0?c('mint'):c('amber');ctx.fillStyle=appearance.fill?.(v,z)??c('surface');
    ctx.beginPath();ctx.arc(x,y,appearance.radius?.(v,z)??7,0,Math.PI*2);ctx.fill();ctx.stroke();
    ctx.fillStyle=c('text');ctx.font='11px Arial';const name=z.name.replace(' downtown','');
    const width=ctx.measureText(name).width;
    ctx.fillText(name,Math.max(4,Math.min(x+10,ctx.canvas.clientWidth-width-5)),Math.max(12,y-6));
  }
}
