// TRACE: FR-065, NFR-015, TC-195-D, AC-022, TC-232-XSS, TASK-036b
// ReasoningTracePanel — collapsible panel with aria-expanded / aria-controls.
// Content rendered as escaped text — no dangerouslySetInnerHTML (TC-232-XSS).

import React, { useState } from 'react'

/**
 * Props for ReasoningTracePanel.
 * TRACE: FR-065, TC-195-D, TASK-036b.
 */
export interface ReasoningTracePanelProps {
  /** Reasoning trace strings from agent outputs */
  traces: string[] | undefined | null
  /** Optional panel title (default: "Reasoning Traces") */
  panelTitle?: string
}

const PANEL_ID = 'reasoning-trace-panel-content'
const TOGGLE_ID = 'reasoning-trace-panel-toggle'

/**
 * ReasoningTracePanel — collapsible section showing agent reasoning traces.
 *
 * ARIA attributes:
 *   - Toggle button: aria-expanded (toggles true/false), aria-controls=PANEL_ID
 *   - Panel: id=PANEL_ID (linked by aria-controls)
 *
 * Content rendered as escaped text — no dangerouslySetInnerHTML (TC-232-XSS).
 * If traces is undefined/null/"Unavailable" is shown (TC-191-D).
 *
 * TRACE: FR-065, NFR-015, TC-195-D, AC-022, TC-232-XSS, TASK-036b.
 */
export function ReasoningTracePanel({
  traces,
  panelTitle = 'Reasoning Traces',
}: ReasoningTracePanelProps): React.ReactElement {
  const [isExpanded, setIsExpanded] = useState(false)

  // TRACE: TC-195-D — toggle aria-expanded on click
  const handleToggle = () => setIsExpanded((prev) => !prev)

  return (
    <section className="reasoning-trace-panel">
      {/* Toggle button with aria-expanded + aria-controls (TC-195-D) */}
      <button
        id={TOGGLE_ID}
        type="button"
        aria-expanded={isExpanded}
        aria-controls={PANEL_ID}
        className="reasoning-trace-panel__toggle"
        onClick={handleToggle}
        data-testid="reasoning-trace-toggle"
      >
        {panelTitle} {isExpanded ? '▲' : '▼'}
      </button>

      {/* Collapsible panel referenced by aria-controls */}
      <div
        id={PANEL_ID}
        role="region"
        aria-labelledby={TOGGLE_ID}
        hidden={!isExpanded}
        className="reasoning-trace-panel__content"
        data-testid="reasoning-trace-content"
      >
        {traces == null || traces.length === 0 ? (
          <p className="reasoning-trace-panel__unavailable">Unavailable</p>
        ) : (
          <ol className="reasoning-trace-panel__list">
            {traces.map((trace, index) => (
              /* Rendered as text — no dangerouslySetInnerHTML (TC-232-XSS) */
              <li key={index} className="reasoning-trace-panel__item">
                {trace}
              </li>
            ))}
          </ol>
        )}
      </div>
    </section>
  )
}

export default ReasoningTracePanel
