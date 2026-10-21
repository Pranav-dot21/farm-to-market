import {useEffect,useRef,useState} from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {Market,Price,summarize,directionsURL} from '../../lib/market';
import {useLanguage} from '../../context/LanguageContext';
import {Card,Button,Notice,Money} from './shared';

export default function MarketAreasMap({markets,prices,onSelect}:{markets:Market[];prices:Price[];onSelect:(id:number)=>void}) {
 const {t,locale}=useLanguage();const node=useRef<HTMLDivElement>(null);const map=useRef<L.Map|null>(null);const [tileError,setTileError]=useState(false);
 useEffect(()=>{
  if(!node.current||!markets.length)return;
  setTileError(false);
  const instance=L.map(node.current,{scrollWheelZoom:false}).setView([22,79],5);map.current=instance;
  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).on('tileerror',()=>setTileError(true)).addTo(instance);
  const bounds:L.LatLngExpression[]=[];
  markets.forEach((market,index)=>{
   const coords:L.LatLngExpression=[market.coordinates.lat,market.coordinates.lng];bounds.push(coords);
   const nearby=markets.filter(m=>Math.abs(m.coordinates.lat-market.coordinates.lat)<1.2&&Math.abs(m.coordinates.lng-market.coordinates.lng)<1.2);
   const labelOffset=(nearby.findIndex(m=>m.id===market.id)-(nearby.length-1)/2)*36;
   const marker=L.marker(coords,{icon:L.divIcon({className:'market-area-pin',html:`<span style="transform:translateX(${labelOffset}px)">${index+1}</span>`,iconSize:[32,32],iconAnchor:[16,16]}),title:market.name+' · '+market.location,alt:market.name,keyboard:true}).addTo(instance);
   const popup=document.createElement('div');const heading=document.createElement('strong');heading.textContent=market.name;popup.append(heading);
   const detail=document.createElement('p');const stat=summarize(prices,market.name);detail.textContent=market.location+' · '+t('currentPrice')+': '+(stat.current?new Intl.NumberFormat(locale,{style:'currency',currency:'INR'}).format(stat.current)+'/kg':t('noData'));popup.append(detail);
   const button=document.createElement('button');button.className='market-popup-button';button.textContent=t('view');button.onclick=()=>onSelect(market.id);popup.append(button);
   const link=document.createElement('a');link.textContent=t('openMap');link.href='https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(market.name+', '+market.location+', India');link.target='_blank';link.rel='noopener noreferrer';popup.append(link);marker.bindPopup(popup);
   marker.getElement()?.setAttribute('aria-label',market.name+' · '+market.location);
  });
  instance.fitBounds(L.latLngBounds(bounds),{padding:[35,35],maxZoom:10});
  const observer=new ResizeObserver(()=>instance.invalidateSize());observer.observe(node.current);
  return()=>{observer.disconnect();instance.remove();map.current=null;};
 },[markets,prices,locale]);
 return <Card title={t('marketAreas')}><Notice>{t('publishedMapNote')}</Notice>
  {tileError&&<Notice error>{t('mapTilesError')}</Notice>}
  <div ref={node} className="market-areas-map" role="region" aria-label={t('marketAreas')}/>
  <Button onClick={()=>{if(markets.length)map.current?.fitBounds(L.latLngBounds(markets.map(m=>[m.coordinates.lat,m.coordinates.lng] as [number,number])),{padding:[35,35],maxZoom:10});}}>{t('showAllAreas')} · {markets.length.toLocaleString(locale)}</Button>
  <ol className="market-area-list">{markets.map((market,index)=><li key={market.id}><span className="market-area-number">{index+1}</span><div><strong>{market.name}</strong><p>{market.location} · {summarize(prices,market.name).history.length?<><Money value={summarize(prices,market.name).current}/>/kg</>:t('noData')}</p><div className="market-area-actions"><button onClick={()=>onSelect(market.id)}>{t('view')}</button><a href={'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(market.name+', '+market.location+', India')} target="_blank" rel="noopener noreferrer">{t('openMap')}</a><a href={directionsURL(market.name+', '+market.location+', India')} target="_blank" rel="noopener noreferrer">{t('directions')}</a></div></div></li>)}</ol>
 </Card>;
}

