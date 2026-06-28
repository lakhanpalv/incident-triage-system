// TRACE: FR-065, ADR-003, NFR-015, TASK-036
// incidentStatus.ts — polling hook for GET /incidents/{id}/status
// Uses MSAL token for authentication. Shows stale-data indicator on failure (ADR-003).

import { useState, useEffect, useCallback, useRef } from 'react'
import { useMsal } from '@azure/msal-react'
import { apiLoginRequest } from '../auth/msalConfig'

/**
 * Shape of the incident status response from the HITL API.
 * Matches the response body of GET /incidents/{id}/status.
 * TRACE: FR-065, TASK-036.
 */
export interface IncidentStatus {
  incident_id: string
  service?: string
  environment?: string
  severity?: string
  urgency?: string
  category?: string
  confidence?: number
  routing_target_team?: string
  escalation_level?: string
  reasoning_traces?: string[]
  priority?: string
  triage_outcome?: string
  hitl_required?: boolean
  decision?: null | Record<string, unknown>
}

/**
 * Return value of the polling hook.
 * TRACE: FR-065, ADR-003, TASK-036.
 */
export interface PollingState {
  status: IncidentStatus | null
  loading: boolean
  error: string | null
  /** True when the last poll request failed — shows stale-data indicator (ADR-003) */
  isStale: boolean
}

/**
 * React hook that polls GET /incidents/{incidentId}/status on an interval.
 *
 * On each poll it acquires an MSAL access token silently, attaches it as
 * Authorization: Bearer header, then updates status.
 *
 * If a request fails, isStale is set to true and the previous data is retained
 * (ADR-003: stale-data indicator rather than blank/error state).
 *
 * @param incidentId  - Incident to poll for
 * @param intervalMs  - Polling interval in milliseconds (default 3000)
 * TRACE: FR-065, ADR-003, NFR-015, TASK-036.
 */
export function useIncidentStatusPolling(
  incidentId: string,
  intervalMs = 3000,
): PollingState {
  const { instance, accounts } = useMsal()
  const [state, setState] = useState<PollingState>({
    status: null,
    loading: true,
    error: null,
    isStale: false,
  })
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  // TRACE: FR-065, ADR-003 — single fetch with token acquisition
  const fetchStatus = useCallback(async () => {
    if (!accounts[0]) {
      setState((prev) => ({ ...prev, loading: false, error: 'Not authenticated' }))
      return
    }
    try {
      const tokenResponse = await instance.acquireTokenSilent({
        ...apiLoginRequest,
        account: accounts[0],
      })
      const response = await fetch(`/incidents/${encodeURIComponent(incidentId)}/status`, {
        headers: { Authorization: `Bearer ${tokenResponse.accessToken}` },
      })
      if (!response.ok) {
        // Mark stale but keep previous data (ADR-003)
        setState((prev) => ({ ...prev, isStale: true, loading: false }))
        return
      }
      const data: IncidentStatus = await response.json() as IncidentStatus
      setState({ status: data, loading: false, error: null, isStale: false })
    } catch {
      // Network or token failure — keep previous data, mark stale (ADR-003)
      setState((prev) => ({ ...prev, isStale: true, loading: false }))
    }
  }, [instance, accounts, incidentId])

  // TRACE: ADR-003, TASK-036 — start polling on mount, clear on unmount
  useEffect(() => {
    void fetchStatus()
    intervalRef.current = setInterval(() => { void fetchStatus() }, intervalMs)
    return () => {
      if (intervalRef.current !== null) {
        clearInterval(intervalRef.current)
      }
    }
  }, [fetchStatus, intervalMs])

  return state
}
