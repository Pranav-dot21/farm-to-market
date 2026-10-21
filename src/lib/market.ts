import { useEffect, useState } from 'react';
import { api } from './api';
export interface Coordinates {lat:number;lng:number}
export interface Market {id:number;name:string;location:string;coordinates:Coordinates;spoilageRisk:string}
export interface Price {date:string;price:number;is_predicted:boolean;crop:string;market:string}
export function useCatalog(){
  const [crops,setCrops]=useState<{id:number;name:string}[]>([]);const [markets,setMarkets]=useState<Market[]>([]);const [error,setError]=useState(false);
  const [version,setVersion]=useState(0);
  useEffect(()=>{let active=true;setError(false);Promise.all([api('/crops'),api('/markets')]).then(([c,m])=>{if(active){setCrops(c);setMarkets(m);}}).catch(()=>active&&setError(true));return()=>{active=false;};},[version]);
  return {crops,markets,error,retry:()=>setVersion(v=>v+1)};
}
export function usePrices(crop:string){
  const [prices,setPrices]=useState<Price[]>([]);const [loading,setLoading]=useState(false);const [error,setError]=useState(false);const [version,setVersion]=useState(0);
  useEffect(()=>{let active=true;setPrices([]);setError(false);if(!crop)return;setLoading(true);api<Price[]>('/prices?crop='+encodeURIComponent(crop)).then(data=>active&&setPrices(data)).catch(()=>active&&setError(true)).finally(()=>active&&setLoading(false));return()=>{active=false;};},[crop,version]);
  return {prices,loading,error,retry:()=>setVersion(v=>v+1)};
}
export function distance(a?:Coordinates,b?:Coordinates){
  if(!a||!b)return null;
  const rad=(x:number)=>x*Math.PI/180;
  const h=Math.sin(rad(b.lat-a.lat)/2)**2+Math.cos(rad(a.lat))*Math.cos(rad(b.lat))*Math.sin(rad(b.lng-a.lng)/2)**2;
  return Math.round(6371*2*Math.atan2(Math.sqrt(h),Math.sqrt(Math.max(0,1-h))));
}
export function summarize(prices:Price[],market:string){
  const rows=prices.filter(p=>p.market===market).sort((a,b)=>a.date.localeCompare(b.date));
  const history=rows.filter(p=>!p.is_predicted);const last=history.at(-1);const previous=history.at(-2);
  const limit=last?new Date(last.date+'T12:00:00'):new Date();limit.setDate(limit.getDate()+15);
  const forecast=rows.filter(p=>p.is_predicted&&(!last||p.date>last.date)&&new Date(p.date+'T12:00:00')<=limit);
  const peak=forecast.reduce<Price|undefined>((best,p)=>!best||p.price>best.price?p:best,undefined);
  return {rows,history,forecast,current:last?.price||0,peak:peak?.price||0,peakDate:peak?.date,change:previous&&previous.price?((last!.price-previous.price)/previous.price)*100:0};
}
export function mapURL(coords:Coordinates,satellite=false,place?:string){return `https://maps.google.com/maps?q=${encodeURIComponent(place||`${coords.lat},${coords.lng}`)}&z=${satellite?17:12}&t=${satellite?'k':'m'}&output=embed`;}
export function directionsURL(destination:Coordinates|string,origin?:string){const q=new URLSearchParams({api:'1',destination:typeof destination==='string'?destination:`${destination.lat},${destination.lng}`,travelmode:'driving'});if(origin)q.set('origin',origin);return 'https://www.google.com/maps/dir/?'+q;}
