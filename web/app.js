import {analysisDashboard} from './analysis.js';
import {editorialOverview} from './editorial/overview.js';
import {el,problem} from './workspace.js';
const main=el('main');
let generation=0,disposers=[];
function clean(){disposers.forEach(f=>f());disposers=[]}
function loading(target){target.innerHTML='<p class="empty">Loading approved research data…</p>'}
const pages={
  overview:['Overview','',editorialOverview,''],
  data:['Data Analysis','Explore observed Waymo mileage, trips and reporting coverage.',analysisDashboard,'Observed data'],
};
async function route(){
  clean();const version=++generation;
  const key=location.hash.slice(1).split('/')[0];
  const name=['data','analysis','data-analysis'].includes(key)?'data':'overview',p=pages[name];
  document.querySelectorAll('[data-page]').forEach(a=>{const active=a.dataset.page===name;a.classList.toggle('active',active);if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  document.title='GhostMiles · '+p[0];
  document.querySelector('meta[name="description"]').content=p[1]||'An independent, data-driven investigation into Waymo’s empty miles, operational patterns, and fleet efficiency using California deployment reports.';
  main.setAttribute('aria-busy','true');
  main.classList.toggle('publication-main',name==='overview');
  main.classList.toggle('analysis-main',name==='data');
  if(name==='overview'||name==='data')main.innerHTML='<div id="body"></div>';
  const body=el('body');
  loading(body);
  try{if(name==='overview')await editorialOverview(body,disposers);else await analysisDashboard(body,disposers)}
  catch(e){if(body.isConnected)problem(body,e)}
  if(version===generation)main.setAttribute('aria-busy','false');
}
const theme=document.documentElement;
const appearance=el('appearance');
function applyTheme(value){
  theme.dataset.theme=value;
  appearance.textContent=value==='dark'?'Light mode':'Dark mode';
  appearance.setAttribute('aria-label',appearance.textContent+'; toggle appearance');
  appearance.setAttribute('aria-pressed',String(value==='dark'));
  document.querySelectorAll('canvas').forEach(c=>c.dispatchEvent(new Event('ghost-theme')));
}
applyTheme(localStorage.getItem('ghost-editorial-theme')==='dark'?'dark':'light');
appearance.onclick=()=>{
  const value=theme.dataset.theme==='dark'?'light':'dark';
  localStorage.setItem('ghost-editorial-theme',value);
  applyTheme(value);
};
document.querySelector('.skip').addEventListener('click',event=>{
  event.preventDefault();
  main.focus();
  main.scrollIntoView({block:'start'});
});
window.addEventListener('hashchange',route);route();
