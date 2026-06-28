// TRACE: TC-197-D, TC-198-D, NFR-015, WCAG 2.1 SC 4.1.3, TASK-036a
// LiveRegion.test.tsx — Gate 4 RED stubs for ARIA live region accessibility.
// TC-197-D: aria-live="polite" region present in status banner.
// TC-198-D: aria-live="assertive" region present for P1 incidents.

import React from 'react'
import { render, screen } from '@testing-library/react'
import { LiveRegion } from '../components/LiveRegion'

// ---------------------------------------------------------------------------
// TC-197-D: aria-live="polite" region present in status banner
// ---------------------------------------------------------------------------

// TRACE: TC-197-D, NFR-015, TASK-036a
describe('LiveRegion — TC-197-D (polite)', () => {
  it('renders a region with aria-live="polite"', () => {
    render(<LiveRegion politeMessage="" assertiveMessage="" />)

    const politeRegion = screen.getByTestId('live-region-polite')
    expect(politeRegion).toHaveAttribute('aria-live', 'polite')
  })

  it('polite region announces the pending approval message', () => {
    const msg = 'Incident INC-001 is now pending your approval'
    render(<LiveRegion politeMessage={msg} assertiveMessage="" />)

    const politeRegion = screen.getByTestId('live-region-polite')
    expect(politeRegion).toHaveTextContent(msg)
  })

  it('polite region is present in DOM even when message is empty', () => {
    render(<LiveRegion politeMessage="" assertiveMessage="" />)

    expect(screen.getByTestId('live-region-polite')).toBeInTheDocument()
  })
})

// ---------------------------------------------------------------------------
// TC-198-D: aria-live="assertive" region present for P1 incidents
// ---------------------------------------------------------------------------

// TRACE: TC-198-D, NFR-015, TASK-036a
describe('LiveRegion — TC-198-D (assertive)', () => {
  it('renders a region with aria-live="assertive"', () => {
    render(<LiveRegion politeMessage="" assertiveMessage="" />)

    const assertiveRegion = screen.getByTestId('live-region-assertive')
    expect(assertiveRegion).toHaveAttribute('aria-live', 'assertive')
  })

  it('assertive region announces P1 message', () => {
    const msg = 'P1 incident INC-001 requires immediate attention'
    render(<LiveRegion politeMessage="" assertiveMessage={msg} />)

    const assertiveRegion = screen.getByTestId('live-region-assertive')
    expect(assertiveRegion).toHaveTextContent(msg)
  })

  it('assertive region is present in DOM even when message is empty', () => {
    render(<LiveRegion politeMessage="" assertiveMessage="" />)

    expect(screen.getByTestId('live-region-assertive')).toBeInTheDocument()
  })
})
