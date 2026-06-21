// src/components/PaperList.jsx

const STATUS_LABELS = {
  submitted: 'Queued',
  under_review: 'Reviewing',
  decided: 'Decided',
}

export default function PaperList({ papers, selectedId, onSelect }) {
  if (papers.length === 0) {
    return (
      <div className="text-sm text-ink/40 mono p-4 text-center border border-dashed border-ink/15 rounded-sm">
        No submissions yet
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {papers.map((p) => (
        <button
          key={p.id}
          onClick={() => onSelect(p.id)}
          className={`w-full text-left p-3 border rounded-sm transition-colors ${
            selectedId === p.id ? 'border-accent bg-accent/5' : 'border-ink/15 hover:border-ink/30'
          }`}
        >
          <div className="flex items-center justify-between gap-2">
            <span className="text-sm font-semibold leading-snug line-clamp-2">{p.title}</span>
          </div>
          <div className="flex items-center gap-2 mt-1.5">
            <span className="text-xs mono text-ink/40 uppercase tracking-wide">
              {STATUS_LABELS[p.status] || p.status}
            </span>
            {p.decision && (
              <span className="text-xs mono text-ink/60">
                · {p.decision.aggregated_score.toFixed(1)}/10
              </span>
            )}
          </div>
        </button>
      ))}
    </div>
  )
}
