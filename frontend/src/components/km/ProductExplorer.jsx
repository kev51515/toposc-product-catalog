import { useState, useMemo } from 'react'
import { imgSrc } from '../../hooks/useApi'
import { t, productName, productDesc, productSpecs, productTags, productIndustries, tSpec, industryLabel } from '../../i18n'

export default function ProductExplorer({ lang, products, brands, categories, industries, brandColors, progress, onProgress }) {
  const [filterBrand, setFilterBrand] = useState('')
  const [filterCategory, setFilterCategory] = useState('')
  const [expandedId, setExpandedId] = useState(null)
  const [viewedIds, setViewedIds] = useState(() => new Set(progress?.explorer?.viewedIds || []))

  const filtered = useMemo(() => {
    let result = products
    if (filterBrand) result = result.filter(p => p.brand === filterBrand)
    if (filterCategory) {
      result = result.filter(p =>
        p.category === filterCategory || p.category_en === filterCategory
      )
    }
    return result
  }, [products, filterBrand, filterCategory])

  const markViewed = (id) => {
    const newSet = new Set(viewedIds)
    newSet.add(id)
    setViewedIds(newSet)
    onProgress({ viewedIds: [...newSet] })
  }

  const toggleExpand = (product) => {
    if (expandedId === product.id) {
      setExpandedId(null)
    } else {
      setExpandedId(product.id)
      markViewed(product.id)
    }
  }

  const viewedCount = viewedIds.size
  const totalCount = products.length
  const pct = totalCount > 0 ? Math.round((viewedCount / totalCount) * 100) : 0

  return (
    <div className="km-explorer">
      <div className="km-section-header">
        <h2>{t(lang, 'explorerTitle')}</h2>
        <p>{t(lang, 'explorerDesc')}</p>
        <div className="km-progress-mini">
          <div className="km-progress-bar">
            <div className="km-progress-fill" style={{ width: `${pct}%` }} />
          </div>
          <span>{t(lang, 'explorerProgress', { viewed: viewedCount, total: totalCount, pct })}</span>
        </div>
      </div>

      <div className="km-filters">
        <select value={filterBrand} onChange={e => setFilterBrand(e.target.value)}>
          <option value="">{t(lang, 'allBrands')}</option>
          {brands.map(b => <option key={b} value={b}>{b}</option>)}
        </select>
        <select value={filterCategory} onChange={e => setFilterCategory(e.target.value)}>
          <option value="">{t(lang, 'allCategories')}</option>
          {categories.map(c => (
            <option key={c.en} value={c.en}>
              {lang === 'zh-TW' ? c.zh : c.en}
            </option>
          ))}
        </select>
        <span className="km-filter-count">
          {t(lang, 'explorerShowing', { count: filtered.length })}
        </span>
      </div>

      <div className="explorer-list">
        {filtered.map(product => {
          const isExpanded = expandedId === product.id
          const isViewed = viewedIds.has(product.id)
          const specs = productSpecs(lang, product)
          const tags = productTags(lang, product)
          const indTags = productIndustries(lang, product)

          return (
            <div key={product.id}
              className={`explorer-card ${isExpanded ? 'expanded' : ''} ${isViewed ? 'viewed' : ''}`}
              style={{ borderLeft: `4px solid ${brandColors[product.brand] || '#666'}` }}
            >
              <div className="explorer-card-summary" onClick={() => toggleExpand(product)}>
                <div className="explorer-card-img">
                  {product.image && <img src={imgSrc(product.image)} alt={product.model} loading="lazy" onError={e => { e.target.style.display = 'none' }} />}
                </div>
                <div className="explorer-card-info">
                  <div className="explorer-brand" style={{ color: brandColors[product.brand] || '#666' }}>
                    {product.brand}
                    {isViewed && <span className="viewed-badge">✓ {t(lang, 'explorerViewed')}</span>}
                  </div>
                  <h3>{product.model}</h3>
                  <p className="explorer-name">{productName(lang, product)}</p>
                </div>
                <div className="explorer-expand-icon">{isExpanded ? '▲' : '▼'}</div>
              </div>

              {isExpanded && (
                <div className="explorer-detail">
                  <div className="explorer-detail-section">
                    <h4>{t(lang, 'description')}</h4>
                    <p>{productDesc(lang, product)}</p>
                  </div>

                  {Object.keys(specs).length > 0 && (
                    <div className="explorer-detail-section">
                      <h4>{t(lang, 'specifications')}</h4>
                      <table className="specs-table">
                        <tbody>
                          {Object.entries(specs).map(([key, val]) => (
                            <tr key={key}>
                              <td className="spec-key">{tSpec(lang, key)}</td>
                              <td className="spec-val">{val}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}

                  {tags.length > 0 && (
                    <div className="explorer-detail-section">
                      <h4>{t(lang, 'tags')}</h4>
                      <div className="explorer-tags">
                        {tags.map((tag, i) => <span key={i} className="tag">{tag}</span>)}
                      </div>
                    </div>
                  )}

                  {indTags.length > 0 && (
                    <div className="explorer-detail-section">
                      <h4>{t(lang, 'industryTags')}</h4>
                      <div className="explorer-tags">
                        {indTags.map((ind, i) => <span key={i} className="tag-industry">{ind}</span>)}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
