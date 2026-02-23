import { useState } from 'react'
import { t, tSpec, productName, productDesc, productCategory, productSubcategory, productSpecs, productTags, productIndustries } from '../i18n'
import { imgSrc } from '../hooks/useApi'

export default function ProductModal({ lang, product, brandColors, onClose, onCompare, isInCompare }) {
  const [activeTab, setActiveTab] = useState('overview')
  if (!product) return null

  const brandColor = brandColors[product.brand] || '#666'

  // Rich scraped data
  const richDesc = product.description_zh_rich || ''
  const features  = Array.isArray(product.features_zh) ? product.features_zh : []
  const richSpecs = (product.specs_table_zh && typeof product.specs_table_zh === 'object')
    ? product.specs_table_zh : {}

  // Fallback specs from old data
  const oldSpecs = productSpecs(lang, product)
  const displaySpecs = Object.keys(richSpecs).length > 0 ? richSpecs : oldSpecs

  const tags    = productTags(lang, product)
  const indTags = productIndustries(lang, product)
  const desc    = richDesc || productDesc(lang, product)

  const hasFeatures = features.length > 0
  const hasSpecs    = Object.keys(displaySpecs).length > 0
  const hasTags     = tags.length > 0 || indTags.length > 0

  const tabs = [
    { id: 'overview',  label: lang === 'zh-TW' ? '概覽'    : 'Overview',  disabled: false },
    { id: 'features',  label: lang === 'zh-TW' ? '產品特性' : 'Features',  disabled: !hasFeatures },
    { id: 'specs',     label: lang === 'zh-TW' ? '規格'    : 'Specs',     disabled: !hasSpecs },
    { id: 'tags',      label: lang === 'zh-TW' ? '標籤'    : 'Tags',      disabled: !hasTags },
  ]

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>✕</button>

        {/* ── Header ── */}
        <div className="modal-header" style={{ borderBottom: `3px solid ${brandColor}` }}>
          <div className="modal-brand" style={{ color: brandColor }}>{product.brand}</div>
          <h2>{product.model}</h2>
          <p className="modal-name-zh">{productName(lang, product)}</p>
        </div>

        {/* ── Tabs ── */}
        <div className="modal-tabs">
          {tabs.map(tab => (
            <button
              key={tab.id}
              className={`modal-tab ${activeTab === tab.id ? 'active' : ''} ${tab.disabled ? 'disabled' : ''}`}
              onClick={() => !tab.disabled && setActiveTab(tab.id)}
              disabled={tab.disabled}
              title={tab.disabled ? (lang === 'zh-TW' ? '此產品無此資料' : 'No data for this product') : undefined}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* ── Tab content ── */}
        <div className="modal-tab-content">

          {activeTab === 'overview' && (
            <div className="modal-body">
              <div className="modal-image">
                {product.image
                  ? <img src={imgSrc(product.image)} alt={product.model} />
                  : <div className="no-image">📷</div>
                }
              </div>
              <div className="modal-details">
                <div className="detail-section">
                  <h4>{t(lang, 'description')}</h4>
                  {desc
                    ? <p className="rich-desc">{desc}</p>
                    : <p className="no-data-hint">{t(lang, 'noRichData')}</p>
                  }
                </div>
                <div className="detail-section">
                  <h4>{t(lang, 'category')}</h4>
                  <p>{productCategory(lang, product)}</p>
                  {productSubcategory(lang, product) && (
                    <p>{productSubcategory(lang, product)}</p>
                  )}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'features' && (
            <div className="detail-section features-section">
              <ul className="features-list">
                {features.map((feat, i) => (
                  <li key={i} className="feature-item">{feat}</li>
                ))}
              </ul>
            </div>
          )}

          {activeTab === 'specs' && (
            <div className="detail-section">
              <table className="specs-table">
                <tbody>
                  {Object.entries(displaySpecs).map(([key, val]) => (
                    <tr key={key}>
                      <td className="spec-key">
                        {/* If it's a Chinese key (from scraped data), display as-is; otherwise translate */}
                        {/[\u4e00-\u9fff]/.test(key) ? key : tSpec(lang, key)}
                      </td>
                      <td className="spec-val">{Array.isArray(val) ? val.join(', ') : String(val)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {activeTab === 'tags' && (
            <div>
              {tags.length > 0 && (
                <div className="detail-section">
                  <h4>{t(lang, 'tags')}</h4>
                  <div className="modal-tags">
                    {tags.map((tag, i) => <span key={i} className="tag">{tag}</span>)}
                  </div>
                </div>
              )}
              {indTags.length > 0 && (
                <div className="detail-section">
                  <h4>{t(lang, 'industryTags')}</h4>
                  <div className="modal-tags">
                    {indTags.map((tag, i) => <span key={i} className="tag-industry">{tag}</span>)}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* ── Footer ── */}
        <div className="modal-footer">
          <button className="btn-compare-modal" onClick={onCompare}>
            {isInCompare ? t(lang, 'removeFromCompare') : t(lang, 'addToCompare')}
          </button>
          {product.url && (
            <a href={product.url} target="_blank" rel="noopener noreferrer" className="btn-link">
              {t(lang, 'viewOriginal')}
            </a>
          )}
        </div>
      </div>
    </div>
  )
}
