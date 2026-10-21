import {useLanguage} from '../context/LanguageContext';
export function FarmingWelcome({compact=false}:{compact?:boolean}) {
  const {t}=useLanguage();
  return <section className={'farming-welcome'+(compact?' compact':'')}>
    <div className="farming-story">
      <span className="farming-eyebrow">{t('farmerPortal')}</span>
      <h2>{t('harvestHeadline')}</h2>
      <p>{t('harvestIntro')}</p>
      <div className="farming-tags"><span>{t('prices')}</span><span>{t('weather')}</span><span>{t('markets')}</span></div>
    </div>
    <figure className="farmer-portrait"><img src="/images/farming-enhanced.png" alt={t('farmingScene')} />
    </figure>
  </section>;
}
export function GovernmentResources() {
  const {t}=useLanguage();
  return <section className="government-resources">
    <div><h3>{t('govResources')}</h3><p>{t('independentPortal')}</p></div>
    <div className="resource-links">
      <a href="https://enam.gov.in/" target="_blank" rel="noreferrer"><img src="/images/enam.png" alt="eNAM"/><span>{t('nationalMarket')} ↗</span></a>
      <a href="https://sfacindia.com/" target="_blank" rel="noreferrer"><img src="/images/sfac.png" alt="SFAC"/><span>{t('smallFarmers')} ↗</span></a>
      <a href="https://pmkisan.gov.in/" target="_blank" rel="noreferrer"><strong>PM-KISAN</strong><span>{t('farmerSupport')} ↗</span></a>
    </div>
  </section>;
}
export function CropGallery() {
  const {t}=useLanguage();
  return <section className="crop-gallery" aria-label={t('ourFields')}>
    <figure><img src="/images/rice.jpg" loading="lazy" alt={t('ricePhoto')}/><figcaption><strong>{t('Rice (Common)')}</strong><span><a href="https://commons.wikimedia.org/wiki/File:Rice_fields_in_rural_India.jpg" target="_blank" rel="noreferrer">Phil Bus</a> · <a href="https://creativecommons.org/licenses/by-sa/2.0/" target="_blank" rel="noreferrer">CC BY-SA 2.0</a> · {t('photoCrop')}</span></figcaption></figure>
    <figure><img src="/images/wheat.jpg" loading="lazy" alt={t('wheatPhoto')}/><figcaption><strong>{t('Wheat')}</strong><span><a href="https://unsplash.com/photos/y4xZxzN754M" target="_blank" rel="noreferrer">Melissa Askew / Unsplash</a></span></figcaption></figure>
  </section>;
}
