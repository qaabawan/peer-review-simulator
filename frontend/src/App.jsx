// src/App.jsx
import { useState } from 'react'
import { ScrollText } from 'lucide-react'
import { usePapers } from './hooks/usePapers'
import SubmissionForm from './components/SubmissionForm'
import AgentPipeline from './components/AgentPipeline'
import ReviewCard from './components/ReviewCard'
import DecisionPanel from './components/DecisionPanel'
import PaperList from './components/PaperList'

export default function App() {
  const { papers, loading, error, submitPaper, importFromArxiv } = usePapers()
  const [selectedId, setSelectedId] = useState(null)

  async function handleSubmit(payload) {
    const result = await submitPaper(payload)
    setSelectedId(result.id)
  }

  async function handleImportArxiv(arxivId) {
    const result = await importFromArxiv(arxivId)
    setSelectedId(result.id)
  }

  const selectedPaper = papers.find((p) => p.id === selectedId) || papers[0] || null

  return (
    <div className="min-h-screen">
      <header className="border-b border-ink/15 bg-paper/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-6 py-5 flex items-center gap-3">
          <ScrollText size={24} className="text-accent" />
          <div>
            <h1 className="text-lg font-bold leading-none">Multi-Agent Academic Peer Review Simulator</h1>
            <p className="text-xs mono text-ink/40 mt-1">
              7 collaborating agents · AutoGen · GPT-4o · arXiv · PostgreSQL
            </p>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8 grid grid-cols-12 gap-6">
        {/* Left column: submission form + paper list */}
        <div className="col-span-12 lg:col-span-4 space-y-6">
          <SubmissionForm
            onSubmit={handleSubmit}
            onImportArxiv={handleImportArxiv}
            loading={loading}
          />

          {error && (
            <div className="text-sm text-accent border border-accent/30 bg-accent/5 rounded-sm p-3">
              {error}
            </div>
          )}

          <div>
            <h2 className="text-xs mono uppercase tracking-wider text-ink/50 mb-3">
              Submissions ({papers.length})
            </h2>
            <PaperList papers={papers} selectedId={selectedPaper?.id} onSelect={setSelectedId} />
          </div>
        </div>

        {/* Right column: pipeline status + reviews + decision */}
        <div className="col-span-12 lg:col-span-8 space-y-6">
          {!selectedPaper ? (
            <div className="border border-dashed border-ink/15 rounded-sm p-12 text-center text-ink/40 mono text-sm">
              Submit a paper or import one from arXiv to see the agent pipeline in action.
            </div>
          ) : (
            <>
              <div className="border border-ink/15 rounded-sm p-5">
                <h2 className="text-base font-bold mb-1">{selectedPaper.title}</h2>
                <p className="text-xs mono text-ink/40 mb-5">
                  {selectedPaper.authors?.join(', ') || 'Unknown authors'} · {selectedPaper.domain}
                </p>
                <AgentPipeline status={selectedPaper.status} />
              </div>

              {selectedPaper.reviews && selectedPaper.reviews.length > 0 && (
                <div>
                  <h2 className="text-xs mono uppercase tracking-wider text-ink/50 mb-3">
                    Expert reviews
                  </h2>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {selectedPaper.reviews.map((r, i) => (
                      <ReviewCard key={i} review={r} />
                    ))}
                  </div>
                </div>
              )}

              {selectedPaper.decision && (
                <div>
                  <h2 className="text-xs mono uppercase tracking-wider text-ink/50 mb-3">
                    Final outcome
                  </h2>
                  <DecisionPanel paper={selectedPaper} />
                </div>
              )}
            </>
          )}
        </div>
      </main>
    </div>
  )
}
