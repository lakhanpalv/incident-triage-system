// TRACE: TC-193-D, NFR-015, TASK-036a
// ConfirmationDialog.test.tsx — Gate 4 RED stubs for P1 confirmation dialog ARIA.
// TC-193-D: P1 confirmation dialog must have role="dialog" and aria-modal="true".

import React from 'react'
import { render, screen } from '@testing-library/react'
import { ConfirmationDialog } from '../components/ConfirmationDialog'

// ---------------------------------------------------------------------------
// TC-193-D: P1 confirmation dialog has role="dialog" and aria-modal="true"
// ---------------------------------------------------------------------------

// TRACE: TC-193-D, NFR-015, TASK-036a
describe('ConfirmationDialog — TC-193-D', () => {
  it('has role="dialog" when open', () => {
    render(
      <ConfirmationDialog
        isOpen={true}
        title="Confirm P1 Action"
        message="Are you sure you want to approve this P1 incident?"
        onConfirm={() => undefined}
        onClose={() => undefined}
      />,
    )

    const dialog = screen.getByRole('dialog')
    expect(dialog).toBeInTheDocument()
  })

  it('has aria-modal="true" when open', () => {
    render(
      <ConfirmationDialog
        isOpen={true}
        title="Confirm P1 Action"
        message="Are you sure you want to approve this P1 incident?"
        onConfirm={() => undefined}
        onClose={() => undefined}
      />,
    )

    const dialog = screen.getByRole('dialog')
    expect(dialog).toHaveAttribute('aria-modal', 'true')
  })

  it('is not rendered when isOpen is false', () => {
    render(
      <ConfirmationDialog
        isOpen={false}
        title="Confirm P1 Action"
        message="Are you sure?"
        onConfirm={() => undefined}
        onClose={() => undefined}
      />,
    )

    expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
  })

  it('has aria-labelledby referencing the title element', () => {
    render(
      <ConfirmationDialog
        isOpen={true}
        title="Confirm P1 Action"
        message="Are you sure?"
        onConfirm={() => undefined}
        onClose={() => undefined}
      />,
    )

    const dialog = screen.getByRole('dialog')
    const labelledBy = dialog.getAttribute('aria-labelledby')
    expect(labelledBy).toBeTruthy()
    // The element referenced by aria-labelledby must exist in the DOM
    const titleEl = document.getElementById(labelledBy!)
    expect(titleEl).not.toBeNull()
    expect(titleEl!.textContent).toBe('Confirm P1 Action')
  })
})
