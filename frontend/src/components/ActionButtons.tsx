// TRACE: FR-065, NFR-015, TC-196-D, AC-022, AC-023, TASK-036b
// ActionButtons — approve/override/escalate HITL action buttons.
// All buttons are native <button> elements (Tab-navigable, Enter/Space activatable).
// P1 action triggers ConfirmationDialog before submitting.

import React, { useRef, useState } from 'react'
import { ConfirmationDialog } from './ConfirmationDialog'

/**
 * HITL action type.
 * TRACE: FR-043, TASK-036b.
 */
export type HitlAction = 'approve' | 'override' | 'escalate'

/**
 * Props for ActionButtons.
 * TRACE: FR-065, TC-196-D, TASK-036b.
 */
export interface ActionButtonsProps {
  incidentId: string
  /** Whether this is a P1 incident (triggers ConfirmationDialog before submit) */
  isP1: boolean
  /** Called when an action is confirmed and submitted */
  onAction: (action: HitlAction, incidentId: string) => void | Promise<void>
  /** Whether buttons should be disabled (e.g. during submission) */
  disabled?: boolean
}

/**
 * ActionButtons component.
 *
 * All three action buttons (Approve, Override, Escalate) are native <button> elements:
 *   - Reachable via Tab (natural order)
 *   - Activatable via Enter and Space (browser default for button elements)
 *
 * P1 incidents: clicking any action opens ConfirmationDialog first.
 * Non-P1 incidents: action submitted immediately.
 *
 * TRACE: FR-065, NFR-015, TC-196-D, AC-022, AC-023, TASK-036b.
 */
export function ActionButtons({
  incidentId,
  isP1,
  onAction,
  disabled = false,
}: ActionButtonsProps): React.ReactElement {
  const [pendingAction, setPendingAction] = useState<HitlAction | null>(null)
  const [dialogOpen, setDialogOpen] = useState(false)
  const triggerRef = useRef<HTMLButtonElement>(null)

  // TRACE: AC-022 — handle button click; P1 shows confirmation dialog
  const handleClick = (action: HitlAction) => {
    if (isP1) {
      setPendingAction(action)
      setDialogOpen(true)
    } else {
      void onAction(action, incidentId)
    }
  }

  // TRACE: AC-022 — confirm from dialog: submit the pending action
  const handleConfirm = () => {
    setDialogOpen(false)
    if (pendingAction) {
      void onAction(pendingAction, incidentId)
    }
    setPendingAction(null)
  }

  // TRACE: AC-022 — cancel from dialog: dismiss without submitting
  const handleClose = () => {
    setDialogOpen(false)
    setPendingAction(null)
  }

  return (
    <>
      {/* All buttons are native <button> elements — Tab/Enter/Space work by default (TC-196-D) */}
      <div className="action-buttons" role="group" aria-label="Incident actions" data-testid="action-buttons">
        <button
          ref={triggerRef}
          type="button"
          className="action-buttons__approve"
          onClick={() => handleClick('approve')}
          disabled={disabled}
          data-testid="btn-approve"
          aria-label="Approve incident triage decision"
        >
          Approve
        </button>
        <button
          type="button"
          className="action-buttons__override"
          onClick={() => handleClick('override')}
          disabled={disabled}
          data-testid="btn-override"
          aria-label="Override incident triage decision"
        >
          Override
        </button>
        <button
          type="button"
          className="action-buttons__escalate"
          onClick={() => handleClick('escalate')}
          disabled={disabled}
          data-testid="btn-escalate"
          aria-label="Escalate incident"
        >
          Escalate
        </button>
      </div>

      {/* P1 confirmation dialog — only rendered when open (TC-193-D) */}
      <ConfirmationDialog
        isOpen={dialogOpen}
        title={`Confirm ${pendingAction ?? ''} for P1 Incident`}
        message={`You are about to ${pendingAction ?? 'act'} on P1 incident ${incidentId}. This action cannot be undone.`}
        onConfirm={handleConfirm}
        onClose={handleClose}
        triggerRef={triggerRef as React.RefObject<HTMLElement>}
      />
    </>
  )
}

export default ActionButtons
