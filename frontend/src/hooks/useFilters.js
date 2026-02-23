/**
 * useFilters — manages all product filter state and API calls.
 *
 * Extracted from App.jsx to keep App focused on layout/routing only.
 * Uses refs for the "latest value" pattern to avoid stale closures in
 * async callbacks without adding them as useCallback dependencies.
 */
import { useState, useRef, useCallback } from 'react'
import { fetchApi } from './useApi'

export function useFilters() {
  // ── Data ─────────────────────────────────────────────────────────────────
  const [products,   setProducts]   = useState([])
  const [brands,     setBrands]     = useState([])
  const [categories, setCategories] = useState([])
  const [industries, setIndustries] = useState([])
  const [loading,    setLoading]    = useState(false)

  // ── Filter state ──────────────────────────────────────────────────────────
  const [searchQuery,       setSearchQuery]       = useState('')
  const [selectedBrand,     setSelectedBrand]     = useState('')
  const [selectedCategory,  setSelectedCategory]  = useState('')
  const [selectedIndustry,  setSelectedIndustry]  = useState('')
  const [availableBrands,   setAvailableBrands]   = useState([])
  const [availableCategories, setAvailableCategories] = useState([])

  // ── Refs for "latest value" access in async handlers ─────────────────────
  const reqRef          = useRef(0)
  const brandsRef       = useRef([])
  const categoriesRef   = useRef([])
  const selBrandRef     = useRef('')
  const selCategoryRef  = useRef('')
  const selIndustryRef  = useRef('')

  // Keep refs in sync every render
  brandsRef.current      = brands
  categoriesRef.current  = categories
  selBrandRef.current    = selectedBrand
  selCategoryRef.current = selectedCategory
  selIndustryRef.current = selectedIndustry

  // ── Core loader ───────────────────────────────────────────────────────────
  const loadProducts = useCallback(async (params = {}) => {
    const reqId = ++reqRef.current
    setLoading(true)
    try {
      const data = await fetchApi('/products', params)
      if (reqId === reqRef.current) setProducts(data.products || [])
    } finally {
      if (reqId === reqRef.current) setLoading(false)
    }
  }, [])

  // ── Initialize (call once when entering sales mode) ───────────────────────
  const initialize = useCallback(async () => {
    const [b, c, i] = await Promise.all([
      fetchApi('/brands'),
      fetchApi('/categories'),
      fetchApi('/industries'),
    ])
    const allBrands = b.brands      || []
    const allCats   = c.categories  || []
    setBrands(allBrands)
    setCategories(allCats)
    setIndustries(i.industries || [])
    setAvailableBrands(allBrands)
    setAvailableCategories(allCats)
    loadProducts()
  }, [loadProducts])

  // ── Search ────────────────────────────────────────────────────────────────
  const handleSearch = useCallback(async (query) => {
    const ind = selIndustryRef.current
    setSearchQuery(query)
    setSelectedBrand('')
    setSelectedCategory('')
    setAvailableBrands(brandsRef.current)
    setAvailableCategories(categoriesRef.current)

    if (!query.trim()) {
      loadProducts(ind ? { industry: ind } : {})
      return
    }

    const reqId = ++reqRef.current
    setLoading(true)
    try {
      const data = await fetchApi('/search', {
        q: query, limit: 50,
        ...(ind ? { industry: ind } : {}),
      })
      if (reqId === reqRef.current) setProducts(data.results || [])
    } finally {
      if (reqId === reqRef.current) setLoading(false)
    }
  }, [loadProducts])

  // ── Brand filter ──────────────────────────────────────────────────────────
  const handleBrandFilter = useCallback(async (brand) => {
    const ind     = selIndustryRef.current
    const selCat  = selCategoryRef.current
    setSearchQuery('')

    if (brand) {
      const catData   = await fetchApi('/categories', { brand })
      const brandCats = catData.categories || []
      setAvailableCategories(brandCats)

      const catStillValid = selCat && brandCats.some(c => c.en === selCat)
      const nextCategory  = catStillValid ? selCat : ''
      setSelectedCategory(nextCategory)
      setSelectedBrand(brand)
      loadProducts({ brand, ...(nextCategory ? { category: nextCategory } : {}), ...(ind ? { industry: ind } : {}) })

      if (nextCategory) {
        const brandData = await fetchApi('/brands', { category: nextCategory })
        setAvailableBrands(brandData.brands || brandsRef.current)
      } else {
        setAvailableBrands(brandsRef.current)
      }
    } else {
      setSelectedBrand('')
      setAvailableCategories(categoriesRef.current)
      if (selCat) {
        const brandData = await fetchApi('/brands', { category: selCat })
        setAvailableBrands(brandData.brands || brandsRef.current)
        loadProducts({ category: selCat, ...(ind ? { industry: ind } : {}) })
      } else {
        setAvailableBrands(brandsRef.current)
        loadProducts(ind ? { industry: ind } : {})
      }
    }
  }, [loadProducts])

  // ── Category filter ───────────────────────────────────────────────────────
  const handleCategoryFilter = useCallback(async (category) => {
    const ind    = selIndustryRef.current
    const selBr  = selBrandRef.current
    setSearchQuery('')

    if (category) {
      const brandData = await fetchApi('/brands', { category })
      const catBrands = brandData.brands || []
      setAvailableBrands(catBrands)

      const brandStillValid = selBr && catBrands.includes(selBr)
      const nextBrand       = brandStillValid ? selBr : ''
      setSelectedBrand(nextBrand)
      setSelectedCategory(category)
      loadProducts({ category, ...(nextBrand ? { brand: nextBrand } : {}), ...(ind ? { industry: ind } : {}) })

      if (nextBrand) {
        const catData = await fetchApi('/categories', { brand: nextBrand })
        setAvailableCategories(catData.categories || categoriesRef.current)
      } else {
        setAvailableCategories(categoriesRef.current)
      }
    } else {
      setSelectedCategory('')
      setAvailableBrands(brandsRef.current)
      if (selBr) {
        const catData = await fetchApi('/categories', { brand: selBr })
        setAvailableCategories(catData.categories || categoriesRef.current)
        loadProducts({ brand: selBr, ...(ind ? { industry: ind } : {}) })
      } else {
        setAvailableCategories(categoriesRef.current)
        loadProducts(ind ? { industry: ind } : {})
      }
    }
  }, [loadProducts])

  // ── Industry filter ───────────────────────────────────────────────────────
  const handleIndustryChange = useCallback((industry) => {
    setSelectedIndustry(industry)
    setSearchQuery('')
    setSelectedBrand('')
    setSelectedCategory('')
    setAvailableBrands(brandsRef.current)
    setAvailableCategories(categoriesRef.current)
    loadProducts(industry ? { industry } : {})
  }, [loadProducts])

  // ── Clear all ─────────────────────────────────────────────────────────────
  const handleClearAllFilters = useCallback(() => {
    const ind = selIndustryRef.current
    setSelectedBrand('')
    setSelectedCategory('')
    setAvailableBrands(brandsRef.current)
    setAvailableCategories(categoriesRef.current)
    loadProducts(ind ? { industry: ind } : {})
  }, [loadProducts])

  return {
    // Data
    products, brands, categories, industries, loading,
    // Filter state
    searchQuery, selectedBrand, selectedCategory, selectedIndustry,
    availableBrands, availableCategories,
    // Actions
    initialize,
    handleSearch,
    handleBrandFilter,
    handleCategoryFilter,
    handleIndustryChange,
    handleClearAllFilters,
  }
}
