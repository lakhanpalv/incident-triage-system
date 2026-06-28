// TRACE: NFR-015, TC-197-D, TC-198-D, TC-199-D, WCAG 2.1 SC 4.1.3, TASK-036d
// LiveRegion — ARIA live regions for incident status announcements.
// polite: non-urgent state changes (PENDING_APPROVAL transitions)
// assertive: P1 incidents requiring immediate attention

import React from 'react'

/**
 * Props for LiveRegion.
 * TRACE: TC-197-D, TC-198-D, TASK-036d.
 */
export interface LiveRegionProps {
  /** Message to announce in the polite live region (non-urgent state changes) */
  politeMessage?: string
  /** Message to announce in the assertive live region (P1 incidents only) */
  assertiveMessage?: string
}

/**
 * LiveRegion component — dual ARIA live regions for screen reader announcements.
 *
 * aria-live="polite": announces when incident status reaches PENDING_APPROVAL
 *   e.g. "Incident INC-001 is now pending your approval"
 *
 * aria-live="assertive": used ONLY for P1 incidents when immediate attention required.
 *   Screen reader interrupts current reading to announce.
 *
 * Both regions are always present in the DOM (content changes trigger announcements).
 * Empty string = no announcement (avoids spurious reads on initial render).
 *
 * TRACE: NFR-015, TC-197-D, TC-198-D, TC-199-D, WCAG 2.1 SC 4.1.3, TASK-036d.
 */
export function LiveRegion({ politeMessage = '', assertiveMessage = '' }: LiveRegionProps): React.ReactElement {
  return (
    <>
      {/* TC-197-D: polite live region for non-urgent status changes */}
      <div
        aria-live="polite"
        aria-atomic="true"
        className="live-region live-region--polite"
        data-testid="live-region-polite"
      >
        {politeMessage}
      </div>
      {/* TC-198-D: assertive live region for P1 incidents only */}
      <div
        aria-live="assertive"
        aria-atomic="true"
        className="live-region live-region--assertive"
        data-testid="live-region-assertive"
      >
        {assertiveMessage}
      </div>
    </>
  )
}

export default LiveRegion
