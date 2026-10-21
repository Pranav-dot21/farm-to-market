import {useEffect,useState} from 'react';
import {api} from './api';
import {Coordinates} from './market';
export function weatherKey(code:number){return code<=1?'clear':code<=48?'cloudy':code>=95?'storm':(code>=71&&code<=77)||code===85||code===86?'snow':'rain';}
export function advisories(data:any){
  if(!data?.daily?.time)return [];
  const d=data.daily;return d.time.flatMap((time:string,i:number)=>{
    const list:{key:string;date:string}[]=[];
    if(d.precipitation_sum[i]>=20)list.push({key:'rainAlert',date:time});
    if(d.temperature_2m_max[i]>=38)list.push({key:'heatAlert',date:time});
    if(d.wind_speed_10m_max[i]>=40)list.push({key:'windAlert',date:time});
    return list;
  });
}
export function useWeather(coords?:Coordinates){
 const [data,setData]=useState<any>(null);const [loading,setLoading]=useState(false);const [error,setError]=useState(false);const [version,setVersion]=useState(0);
 useEffect(()=>{let active=true;setData(null);setError(false);if(!coords){setLoading(false);return;}setLoading(true);api('/weather?lat='+coords.lat+'&lng='+coords.lng).then(d=>{if(!d?.current||!Array.isArray(d?.daily?.time))throw new Error('Weather unavailable');if(active)setData(d);}).catch(()=>active&&setError(true)).finally(()=>active&&setLoading(false));return()=>{active=false;};},[coords?.lat,coords?.lng,version]);
 return {data,loading,error,retry:()=>setVersion(v=>v+1)};
}
