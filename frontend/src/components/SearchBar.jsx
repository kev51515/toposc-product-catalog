import { useState, useEffect } from 'react'
import { t, industryLabel } from '../i18n'

export default function SearchBar({
  lang, value, onSearch,
  industries, selectedIndustry, onIndustryChange,
  // Category filter chips
  categories = [], availableCategories = [], selectedCategory = '', onCategorySelect,
}) {
  const [input, setInput] = useState(value)

  // Sync local input when value is cleared externally (e.g. brand/category filter selected)
  useEffect(() => { setInput(value) }, [value])

  const handleSubmit = (e) => { e.preventDefault(); onSearch(input) }

  // Build a set of available category keys for O(1) lookup
  const availSet = new Set(
    (availableCategories.length ? availableCategories : categories).map(c => c.en)
  )
  // When a brand is active, grey-out categories not available for that brand
  const brandIsSelected = availableCategories.length > 0 && availableCategories.length < categories.length

  return (
    <div className="search-section">
      <form className="search-form" onSubmit={handleSubmit}>
        <input type="text" className="search-input"
          placeholder={t(lang, 'searchPlaceholder')}
          value={input} onChange={e => setInput(e.target.value)} />
        <select className="industry-select" value={selectedIndustry}
          onChange={e => onIndustryChange(e.target.value)}>
          <option value="">{t(lang, 'allIndustries')}</option>
          {industries.map(ind => (
            <option key={ind.en} value={ind.en}>{industryLabel(lang, ind)}</option>
          ))}
        </select>
        <button type="submit" className="btn-search">{t(lang, 'btnSearch')}</button>
      </form>

      {/* Dynamic category filter chips */}
      {categories.length > 0 && (
        <div className="quick-chips category-chips">
          {categories.map(cat => {
            const key = cat.en
            const label = lang === 'zh-TW' ? cat.zh : cat.en
            const isSelected = selectedCategory === key
            const isAvailable = !brandIsSelected || availSet.has(key)
            return (
              <button
                key={key}
                className={`chip category-chip
                  ${isSelected ? ' chip-selected' : ''}
                  ${!isAvailable ? ' chip-unavailable' : ''}`}
                onClick={() => isAvailable && onCategorySelect(isSelected ? '' : key)}
                disabled={!isAvailable}
                title={!isAvailable
                  ? (lang === 'zh-TW' ? '此品牌無此類別' : 'Not available for selected brand')
                  : undefined}
              >
                {label}
              </button>
            )
          })}
        </div>
      )}
    </div>
  )
}
