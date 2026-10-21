import CursorEffects from './components/CursorEffects';
import FloatingChat from './components/FloatingChat';
import {useState,useEffect} from 'react';
import LoginPage from './components/LoginPage';
import Dashboard from './components/Dashboard';
import {ThemeProvider} from './context/ThemeContext';
import {LanguageProvider,useLanguage} from './context/LanguageContext';
import {UserProvider,Account} from './context/UserContext';
import {api,post} from './lib/api';
import {Notice,Button} from './components/features/shared';
function SessionApp(){
 const [user,setUser]=useState<Account|null>(null);const [loading,setLoading]=useState(true);const [error,setError]=useState(false);const {t}=useLanguage();
 const load=()=>{setLoading(true);setError(false);api('/session').then(result=>setUser(result.user)).catch(()=>setError(true)).finally(()=>setLoading(false));};
 useEffect(load,[]);
 if(loading)return <div className="p-8"><Notice>{t('loading')}</Notice></div>;
 if(error)return <div className="p-8 space-y-4"><Notice error>{t('error')}</Notice><Button onClick={load}>{t('retry')}</Button></div>;
 return user?<UserProvider key={user.id} user={user}><Dashboard onLogout={async()=>{try{await post('/logout');setUser(null);}catch{setError(true);}}}/></UserProvider>:<><LoginPage onLogin={setUser}/><FloatingChat/></>;
}
export default function App(){return <ThemeProvider><LanguageProvider><CursorEffects/><SessionApp/></LanguageProvider></ThemeProvider>;}
