import { useState, useEffect, useCallback } from 'react'

const API_BASE = '/api'

/** Route product images through our proxy to avoid hotlink blocking */
export function imgSrc(url) {
  if (!url) return ''
  if (url.includes('toposc.com')) {
    return `${API_BASE}/img?url=${encodeURIComponent(url)}`
  }
  return url
}

export function useApi(endpoint, params = {}) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const queryStr = new URLSearchParams(
    Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
  ).toString()
  const url = `${API_BASE}${endpoint}${queryStr ? '?' + queryStr : ''}`

  useEffect(() => {
    setLoading(true)
    fetch(url)
      .then(r => r.json())
      .then(d => { setData(d); setError(null) })
      .catch(e => setError(e.message))
      .finally(() => setLoading(false))
  }, [url])

  return { data, loading, error }
}

export async function fetchApi(endpoint, params = {}) {
  const queryStr = new URLSearchParams(
    Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
  ).toString()
  const url = `${API_BASE}${endpoint}${queryStr ? '?' + queryStr : ''}`
  const res = await fetch(url)
  return res.json()
}
