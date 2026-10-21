import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { Language, languages, translations } from './translations';
export type { Language } from './translations';
const LanguageContext = createContext<{language:Language;setLanguage:(lang:Language)=>void;t:(key:string)=>string;locale:string} | undefined>(undefined);
export function LanguageProvider({children}:{children:ReactNode}) {
  const [language,setLanguage] = useState<Language>(() => {
    const saved = localStorage.getItem('language');
    return languages.includes(saved as Language) ? saved as Language : 'en';
  });
  useEffect(()=>{ localStorage.setItem('language',language);document.documentElement.lang=language; },[language]);
  const t=(key:string)=>translations[language][key] || translations.en[key] || key;
  return <LanguageContext.Provider value={{language,setLanguage,t,locale:language+'-IN'}}>{children}</LanguageContext.Provider>;
}
export function useLanguage(){ const value=useContext(LanguageContext);if(!value)throw new Error('Missing LanguageProvider');return value; }
