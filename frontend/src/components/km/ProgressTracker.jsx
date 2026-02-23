import { t } from '../../i18n'

export default function ProgressTracker({ lang, products, brands, categories, progress, onReset }) {
  const explorerViewed = progress?.explorer?.viewedIds?.length || 0
  const totalProducts = products.length
  const explorerPct = totalProducts > 0 ? Math.round((explorerViewed / totalProducts) * 100) : 0

  const quizHistory = progress?.quiz?.history || []
  const totalQuizzes = quizHistory.length
  const avgQuizScore = totalQuizzes > 0
    ? Math.round(quizHistory.reduce((sum, h) => sum + (h.score / h.total) * 100, 0) / totalQuizzes)
    : 0
  const bestQuizScore = totalQuizzes > 0
    ? Math.round(Math.max(...quizHistory.map(h => (h.score / h.total) * 100)))
    : 0

  const fcHistory = progress?.flashcards?.history || []
  const totalFlashcardSessions = fcHistory.length
  const totalCardsReviewed = fcHistory.reduce((sum, h) => sum + h.total, 0)
  const totalKnown = fcHistory.reduce((sum, h) => sum + h.known, 0)
  const fcKnownPct = totalCardsReviewed > 0 ? Math.round((totalKnown / totalCardsReviewed) * 100) : 0

  const chHistory = progress?.challenge?.history || []
  const totalChallenges = chHistory.length
  const avgChallenge = totalChallenges > 0
    ? Math.round(chHistory.reduce((sum, h) => sum + (h.score / h.total) * 100, 0) / totalChallenges)
    : 0

  // Overall score
  const modules = [
    { weight: 30, score: explorerPct },
    { weight: 30, score: avgQuizScore },
    { weight: 20, score: fcKnownPct },
    { weight: 20, score: avgChallenge },
  ]
  const overallScore = Math.round(modules.reduce((sum, m) => sum + (m.weight / 100) * m.score, 0))

  const getLevel = (score) => {
    if (score >= 90) return { label: lang === 'zh-TW' ? '產品專家' : 'Product Expert', color: '#f39c12' }
    if (score >= 70) return { label: lang === 'zh-TW' ? '進階學員' : 'Advanced Learner', color: '#27ae60' }
    if (score >= 40) return { label: lang === 'zh-TW' ? '學習中' : 'Learning', color: '#3498db' }
    return { label: lang === 'zh-TW' ? '新手入門' : 'Beginner', color: '#95a5a6' }
  }

  const level = getLevel(overallScore)

  return (
    <div className="km-progress-tracker">
      <div className="km-section-header">
        <h2>{t(lang, 'progressTitle')}</h2>
        <p>{t(lang, 'progressDesc')}</p>
      </div>

      {/* Overall Score */}
      <div className="progress-overview">
        <div className="progress-score-circle">
          <svg viewBox="0 0 120 120" width="120" height="120">
            <circle cx="60" cy="60" r="54" fill="none" stroke="#e8e8e8" strokeWidth="8" />
            <circle cx="60" cy="60" r="54" fill="none" stroke={level.color} strokeWidth="8"
              strokeDasharray={`${(overallScore / 100) * 339.3} 339.3`}
              strokeLinecap="round" transform="rotate(-90 60 60)" />
          </svg>
          <div className="progress-score-text">
            <span className="progress-score-num">{overallScore}</span>
            <span className="progress-score-label">%</span>
          </div>
        </div>
        <div className="progress-level">
          <h3 style={{ color: level.color }}>{level.label}</h3>
          <p>{t(lang, 'progressOverall')}</p>
        </div>
      </div>

      {/* Module Breakdown */}
      <div className="progress-modules">
        {/* Explorer */}
        <div className="progress-module">
          <div className="pm-header">
            <h4>{t(lang, 'kmTabExplorer')}</h4>
          </div>
          <div className="pm-stats">
            <div className="pm-bar">
              <div className="pm-bar-fill" style={{ width: `${explorerPct}%`, background: '#3498db' }} />
            </div>
            <span className="pm-value">{explorerViewed}/{totalProducts} {t(lang, 'progressProductsViewed')}</span>
          </div>
        </div>

        {/* Quiz */}
        <div className="progress-module">
          <div className="pm-header">
            <h4>{t(lang, 'kmTabQuiz')}</h4>
          </div>
          <div className="pm-stats">
            <div className="pm-bar">
              <div className="pm-bar-fill" style={{ width: `${avgQuizScore}%`, background: '#27ae60' }} />
            </div>
            <span className="pm-value">
              {t(lang, 'progressQuizStats', { total: totalQuizzes, avg: avgQuizScore, best: bestQuizScore })}
            </span>
          </div>
        </div>

        {/* Flashcards */}
        <div className="progress-module">
          <div className="pm-header">
            <h4>{t(lang, 'kmTabFlashcards')}</h4>
          </div>
          <div className="pm-stats">
            <div className="pm-bar">
              <div className="pm-bar-fill" style={{ width: `${fcKnownPct}%`, background: '#e67e22' }} />
            </div>
            <span className="pm-value">
              {t(lang, 'progressFcStats', { sessions: totalFlashcardSessions, cards: totalCardsReviewed, pct: fcKnownPct })}
            </span>
          </div>
        </div>

        {/* Challenge */}
        <div className="progress-module">
          <div className="pm-header">
            <h4>{t(lang, 'kmTabChallenge')}</h4>
          </div>
          <div className="pm-stats">
            <div className="pm-bar">
              <div className="pm-bar-fill" style={{ width: `${avgChallenge}%`, background: '#9b59b6' }} />
            </div>
            <span className="pm-value">
              {t(lang, 'progressChStats', { total: totalChallenges, avg: avgChallenge })}
            </span>
          </div>
        </div>
      </div>

      {/* Recent Activity */}
      {(quizHistory.length > 0 || fcHistory.length > 0 || chHistory.length > 0) && (
        <div className="progress-recent">
          <h3>{t(lang, 'progressRecent')}</h3>
          <div className="progress-timeline">
            {[...quizHistory.map(h => ({ ...h, type: 'quiz' })),
              ...fcHistory.map(h => ({ ...h, type: 'flashcard' })),
              ...chHistory.map(h => ({ ...h, type: 'challenge' }))]
              .sort((a, b) => b.date - a.date)
              .slice(0, 10)
              .map((item, i) => (
                <div key={i} className="timeline-item">
                  <span className="timeline-icon">
                    {item.type === 'quiz' ? '—' : item.type === 'flashcard' ? '—' : '—'}
                  </span>
                  <span className="timeline-desc">
                    {item.type === 'quiz' && `${t(lang, 'kmTabQuiz')}: ${item.score}/${item.total}`}
                    {item.type === 'flashcard' && `${t(lang, 'kmTabFlashcards')}: ${item.known}/${item.total} ${t(lang, 'fcKnown')}`}
                    {item.type === 'challenge' && `${t(lang, 'kmTabChallenge')}: ${item.score}/${item.total}`}
                  </span>
                  <span className="timeline-date">{new Date(item.date).toLocaleDateString()}</span>
                </div>
              ))}
          </div>
        </div>
      )}

      <div className="progress-actions">
        <button className="btn-reset-progress" onClick={() => {
          if (window.confirm(lang === 'zh-TW' ? '確定要重設所有學習進度嗎？' : 'Reset all learning progress?')) {
            onReset()
          }
        }}>
          {t(lang, 'progressReset')}
        </button>
      </div>
    </div>
  )
}
