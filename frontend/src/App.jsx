import { useEffect, useState } from 'react'
import { BRAND_COLORS } from './constants'
import { useFilters } from './hooks/useFilters'
import { t } from './i18n'
import LandingPage   from './components/LandingPage'
import Header        from './components/Header'
import SearchBar     from './components/SearchBar'
import Sidebar       from './components/Sidebar'
import ProductGrid   from './components/ProductGrid'
import ProductModal  from './components/ProductModal'
import CompareView   from './components/CompareView'
import IndustryView  from './components/IndustryView'
import KMDashboard   from './components/km/KMDashboard'
import './App.css'

export default function App() {
  const [lang, setLang] = useState('zh-TW')
  const [mode, setMode] = useState('landing')   // 'landing' | 'sales' | 'km'
  const [tab,  setTab]  = useState('browse')
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [compareList,     setCompareList]     = useState([])

  const {
    products, brands, categories, industries, loading,
    searchQuery, selectedBrand, selectedCategory, selectedIndustry,
    availableBrands, availableCategories,
    initialize,
    handleSearch, handleBrandFilter, handleCategoryFilter,
    handleIndustryChange, handleClearAllFilters,
  } = useFilters()

  // Bootstrap data when entering sales mode
  useEffect(() => {
    if (mode === 'sales') initialize()
  }, [mode]) // eslint-disable-line react-hooks/exhaustive-deps

  const toggleCompare = (product) => {
    setCompareList(prev => {
      if (prev.find(p => p.id === product.id)) return prev.filter(p => p.id !== product.id)
      return prev.length >= 4 ? prev : [...prev, product]
    })
  }

  // ── Landing ────────────────────────────────────────────────────────────────
  if (mode === 'landing') {
    return (
      <div className="app">
        <LandingPage lang={lang} setLang={setLang} onSelectMode={setMode} />
      </div>
    )
  }

  // ── Knowledge Management ───────────────────────────────────────────────────
  if (mode === 'km') {
    return (
      <div className="app">
        <KMDashboard lang={lang} setLang={setLang} onBack={() => setMode('landing')} brandColors={BRAND_COLORS} />
      </div>
    )
  }

  // ── Sales mode ─────────────────────────────────────────────────────────────
  return (
    <div className="app">
      <Header
        lang={lang} setLang={setLang}
        tab={tab}   setTab={setTab}
        productCount={products.length}
        onBack={() => setMode('landing')}
      />

      {tab === 'browse' && (
        <div className="main-layout">
          <Sidebar
            lang={lang}
            brands={brands}
            availableBrands={availableBrands}
            selectedBrand={selectedBrand}
            selectedCategory={selectedCategory}
            onBrandSelect={handleBrandFilter}
            brandColors={BRAND_COLORS}
          />

          <div className="content">
            <SearchBar
              lang={lang} value={searchQuery} onSearch={handleSearch}
              industries={industries} selectedIndustry={selectedIndustry}
              onIndustryChange={handleIndustryChange}
              categories={categories}
              availableCategories={availableCategories}
              selectedCategory={selectedCategory}
              onCategorySelect={handleCategoryFilter}
            />

            {/* Active filter chips */}
            {(selectedBrand || selectedCategory) && (
              <div className="active-filters">
                <span className="active-filters-label">
                  {lang === 'zh-TW' ? '篩選中：' : 'Active filters:'}
                </span>
                {selectedBrand && (
                  <span className="active-filter-chip">
                    <span className="brand-dot" style={{ background: BRAND_COLORS[selectedBrand] || '#888' }} />
                    {selectedBrand}
                    <button onClick={() => handleBrandFilter('')} title="Remove">×</button>
                  </span>
                )}
                {selectedCategory && (
                  <span className="active-filter-chip">
                    {lang === 'zh-TW'
                      ? categories.find(c => c.en === selectedCategory)?.zh || selectedCategory
                      : selectedCategory}
                    <button onClick={() => handleCategoryFilter('')} title="Remove">×</button>
                  </span>
                )}
                {selectedBrand && selectedCategory && (
                  <button className="active-filter-clear-all" onClick={handleClearAllFilters}>
                    {lang === 'zh-TW' ? '清除全部' : 'Clear all'}
                  </button>
                )}
              </div>
            )}

            <ProductGrid
              lang={lang} products={products} loading={loading}
              brandColors={BRAND_COLORS}
              onProductClick={setSelectedProduct}
              compareList={compareList}
              onToggleCompare={toggleCompare}
            />
          </div>
        </div>
      )}

      {tab === 'compare' && (
        <CompareView
          lang={lang} compareList={compareList}
          onRemove={id => setCompareList(prev => prev.filter(p => p.id !== id))}
          onClear={() => setCompareList([])}
          brandColors={BRAND_COLORS}
        />
      )}

      {tab === 'industry' && (
        <IndustryView lang={lang} industries={industries} brandColors={BRAND_COLORS} onProductClick={setSelectedProduct} />
      )}

      {selectedProduct && (
        <ProductModal
          lang={lang} product={selectedProduct} brandColors={BRAND_COLORS}
          onClose={() => setSelectedProduct(null)}
          onCompare={() => { toggleCompare(selectedProduct); setSelectedProduct(null) }}
          isInCompare={compareList.some(p => p.id === selectedProduct.id)}
        />
      )}

      {compareList.length > 0 && tab === 'browse' && (
        <div className="compare-bar">
          <span>{t(lang, 'compareBar', { count: compareList.length })}</span>
          <div className="compare-bar-items">
            {compareList.map(p => (
              <span key={p.id} className="compare-chip">
                {p.model} <button onClick={() => toggleCompare(p)}>×</button>
              </span>
            ))}
          </div>
          <button className="btn-compare" onClick={() => setTab('compare')}>
            {t(lang, 'compareNow')}
          </button>
        </div>
      )}
    </div>
  )
}
