// TRACE: FR-065, NFR-015, TC-193-D, AC-022, TC-232-XSS, TASK-036b
// ConfirmationDialog — ARIA-compliant modal dialog for P1 action confirmation.
// Focus trap: Tab cycles within dialog only. Focus returns to trigger on dismiss.
// No dangerouslySetInnerHTML — all incident content rendered as escaped text.

import React, { useEffect, useRef, useCallback } from 'react'

/**
 * Props for ConfirmationDialog.
 * TRACE: FR-065, TC-193-D, TASK-036b.
 */
export interface ConfirmationDialogProps {
  /** Whether the dialog is currently open */
  isOpen: boolean
  /** Dialog title shown to the user */
  title: string
  /** Descriptive message — rendered as escaped text (TC-232-XSS) */
  message: string
  /** Called when the user confirms the action */
  onConfirm: () => void
  /** Called when the user cancels / dialog is dismissed */
  onClose: () => void
  /** Ref to the element that triggered the dialog (for focus return on dismiss) */
  triggerRef?: React.RefObject<HTMLElement>
}

/**
 * ConfirmationDialog — P1 HITL action confirmation modal.
 *
 * ARIA attributes:
 *   - role="dialog"
 *   - aria-modal="true"
 *   - aria-labelledby references the title element id
 *
 * Focus trap: Tab / Shift+Tab cycle within dialog. Escape closes dialog.
 * Focus returns to triggerRef element on dismiss (AC-022).
 * Content rendered as escaped text — no dangerouslySetInnerHTML (TC-232-XSS).
 *
 * TRACE: FR-065, NFR-015, TC-193-D, AC-022, TC-232-XSS, TASK-036b.
 */
export function ConfirmationDialog({
  isOpen,
  title,
  message,
  onConfirm,
  onClose,
  triggerRef,
}: ConfirmationDialogProps): React.ReactElement | null {
  const dialogRef = useRef<HTMLDivElement>(null)
  const confirmBtnRef = useRef<HTMLButtonElement>(null)
  const titleId = 'confirmation-dialog-title'

  // TRACE: AC-022, TC-193-D — move focus into dialog when it opens
  useEffect(() => {
    if (isOpen && confirmBtnRef.current) {
      confirmBtnRef.current.focus()
    }
    if (!isOpen && triggerRef?.current) {
      triggerRef.current.focus()
    }
  }, [isOpen, triggerRef])

  // TRACE: AC-022 — focus trap: Tab cycles within focusable dialog elements
  const handleKeyDown = useCallback(
    (event: React.KeyboardEvent<HTMLDivElement>) => {
      if (event.key === 'Escape') {
        onClose()
        return
      }
      if (event.key !== 'Tab') return

      const dialog = dialogRef.current
      if (!dialog) return
      const focusable = Array.from(
        dialog.querySelectorAll<HTMLElement>(
          'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])',
        ),
      ).filter((el) => !el.hasAttribute('disabled'))

      if (focusable.length === 0) return

      const first = focusable[0]
      const last = focusable[focusable.length - 1]

      if (event.shiftKey) {
        if (document.activeElement === first) {
          last.focus()
          event.preventDefault()
        }
      } else {
        if (document.activeElement === last) {
          first.focus()
          event.preventDefault()
        }
      }
    },
    [onClose],
  )

  if (!isOpen) return null

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby={titleId}
      ref={dialogRef}
      onKeyDown={handleKeyDown}
      className="confirmation-dialog"
      data-testid="confirmation-dialog"
    >
      <div className="confirmation-dialog__content">
        {/* Title rendered as text — no dangerouslySetInnerHTML (TC-232-XSS) */}
        <h2 id={titleId} className="confirmation-dialog__title">
          {title}
        </h2>
        {/* Message rendered as text — no dangerouslySetInnerHTML (TC-232-XSS) */}
        <p className="confirmation-dialog__message">{message}</p>
        <div className="confirmation-dialog__actions">
          <button
            ref={confirmBtnRef}
            type="button"
            className="confirmation-dialog__confirm"
            onClick={onConfirm}
            data-testid="dialog-confirm-btn"
          >
            Confirm
          </button>
          <button
            type="button"
            className="confirmation-dialog__cancel"
            onClick={onClose}
            data-testid="dialog-cancel-btn"
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

export default ConfirmationDialog
