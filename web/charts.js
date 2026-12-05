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
