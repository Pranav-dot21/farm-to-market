import {useState} from 'react';
import {useCatalog,Coordinates} from '../../lib/market';
import {useUser} from '../../context/UserContext';
import {useLanguage} from '../../context/LanguageContext';
import {Card,MapView,Notice,inputClass} from './shared';
export default function SatellitePanel(){
 const {t}=useLanguage();const {farmData}=useUser();const {markets}=useCatalog();const [place,setPlace]=useState('');const [satellite,setSatellite]=useState(true);
 const market=markets.find(m=>String(m.id)===place)||markets[0];const farm=place==='farm'&&farmData?.coordinates;const coords:Coordinates|undefined=farm||market?.coordinates;
 return <Card title={t('satellite')}><Notice>{t('satelliteNote')}</Notice><div className="satellite-controls"><select aria-label={t('location')} className={inputClass} value={place||String(market?.id||'')} onChange={e=>setPlace(e.target.value)}>{farmData?.coordinates&&<option value="farm">{t('farmProfile')}</option>}{markets.map(m=><option key={m.id} value={m.id}>{m.name} · {m.location}</option>)}</select><label><input type="checkbox" checked={satellite} onChange={e=>setSatellite(e.target.checked)}/>{t('satellite')}</label></div>{coords&&<MapView coords={coords} satellite={satellite} title={farm?t('farmProfile'):market!.name} place={farm?undefined:market!.name+', '+market!.location+', India'}/>}</Card>;
}
