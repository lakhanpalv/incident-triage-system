// TRACE: FR-065, ADR-003, NFR-015, TC-191-D, TC-197-D, TC-198-D, TASK-036, TASK-036b, TASK-036d
// IncidentStatusPanel — renders all FR-065 mandatory fields before action buttons.
// Shows "Unavailable" for any missing/failed agent section (TC-191-D).
// No dangerouslySetInnerHTML for any incident content (TC-232-XSS).

import React, { useEffect, useState } from 'react'
import type { IncidentStatus } from '../api/incidentStatus'
import { ConfidenceIndicator } from './ConfidenceIndicator'
import { ReasoningTracePanel } from './ReasoningTracePanel'
import { ActionButtons } from './ActionButtons'
import type { HitlAction } from './ActionButtons'
import { LiveRegion } from './LiveRegion'

/**
 * Props for IncidentStatusPanel.
 * TRACE: FR-065, TASK-036.
 */
export interface IncidentStatusPanelProps {
  /** Current incident status from polling hook */
  status: IncidentStatus | null
  /** True when last poll request failed — shows stale-data indicator (ADR-003) */
  isStale: boolean
  /** True when data is still loading on first fetch */
  loading: boolean
  /** Called when a HITL action is submitted */
  onAction: (action: HitlAction, incidentId: string) => void | Promise<void>
}

/** Helper: render a field value or "Unavailable" fallback (TC-191-D). */
function FieldValue({ value }: { value: string | number | undefined | null }): React.ReactElement {
  if (value == null || value === '') {
    return <span className="field-value field-value--unavailable">Unavailable</span>
  }
  return <span className="field-value">{String(value)}</span>
}

/**
 * IncidentStatusPanel — main HITL dashboard panel.
 *
 * Renders all FR-065 mandatory fields (in order) before action buttons:
 *   incident_id, service, environment, severity, urgency, category,
 *   confidence, routing_target_team, escalation_level, reasoning_traces
 *
 * Also includes:
 *   - "Unavailable" for any missing/failed agent section (TC-191-D)
 *   - Stale-data indicator when polling fails (ADR-003)
 *   - ConfirmationDialog for P1 actions via ActionButtons (TC-193-D)
 *   - Collapsible ReasoningTracePanel with ARIA (TC-195-D)
 *   - ARIA live regions for status transitions (TC-197-D, TC-198-D)
 *
 * TRACE: FR-065, ADR-003, NFR-015, TC-191-D, TASK-036, TASK-036b, TASK-036d.
 */
export function IncidentStatusPanel({
  status,
  isStale,
  loading,
  onAction,
}: IncidentStatusPanelProps): React.ReactElement {
  const [politeMsg, setPoliteMsg] = useState('')
  const [assertiveMsg, setAssertiveMsg] = useState('')

  const isP1 = status?.priority === 'P1'
  const isPendingApproval = status?.triage_outcome === 'pending_human_review'

  // TRACE: TC-197-D, TC-198-D, TASK-036d — update live regions when status changes
  useEffect(() => {
    if (!status) return
    if (isPendingApproval) {
      const msg = `Incident ${status.incident_id} is now pending your approval`
      if (isP1) {
        setAssertiveMsg(msg)
        setPoliteMsg('')
      } else {
        setPoliteMsg(msg)
        setAssertiveMsg('')
      }
    }
  }, [status, isPendingApproval, isP1])

  if (loading) {
    return <div className="incident-status-panel incident-status-panel--loading" role="status">Loading…</div>
  }

  if (!status) {
    return (
      <div className="incident-status-panel incident-status-panel--empty" role="status">
        No incident data available.
      </div>
    )
  }

  return (
    <div className="incident-status-panel" data-testid="incident-status-panel">
      {/* TRACE: ADR-003 — stale-data indicator when polling fails */}
      {isStale && (
        <div className="incident-status-panel__stale-banner" role="alert" aria-live="polite">
          Data may be stale — last update failed. Retrying…
        </div>
      )}

      {/* TRACE: TC-197-D, TC-198-D, TASK-036d — ARIA live regions */}
      <LiveRegion politeMessage={politeMsg} assertiveMessage={assertiveMsg} />

      {/* FR-065 mandatory fields — all shown before action buttons */}
      <dl className="incident-status-panel__fields">
        <div className="incident-status-panel__field">
          <dt>Incident ID</dt>
          <dd><FieldValue value={status.incident_id} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Service</dt>
          <dd><FieldValue value={status.service} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Environment</dt>
          <dd><FieldValue value={status.environment} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Severity</dt>
          <dd><FieldValue value={status.severity} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Urgency</dt>
          <dd><FieldValue value={status.urgency} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Category</dt>
          <dd><FieldValue value={status.category} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Confidence</dt>
          <dd><ConfidenceIndicator confidence={status.confidence} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Target Team</dt>
          <dd><FieldValue value={status.routing_target_team} /></dd>
        </div>
        <div className="incident-status-panel__field">
          <dt>Escalation Level</dt>
          <dd><FieldValue value={status.escalation_level} /></dd>
        </div>
      </dl>

      {/* FR-065: reasoning_traces — collapsible ARIA panel (TC-195-D) */}
      <ReasoningTracePanel traces={status.reasoning_traces} />

      {/* TRACE: TC-196-D — action buttons after all mandatory fields */}
      <ActionButtons
        incidentId={status.incident_id}
        isP1={isP1}
        onAction={onAction}
      />
    </div>
  )
}

export default IncidentStatusPanel
