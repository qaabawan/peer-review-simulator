// src/components/AgentPipeline.jsx
import { CheckCircle2, Circle, Loader2 } from 'lucide-react'

const STAGES = [
  { key: 'submitted', label: 'Submission Agent', desc: 'Formats & classifies paper' },
  { key: 'under_review', label: 'Expert Agents (×3)', desc: 'Methodology · Novelty · Clarity' },
  { key: 'aggregating', label: 'Aggregator Agent', desc: 'Consolidates reviews' },
  { key: 'deciding', label: 'Decision Agent', desc: 'Accept / reject recommendation' },
  { key: 'decided', label: 'Author Agent', desc: 'Drafts response letter' },
]

function stageIndex(status) {
  if (status === 'submitted') return 0
  if (status === 'under_review') return 1
  if (status === 'decided') return 4
  return 0
}

export default function AgentPipeline({ status }) {
  const currentIndex = stageIndex(status)
  const isComplete = status === 'decided'

  return (
    <div className="flex flex-col gap-0">
      {STAGES.map((stage, i) => {
        const done = isComplete || i < currentIndex
        const active = !isComplete && i === currentIndex

        return (
          <div key={stage.key} className="flex gap-3">
            <div className="flex flex-col items-center">
              <div className="shrink-0">
                {done ? (
                  <CheckCircle2 size={18} className="text-sage" />
                ) : active ? (
                  <Loader2 size={18} className="text-accent animate-spin" />
                ) : (
                  <Circle size={18} className="text-ink/20" />
                )}
              </div>
              {i < STAGES.length - 1 && (
                <div className={`w-px flex-1 my-1 ${done ? 'bg-sage/40' : 'bg-ink/10'}`} style={{ minHeight: '20px' }} />
              )}
            </div>
            <div className="pb-5">
              <div className={`text-sm font-semibold ${done || active ? 'text-ink' : 'text-ink/40'}`}>
                {stage.label}
              </div>
              <div className={`text-xs mono mt-0.5 ${done || active ? 'text-ink/60' : 'text-ink/30'}`}>
                {stage.desc}
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}
