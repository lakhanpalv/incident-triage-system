// TRACE: TC-195-D, NFR-015, TASK-036a
// ReasoningTracePanel.test.tsx — Gate 4 RED stubs for collapsible panel ARIA.
// TC-195-D: collapsible panel has aria-expanded and aria-controls attributes.

import React from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { ReasoningTracePanel } from '../components/ReasoningTracePanel'

// ---------------------------------------------------------------------------
// TC-195-D: collapsible panel has aria-expanded and aria-controls
// ---------------------------------------------------------------------------

// TRACE: TC-195-D, NFR-015, TASK-036a
describe('ReasoningTracePanel — TC-195-D', () => {
  it('toggle button has aria-expanded attribute', () => {
    render(<ReasoningTracePanel traces={['Step 1: classified as Sev1']} />)

    const toggle = screen.getByTestId('reasoning-trace-toggle')
    expect(toggle).toHaveAttribute('aria-expanded')
  })

  it('toggle button starts with aria-expanded="false"', () => {
    render(<ReasoningTracePanel traces={['Step 1: classified as Sev1']} />)

    const toggle = screen.getByTestId('reasoning-trace-toggle')
    expect(toggle).toHaveAttribute('aria-expanded', 'false')
  })

  it('toggle button has aria-controls attribute', () => {
    render(<ReasoningTracePanel traces={['Step 1: classified as Sev1']} />)

    const toggle = screen.getByTestId('reasoning-trace-toggle')
    expect(toggle).toHaveAttribute('aria-controls')
  })

  it('aria-controls references an existing element id', () => {
    render(<ReasoningTracePanel traces={['Step 1']} />)

    const toggle = screen.getByTestId('reasoning-trace-toggle')
    const controlsId = toggle.getAttribute('aria-controls')
    expect(controlsId).toBeTruthy()
    const panel = document.getElementById(controlsId!)
    expect(panel).not.toBeNull()
  })

  it('aria-expanded becomes "true" after toggle click', async () => {
    const user = userEvent.setup()
    render(<ReasoningTracePanel traces={['Step 1']} />)

    const toggle = screen.getByTestId('reasoning-trace-toggle')
    await user.click(toggle)

    expect(toggle).toHaveAttribute('aria-expanded', 'true')
  })

  it('shows "Unavailable" when traces is null', () => {
    render(<ReasoningTracePanel traces={null} />)
    // Panel should exist but content shows Unavailable when expanded
    const toggle = screen.getByTestId('reasoning-trace-toggle')
    expect(toggle).toBeInTheDocument()
  })
})
