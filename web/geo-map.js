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
let detailedStreets;

function loadStreets() {
  if (!detailedStreets) {
    const request=new AbortController();
    const deadline=setTimeout(()=>request.abort(),4500);
    detailedStreets = fetch('/api/v1/geography/west-la', {signal:request.signal})
      .then(response => {
        if (!response.ok) throw new Error('Local street detail unavailable');
        return response.json();
      }).then(paths => {
        if (!Array.isArray(paths) || paths.length < majorStreets.length) throw new Error('Invalid street detail');
        return paths;
      }).catch(error => {
        detailedStreets = null;
        throw error;
      }).finally(()=>clearTimeout(deadline));
  }
  return detailedStreets;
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

export function geographicMap(container, zones, {inspect, compact=false, reference}={}) {
  const L = window.L;
  const frame = container.closest('.geo-wrap');
  const status = frame.querySelector('.geo-status');
  const map = L.map(container, {
    zoomSnap:.25, minZoom:reference?8:10, maxZoom:17, scrollWheelZoom:false,
    zoomControl:true, attributionControl:true, fadeAnimation:false, zoomAnimation:false,
    markerZoomAnimation:false,
    maxBounds:reference?[[33.81,-118.78],[34.33,-118.11]]:[[33.91,-118.62],[34.17,-118.29]], maxBoundsViscosity:.8,
  });
  map.attributionControl.setPrefix(false).addAttribution(
    '<a href="https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2025.html">U.S. Census Bureau · TIGER/Line 2025</a>');
  const streets = L.layerGroup().addTo(map);
  const labels = L.layerGroup().addTo(map);
  const simulation = L.layerGroup().addTo(map);
  const baseRenderer = L.canvas({padding:.25});
  const bounds = L.latLngBounds(BOUNDS);
  const study = L.latLngBounds(zones.map(position));
  let disposed = false, selection = null;
  const markers = Object.create(null);
  const reset = () => map.fitBounds(reference?.ring ?? DEFAULT_VIEW,{padding:[14,18],animate:false});
  const fit = () => map.fitBounds(study.isValid()?study.pad(.16):bounds,{padding:[25,24],animate:false});
  frame.querySelector('.geo-reset').onclick = reset;
  frame.querySelector('.geo-fit').onclick = fit;
  reset();

  function drawRoads(paths, detail) {
    streets.clearLayers();
    const local = paths.filter(row=>row[0]===1).map(row=>row[2]);
    const arterial = paths.filter(row=>row[0]===2).map(row=>row[2]);
    const highway = paths.filter(row=>row[0]===3).map(row=>row[2]);
    const css = getComputedStyle(container);
    const color = name=>css.getPropertyValue('--geo-'+name).trim();
    const add = (lines, options) => {
      if (lines.length) L.polyline(lines,{renderer:baseRenderer,interactive:false,smoothFactor:1.2,...options}).addTo(streets);
    };
    add(local,{color:color('local'),weight:map.getZoom()>=13.5?1.45:.8,opacity:.8});
    add(arterial,{color:color('case'),weight:3.8,opacity:.9});
    add(arterial,{color:color('arterial'),weight:2.15,opacity:1});
    add(highway,{color:color('case'),weight:5,opacity:1});
    add(highway,{color:color('highway'),weight:3.1,opacity:1});
    labels.clearLayers();
    if(map.getZoom()>=12){
      const longest = new Map();
      for (const [,name,line] of paths) {
        if(!ROAD_LABELS.has(name))continue;
        const middle=line[Math.floor(line.length/2)];
        if(!bounds.contains(middle)||!map.getBounds().pad(-.05).contains(middle))continue;
        const length=line.slice(1).reduce((total,point,i)=>total+Math.hypot(point[0]-line[i][0],point[1]-line[i][1]),0);
        if(length>(longest.get(name)?.length||0))longest.set(name,{middle,length});
      }
      for(const [name,{middle}] of longest){
        L.tooltip({permanent:true,direction:'center',className:'geo-road-label',opacity:1})
          .setLatLng(middle).setContent(text(name.replace('I- ','I-'))).addTo(labels);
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
  const zoneLayer = L.layerGroup().addTo(map);
  const names = L.layerGroup().addTo(map);
  if(reference){
    L.polygon(reference.ring,{className:'study-reference-ring',color:'#876334',weight:2,
      dashArray:'7 5',fill:false,interactive:false}).addTo(zoneLayer);
    L.rectangle(reference.street_bounds,{className:'study-street-extent',color:'#4f7157',weight:1.4,
      dashArray:'3 3',fill:false,interactive:false}).addTo(zoneLayer);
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
  let paths=majorStreets, detail='fallback';
  function redraw(){drawRoads(paths,detail)}
  let redrawTimer;
  const settle=()=>{clearTimeout(redrawTimer);redrawTimer=setTimeout(()=>{if(!disposed){redraw();showNames()}},75)};
  map.on('zoomend moveend',settle);
  const resize=new ResizeObserver(()=>{if(!disposed){map.invalidateSize({pan:false});showNames()}});
  resize.observe(container);
  const theme=new MutationObserver(redraw);
  theme.observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  redraw();
  showNames();
  status.textContent='Major streets · local map';
  loadStreets().then(data=>{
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
