import { useState, useEffect } from 'react'

const API_BASE = '/api'

/**
 * Route product images to our fast local cache endpoint.
 *
 * Images are stored by their *original basename* (e.g. NJ_NJR.webp),
 * served directly via /api/images/<fname> — no proxy overhead for cached files.
 * Falls back to the /api/img proxy for any URL not already cached.
 */
export function imgSrc(url) {
  if (!url) return ''
  if (url.includes('toposc.com')) {
    const fname = url.split('?')[0].split('/').pop()
    return fname ? `${API_BASE}/images/${fname}` : `${API_BASE}/img?url=${encodeURIComponent(url)}`
  }
  return url
}

/**
 * Simple data-fetching hook for read-only API calls.
 * Re-fetches whenever endpoint or params change.
 */
export function useApi(endpoint, params = {}) {
  const [data,    setData]    = useState(null)
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState(null)

  // Stable cache key: serialize params so the effect only re-runs on real changes
  const queryStr = new URLSearchParams(
    Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
  ).toString()
  const url = `${API_BASE}${endpoint}${queryStr ? '?' + queryStr : ''}`

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    fetch(url)
      .then(r => r.json())
      .then(d => { if (!cancelled) { setData(d); setError(null) } })
      .catch(e => { if (!cancelled) setError(e.message) })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [url])

  return { data, loading, error }
}

/**
 * One-shot async fetch — used for imperative calls inside event handlers.
 */
export async function fetchApi(endpoint, params = {}) {
  const queryStr = new URLSearchParams(
    Object.fromEntries(Object.entries(params).filter(([, v]) => v != null && v !== ''))
  ).toString()
  const res = await fetch(`${API_BASE}${endpoint}${queryStr ? '?' + queryStr : ''}`)
  return res.json()
}
