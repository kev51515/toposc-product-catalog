import { t } from '../i18n'

export default function LandingPage({ lang, setLang, onSelectMode }) {
  const toggleLang = () => setLang(lang === 'zh-TW' ? 'en' : 'zh-TW')

  return (
    <div className="landing-page">
      <div className="landing-header">
        <h1>{t(lang, 'appTitle')}</h1>
        <p className="landing-subtitle">{t(lang, 'appSubtitle')}</p>
        <button className="lang-toggle landing-lang" onClick={toggleLang}>
          {lang === 'zh-TW' ? 'EN' : '中文'}
        </button>
      </div>

      <div className="landing-cards">
        <div className="landing-card sales-card" onClick={() => onSelectMode('sales')}>
          <h2>{t(lang, 'landingSalesTitle')}</h2>
          <p className="landing-card-desc">{t(lang, 'landingSalesDesc')}</p>
          <ul className="landing-features">
            <li>{t(lang, 'landingSalesF1')}</li>
            <li>{t(lang, 'landingSalesF2')}</li>
            <li>{t(lang, 'landingSalesF3')}</li>
            <li>{t(lang, 'landingSalesF4')}</li>
          </ul>
          <div className="landing-card-action">{t(lang, 'landingSalesBtn')} →</div>
        </div>

        <div className="landing-card km-card" onClick={() => onSelectMode('km')}>
          <h2>{t(lang, 'landingKMTitle')}</h2>
          <p className="landing-card-desc">{t(lang, 'landingKMDesc')}</p>
          <ul className="landing-features">
            <li>{t(lang, 'landingKMF1')}</li>
            <li>{t(lang, 'landingKMF2')}</li>
            <li>{t(lang, 'landingKMF3')}</li>
            <li>{t(lang, 'landingKMF4')}</li>
          </ul>
          <div className="landing-card-action">{t(lang, 'landingKMBtn')} →</div>
        </div>
      </div>

      <div className="landing-footer">
        <p>{t(lang, 'landingFooter')}</p>
      </div>
    </div>
  )
}
