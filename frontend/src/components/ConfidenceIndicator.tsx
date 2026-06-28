// TRACE: FR-065, AC-021, PDR-001, TASK-036
// ConfidenceIndicator — renders confidence label + amber warning for [0.5, 0.7) range.

import React from 'react'

/**
 * Props for ConfidenceIndicator.
 * TRACE: FR-065, AC-021, TASK-036.
 */
export interface ConfidenceIndicatorProps {
  /** Confidence score from 0.0 to 1.0 */
  confidence: number | undefined | null
}

/**
 * Maps a confidence score to a human-readable label.
 * - < 0.5  → "Low"
 * - [0.5, 0.79] → "Medium"
 * - ≥ 0.8  → "High"
 * TRACE: AC-021, PDR-001, TASK-036.
 */
function getConfidenceLabel(confidence: number): 'Low' | 'Medium' | 'High' {
  if (confidence < 0.5) return 'Low'
  if (confidence < 0.8) return 'Medium'
  return 'High'
}

/**
 * Whether to show the amber ⚠ indicator (range [0.5, 0.7)).
 * TRACE: AC-021, PDR-001, TASK-036.
 */
function showAmberWarning(confidence: number): boolean {
  return confidence >= 0.5 && confidence < 0.7
}

/**
 * ConfidenceIndicator component.
 *
 * Renders a confidence label and an amber ⚠ warning for borderline confidence
 * scores (AC-021, PDR-001). If confidence is not available, shows "Unavailable".
 *
 * TRACE: FR-065, AC-021, PDR-001, TASK-036.
 */
export function ConfidenceIndicator({ confidence }: ConfidenceIndicatorProps): React.ReactElement {
  if (confidence == null) {
    return (
      <span className="confidence confidence--unavailable" aria-label="Confidence: Unavailable">
        Unavailable
      </span>
    )
  }

  const label = getConfidenceLabel(confidence)
  const amber = showAmberWarning(confidence)

  return (
    <span
      className={`confidence confidence--${label.toLowerCase()}`}
      aria-label={`Confidence: ${label} (${(confidence * 100).toFixed(0)}%)`}
    >
      {label} ({(confidence * 100).toFixed(0)}%)
      {amber && (
        <span className="confidence__amber-warning" aria-label="Borderline confidence — human review recommended">
          {' '}⚠
        </span>
      )}
    </span>
  )
}

export default ConfidenceIndicator
