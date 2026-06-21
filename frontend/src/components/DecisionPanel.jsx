// src/components/DecisionPanel.jsx
import { CheckCircle, XCircle, AlertCircle, Calendar, MessageSquare, Stethoscope } from 'lucide-react'

const DECISION_CONFIG = {
  accept: { label: 'Accept', icon: CheckCircle, color: 'text-sage', bg: 'bg-sage/10', border: 'border-sage/30' },
  minor_revision: { label: 'Minor revision', icon: AlertCircle, color: 'text-gold', bg: 'bg-gold/10', border: 'border-gold/30' },
  major_revision: { label: 'Major revision', icon: AlertCircle, color: 'text-accent', bg: 'bg-accent/10', border: 'border-accent/30' },
  reject: { label: 'Reject', icon: XCircle, color: 'text-accent', bg: 'bg-accent/10', border: 'border-accent/30' },
}

export default function DecisionPanel({ paper }) {
  const decision = paper.decision
  if (!decision) return null

  const config = DECISION_CONFIG[decision.recommendation] || DECISION_CONFIG.major_revision
  const Icon = config.icon

  return (
    <div className="space-y-5 fade-up">
      <div className={`border ${config.border} ${config.bg} rounded-sm p-5 flex items-center gap-4`}>
        <Icon size={32} className={config.color} />
        <div>
          <div className="text-xs mono uppercase tracking-wider text-ink/50">Final decision</div>
          <div className={`text-xl font-bold ${config.color}`}>{config.label}</div>
        </div>
        <div className="ml-auto text-right">
          <div className="text-xs mono uppercase tracking-wider text-ink/50">Aggregated score</div>
          <div className="text-xl font-bold mono">{decision.aggregated_score.toFixed(1)}/10</div>
        </div>
      </div>

      <div className="border border-ink/15 rounded-sm p-5">
        <div className="text-xs mono uppercase tracking-wider text-ink/50 mb-2">Consolidated summary</div>
        <p className="text-sm leading-relaxed text-ink/85">{decision.consolidated_summary}</p>
      </div>

      {decision.response_letter && (
        <div className="border border-ink/15 rounded-sm p-5 bg-paper">
          <div className="flex items-center gap-2 text-xs mono uppercase tracking-wider text-ink/50 mb-3">
            <MessageSquare size={14} /> Author response letter
          </div>
          <p className="text-sm leading-relaxed text-ink/85 whitespace-pre-wrap font-serif">
            {decision.response_letter}
          </p>
        </div>
      )}

      {/* Integration status row: Calendar, SMS, FHIR */}
      <div className="grid grid-cols-3 gap-3">
        <div className="border border-ink/10 rounded-sm p-3 text-center">
          <Calendar size={16} className="mx-auto mb-1.5 text-ink/40" />
          <div className="text-xs mono text-ink/40 uppercase tracking-wide">Calendar</div>
          <div className="text-xs mt-1 text-ink/60">
            {paper.calendar_event_link ? 'Deadline scheduled' : 'Not configured'}
          </div>
        </div>
        <div className="border border-ink/10 rounded-sm p-3 text-center">
          <MessageSquare size={16} className="mx-auto mb-1.5 text-ink/40" />
          <div className="text-xs mono text-ink/40 uppercase tracking-wide">SMS alert</div>
          <div className="text-xs mt-1 text-ink/60">
            {paper.sms_notification_status?.sent ? 'Sent' : paper.sms_notification_status ? 'Skipped' : 'No phone given'}
          </div>
        </div>
        <div className="border border-ink/10 rounded-sm p-3 text-center">
          <Stethoscope size={16} className="mx-auto mb-1.5 text-ink/40" />
          <div className="text-xs mono text-ink/40 uppercase tracking-wide">FHIR check</div>
          <div className="text-xs mt-1 text-ink/60">
            {paper.fhir_validation_result
              ? paper.fhir_validation_result.valid ? 'Valid' : 'Issues found'
              : 'N/A for this domain'}
          </div>
        </div>
      </div>
    </div>
  )
}
