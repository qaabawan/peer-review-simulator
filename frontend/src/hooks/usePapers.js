// src/hooks/usePapers.js
import { useState, useCallback, useEffect } from 'react'
import { api } from '../lib/api'

export function usePapers() {
  const [papers, setPapers] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const refresh = useCallback(async () => {
    try {
      const data = await api.listPapers()
      setPapers(data)
    } catch (e) {
      setError(e.message)
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const submitPaper = useCallback(async (payload) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.submitPaper(payload)
      setPapers((prev) => [result, ...prev])
      return result
    } catch (e) {
      setError(e.message)
      throw e
    } finally {
      setLoading(false)
    }
  }, [])

  const importFromArxiv = useCallback(async (arxivId) => {
    setLoading(true)
    setError(null)
    try {
      const result = await api.importFromArxiv(arxivId)
      setPapers((prev) => [result, ...prev])
      return result
    } catch (e) {
      setError(e.message)
      throw e
    } finally {
      setLoading(false)
    }
  }, [])

  return { papers, loading, error, submitPaper, importFromArxiv, refresh }
}
