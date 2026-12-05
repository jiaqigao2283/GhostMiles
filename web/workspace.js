export const el=(id)=>document.getElementById(id);
export const esc=(v)=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
export const num=(v,d=0)=>v==null?'—':Number(v).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
export const pct=(v,d=1)=>v==null?'—':num(v*100,d)+'%';
export const money=(v,d=0)=>v==null?'—':(v<0?'−':'')+'$'+num(Math.abs(v),d);
export const signed=(v,d=1)=>v==null?'—':(v>0?'+':v<0?'−':'')+num(Math.abs(v),d);
export const tag=(kind,label)=>'<span class="tag '+kind+'">'+esc(label)+'</span>';
export const opt=(value,label,chosen)=>'<option value="'+esc(value)+'"'+(value===chosen?' selected':'')+'>'+esc(label)+'</option>';
export const stat=(label,val,sub)=>'<div class="metric"><div class="label">'+esc(label)+'</div><strong>'+esc(val)+'</strong><small>'+esc(sub)+'</small></div>';
export const table=(headers,rows,more='')=>'<div class="table-wrap '+more+'"><table><thead><tr>'+headers.map(x=>'<th scope="col">'+esc(x)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+esc(x)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
export const metricLabels={total_miles:'Total fleet miles',served_rate:'Passenger completion',contribution:'Modeled contribution',completely_empty_miles:'Completely empty miles',empty_miles:'Empty miles',traction_kwh:'Traction energy',parcels_delivered:'Delivered packages',wait_p95_served_s:'Served wait P95',resolution_mean_s:'All-request resolution'};
export const nice=(v)=>String(v??'').replaceAll('_',' ').replace(/^./,c=>c.toUpperCase());
export const button=(id,label,primary=false)=>'<button type="button" class="button '+(primary?'primary':'')+'" id="'+id+'">'+esc(label)+'</button>';
export async function api(path,payload){
  const res=await fetch('/api/v1'+path,payload===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const body=await res.json();
  if(!res.ok)throw Error(body.error?.message??'The local service could not complete this request.');
  return body;
}
export function problem(target,error){target.innerHTML='<div class="error" role="alert">'+esc(error.message||error)+'</div>'}
export function hero(title,description,actions='',eyebrow=''){
  return '<section class="hero"><div>'+(eyebrow?'<span class="eyebrow">'+esc(eyebrow)+'</span>':'')+
    '<h1>'+esc(title)+'</h1><p>'+esc(description)+'</p></div>'+actions+'</section>';
}
export function panel(title,desc,content,action=''){
  return '<section class="panel"><div class="panel-head"><div><h2>'+esc(title)+'</h2>'+(desc?'<p>'+esc(desc)+'</p>':'')+'</div>'+action+'</div>'+content+'</section>';
}
export function field(label,name,input){return '<label>'+esc(label)+input.replace('<input','<input name="'+name+'"').replace('<select','<select name="'+name+'"')+'</label>'}
export function readForm(form,numeric=[]){
  const data=Object.fromEntries(new FormData(form));
  numeric.forEach(k=>{if(k in data)data[k]=Number(data[k])});
  return data;
}
function inlineMarkdown(target,text,resolveLink){
  const pattern=/`([^`]+)`|\*\*([^*]+)\*\*|\*([^*]+)\*|\[([^\]]+)\]\(([^)]+)\)|\\\((.*?)\\\)/g;
  let offset=0;
  for(const match of text.matchAll(pattern)){
    target.append(text.slice(offset,match.index));
    const [,code,strong,em,label,href,math]=match;
    let link;
    if(href){
      try { link=/^https?:\/\//i.test(href)?href:resolveLink?.(href); }
      catch { link=undefined; }
    }
    if(href&&!link)target.append(label);
    else{
      const node=document.createElement(code?'code':strong?'strong':em?'em':math?'code':'a');
      node.textContent=code??strong??em??math??label;
      if(link){node.href=link;node.rel='noreferrer'}
      if(math)node.setAttribute('aria-label','Mathematical expression: '+math);
      target.append(node);
    }
    offset=match.index+match[0].length;
  }
  target.append(text.slice(offset));
}

export function safeMarkdown(target,raw,resolveLink){
  const lines=raw.replaceAll('\r','').split('\n');
  const headings=[];
  const cells=line=>line.trim().replace(/^\||\|$/g,'').split('|').map(cell=>cell.trim());
  const put=(parent,tag,text)=>{
    const node=document.createElement(tag);inlineMarkdown(node,text,resolveLink);parent.append(node);return node;
  };
  target.replaceChildren();
  for(let i=0;i<lines.length;i++){
    const line=lines[i];
    if(!line.trim())continue;
    if(/^\s*```/.test(line)){
      const code=[];
      while(++i<lines.length&&!/^\s*```/.test(lines[i]))code.push(lines[i]);
      const pre=document.createElement('pre'), content=document.createElement('code');
      content.textContent=code.join('\n');pre.append(content);target.append(pre);continue;
    }
    const heading=line.match(/^(#{1,6})\s+(.+)$/);
    if(heading){
      const node=put(target,'h'+Math.min(6,heading[1].length+1),heading[2]);
      headings.push(node);continue;
    }
    if(line.trim().startsWith('|')&&lines[i+1]?.includes('|')&&cells(lines[i+1]).every(c=>/^:?-{3,}:?$/.test(c))){
      const wrap=document.createElement('div');wrap.className='table-wrap';
      const grid=document.createElement('table'),header=grid.createTHead().insertRow();
      for(const cell of cells(line))put(header,'th',cell).scope='col';
      const body=grid.createTBody();i+=2;
      while(i<lines.length&&lines[i].trim().startsWith('|')){
        const row=body.insertRow();for(const cell of cells(lines[i]))put(row,'td',cell);i++;
      }
      i--;wrap.append(grid);target.append(wrap);continue;
    }
    const item=line.match(/^\s*(?:([-*+])|(\d+)[.)])\s+(.+)/);
    if(item){
      const ordered=Boolean(item[2]), list=document.createElement(ordered?'ol':'ul');
      const matcher=ordered?/^\s*\d+[.)]\s+(.+)/:/^\s*[-*+]\s+(.+)/;
      do{put(list,'li',lines[i].match(matcher)[1]);i++}while(i<lines.length&&matcher.test(lines[i]));
      i--;target.append(list);continue;
    }
    if(/^>\s?/.test(line)){put(target,'blockquote',line.replace(/^>\s?/,''));continue}
    put(target,'p',line);
  }
  return headings;
}
export async function watchJob(id,container,onComplete,{compact=false}={}){
  sessionStorage.setItem('ghost-current-job',id);
  let activities=false, completed=false, failures=0, latest=[];
  container.innerHTML='<div class="row"><span class="tag sim" id="job-state">Queued</span><span class="mono">'+esc(id)+'</span>'+
    button('job-cancel','Cancel')+(!compact?button('job-activity','Show activity'):'')+'</div><progress class="progress section-gap" id="job-progress" max="100"></progress><div id="job-events" class="section-gap"></div>';
  const cancel=container.querySelector('#job-cancel');
  const progress=container.querySelector('#job-progress');
  const output=container.querySelector('#job-events');
  const state=container.querySelector('#job-state');
  cancel.onclick=async()=>{
    cancel.disabled=true;
    try{await api('/jobs/'+id+'/cancel',{})}
    catch(error){cancel.disabled=completed;problem(output,error)}
  };
  function showEvents(job){
    const cohorts=latest.filter(event=>event.state==='cohort_finished').at(-1);
    if(activities||completed&&job?.status!=='completed'){
      output.innerHTML=table(['Step','Activity'],latest.map(event=>[event.sequence,
        nice(event.state)+' '+(event.payload.rationale||event.payload.tool||event.payload.category||'')]),'tall');
    }else{
      const last=latest.at(-1);
      output.textContent=last?nice(last.state)+(cohorts?' · '+cohorts.payload.completed+'/'+cohorts.payload.total+' cohorts':''):'Waiting for worker';
    }
  }
  let latestJob;
  if(!compact){
    const toggle=container.querySelector('#job-activity');
    toggle.onclick=()=>{
      activities=!activities;
      toggle.textContent=activities?'Hide activity':'Show activity';
      showEvents(latestJob);
    };
  }
  async function poll(){
    if(!state.isConnected)return;
    try{
      const [job,events]=await Promise.all([api('/jobs/'+id),api('/jobs/'+id+'/events')]);
      if(!state.isConnected)return;
      failures=0;
      latest=events;
      latestJob=job;
      state.textContent=job.cancel_requested&&job.status==='running'?'Cancellation requested':nice(job.status);
      const cohorts=events.filter(event=>event.state==='cohort_finished').at(-1);
      if(cohorts){progress.max=cohorts.payload.total;progress.value=cohorts.payload.completed}
      completed=!['queued','running'].includes(job.status);
      if(completed){progress.max=100;progress.value=100;cancel.disabled=true}
      showEvents(job);
      if(completed)await onComplete(job);
      else setTimeout(poll,350);
    }catch(error){
      if(!state.isConnected)return;
      problem(output,error);
      if(!completed&&++failures<=3)setTimeout(poll,400*failures);
    }
  }
  await poll();
}
