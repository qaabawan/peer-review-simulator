// src/lib/api.js

// IMPORTANT: After deploying your backend on Railway, replace this with your
// live backend URL, e.g. "https://peer-review-backend-production.up.railway.app/api"
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

async function handleResponse(res) {
  if (!res.ok) {
    const errBody = await res.json().catch(() => ({}))
    throw new Error(errBody.detail || `Request failed with status ${res.status}`)
  }
  return res.json()
}

export const api = {
  async submitPaper(payload) {
    const res = await fetch(`${API_BASE}/papers/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    return handleResponse(res)
  },

  async importFromArxiv(arxivId) {
    const res = await fetch(`${API_BASE}/papers/import-arxiv`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ arxiv_id: arxivId }),
    })
    return handleResponse(res)
  },

  async listPapers() {
    const res = await fetch(`${API_BASE}/papers`)
    return handleResponse(res)
  },

  async getPaper(paperId) {
    const res = await fetch(`${API_BASE}/papers/${paperId}`)
    return handleResponse(res)
  },

  async searchArxiv(query, maxResults = 5) {
    const res = await fetch(
      `${API_BASE}/arxiv/search?query=${encodeURIComponent(query)}&max_results=${maxResults}`
    )
    return handleResponse(res)
  },
}
