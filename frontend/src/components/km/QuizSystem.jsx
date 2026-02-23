import { useState, useMemo, useCallback } from 'react'
import { imgSrc } from '../../hooks/useApi'
import { t, productName, productDesc, productSpecs, tSpec } from '../../i18n'

function shuffleArray(arr) {
  const a = [...arr]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

function generateQuestions(products, lang, count = 10) {
  if (products.length < 4) return []
  const shuffled = shuffleArray(products)
  const questions = []
  const qTypes = ['brand', 'model', 'spec', 'image', 'description']

  for (let i = 0; i < Math.min(count, shuffled.length); i++) {
    const correct = shuffled[i]
    const others = shuffleArray(products.filter(p => p.id !== correct.id)).slice(0, 3)
    const qType = qTypes[i % qTypes.length]

    let question, options, answer

    if (qType === 'brand') {
      question = lang === 'zh-TW'
        ? `「${correct.model}」屬於哪個品牌？`
        : `Which brand does "${correct.model}" belong to?`
      const allBrands = [...new Set(products.map(p => p.brand))]
      const wrongBrands = shuffleArray(allBrands.filter(b => b !== correct.brand)).slice(0, 3)
      options = shuffleArray([correct.brand, ...wrongBrands])
      answer = correct.brand
    } else if (qType === 'model') {
      const name = productName(lang, correct)
      question = lang === 'zh-TW'
        ? `以下哪個型號對應「${name}」？`
        : `Which model corresponds to "${name}"?`
      options = shuffleArray([correct.model, ...others.map(p => p.model)])
      answer = correct.model
    } else if (qType === 'spec') {
      const specs = productSpecs(lang, correct)
      const specEntries = Object.entries(specs)
      if (specEntries.length > 0) {
        const [specKey, specVal] = specEntries[Math.floor(Math.random() * specEntries.length)]
        const specLabel = tSpec(lang, specKey)
        question = lang === 'zh-TW'
          ? `「${correct.model}」的${specLabel}是什麼？`
          : `What is the ${specLabel} of "${correct.model}"?`
        const otherSpecs = others.map(p => {
          const s = productSpecs(lang, p)
          return s[specKey] || (lang === 'zh-TW' ? '無資料' : 'N/A')
        }).filter(v => v !== specVal)
        const wrongOpts = [...new Set(otherSpecs)].slice(0, 3)
        while (wrongOpts.length < 3) {
          wrongOpts.push(lang === 'zh-TW' ? '其他規格' : 'Other')
        }
        options = shuffleArray([specVal, ...wrongOpts.slice(0, 3)])
        answer = specVal
      } else {
        // Fallback to brand question
        question = lang === 'zh-TW'
          ? `「${correct.model}」屬於哪個品牌？`
          : `Which brand does "${correct.model}" belong to?`
        const allBrands = [...new Set(products.map(p => p.brand))]
        const wrongBrands = shuffleArray(allBrands.filter(b => b !== correct.brand)).slice(0, 3)
        options = shuffleArray([correct.brand, ...wrongBrands])
        answer = correct.brand
      }
    } else if (qType === 'image') {
      if (correct.image) {
        question = lang === 'zh-TW'
          ? '這張圖片對應哪個產品型號？'
          : 'Which product model matches this image?'
        options = shuffleArray([correct.model, ...others.map(p => p.model)])
        answer = correct.model
        questions.push({ question, options, answer, image: correct.image, product: correct })
        continue
      } else {
        question = lang === 'zh-TW'
          ? `「${correct.model}」屬於哪個品牌？`
          : `Which brand does "${correct.model}" belong to?`
        const allBrands = [...new Set(products.map(p => p.brand))]
        const wrongBrands = shuffleArray(allBrands.filter(b => b !== correct.brand)).slice(0, 3)
        options = shuffleArray([correct.brand, ...wrongBrands])
        answer = correct.brand
      }
    } else {
      const desc = productDesc(lang, correct)
      if (desc && desc.length > 10) {
        const shortDesc = desc.length > 80 ? desc.slice(0, 80) + '...' : desc
        question = lang === 'zh-TW'
          ? `以下描述對應哪個產品？\n「${shortDesc}」`
          : `Which product matches this description?\n"${shortDesc}"`
        options = shuffleArray([correct.model, ...others.map(p => p.model)])
        answer = correct.model
      } else {
        question = lang === 'zh-TW'
          ? `「${correct.model}」屬於哪個品牌？`
          : `Which brand does "${correct.model}" belong to?`
        const allBrands = [...new Set(products.map(p => p.brand))]
        const wrongBrands = shuffleArray(allBrands.filter(b => b !== correct.brand)).slice(0, 3)
        options = shuffleArray([correct.brand, ...wrongBrands])
        answer = correct.brand
      }
    }

    questions.push({ question, options, answer, product: correct })
  }
  return questions
}

export default function QuizSystem({ lang, products, brands, categories, brandColors, progress, onProgress }) {
  const [quizBrand, setQuizBrand] = useState('')
  const [quizCategory, setQuizCategory] = useState('')
  const [quizStarted, setQuizStarted] = useState(false)
  const [questions, setQuestions] = useState([])
  const [currentQ, setCurrentQ] = useState(0)
  const [selected, setSelected] = useState(null)
  const [showResult, setShowResult] = useState(false)
  const [score, setScore] = useState(0)
  const [answers, setAnswers] = useState([])
  const [quizFinished, setQuizFinished] = useState(false)

  const filteredProducts = useMemo(() => {
    let result = products
    if (quizBrand) result = result.filter(p => p.brand === quizBrand)
    if (quizCategory) result = result.filter(p => p.category === quizCategory || p.category_en === quizCategory)
    return result
  }, [products, quizBrand, quizCategory])

  const startQuiz = () => {
    const qs = generateQuestions(filteredProducts, lang, 10)
    if (qs.length === 0) return
    setQuestions(qs)
    setCurrentQ(0)
    setSelected(null)
    setShowResult(false)
    setScore(0)
    setAnswers([])
    setQuizFinished(false)
    setQuizStarted(true)
  }

  const handleAnswer = (option) => {
    if (showResult) return
    setSelected(option)
    setShowResult(true)
    const isCorrect = option === questions[currentQ].answer
    if (isCorrect) setScore(s => s + 1)
    setAnswers(prev => [...prev, { question: questions[currentQ].question, selected: option, correct: questions[currentQ].answer, isCorrect }])
  }

  const nextQuestion = () => {
    if (currentQ + 1 >= questions.length) {
      setQuizFinished(true)
      // Save quiz result
      const quizHistory = progress?.quiz?.history || []
      quizHistory.push({
        date: Date.now(),
        score: score + (selected === questions[currentQ]?.answer ? 0 : 0), // already counted
        total: questions.length,
        brand: quizBrand || 'all',
        category: quizCategory || 'all'
      })
      onProgress({ history: quizHistory, totalQuizzes: quizHistory.length })
    } else {
      setCurrentQ(c => c + 1)
      setSelected(null)
      setShowResult(false)
    }
  }

  if (!quizStarted) {
    return (
      <div className="km-quiz">
        <div className="km-section-header">
          <h2>{t(lang, 'quizTitle')}</h2>
          <p>{t(lang, 'quizDesc')}</p>
        </div>

        <div className="quiz-setup">
          <div className="quiz-setup-card">
            <h3>{t(lang, 'quizSetup')}</h3>
            <div className="km-filters">
              <label>
                {t(lang, 'quizFilterBrand')}
                <select value={quizBrand} onChange={e => setQuizBrand(e.target.value)}>
                  <option value="">{t(lang, 'allBrands')}</option>
                  {brands.map(b => <option key={b} value={b}>{b}</option>)}
                </select>
              </label>
              <label>
                {t(lang, 'quizFilterCategory')}
                <select value={quizCategory} onChange={e => setQuizCategory(e.target.value)}>
                  <option value="">{t(lang, 'allCategories')}</option>
                  {categories.map(c => (
                    <option key={c.en} value={c.en}>{lang === 'zh-TW' ? c.zh : c.en}</option>
                  ))}
                </select>
              </label>
            </div>
            <p className="quiz-pool-info">
              {t(lang, 'quizPoolSize', { count: filteredProducts.length })}
            </p>
            <button className="btn-start-quiz" onClick={startQuiz}
              disabled={filteredProducts.length < 4}>
              {t(lang, 'quizStart')}
            </button>
            {filteredProducts.length < 4 && (
              <p className="quiz-warning">{t(lang, 'quizMinProducts')}</p>
            )}
          </div>

          {(progress?.quiz?.history || []).length > 0 && (
            <div className="quiz-history">
              <h3>{t(lang, 'quizHistory')}</h3>
              {(progress.quiz.history || []).slice(-5).reverse().map((h, i) => (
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

  if (quizFinished) {
    const finalScore = answers.filter(a => a.isCorrect).length
    const pct = Math.round((finalScore / questions.length) * 100)
    return (
      <div className="km-quiz">
        <div className="quiz-result">
          <div className="quiz-result-header">
            <div className="quiz-result-score">{finalScore}/{questions.length}</div>
            <div className="quiz-result-pct">{pct}%</div>
            <div className="quiz-result-grade">
              {pct >= 90 ? t(lang, 'quizExcellent') :
               pct >= 70 ? t(lang, 'quizGood') :
               pct >= 50 ? t(lang, 'quizKeepLearning') :
               t(lang, 'quizNeedsPractice')}
            </div>
          </div>

          <div className="quiz-result-review">
            <h3>{t(lang, 'quizReview')}</h3>
            {answers.map((a, i) => (
              <div key={i} className={`quiz-review-item ${a.isCorrect ? 'correct' : 'wrong'}`}>
                <span className="review-icon">{a.isCorrect ? '✓' : '✗'}</span>
                <div className="review-content">
                  <p className="review-q">{a.question}</p>
                  {!a.isCorrect && (
                    <p className="review-answer">
                      {t(lang, 'quizCorrectAnswer')}: <strong>{a.correct}</strong>
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>

          <div className="quiz-result-actions">
            <button className="btn-start-quiz" onClick={startQuiz}>{t(lang, 'quizRetry')}</button>
            <button className="btn-quiz-back" onClick={() => setQuizStarted(false)}>{t(lang, 'quizBackSetup')}</button>
          </div>
        </div>
      </div>
    )
  }

  const q = questions[currentQ]
  return (
    <div className="km-quiz">
      <div className="quiz-progress">
        <div className="quiz-progress-bar">
          <div className="quiz-progress-fill" style={{ width: `${((currentQ + 1) / questions.length) * 100}%` }} />
        </div>
        <span>{t(lang, 'quizProgress', { current: currentQ + 1, total: questions.length, score })}</span>
      </div>

      <div className="quiz-card">
        {q.image && (
          <div className="quiz-image">
            <img src={imgSrc(q.image)} alt="product" />
          </div>
        )}
        <h3 className="quiz-question">{q.question}</h3>
        <div className="quiz-options">
          {q.options.map((opt, i) => {
            let cls = 'quiz-option'
            if (showResult) {
              if (opt === q.answer) cls += ' correct'
              else if (opt === selected) cls += ' wrong'
            } else if (opt === selected) {
              cls += ' selected'
            }
            return (
              <button key={i} className={cls} onClick={() => handleAnswer(opt)}>
                <span className="option-letter">{String.fromCharCode(65 + i)}</span>
                <span className="option-text">{opt}</span>
              </button>
            )
          })}
        </div>
        {showResult && (
          <div className="quiz-feedback">
            <p className={selected === q.answer ? 'feedback-correct' : 'feedback-wrong'}>
              {selected === q.answer
                ? (lang === 'zh-TW' ? '✓ 答對了！' : '✓ Correct!')
                : (lang === 'zh-TW' ? `✗ 答錯了。正確答案是：${q.answer}` : `✗ Wrong. The correct answer is: ${q.answer}`)}
            </p>
            <button className="btn-next" onClick={nextQuestion}>
              {currentQ + 1 >= questions.length ? t(lang, 'quizSeeResults') : t(lang, 'quizNext')}
            </button>
          </div>
        )}
      </div>
    </div>
  )
}
