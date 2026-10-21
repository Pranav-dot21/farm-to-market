import {useState} from 'react';
import {useUser} from '../../context/UserContext';
import {useLanguage} from '../../context/LanguageContext';
import {Card,Notice,Button} from './shared';
export default function NotificationsPanel({onNavigate}:{onNavigate:(tab:string,marketId?:number)=>void}){
 const {notifications,clearNotification,preferences,setPreferences}=useUser();const {t,locale}=useLanguage();const [filter,setFilter]=useState('all');const [error,setError]=useState(false);const [busy,setBusy]=useState(false);
 const run=async(action:()=>Promise<void>)=>{setError(false);setBusy(true);try{await action();}catch{setError(true);}finally{setBusy(false);}};
 const filtered=notifications.filter(n=>(filter==='all'||n.type===filter)&&preferences[n.type]!==false);
 return <div className="space-y-6"><Card title={t('notifications')}><div className="flex flex-wrap gap-2">{['all','price','weather','profit'].map(k=><Button key={k} onClick={()=>setFilter(k)} aria-pressed={filter===k} className={filter===k?'ring-2 ring-blue-500':''}>{t(k==='price'?'prices':k)} ({notifications.filter(n=>k==='all'||n.type===k).length})</Button>)}</div></Card>{error&&<Notice error>{t('error')}</Notice>}{!filtered.length&&<Notice>{t('empty')}</Notice>}{filtered.map(n=><Card key={n.id} title={n.titleKey?t(n.titleKey):n.type==='profit'?t('plans'):n.title}><p>{n.messageKey?t(n.messageKey):n.message}</p>{n.date&&<p>{new Date(n.date+'T12:00:00').toLocaleDateString(locale)}</p>}<p className="text-sm my-3">{new Date(n.timestamp).toLocaleString(locale)}</p><div className="flex gap-2"><Button onClick={()=>onNavigate(n.target||(n.type==='weather'?'weather':n.type==='profit'?'profit':'markets'),n.marketId)}>{t('view')}</Button><Button disabled={busy} onClick={()=>run(()=>clearNotification(n.id))}>{t('dismiss')}</Button></div></Card>)}<Card title={t('preferences')}><div className="space-y-4">{['price','weather','profit','demand'].map(k=><label className="flex items-center gap-3" key={k}><input type="checkbox" disabled={busy} checked={preferences[k]!==false} onChange={e=>run(()=>setPreferences({...preferences,[k]:e.target.checked}))}/>{t(k==='price'?'prices':k)}</label>)}</div></Card></div>;
}

