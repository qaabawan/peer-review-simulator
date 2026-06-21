// src/components/ReviewCard.jsx

const PERSONA_LABELS = {
  methodology_expert: 'Methodology',
  novelty_expert: 'Novelty & significance',
  clarity_expert: 'Clarity & presentation',
}

function scoreColor(score) {
  if (score >= 7.5) return 'text-sage'
  if (score >= 5.5) return 'text-gold'
  return 'text-accent'
}

export default function ReviewCard({ review }) {
  return (
    <div className="border border-ink/15 rounded-sm p-4 bg-paper fade-up">
      <div className="flex items-start justify-between mb-3">
        <div>
          <div className="text-xs mono uppercase tracking-wider text-ink/40">
            {PERSONA_LABELS[review.reviewer_persona] || review.reviewer_persona}
          </div>
          <div className="text-sm font-semibold mt-0.5">{review.reviewer_name}</div>
        </div>
        <div className={`text-2xl font-bold mono ${scoreColor(review.score)}`}>
          {review.score.toFixed(1)}
        </div>
      </div>

      <div className="space-y-2 text-sm leading-relaxed">
        <div>
          <span className="text-sage font-semibold text-xs mono uppercase tracking-wide">Strengths · </span>
          <span className="text-ink/80">{review.strengths}</span>
        </div>
        <div>
          <span className="text-accent font-semibold text-xs mono uppercase tracking-wide">Weaknesses · </span>
          <span className="text-ink/80">{review.weaknesses}</span>
        </div>
      </div>

      <details className="mt-3 group">
        <summary className="text-xs mono text-ink/40 cursor-pointer hover:text-ink/70 transition-colors list-none flex items-center gap-1">
          <span className="group-open:rotate-90 transition-transform inline-block">›</span> Full reviewer comments
        </summary>
        <p className="text-sm text-ink/70 mt-2 leading-relaxed pl-3 border-l border-ink/10">
          {review.detailed_comments}
        </p>
      </details>

      <div className="mt-3 pt-2 border-t border-ink/10 text-xs mono text-ink/30">
        confidence: {(review.confidence * 100).toFixed(0)}%
      </div>
    </div>
  )
}
