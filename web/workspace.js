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
