import {createContext,useContext,useState,useEffect,useRef,ReactNode} from 'react';
import {api,put,post} from '../lib/api';
import {Coordinates} from '../lib/market';
export interface FarmData {crop:string;quantity:number;harvestDate:string;location:string;storage:string;productionCost?:number;coordinates?:Coordinates}
export interface Account {id:number;name:string;email:string}
interface State {farmData:FarmData|null;confirmedMarkets:any[];notifications:any[];dismissedNotifications:string[];preferences:Record<string,boolean>;satelliteEnabled:boolean}
const empty:State={farmData:null,confirmedMarkets:[],notifications:[],dismissedNotifications:[],preferences:{price:true,weather:true,profit:true,demand:true},satelliteEnabled:false};
interface Context extends State {user:Account;loading:boolean;error:boolean;setFarmData:(data:FarmData)=>Promise<void>;confirmMarket:(data:any)=>Promise<void>;clearNotification:(id:string)=>Promise<void>;addNotification:(data:any)=>Promise<void>;setPreferences:(data:Record<string,boolean>)=>Promise<void>;setSatelliteEnabled:(value:boolean)=>Promise<void>;refresh:()=>Promise<void>}
const UserContext=createContext<Context|undefined>(undefined);
export function UserProvider({children,user}:{children:ReactNode;user:Account}){
 const [state,setState]=useState<State>(empty);const stateRef=useRef(state);const [loading,setLoading]=useState(true);const [error,setError]=useState(false);const queue=useRef<Promise<any>>(Promise.resolve());
 const accept=(value:State)=>{stateRef.current=value;setState(value);};
 const refresh=async()=>{setError(false);try{accept(await api('/state'));}catch(e){setError(true);throw e;}finally{setLoading(false);}};
 useEffect(()=>{refresh().catch(()=>{});},[user.id]);
 const change=(derive:(current:State)=>Partial<State>)=>{const next=queue.current.catch(()=>{}).then(async()=>{accept(await put('/state',derive(stateRef.current)));});queue.current=next;return next;};
 const confirmMarket=(data:any)=>{const next=queue.current.catch(()=>{}).then(async()=>{accept(await post('/sales',data));});queue.current=next;return next;};
 return <UserContext.Provider value={{...state,user,loading,error,refresh,setFarmData:data=>change(()=>({farmData:data})),confirmMarket,clearNotification:id=>change(s=>({notifications:s.notifications.filter(n=>n.id!==id),dismissedNotifications:[...s.dismissedNotifications,id].slice(-500)})),addNotification:data=>change(s=>({notifications:s.preferences[data.type]===false||s.notifications.some(n=>n.id===data.id)||s.dismissedNotifications.includes(data.id)?s.notifications:[...s.notifications,{...data,id:data.id||crypto.randomUUID(),timestamp:data.timestamp||new Date().toISOString()}].slice(-500)})),setPreferences:data=>change(()=>({preferences:data})),setSatelliteEnabled:value=>change(()=>({satelliteEnabled:value}))}}>{children}</UserContext.Provider>;
}
export function useUser(){const value=useContext(UserContext);if(!value)throw new Error('Missing UserProvider');return value;}


export function useOptionalUser(){return useContext(UserContext);}
