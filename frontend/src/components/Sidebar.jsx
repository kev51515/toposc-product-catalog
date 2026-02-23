import { t } from '../i18n'

export default function Sidebar({
  lang, brands,
  availableBrands,
  selectedBrand,
  onBrandSelect, brandColors,
  // category filter active — used to decide whether to grey out unavailable brands
  selectedCategory,
}) {
  // When a category is selected, only show brands that carry it
  const filterActive = !!selectedCategory
  const brandAvailSet = new Set(availableBrands && availableBrands.length ? availableBrands : brands)

  const visibleBrands = filterActive
    ? brands.filter(b => brandAvailSet.has(b)).sort((a, b) => a.localeCompare(b))
    : [...brands].sort((a, b) => a.localeCompare(b))

  return (
    <aside className="sidebar">
      <div className="sidebar-section">
        <h3>{t(lang, 'sidebarBrands')}</h3>
        <button
          className={`sidebar-btn ${!selectedBrand ? 'active' : ''}`}
          onClick={() => onBrandSelect('')}
        >{t(lang, 'allBrands')}</button>

        {visibleBrands.map(brand => {
          const isActive = selectedBrand === brand
          return (
            <button
              key={brand}
              className={`sidebar-btn ${isActive ? 'active' : ''}`}
              onClick={() => onBrandSelect(brand)}
              style={isActive ? { borderLeft: `4px solid ${brandColors[brand] || '#666'}` } : {}}
            >
              <span className="brand-dot" style={{ background: brandColors[brand] || '#888' }} />
              {brand}
            </button>
          )
        })}
      </div>
    </aside>
  )
}
