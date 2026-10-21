import {useState} from 'react';
import {CircleHelp, X} from 'lucide-react';
import {useLanguage} from '../context/LanguageContext';
import {languages, languageNames, type Language} from '../context/translations';
import AIAssistant from './features/AIAssistant';

export default function FloatingChat({onNavigate = () => {}}:{onNavigate?:(tab:string)=>void}) {
  const [open,setOpen]=useState(false);
  const {t,language,setLanguage}=useLanguage();
  return <div className="floating-chat">
    {open && <section className="chat-panel" role="dialog" aria-label={t('aiAssistant')}>
      <header className="chat-header">
        <strong>{t('aiAssistant')}</strong>
        <button className="chat-close" aria-label={t('chatClose')} onClick={()=>setOpen(false)}><X size={22}/></button>
      </header>
      <div className="chat-language"><label htmlFor="chat-language">{t('language')}</label>
        <select id="chat-language" value={language} onChange={e=>setLanguage(e.target.value as Language)}>
          {languages.map((code,i)=><option key={code} value={code} lang={code}>{languageNames[i]}</option>)}
        </select>
      </div>
      <div className="chat-body"><AIAssistant onNavigate={tab=>{onNavigate(tab);setOpen(false);}}/></div>
    </section>}
    <button className="chat-launcher" aria-expanded={open} aria-label={open?t('chatClose'):t('help')} onClick={()=>setOpen(!open)}>
      {open?<X size={18}/>:<><CircleHelp size={18}/><span>{t('help')}</span></>}
    </button>
  </div>;
}
