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
export function safeMarkdown(target,raw){
  target.replaceChildren();let list=null,block=null;
  for(const line of raw.split('\n')){
    if(line.startsWith('```')){
      if(block){target.append(block);block=null}else block=document.createElement('pre');
      continue;
    }
    if(block){block.textContent+=line+'\n';continue}
    if(!line.trim()){list=null;continue}
    const md=line.match(/^(#{1,5})\s+(.*)$/);
    if(md){const node=document.createElement(md[1].length===1?'h2':'h3');node.textContent=md[2];target.append(node);list=null;continue}
    const item=line.match(/^\s*[-*]\s+(.*)$/);
    if(item){if(!list){list=document.createElement('ul');target.append(list)}const li=document.createElement('li');li.textContent=item[1];list.append(li);continue}
    list=null;const p=document.createElement('p');
    const matches=[...line.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)];let offset=0;
    for(const m of matches){p.append(line.slice(offset,m.index));if(/^https?:\/\//.test(m[2])){const a=document.createElement('a');a.href=m[2];a.rel='noreferrer';a.textContent=m[1];p.append(a)}else p.append(m[1]);offset=m.index+m[0].length}
    p.append(line.slice(offset));target.append(p);
  }
}
export async function watchJob(id,container,onComplete,{compact=false}={}){
  sessionStorage.setItem('ghost-current-job',id);
  let activities=false,alive=true,completed=false;
  container.innerHTML='<div class="row"><span class="tag sim" id="job-state">Queued</span><span class="mono">'+esc(id)+'</span>'+
      button('job-cancel','Cancel')+(!compact?button('job-activity','Show activity'):'')+'</div><progress class="progress section-gap" id="job-progress" max="100"></progress><div id="job-events" class="section-gap"></div>';
  const cancel=container.querySelector('#job-cancel'),progress=container.querySelector('#job-progress');
  cancel.onclick=async()=>{cancel.disabled=true;try{await api('/jobs/'+id+'/cancel',{})}catch(e){problem(container.querySelector('#job-events'),e)}};
  if(!compact)container.querySelector('#job-activity').onclick=()=>{activities=!activities;container.querySelector('#job-activity').textContent=activities?'Hide activity':'Show activity';refresh()};
  async function refresh(){
    try{
      const [job,events]=await Promise.all([api('/jobs/'+id),api('/jobs/'+id+'/events')]);
      if(!alive||!container.isConnected)return;
      container.querySelector('#job-state').textContent=job.cancel_requested&&job.status==='running'?'Cancellation requested':nice(job.status);
      const cohorts=events.filter(e=>e.state==='cohort_finished').at(-1);
      if(cohorts){progress.max=cohorts.payload.total;progress.value=cohorts.payload.completed;}
      const terminal=!['queued','running'].includes(job.status);
      if(terminal){progress.max=100;progress.value=100;cancel.disabled=true}
      if(activities||terminal&&job.status!=='completed'){
        container.querySelector('#job-events').innerHTML=table(['Step','Activity'],events.map(e=>[e.sequence,nice(e.state)+' '+(e.payload.rationale||e.payload.tool||e.payload.category||'')]),'tall');
      }else{
        const last=events.at(-1);
        container.querySelector('#job-events').textContent=last?nice(last.state)+(cohorts?' · '+cohorts.payload.completed+'/'+cohorts.payload.total+' cohorts':''):'Waiting for worker';
      }
      if(terminal&&!completed){completed=true;await onComplete(job)}
      if(!terminal)setTimeout(refresh,350);
    }catch(e){if(container.isConnected)problem(container,e)}
  }
  await refresh();
  return ()=>{alive=false};
}
