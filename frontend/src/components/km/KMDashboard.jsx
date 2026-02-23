import { useState, useEffect } from 'react'
import { t } from '../../i18n'
import { fetchApi } from '../../hooks/useApi'
import ProductExplorer from './ProductExplorer'
import QuizSystem from './QuizSystem'
import Flashcards from './Flashcards'
import SpecChallenge from './SpecChallenge'
import ProgressTracker from './ProgressTracker'

const KM_TABS = [
  { id: 'explorer', labelKey: 'kmTabExplorer' },
  { id: 'quiz', labelKey: 'kmTabQuiz' },
  { id: 'flashcards', labelKey: 'kmTabFlashcards' },
  { id: 'challenge', labelKey: 'kmTabChallenge' },
  { id: 'progress', labelKey: 'kmTabProgress' },
]

export default function KMDashboard({ lang, setLang, onBack, brandColors }) {
  const [kmTab, setKmTab] = useState('explorer')
  const [products, setProducts] = useState([])
  const [brands, setBrands] = useState([])
  const [categories, setCategories] = useState([])
  const [industries, setIndustries] = useState([])
  const [progress, setProgress] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('km_progress') || '{}')
    } catch { return {} }
  })

  useEffect(() => {
    Promise.all([
      fetchApi('/products'),
      fetchApi('/brands'),
      fetchApi('/categories'),
      fetchApi('/industries'),
    ]).then(([p, b, c, i]) => {
      setProducts(p.products || [])
      setBrands(b.brands || [])
      setCategories(c.categories || [])
      setIndustries(i.industries || [])
    })
  }, [])

  const saveProgress = (key, data) => {
    const updated = { ...progress, [key]: data, lastUpdated: Date.now() }
    setProgress(updated)
    localStorage.setItem('km_progress', JSON.stringify(updated))
  }

  const toggleLang = () => setLang(lang === 'zh-TW' ? 'en' : 'zh-TW')

  return (
    <div className="km-dashboard">
      <header className="km-header">
        <button className="km-back" onClick={onBack}>← {t(lang, 'kmBackHome')}</button>
        <div className="km-header-title">
          <h1>{t(lang, 'kmTitle')}</h1>
          <span className="km-header-sub">{t(lang, 'kmSubtitle')}</span>
        </div>
        <div className="km-header-right">
          <button className="lang-toggle" onClick={toggleLang}>
            {lang === 'zh-TW' ? 'EN' : '中文'}
          </button>
        </div>
      </header>

      <nav className="km-tabs">
        {KM_TABS.map(tab => (
          <button
            key={tab.id}
            className={`km-tab ${kmTab === tab.id ? 'active' : ''}`}
            onClick={() => setKmTab(tab.id)}
          >
            <span className="km-tab-label">{t(lang, tab.labelKey)}</span>
          </button>
        ))}
      </nav>

      <div className="km-content">
        {kmTab === 'explorer' && (
          <ProductExplorer
            lang={lang} products={products} brands={brands}
            categories={categories} industries={industries}
            brandColors={brandColors} progress={progress}
            onProgress={(data) => saveProgress('explorer', data)}
          />
        )}
        {kmTab === 'quiz' && (
          <QuizSystem
            lang={lang} products={products} brands={brands}
            categories={categories} brandColors={brandColors}
            progress={progress}
            onProgress={(data) => saveProgress('quiz', data)}
          />
        )}
        {kmTab === 'flashcards' && (
          <Flashcards
            lang={lang} products={products} brandColors={brandColors}
            progress={progress}
            onProgress={(data) => saveProgress('flashcards', data)}
          />
        )}
        {kmTab === 'challenge' && (
          <SpecChallenge
            lang={lang} products={products} brandColors={brandColors}
            progress={progress}
            onProgress={(data) => saveProgress('challenge', data)}
          />
        )}
        {kmTab === 'progress' && (
          <ProgressTracker
            lang={lang} products={products} brands={brands}
            categories={categories} progress={progress}
            onReset={() => { setProgress({}); localStorage.removeItem('km_progress') }}
          />
        )}
      </div>
    </div>
  )
}
