// src/components/SubmissionForm.jsx
import { useState } from 'react'
import { FileText, Send, Search, Loader2 } from 'lucide-react'
import { api } from '../lib/api'

const DOMAINS = ['general', 'machine_learning', 'nlp', 'computer_vision', 'systems', 'theory', 'hci', 'clinical']

export default function SubmissionForm({ onSubmit, onImportArxiv, loading }) {
  const [mode, setMode] = useState('manual') // 'manual' | 'arxiv'
  const [title, setTitle] = useState('')
  const [abstract, setAbstract] = useState('')
  const [authors, setAuthors] = useState('')
  const [domain, setDomain] = useState('general')
  const [authorPhone, setAuthorPhone] = useState('')
  const [arxivId, setArxivId] = useState('')
  const [arxivResults, setArxivResults] = useState([])
  const [searching, setSearching] = useState(false)
  const [arxivQuery, setArxivQuery] = useState('')

  async function handleManualSubmit(e) {
    e.preventDefault()
    if (!title.trim() || !abstract.trim()) return
    await onSubmit({
      title: title.trim(),
      abstract: abstract.trim(),
      authors: authors.split(',').map((a) => a.trim()).filter(Boolean),
      domain,
      author_phone: authorPhone.trim() || null,
    })
    setTitle('')
    setAbstract('')
    setAuthors('')
    setAuthorPhone('')
  }

  async function handleArxivImport(e) {
    e.preventDefault()
    if (!arxivId.trim()) return
    await onImportArxiv(arxivId.trim())
    setArxivId('')
  }

  async function handleArxivSearch(e) {
    e.preventDefault()
    if (!arxivQuery.trim()) return
    setSearching(true)
    try {
      const results = await api.searchArxiv(arxivQuery.trim(), 5)
      setArxivResults(results)
    } catch {
      setArxivResults([])
    } finally {
      setSearching(false)
    }
  }

  return (
    <div className="border border-ink/15 bg-paper rounded-sm">
      <div className="flex border-b border-ink/15">
        <button
          onClick={() => setMode('manual')}
          className={`flex-1 py-3 px-4 text-sm mono tracking-wide transition-colors ${
            mode === 'manual' ? 'bg-ink text-paper' : 'text-ink/60 hover:text-ink'
          }`}
        >
          MANUAL SUBMISSION
        </button>
        <button
          onClick={() => setMode('arxiv')}
          className={`flex-1 py-3 px-4 text-sm mono tracking-wide transition-colors ${
            mode === 'arxiv' ? 'bg-ink text-paper' : 'text-ink/60 hover:text-ink'
          }`}
        >
          IMPORT FROM ARXIV
        </button>
      </div>

      {mode === 'manual' ? (
        <form onSubmit={handleManualSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-xs mono uppercase tracking-wider text-ink/50 mb-1.5">
              Paper title
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Attention Is All You Need"
              className="w-full bg-transparent border border-ink/20 rounded-sm px-3 py-2.5 text-ink placeholder:text-ink/30 focus:outline-none focus:border-accent transition-colors"
              required
            />
          </div>

          <div>
            <label className="block text-xs mono uppercase tracking-wider text-ink/50 mb-1.5">
              Abstract
            </label>
            <textarea
              value={abstract}
              onChange={(e) => setAbstract(e.target.value)}
              placeholder="Paste the paper abstract here..."
              rows={5}
              className="w-full bg-transparent border border-ink/20 rounded-sm px-3 py-2.5 text-ink placeholder:text-ink/30 focus:outline-none focus:border-accent transition-colors resize-none"
              required
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs mono uppercase tracking-wider text-ink/50 mb-1.5">
                Authors (comma separated)
              </label>
              <input
                type="text"
                value={authors}
                onChange={(e) => setAuthors(e.target.value)}
                placeholder="A. Vaswani, N. Shazeer"
                className="w-full bg-transparent border border-ink/20 rounded-sm px-3 py-2.5 text-ink placeholder:text-ink/30 focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            <div>
              <label className="block text-xs mono uppercase tracking-wider text-ink/50 mb-1.5">
                Domain
              </label>
              <select
                value={domain}
                onChange={(e) => setDomain(e.target.value)}
                className="w-full bg-paper border border-ink/20 rounded-sm px-3 py-2.5 text-ink focus:outline-none focus:border-accent transition-colors"
              >
                {DOMAINS.map((d) => (
                  <option key={d} value={d}>{d.replace('_', ' ')}</option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs mono uppercase tracking-wider text-ink/50 mb-1.5">
              Author phone (optional — for SMS decision alert)
            </label>
            <input
              type="text"
              value={authorPhone}
              onChange={(e) => setAuthorPhone(e.target.value)}
              placeholder="+923001234567"
              className="w-full bg-transparent border border-ink/20 rounded-sm px-3 py-2.5 text-ink placeholder:text-ink/30 focus:outline-none focus:border-accent transition-colors"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-ink text-paper py-3 rounded-sm flex items-center justify-center gap-2 hover:bg-accent transition-colors disabled:opacity-50 mono text-sm tracking-wide"
          >
            {loading ? (
              <>
                <Loader2 size={16} className="animate-spin" /> RUNNING AGENT PIPELINE...
              </>
            ) : (
              <>
                <Send size={16} /> SUBMIT FOR REVIEW
              </>
            )}
          </button>
        </form>
      ) : (
        <div className="p-6 space-y-5">
          <form onSubmit={handleArxivSearch} className="flex gap-2">
            <input
              type="text"
              value={arxivQuery}
              onChange={(e) => setArxivQuery(e.target.value)}
              placeholder="Search arXiv, e.g. 'diffusion models'"
              className="flex-1 bg-transparent border border-ink/20 rounded-sm px-3 py-2.5 text-ink placeholder:text-ink/30 focus:outline-none focus:border-accent transition-colors"
            />
            <button
              type="submit"
              disabled={searching}
              className="px-4 border border-ink/20 rounded-sm hover:border-accent hover:text-accent transition-colors"
            >
              {searching ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
            </button>
          </form>

          {arxivResults.length > 0 && (
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {arxivResults.map((r) => (
                <button
                  key={r.arxiv_id}
                  onClick={() => setArxivId(r.arxiv_id)}
                  className={`w-full text-left p-3 border rounded-sm transition-colors ${
                    arxivId === r.arxiv_id ? 'border-accent bg-accent/5' : 'border-ink/15 hover:border-ink/30'
                  }`}
                >
                  <div className="text-sm font-semibold leading-snug">{r.title}</div>
                  <div className="text-xs mono text-ink/50 mt-1">{r.arxiv_id} · {r.authors.slice(0, 3).join(', ')}</div>
                </button>
              ))}
            </div>
          )}

          <form onSubmit={handleArxivImport} className="space-y-3 pt-2 border-t border-ink/10">
            <label className="block text-xs mono uppercase tracking-wider text-ink/50">
              arXiv ID to import
            </label>
            <input
              type="text"
              value={arxivId}
              onChange={(e) => setArxivId(e.target.value)}
              placeholder="2301.00001"
              className="w-full bg-transparent border border-ink/20 rounded-sm px-3 py-2.5 text-ink placeholder:text-ink/30 focus:outline-none focus:border-accent transition-colors"
            />
            <button
              type="submit"
              disabled={loading || !arxivId.trim()}
              className="w-full bg-ink text-paper py-3 rounded-sm flex items-center justify-center gap-2 hover:bg-accent transition-colors disabled:opacity-50 mono text-sm tracking-wide"
            >
              {loading ? (
                <>
                  <Loader2 size={16} className="animate-spin" /> IMPORTING & REVIEWING...
                </>
              ) : (
                <>
                  <FileText size={16} /> IMPORT & RUN REVIEW
                </>
              )}
            </button>
          </form>
        </div>
      )}
    </div>
  )
}
