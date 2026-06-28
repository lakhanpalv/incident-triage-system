// TRACE: TC-196-D, NFR-015, TASK-036a
// ActionButtons.test.tsx — Gate 4 RED stubs for action button keyboard accessibility.
// TC-196-D: action buttons are Tab-navigable and Enter/Space activatable.

import React from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ActionButtons } from '../components/ActionButtons'

// ---------------------------------------------------------------------------
// TC-196-D: action buttons are Tab-navigable and Enter/Space activatable
// ---------------------------------------------------------------------------

// TRACE: TC-196-D, NFR-015, TASK-036a
describe('ActionButtons — TC-196-D', () => {
  it('renders all three action buttons', () => {
    render(<ActionButtons incidentId="INC-001" isP1={false} onAction={() => undefined} />)

    expect(screen.getByTestId('btn-approve')).toBeInTheDocument()
    expect(screen.getByTestId('btn-override')).toBeInTheDocument()
    expect(screen.getByTestId('btn-escalate')).toBeInTheDocument()
  })

  it('all buttons are native button elements (Tab-navigable by default)', () => {
    render(<ActionButtons incidentId="INC-001" isP1={false} onAction={() => undefined} />)

    const approve = screen.getByTestId('btn-approve')
    const override = screen.getByTestId('btn-override')
    const escalate = screen.getByTestId('btn-escalate')

    expect(approve.tagName).toBe('BUTTON')
    expect(override.tagName).toBe('BUTTON')
    expect(escalate.tagName).toBe('BUTTON')
  })

  it('approve button fires onAction with "approve" on click', async () => {
    const user = userEvent.setup()
    const onAction = vi.fn()
    render(<ActionButtons incidentId="INC-001" isP1={false} onAction={onAction} />)

    await user.click(screen.getByTestId('btn-approve'))
    expect(onAction).toHaveBeenCalledWith('approve', 'INC-001')
  })

  it('approve button activatable via Enter key', async () => {
    const user = userEvent.setup()
    const onAction = vi.fn()
    render(<ActionButtons incidentId="INC-001" isP1={false} onAction={onAction} />)

    const approveBtn = screen.getByTestId('btn-approve')
    approveBtn.focus()
    await user.keyboard('{Enter}')
    expect(onAction).toHaveBeenCalledWith('approve', 'INC-001')
  })

  it('approve button activatable via Space key', async () => {
    const user = userEvent.setup()
    const onAction = vi.fn()
    render(<ActionButtons incidentId="INC-001" isP1={false} onAction={onAction} />)

    const approveBtn = screen.getByTestId('btn-approve')
    approveBtn.focus()
    await user.keyboard('{ }')
    expect(onAction).toHaveBeenCalledWith('approve', 'INC-001')
  })

  it('P1 approve opens ConfirmationDialog (role="dialog") instead of direct submit', async () => {
    const user = userEvent.setup()
    const onAction = vi.fn()
    render(<ActionButtons incidentId="INC-001" isP1={true} onAction={onAction} />)

    await user.click(screen.getByTestId('btn-approve'))

    // Dialog should be present — action not yet submitted
    expect(screen.getByRole('dialog')).toBeInTheDocument()
    expect(onAction).not.toHaveBeenCalled()
  })

  it('P1 action submits after confirming in dialog', async () => {
    const user = userEvent.setup()
    const onAction = vi.fn()
    render(<ActionButtons incidentId="INC-001" isP1={true} onAction={onAction} />)

    await user.click(screen.getByTestId('btn-approve'))
    await user.click(screen.getByTestId('dialog-confirm-btn'))

    expect(onAction).toHaveBeenCalledWith('approve', 'INC-001')
  })
})
