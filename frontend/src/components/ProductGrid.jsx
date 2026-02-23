import { t, productName, productDesc, productIndustries } from '../i18n'
import { imgSrc } from '../hooks/useApi'

export default function ProductGrid({ lang, products, loading, brandColors, onProductClick, compareList, onToggleCompare }) {
  if (loading) return <div className="loading">{t(lang, 'loading')}</div>
  if (!products.length) return <div className="empty">{t(lang, 'noProducts')}</div>

  return (
    <div className="product-grid">
      {products.map(product => {
        const isCompare = compareList.some(p => p.id === product.id)
        const brandColor = brandColors[product.brand] || '#666'
        const desc = productDesc(lang, product)
        const indTags = productIndustries(lang, product)
        return (
          <div key={product.id}
            className={`product-card ${isCompare ? 'in-compare' : ''}`}
            style={{ borderTop: `3px solid ${brandColor}` }}>
            <div className="card-image" onClick={() => onProductClick(product)}>
              {product.image ? (
                <img src={imgSrc(product.image)} alt={product.model} loading="lazy" onError={e => { e.target.style.display = 'none' }} />
              ) : <div className="no-image">📷</div>}
            </div>
            <div className="card-body" onClick={() => onProductClick(product)}>
              <div className="card-brand" style={{ color: brandColor }}>{product.brand}</div>
              <h4 className="card-model">{product.model}</h4>
              <p className="card-name">{productName(lang, product)}</p>
              <p className="card-desc">{desc.length > 80 ? desc.substring(0, 80) + '…' : desc}</p>
              <div className="card-tags">
                {indTags.slice(0, 3).map(tag => (
                  <span key={tag} className="tag-industry">{tag}</span>
                ))}
              </div>
            </div>
            <div className="card-actions">
              <button className={`btn-compare-sm ${isCompare ? 'active' : ''}`}
                onClick={(e) => { e.stopPropagation(); onToggleCompare(product) }}>
                {isCompare ? t(lang, 'inCompare') : t(lang, 'addCompare')}
              </button>
            </div>
          </div>
        )
      })}
    </div>
  )
}
