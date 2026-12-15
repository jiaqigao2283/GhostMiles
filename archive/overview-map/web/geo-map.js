import {majorStreets} from './geography/west-la-fallback.js';

const BOUNDS = [[33.981, -118.537], [34.107, -118.361]];
const DEFAULT_VIEW = [[34.009, -118.518], [34.088, -118.374]];
const ROAD_LABELS = new Set([
  'I- 10', 'I- 405', 'Wilshire Blvd', 'Sunset Blvd', 'Santa Monica Blvd',
  'Olympic Blvd', 'Pico Blvd', 'Venice Blvd', 'Pacific Coast Hwy', 'Sepulveda Blvd',
]);
const PLACE_LABELS = {
  campus:'UCLA campus', village:'Westwood Village', brentwood:'Brentwood',
  santa_monica:'Santa Monica', beverly_hills:'Beverly Hills', century:'Century City',
  culver_city:'Culver City', sawtelle:'Sawtelle',
};
const SHORT_LABELS = new Set(['campus', 'village', 'santa_monica', 'beverly_hills', 'culver_city']);
const ATLAS_PLACES = [
  ['Brentwood', [34.056,-118.484]],
  ['Bel Air',[34.097,-118.449]],
  ['Santa Monica',[34.021,-118.493]],
  ['Beverly Hills',[34.075,-118.399]],
  ['Century City',[34.057,-118.412]],
  ['Culver City',[34.019,-118.397]],
  ['Marina del Rey',[33.981,-118.451]],
];
const streetRequests = new Map();

function loadStreets(url, minimumPaths) {
  if (!streetRequests.has(url)) {
    const request = new AbortController();
    const deadline = setTimeout(() => request.abort(), 4500);
    const pending = fetch(url, {signal: request.signal})
      .then(response => {
        if (!response.ok) throw new Error('Local street detail unavailable');
        return response.json();
      }).then(paths => {
        if (!Array.isArray(paths) || paths.length < minimumPaths) throw new Error('Invalid street detail');
        return paths;
      }).catch(error => {
        streetRequests.delete(url);
        throw error;
      }).finally(() => clearTimeout(deadline));
    streetRequests.set(url, pending);
  }
  return streetRequests.get(url);
}

function text(value) {
  const node = document.createElement('span');
  node.textContent = value;
  return node;
}

export function position(zone) {
  return [zone.latitude, zone.longitude];
}

export function geoMarkup(id, label) {
  return '<div class="geo-wrap" id="'+id+'-frame"><div id="'+id+'" class="geo-map map" role="region" aria-label="'+label+'"></div>'+
    '<div class="geo-footer"><button type="button" class="button geo-reset">Reset view</button>'+
    '<button type="button" class="button geo-fit">Fit study region</button>'+
    '<output class="source geo-status" aria-live="polite">Loading local streets…</output></div></div>';
}

export function geographicMap(container, zones, {inspect, compact=false, reference, atlas}={}) {
  const L = window.L;
  const frame = container.closest('.geo-wrap');
  const status = frame.querySelector('.geo-status');
  const map = L.map(container, {
    zoomSnap:.25, minZoom:reference?8:10, maxZoom:17, scrollWheelZoom:false,
    zoomControl:true, attributionControl:true, fadeAnimation:false, zoomAnimation:false,
    markerZoomAnimation:false,
    maxBounds:atlas?atlas.bounds:[[33.91,-118.62],[34.17,-118.29]], maxBoundsViscosity:.8,
  });
  map.attributionControl.setPrefix(false).addAttribution(
    '<a href="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html">U.S. Census Bureau · TIGER/Line 2025</a>');
  const streets = L.layerGroup().addTo(map);
  const labels = L.layerGroup().addTo(map);
  const simulation = L.layerGroup().addTo(map);
  const baseRenderer = L.canvas({padding:.25});
  const bounds = L.latLngBounds(atlas?.bounds ?? BOUNDS);
  const study = L.latLngBounds(zones.map(position));
  let disposed = false, selection = null;
  const markers = Object.create(null);
  let camera='reference', adjustingCamera=false;
  const reset = () => focus('reference');
  const fit = () => focus('zones');
  function focus(mode) {
    camera=mode;
    adjustingCamera=true;
    const area=mode==='zones'?(study.isValid()?study.pad(.16):bounds):(reference?.ring??DEFAULT_VIEW);
    try{map.fitBounds(area,{padding:[18,18],animate:false})}
    finally{adjustingCamera=false}
  }
  frame.querySelector('.geo-reset').onclick = reset;
  frame.querySelector('.geo-fit').onclick = fit;
  function limitZoom() {
    if(atlas){
      // Recalculate against the base minimum so a desktop minimum cannot clamp a mobile fit.
      map.setMinZoom(8);
      const cover=map.getBoundsZoom(bounds,true);
      const fitReference=map.getBoundsZoom(reference.ring,false,L.point(36,36));
      map.setMinZoom(Math.min(cover,fitReference));
    }
  }
  limitZoom();
  reset();
  if(atlas)map.on('dragstart zoomstart',()=>{if(!adjustingCamera)camera='manual'});
  const context = atlas ? atlasLayers(L, map, atlas, reference) : null;

  let roadStyle;
  function drawRoads(paths, detail) {
    const style = [detail, document.documentElement.dataset.theme, map.getZoom() >= 13.5].join('/');
    if(!atlas || roadStyle!==style){
      roadStyle=style;
      streets.clearLayers();
      const local = paths.filter(row=>row[0]===1).map(row=>row[2]);
      const arterial = paths.filter(row=>row[0]===2).map(row=>row[2]);
      const highway = paths.filter(row=>row[0]===3).map(row=>row[2]);
      const css = getComputedStyle(container);
      const color = name=>css.getPropertyValue('--geo-'+name).trim();
      const add = (lines, options) => {
        if (lines.length) L.polyline(lines,{renderer:baseRenderer,interactive:false,smoothFactor:1.2,...options}).addTo(streets);
      };
      add(local,{color:color('local'),weight:map.getZoom()>=13.5?1.45:.76,opacity:atlas?1:.8});
      add(arterial,{color:color('case'),weight:3.8,opacity:.9});
      add(arterial,{color:color('arterial'),weight:2.15,opacity:1});
      add(highway,{color:color('case'),weight:5,opacity:1});
      add(highway,{color:color('highway'),weight:atlas?2.5:3.1,opacity:1});
    }
    labels.clearLayers();
    if(map.getZoom()>=12){
      const longest = new Map();
      for (const [,name,line] of paths) {
        if(!ROAD_LABELS.has(name))continue;
        const middle=line[Math.floor(line.length/2)];
        if(!bounds.contains(middle)||!map.getBounds().pad(-.05).contains(middle))continue;
        if(atlas&&!/^I-/.test(name)){
          const point=map.latLngToContainerPoint(middle);
          const labels=[...ATLAS_PLACES.map(([,place])=>place),reference.ring[34]];
          if(labels.some(place=>point.distanceTo(map.latLngToContainerPoint(place))<46))continue;
        }
        const length=line.slice(1).reduce((total,point,i)=>total+Math.hypot(point[0]-line[i][0],point[1]-line[i][1]),0);
        if(length>(longest.get(name)?.length||0))longest.set(name,{middle,length});
      }
      for(const [name,{middle}] of longest){
        const shield=atlas&&/^I-/.test(name);
        L.tooltip({permanent:true,direction:'center',className:shield?'atlas-interstate':'geo-road-label',opacity:1})
          .setLatLng(middle).setContent(text(shield?name.replace(/^I-\s*/, ''):name.replace('I- ','I-'))).addTo(labels);
      }
    }
    container.dataset.basemap = detail;
    container.dataset.streetPaths = String(paths.length);
  }

  function zoneStyle(zone, appearance) {
    const chosen=selection===zone.id, known=appearance?.available!==false;
    return {radius:appearance?.radius??(chosen?7:4),color:known?'var(--geo-zone-border)':'var(--geo-missing)',
      weight:chosen?2.6:1.2,fillColor:appearance?.color??'var(--geo-zone)',fillOpacity:known?(appearance?.opacity??.9):0};
  }
  const zoneLayer = L.layerGroup();
  if(!atlas)zoneLayer.addTo(map);
  const names = L.layerGroup().addTo(map);
  if(context){
    context.controls(zoneLayer);
    frame.querySelector('.geo-fit').textContent='Fit modeled zones';
  }
  for (const zone of zones) {
    const circle=L.circleMarker(position(zone),{
      ...zoneStyle(zone),
      ...(reference&&zone.id==='campus'?{radius:7,weight:2}:{}),
    }).addTo(zoneLayer);
    circle.bindTooltip(text(zone.name),{direction:'top',className:'geo-popup'});
    if(inspect){
      const hit=circle.getElement();
      hit.setAttribute('tabindex','0');hit.setAttribute('role','button');hit.setAttribute('aria-label','Inspect '+zone.name);
      hit.addEventListener('keydown',event=>{
        if(event.key==='Enter'||event.key===' '){event.preventDefault();event.stopPropagation();inspect(zone);}
      });
      circle.on('click',()=>inspect(zone));
    }
    markers[zone.id]=circle;
  }
  function showZones(get, selected) {
    selection=selected;
    for(const zone of zones){
      const appearance=get(zone);
      markers[zone.id].setStyle(zoneStyle(zone,appearance)).setRadius(zoneStyle(zone,appearance).radius);
      markers[zone.id].setTooltipContent(text(appearance?.text??zone.name));
    }
  }
  function showNames(){
    names.clearLayers();
    if(atlas){atlasNames(L,map,names,zones,container);return;}
    const short=container.clientWidth<500;
    for(const zone of zones){
      const label=PLACE_LABELS[zone.id];
      if(!label || (reference&&map.getZoom()<12&&zone.id!=='campus') || ((short || compact&&container.clientWidth<570) && !SHORT_LABELS.has(zone.id)))continue;
      const point=map.latLngToContainerPoint(position(zone));
      const right=point.x<container.clientWidth-105;
      const dy=zone.id==='century'?14:zone.id==='beverly_hills'?-10:0;
      L.tooltip({permanent:true,direction:right?'right':'left',offset:[right?8:-8,dy],className:'geo-place-label',opacity:1})
        .setLatLng(position(zone)).setContent(text(label)).addTo(names);
    }
  }
  let paths=atlas?.roads ?? majorStreets, detail='fallback';
  function redraw(){drawRoads(paths,detail)}
  let redrawTimer;
  const settle=()=>{clearTimeout(redrawTimer);redrawTimer=setTimeout(()=>{if(!disposed){redraw();showNames()}},75)};
  map.on('zoomend moveend',settle);
  const resize=new ResizeObserver(()=>{
    if(disposed)return;
    const previous=camera;
    map.invalidateSize({pan:false});
    limitZoom();
    if(atlas&&previous!=='manual')focus(previous);
    showNames();
  });
  resize.observe(container);
  const theme=new MutationObserver(redraw);
  theme.observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  redraw();
  showNames();
  status.textContent='Major streets · local map';
  loadStreets(atlas?'/editorial/atlas-streets.json':'/api/v1/geography/west-la',paths.length).then(data=>{
    if(disposed)return;
    paths=data;detail='detailed';redraw();
    status.textContent='Street detail · local map';
  }).catch(()=>{
    if(!disposed)status.textContent='Street detail unavailable · showing local major roads';
  });
  return {map,L,simulation,showZones,fit,reset,zoom(factor){map.setZoom(map.getZoom()+Math.log2(factor))},
    dispose(){
      if(disposed)return;
      disposed=true;clearTimeout(redrawTimer);resize.disconnect();theme.disconnect();map.remove();
    }};
}

function atlasNames(L,map,layer,zones,container){
  const anchor=(name,point,style='')=>{
    if(!map.getBounds().pad(-.08).contains(point))return;
    const {x}=map.latLngToContainerPoint(point);
    const labelPadding=name.length*(style?4:3.5);
    if(x<labelPadding||x>container.clientWidth-labelPadding)return;
    L.tooltip({direction:'center',permanent:true,opacity:1,className:'atlas-place '+style})
      .setLatLng(point).setContent(text(name)).addTo(layer);
  };
  anchor('Pacific Ocean',[34.005,-118.552],'atlas-ocean-label');
  anchor('Santa Monica Mountains',[34.122,-118.526],'atlas-natural-label');
  for(const [name,point] of ATLAS_PLACES){
    if(container.clientWidth<520 && ['Century City','Bel Air','Marina del Rey'].includes(name))continue;
    anchor(name,point);
  }
  if(map.getZoom()>=12.5){
    const westwood=zones.find(zone=>zone.id==='village');
    if(westwood)anchor('Westwood',position(westwood));
  }
}

function atlasLayers(L,map,atlas,reference){
  const pane=(name,index)=>{
    const element=map.createPane(name);
    element.style.zIndex=index;
    element.style.pointerEvents='none';
  };
  pane('landscape',240);pane('parks',245);pane('water',250);pane('reference',405);
  // The landscape raster comes from Open Data elevation samples, with live vector overlays.
  if(atlas.relief){
    L.imageOverlay(atlas.relief,atlas.bounds,{pane:'landscape',className:'atlas-relief',interactive:false}).addTo(map);
    map.attributionControl.addAttribution('<a href="https://registry.opendata.aws/terrain-tiles/">Mapzen · USGS terrain</a>');
  }
  const shapes=(rows,name,klass)=>rows.forEach(([,rings])=>
    L.polygon(rings,{pane:name,className:klass,stroke:false,fillOpacity:1,interactive:false}).addTo(map));
  shapes(atlas.parks,'parks','atlas-park');
  shapes(atlas.water,'water','atlas-water');
  L.control.scale({metric:false,imperial:true,maxWidth:130}).addTo(map);
  const radius=L.layerGroup([
    L.polygon(reference.ring,{pane:'reference',className:'study-reference-ring',weight:2,
      dashArray:'7 5',fillOpacity:.10,interactive:false}),
    L.tooltip({permanent:true,direction:'right',opacity:1,className:'atlas-distance-label'})
      .setLatLng(reference.ring[34]).setContent(text('5 miles')),
  ]).addTo(map);
  const coverage=L.layerGroup([
    L.rectangle(atlas.bounds,{pane:'reference',className:'study-street-extent',weight:1.5,
      dashArray:'3 3',fillOpacity:.04,interactive:false}),
  ]);
  L.circleMarker(reference.center,{pane:'reference',radius:8,color:'#f8f7f2',fillColor:'#105641',
    fillOpacity:1,weight:2.5,interactive:false}).addTo(map);
  L.tooltip({permanent:true,direction:'top',opacity:1,offset:[0,-8],className:'atlas-ucla-label'})
    .setLatLng(reference.center).setContent(text('UCLA')).addTo(map);

  return {controls(zones){
    const layers=L.control({position:'topright'});
    layers.onAdd=()=>{
      const form=L.DomUtil.create('fieldset','atlas-controls');
      form.setAttribute('aria-label','Map layers');
      L.DomEvent.disableClickPropagation(form);
      L.DomEvent.disableScrollPropagation(form);
      for(const [title,layer,style,selected] of [
        ['Study area (5 miles)',radius,'radius',true],
        ['Street data coverage',coverage,'street',false],
        ['Modeled zones (10)',zones,'zone',false],
      ]){
        const label=document.createElement('label');
        const toggle=document.createElement('input');
        toggle.type='checkbox';toggle.checked=selected;
        const swatch=document.createElement('span');
        swatch.className='atlas-swatch '+style;swatch.setAttribute('aria-hidden','true');
        toggle.onchange=()=>toggle.checked?layer.addTo(map):layer.remove();
        label.append(toggle,swatch,document.createTextNode(title));
        form.append(label);
      }
      return form;
    };
    layers.addTo(map);
  }};
}
