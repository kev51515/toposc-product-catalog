import { useState, useMemo } from 'react'
import { imgSrc } from '../../hooks/useApi'
import { t, productName, productSpecs, tSpec } from '../../i18n'

function shuffleArray(arr) {
  const a = [...arr]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

function generateChallenges(products, lang, count = 8) {
  if (products.length < 3) return []
  const challenges = []
  const shuffled = shuffleArray(products.filter(p => Object.keys(productSpecs(lang, p)).length > 0))

  for (let i = 0; i < Math.min(count, Math.floor(shuffled.length / 2)); i++) {
    const challengeType = i % 3

    if (challengeType === 0) {
      // Match the spec: given a spec value, pick the right product
      const product = shuffled[i]
      const specs = productSpecs(lang, product)
      const entries = Object.entries(specs)
      if (entries.length === 0) continue
      const [specKey, specVal] = entries[Math.floor(Math.random() * entries.length)]
      const others = shuffleArray(shuffled.filter(p => p.id !== product.id)).slice(0, 2)

      challenges.push({
        type: 'match_spec',
        question: lang === 'zh-TW'
          ? `哪個產品的「${tSpec(lang, specKey)}」是「${specVal}」？`
          : `Which product has "${tSpec(lang, specKey)}" of "${specVal}"?`,
        options: shuffleArray([product, ...others]).map(p => ({ id: p.id, model: p.model, brand: p.brand, image: p.image })),
        answerId: product.id,
        specKey,
        specVal,
      })
    } else if (challengeType === 1) {
      // Compare: which product has the higher/specific spec
      const p1 = shuffled[i]
      const p2 = shuffled[(i + 1) % shuffled.length]
      if (p1.id === p2.id) continue
      const specs1 = productSpecs(lang, p1)
      const specs2 = productSpecs(lang, p2)
      // Find a shared spec key
      const sharedKeys = Object.keys(specs1).filter(k => k in specs2)
      if (sharedKeys.length === 0) continue
      const specKey = sharedKeys[Math.floor(Math.random() * sharedKeys.length)]

      challenges.push({
        type: 'compare',
        question: lang === 'zh-TW'
          ? `比較以下兩個產品的「${tSpec(lang, specKey)}」：`
          : `Compare the "${tSpec(lang, specKey)}" of these two products:`,
        products: [
          { ...p1, specValue: specs1[specKey] },
          { ...p2, specValue: specs2[specKey] },
        ],
        specKey,
        // No "answer" - this is educational, user reveals to learn
      })
    } else {
      // Identify: given an image, select the correct spec set
      const product = shuffled[i]
      const specs = productSpecs(lang, product)
      if (Object.keys(specs).length < 2) continue
      const others = shuffleArray(shuffled.filter(p => p.id !== product.id && Object.keys(productSpecs(lang, p)).length > 0)).slice(0, 2)

      challenges.push({
        type: 'identify_specs',
        question: lang === 'zh-TW'
          ? `以下哪組規格屬於「${product.model}」？`
          : `Which set of specs belongs to "${product.model}"?`,
        product: { id: product.id, model: product.model, brand: product.brand, image: product.image },
        options: shuffleArray([product, ...others]).map(p => ({
          id: p.id,
          model: p.model,
          specs: Object.entries(productSpecs(lang, p)).slice(0, 3).map(([k, v]) => `${tSpec(lang, k)}: ${v}`).join(' | ')
        })),
        answerId: product.id,
      })
    }
  }
  return challenges
}

export default function SpecChallenge({ lang, products, brandColors, progress, onProgress }) {
  const [challenges, setChallenges] = useState([])
  const [currentIdx, setCurrentIdx] = useState(0)
  const [selected, setSelected] = useState(null)
  const [showAnswer, setShowAnswer] = useState(false)
  const [score, setScore] = useState(0)
  const [started, setStarted] = useState(false)
  const [finished, setFinished] = useState(false)
  const [revealed, setRevealed] = useState(false)

  const startChallenge = () => {
    const cs = generateChallenges(products, lang, 8)
    if (cs.length === 0) return
    setChallenges(cs)
    setCurrentIdx(0)
    setSelected(null)
    setShowAnswer(false)
    setScore(0)
    setStarted(true)
    setFinished(false)
    setRevealed(false)
  }

  const handleSelect = (id) => {
    if (showAnswer) return
    setSelected(id)
    setShowAnswer(true)
    const c = challenges[currentIdx]
    if (c.answerId && id === c.answerId) {
      setScore(s => s + 1)
    }
  }

  const nextChallenge = () => {
    if (currentIdx + 1 >= challenges.length) {
      setFinished(true)
      const chHistory = progress?.challenge?.history || []
      chHistory.push({ date: Date.now(), score, total: challenges.length })
      onProgress({ history: chHistory })
    } else {
      setCurrentIdx(c => c + 1)
      setSelected(null)
      setShowAnswer(false)
      setRevealed(false)
    }
  }

  if (!started) {
    return (
      <div className="km-challenge">
        <div className="km-section-header">
          <h2>{t(lang, 'challengeTitle')}</h2>
          <p>{t(lang, 'challengeDesc')}</p>
        </div>
        <div className="challenge-setup">
          <button className="btn-start-quiz" onClick={startChallenge}
            disabled={products.length < 3}>
            {t(lang, 'challengeStart')}
          </button>
          {(progress?.challenge?.history || []).length > 0 && (
            <div className="quiz-history">
              <h3>{t(lang, 'challengeHistory')}</h3>
              {(progress.challenge.history || []).slice(-5).reverse().map((h, i) => (
                <div key={i} className="quiz-history-item">
                  <span className="quiz-history-score">{h.score}/{h.total}</span>
                  <span className="quiz-history-pct">{Math.round((h.score / h.total) * 100)}%</span>
                  <span className="quiz-history-date">{new Date(h.date).toLocaleDateString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    )
  }

  if (finished) {
    const pct = challenges.length > 0 ? Math.round((score / challenges.length) * 100) : 0
    return (
      <div className="km-challenge">
        <div className="quiz-result">
          <div className="quiz-result-header">
            <div className="quiz-result-score">{score}/{challenges.length}</div>
            <div className="quiz-result-pct">{pct}%</div>
            <div className="quiz-result-grade">
              {pct >= 90 ? t(lang, 'quizExcellent') :
               pct >= 70 ? t(lang, 'quizGood') :
               pct >= 50 ? t(lang, 'quizKeepLearning') :
               t(lang, 'quizNeedsPractice')}
            </div>
          </div>
          <div className="quiz-result-actions">
            <button className="btn-start-quiz" onClick={startChallenge}>{t(lang, 'quizRetry')}</button>
            <button className="btn-quiz-back" onClick={() => setStarted(false)}>{t(lang, 'quizBackSetup')}</button>
          </div>
        </div>
      </div>
    )
  }

  const c = challenges[currentIdx]

  return (
    <div className="km-challenge">
      <div className="quiz-progress">
        <div className="quiz-progress-bar">
          <div className="quiz-progress-fill" style={{ width: `${((currentIdx + 1) / challenges.length) * 100}%` }} />
        </div>
        <span>{t(lang, 'quizProgress', { current: currentIdx + 1, total: challenges.length, score })}</span>
      </div>

      <div className="challenge-card">
        <h3>{c.question}</h3>

        {c.type === 'match_spec' && (
          <div className="challenge-options">
            {c.options.map(opt => {
              let cls = 'challenge-option'
              if (showAnswer) {
                if (opt.id === c.answerId) cls += ' correct'
                else if (opt.id === selected) cls += ' wrong'
              }
              return (
                <div key={opt.id} className={cls} onClick={() => handleSelect(opt.id)}>
                  <div className="challenge-opt-img">
                    {opt.image && <img src={imgSrc(opt.image)} alt={opt.model} onError={e => { e.target.style.display = 'none' }} />}
                  </div>
                  <div className="challenge-opt-info">
                    <span className="challenge-opt-brand" style={{ color: brandColors[opt.brand] || '#666' }}>{opt.brand}</span>
                    <strong>{opt.model}</strong>
                  </div>
                </div>
              )
            })}
          </div>
        )}

        {c.type === 'compare' && (
          <div className="challenge-compare">
            {c.products.map((p, i) => (
              <div key={p.id} className="challenge-compare-product">
                <div className="challenge-opt-img">
                  {p.image && <img src={imgSrc(p.image)} alt={p.model} onError={e => { e.target.style.display = 'none' }} />}
                </div>
                <strong>{p.model}</strong>
                <span className="challenge-opt-brand" style={{ color: brandColors[p.brand] || '#666' }}>{p.brand}</span>
                {revealed ? (
                  <div className="challenge-spec-reveal">{tSpec(lang, c.specKey)}: <strong>{p.specValue}</strong></div>
                ) : (
                  <div className="challenge-spec-hidden">???</div>
                )}
              </div>
            ))}
            {!revealed && (
              <button className="btn-next" onClick={() => setRevealed(true)}>{t(lang, 'challengeReveal')}</button>
            )}
            {revealed && (
              <button className="btn-next" onClick={nextChallenge}>{t(lang, 'quizNext')}</button>
            )}
          </div>
        )}

        {c.type === 'identify_specs' && (
          <div className="challenge-identify">
            {c.product.image && (
              <div className="challenge-product-img">
                <img src={imgSrc(c.product.image)} alt={c.product.model} onError={e => { e.target.style.display = 'none' }} />
              </div>
            )}
            <div className="challenge-spec-options">
              {c.options.map(opt => {
                let cls = 'challenge-spec-option'
                if (showAnswer) {
                  if (opt.id === c.answerId) cls += ' correct'
                  else if (opt.id === selected) cls += ' wrong'
                }
                return (
                  <div key={opt.id} className={cls} onClick={() => handleSelect(opt.id)}>
                    <p>{opt.specs}</p>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {showAnswer && c.type !== 'compare' && (
          <div className="quiz-feedback">
            <p className={selected === c.answerId ? 'feedback-correct' : 'feedback-wrong'}>
              {selected === c.answerId
                ? (lang === 'zh-TW' ? '✓ 正確！' : '✓ Correct!')
                : (lang === 'zh-TW' ? '✗ 答錯了' : '✗ Incorrect')}
            </p>
            <button className="btn-next" onClick={nextChallenge}>
              {currentIdx + 1 >= challenges.length ? t(lang, 'quizSeeResults') : t(lang, 'quizNext')}
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
