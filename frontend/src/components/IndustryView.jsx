import { useState } from 'react'
import { fetchApi, imgSrc } from '../hooks/useApi'
import { t, industryLabel, productName, productCategory } from '../i18n'

// Keys must match the Title Case strings returned by the API (e.g. 'Automotive', not 'automotive')
const INDUSTRY_ICONS = {
  'Automotive': '🚗', 'Electronics': '💻', 'Aerospace': '✈️',
  'General Manufacturing': '🏭', 'Heavy Industry': '⚙️',
  'Warehouse': '📦', 'Logistics': '🚛',
  'Precision Assembly': '🔬', 'Precision': '🔬',
  'Delicate Assembly': '🔧', 'Industrial Assembly': '🏗️',
  'Heavy Handling': '💪', 'Maintenance': '🛠️',
  'Automation': '🤖', 'Assembly': '🔩',
  'Quality Control': '✅', 'Aviation': '✈️',
  'High-Volume Manufacturing': '📊',
  'Specialized Manufacturing': '⚙️',
}

export default function IndustryView({ lang, industries, brandColors, onProductClick }) {
  const [selectedIndustry, setSelectedIndustry] = useState(null)
  const [bundle, setBundle] = useState([])
  const [loading, setLoading] = useState(false)

  const loadBundle = async (ind) => {
    setSelectedIndustry(ind)
    setLoading(true)
    try {
      const data = await fetchApi('/bundle', { industry: ind.en })
      setBundle(data.bundle || [])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="industry-view">
      <h2>{t(lang, 'industryTitle')}</h2>
      <p className="industry-desc">{t(lang, 'industryDesc')}</p>
      <div className="industry-grid">
        {industries.map(ind => (
          <button key={ind.en}
            className={`industry-card ${selectedIndustry?.en === ind.en ? 'active' : ''}`}
            onClick={() => loadBundle(ind)}>
            <span className="industry-icon">{INDUSTRY_ICONS[ind.en] || '🔧'}</span>
            <span className="industry-name">{industryLabel(lang, ind)}</span>
          </button>
        ))}
      </div>
      {selectedIndustry && (
        <div className="bundle-section">
          <h3>{t(lang, 'bundleTitle', { industry: industryLabel(lang, selectedIndustry) })}</h3>
          {loading ? (
            <div className="loading">{t(lang, 'loadingBundle')}</div>
          ) : bundle.length > 0 ? (
            <div className="bundle-grid">
              {bundle.map(product => (
                <div key={product.id} className="bundle-card"
                  style={{ borderLeft: `4px solid ${brandColors[product.brand] || '#666'}` }}
                  onClick={() => onProductClick(product)}>
                  <div className="bundle-card-img">
                    {product.image && <img src={imgSrc(product.image)} alt={product.model} loading="lazy" onError={e => { e.target.style.display = 'none' }} />}
                  </div>
                  <div className="bundle-card-info">
                    <div className="card-brand" style={{ color: brandColors[product.brand] || '#666' }}>{product.brand}</div>
                    <h4>{product.model}</h4>
                    <p>{productName(lang, product)}</p>
                    <small>{productCategory(lang, product)}</small>
                  </div>
                </div>
              ))}
            </div>
          ) : <p>{t(lang, 'noBundleProducts')}</p>}
        </div>
      )}
    </div>
  )
}
