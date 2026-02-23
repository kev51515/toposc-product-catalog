import { useState, useEffect, useRef } from 'react'
import { fetchApi } from './hooks/useApi'
import { t } from './i18n'
import LandingPage from './components/LandingPage'
import Header from './components/Header'
import SearchBar from './components/SearchBar'
import Sidebar from './components/Sidebar'
import ProductGrid from './components/ProductGrid'
import ProductModal from './components/ProductModal'
import CompareView from './components/CompareView'
import IndustryView from './components/IndustryView'
import KMDashboard from './components/km/KMDashboard'
import './App.css'

const BRAND_COLORS = {
  'Ingersoll Rand': '#1a5632',
  'STANLEY': '#f4b400',
  '3arm': '#e74c3c',
  'HANTAS': '#3498db',
  'CASUN': '#00a86b',
  'DOGA': '#e67e22',
  'OHTAKE': '#9b59b6',
  'Crane/BMS': '#34495e',
  'BMS/Crane': '#34495e',
  'OSC': '#2c3e50',
  '台達/Delta': '#c0392b',
}

export default function App() {
  const [lang, setLang] = useState('zh-TW')
  const [mode, setMode] = useState('landing') // 'landing' | 'sales' | 'km'
  const [tab, setTab] = useState('browse')
  const [products, setProducts] = useState([])
  const [brands, setBrands] = useState([])
  const [categories, setCategories] = useState([])
  const [industries, setIndustries] = useState([])
  const [loading, setLoading] = useState(false)

  // Filter state
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedBrand, setSelectedBrand] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('')
  const [selectedIndustry, setSelectedIndustry] = useState('')

  // Available options for cross-filtering (subset of full lists)
  const [availableBrands, setAvailableBrands] = useState([])
  const [availableCategories, setAvailableCategories] = useState([])

  const [selectedProduct, setSelectedProduct] = useState(null)
  const [compareList, setCompareList] = useState([])

  // Race-condition guard: ignore stale responses from rapid filter clicks
  const loadReqRef = useRef(0)

  useEffect(() => {
    if (mode === 'sales') {
      Promise.all([
        fetchApi('/brands'),
        fetchApi('/categories'),
        fetchApi('/industries'),
      ]).then(([b, c, i]) => {
        const allBrands = b.brands || []
        const allCats = c.categories || []
        setBrands(allBrands)
        setCategories(allCats)
        setIndustries(i.industries || [])
        setAvailableBrands(allBrands)
        setAvailableCategories(allCats)
      })
      loadProducts()
    }
  }, [mode])

  const loadProducts = async (params = {}) => {
    const reqId = ++loadReqRef.current
    setLoading(true)
    try {
      const data = await fetchApi('/products', params)
      if (reqId === loadReqRef.current) {
        setProducts(data.products || [])
      }
    } finally {
      if (reqId === loadReqRef.current) {
        setLoading(false)
      }
    }
  }

  // ── Search ──────────────────────────────────────────────────────────────────
  const handleSearch = async (query) => {
    setSearchQuery(query)
    setSelectedBrand('')
    setSelectedCategory('')
    // Reset available filter lists — text search shows global context
    setAvailableBrands(brands)
    setAvailableCategories(categories)

    if (!query.trim()) {
      loadProducts(selectedIndustry ? { industry: selectedIndustry } : {})
      return
    }

    const reqId = ++loadReqRef.current
    setLoading(true)
    try {
      const data = await fetchApi('/search', {
        q: query, limit: 50,
        industry: selectedIndustry || undefined,
      })
      if (reqId === loadReqRef.current) {
        setProducts(data.results || [])
      }
    } finally {
      if (reqId === loadReqRef.current) {
        setLoading(false)
      }
    }
  }

  // ── Brand filter ─────────────────────────────────────────────────────────────
  const handleBrandFilter = async (brand) => {
    setSearchQuery('')
    const ind = selectedIndustry || undefined

    if (brand) {
      // Fetch which categories this brand has
      const catData = await fetchApi('/categories', { brand })
      const brandCats = catData.categories || []
      setAvailableCategories(brandCats)

      // Keep the current category only if it exists in this brand's set
      const catStillValid = selectedCategory && brandCats.some(c => c.en === selectedCategory)
      const nextCategory = catStillValid ? selectedCategory : ''
      setSelectedCategory(nextCategory)
      setSelectedBrand(brand)
      loadProducts({ brand, category: nextCategory || undefined, industry: ind })

      // Narrow brand list to those sharing the retained category (if any)
      if (nextCategory) {
        const brandData = await fetchApi('/brands', { category: nextCategory })
        setAvailableBrands(brandData.brands || brands)
      } else {
        setAvailableBrands(brands)
      }
    } else {
      // Clearing the brand — restore context
      setSelectedBrand('')
      setAvailableCategories(categories)
      if (selectedCategory) {
        const brandData = await fetchApi('/brands', { category: selectedCategory })
        setAvailableBrands(brandData.brands || brands)
        loadProducts({ category: selectedCategory, industry: ind })
      } else {
        setAvailableBrands(brands)
        loadProducts(ind ? { industry: ind } : {})
      }
    }
  }

  // ── Category filter ───────────────────────────────────────────────────────────
  const handleCategoryFilter = async (category) => {
    setSearchQuery('')
    const ind = selectedIndustry || undefined

    if (category) {
      // Fetch which brands carry this category
      const brandData = await fetchApi('/brands', { category })
      const catBrands = brandData.brands || []
      setAvailableBrands(catBrands)

      // Keep the current brand only if it exists in this category's set
      const brandStillValid = selectedBrand && catBrands.includes(selectedBrand)
      const nextBrand = brandStillValid ? selectedBrand : ''
      setSelectedBrand(nextBrand)
      setSelectedCategory(category)
      loadProducts({ category, brand: nextBrand || undefined, industry: ind })

      // Narrow category list to those available for the retained brand (if any)
      if (nextBrand) {
        const catData = await fetchApi('/categories', { brand: nextBrand })
        setAvailableCategories(catData.categories || categories)
      } else {
        setAvailableCategories(categories)
      }
    } else {
      // Clearing the category — restore context
      setSelectedCategory('')
      setAvailableBrands(brands)
      if (selectedBrand) {
        const catData = await fetchApi('/categories', { brand: selectedBrand })
        setAvailableCategories(catData.categories || categories)
        loadProducts({ brand: selectedBrand, industry: ind })
      } else {
        setAvailableCategories(categories)
        loadProducts(ind ? { industry: ind } : {})
      }
    }
  }

  // ── Clear all filters ─────────────────────────────────────────────────────────
  const handleClearAllFilters = () => {
    setSelectedBrand('')
    setSelectedCategory('')
    setAvailableBrands(brands)
    setAvailableCategories(categories)
    loadProducts(selectedIndustry ? { industry: selectedIndustry } : {})
  }

  // ── Industry filter ───────────────────────────────────────────────────────────
  const handleIndustryChange = (industry) => {
    setSelectedIndustry(industry)
    setSearchQuery('')
    // Industry change resets brand/category to avoid stale cross-filter state
    setSelectedBrand('')
    setSelectedCategory('')
    setAvailableBrands(brands)
    setAvailableCategories(categories)
    loadProducts(industry ? { industry } : {})
  }

  const toggleCompare = (product) => {
    setCompareList(prev => {
      const exists = prev.find(p => p.id === product.id)
      if (exists) return prev.filter(p => p.id !== product.id)
      if (prev.length >= 4) return prev
      return [...prev, product]
    })
  }

  const handleSelectMode = (newMode) => {
    setMode(newMode)
  }

  // Landing Page
  if (mode === 'landing') {
    return (
      <div className="app">
        <LandingPage lang={lang} setLang={setLang} onSelectMode={handleSelectMode} />
      </div>
    )
  }

  // Knowledge Management Mode
  if (mode === 'km') {
    return (
      <div className="app">
        <KMDashboard lang={lang} setLang={setLang} onBack={() => setMode('landing')} brandColors={BRAND_COLORS} />
      </div>
    )
  }

  // Sales Mode
  return (
    <div className="app">
      <Header lang={lang} setLang={setLang} tab={tab} setTab={setTab} productCount={products.length} onBack={() => setMode('landing')} />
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
              lang={lang} products={products} loading={loading} brandColors={BRAND_COLORS}
              onProductClick={setSelectedProduct} compareList={compareList}
              onToggleCompare={toggleCompare}
            />
          </div>
        </div>
      )}
      {tab === 'compare' && (
        <CompareView
          lang={lang} compareList={compareList}
          onRemove={(id) => setCompareList(prev => prev.filter(p => p.id !== id))}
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
          <button className="btn-compare" onClick={() => setTab('compare')}>{t(lang, 'compareNow')}</button>
        </div>
      )}
    </div>
  )
}
