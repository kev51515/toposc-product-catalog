import { useState, useMemo } from 'react'
import { imgSrc } from '../../hooks/useApi'
import { t, productName, productDesc, productSpecs, productTags, productIndustries, tSpec } from '../../i18n'

function shuffleArray(arr) {
  const a = [...arr]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

export default function Flashcards({ lang, products, brandColors, progress, onProgress }) {
  const [filterBrand, setFilterBrand] = useState('')
  const [deck, setDeck] = useState([])
  const [deckStarted, setDeckStarted] = useState(false)
  const [currentIdx, setCurrentIdx] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [known, setKnown] = useState([])
  const [unknown, setUnknown] = useState([])

  const brands = useMemo(() => [...new Set(products.map(p => p.brand))].sort(), [products])

  const startDeck = () => {
    let pool = products
    if (filterBrand) pool = pool.filter(p => p.brand === filterBrand)
    const shuffled = shuffleArray(pool)
    setDeck(shuffled)
    setCurrentIdx(0)
    setFlipped(false)
    setKnown([])
    setUnknown([])
    setDeckStarted(true)
  }

  const handleResponse = (knew) => {
    const current = deck[currentIdx]
    if (knew) {
      setKnown(prev => [...prev, current.id])
    } else {
      setUnknown(prev => [...prev, current.id])
    }

    if (currentIdx + 1 >= deck.length) {
      // Deck finished
      const fcHistory = progress?.flashcards?.history || []
      fcHistory.push({
        date: Date.now(),
        known: known.length + (knew ? 1 : 0),
        unknown: unknown.length + (knew ? 0 : 1),
        total: deck.length,
        brand: filterBrand || 'all'
      })
      onProgress({ history: fcHistory })
      setDeckStarted(false)
    } else {
      setCurrentIdx(c => c + 1)
      setFlipped(false)
    }
  }

  if (!deckStarted || deck.length === 0) {
    const deckDone = known.length + unknown.length > 0
    return (
      <div className="km-flashcards">
        <div className="km-section-header">
          <h2>{t(lang, 'flashcardsTitle')}</h2>
          <p>{t(lang, 'flashcardsDesc')}</p>
        </div>

        {deckDone && (
          <div className="fc-results">
            <h3>{t(lang, 'fcSessionDone')}</h3>
            <div className="fc-results-stats">
              <div className="fc-stat known">
                <span className="fc-stat-num">{known.length}</span>
                <span className="fc-stat-label">{t(lang, 'fcKnown')}</span>
              </div>
              <div className="fc-stat unknown">
                <span className="fc-stat-num">{unknown.length}</span>
                <span className="fc-stat-label">{t(lang, 'fcUnknown')}</span>
              </div>
              <div className="fc-stat total">
                <span className="fc-stat-num">{known.length + unknown.length}</span>
                <span className="fc-stat-label">{t(lang, 'fcTotal')}</span>
              </div>
            </div>
          </div>
        )}

        <div className="fc-setup">
          <div className="km-filters">
            <select value={filterBrand} onChange={e => setFilterBrand(e.target.value)}>
              <option value="">{t(lang, 'allBrands')}</option>
              {brands.map(b => <option key={b} value={b}>{b}</option>)}
            </select>
          </div>
          <button className="btn-start-quiz" onClick={startDeck}>
            {t(lang, 'fcStartDeck')}
          </button>
        </div>
      </div>
    )
  }

  const card = deck[currentIdx]
  const specs = productSpecs(lang, card)
  const tags = productTags(lang, card)
  const indTags = productIndustries(lang, card)

  return (
    <div className="km-flashcards">
      <div className="fc-progress">
        <div className="fc-progress-bar">
          <div className="fc-progress-fill" style={{ width: `${((currentIdx + 1) / deck.length) * 100}%` }} />
        </div>
        <span>{currentIdx + 1} / {deck.length}</span>
        <span className="fc-score-mini">✓ {known.length} | ✗ {unknown.length}</span>
      </div>

      <div className={`fc-card ${flipped ? 'flipped' : ''}`} onClick={() => setFlipped(!flipped)}>
        {!flipped ? (
          <div className="fc-front">
            <div className="fc-card-img">
              {card.image && <img src={imgSrc(card.image)} alt={card.model} onError={e => { e.target.style.display = 'none' }} />}
            </div>
            <div className="fc-brand" style={{ color: brandColors[card.brand] || '#666' }}>{card.brand}</div>
            <h3 className="fc-model">{card.model}</h3>
            <p className="fc-hint">{t(lang, 'fcTapToFlip')}</p>
          </div>
        ) : (
          <div className="fc-back">
            <div className="fc-brand" style={{ color: brandColors[card.brand] || '#666' }}>{card.brand}</div>
            <h3>{card.model}</h3>
            <p className="fc-name">{productName(lang, card)}</p>
            <p className="fc-desc">{productDesc(lang, card)}</p>

            {Object.keys(specs).length > 0 && (
              <table className="specs-table fc-specs">
                <tbody>
                  {Object.entries(specs).slice(0, 5).map(([key, val]) => (
                    <tr key={key}>
                      <td className="spec-key">{tSpec(lang, key)}</td>
                      <td className="spec-val">{val}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {tags.length > 0 && (
              <div className="fc-tags">
                {tags.map((tag, i) => <span key={i} className="tag">{tag}</span>)}
              </div>
            )}

            <p className="fc-hint">{t(lang, 'fcTapToFlip')}</p>
          </div>
        )}
      </div>

      <div className="fc-actions">
        <button className="fc-btn-unknown" onClick={() => handleResponse(false)}>
          ✗ {t(lang, 'fcDontKnow')}
        </button>
        <button className="fc-btn-known" onClick={() => handleResponse(true)}>
          ✓ {t(lang, 'fcKnewIt')}
        </button>
      </div>
    </div>
  )
}
