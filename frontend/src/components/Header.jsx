import { t } from '../i18n'

export default function Header({ lang, setLang, tab, setTab, productCount, onBack }) {
  const toggleLang = () => setLang(lang === 'zh-TW' ? 'en' : 'zh-TW')

  return (
    <header className="header">
      {onBack && (
        <button className="header-back" onClick={onBack}>← {t(lang, 'backToHome')}</button>
      )}
      <div className="header-left">
        <h1>{t(lang, 'appTitle')}</h1>
        <span className="subtitle">{t(lang, 'appSubtitle')}</span>
      </div>
      <nav className="tabs">
        <button className={`tab ${tab === 'browse' ? 'active' : ''}`} onClick={() => setTab('browse')}>
          {t(lang, 'tabBrowse')}
        </button>
        <button className={`tab ${tab === 'compare' ? 'active' : ''}`} onClick={() => setTab('compare')}>
          {t(lang, 'tabCompare')}
        </button>
        <button className={`tab ${tab === 'industry' ? 'active' : ''}`} onClick={() => setTab('industry')}>
          {t(lang, 'tabIndustry')}
        </button>
      </nav>
      <div className="header-right">
        <button className="lang-toggle" onClick={toggleLang}>
          {lang === 'zh-TW' ? 'EN' : '中文'}
        </button>
        <span className="product-count">{t(lang, 'productCount', { count: productCount })}</span>
      </div>
    </header>
  )
}
