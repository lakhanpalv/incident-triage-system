// TRACE: FR-065, ADR-003, NFR-015, TASK-036
// App.tsx — root application component with MSAL provider and polling.

import React from 'react'
import { MsalProvider, useIsAuthenticated, useMsal } from '@azure/msal-react'
import { PublicClientApplication } from '@azure/msal-browser'
import { msalConfig, apiLoginRequest } from './auth/msalConfig'
import { useIncidentStatusPolling } from './api/incidentStatus'
import { IncidentStatusPanel } from './components/IncidentStatusPanel'
import type { HitlAction } from './components/ActionButtons'

// TRACE: ADR-003, TASK-036 — MSAL instance (singleton, created once)
const msalInstance = new PublicClientApplication(msalConfig)

// TRACE: FR-065, TASK-036 — read incidentId from query param for demo; real use passes via routing
const DEMO_INCIDENT_ID = new URLSearchParams(window.location.search).get('incident') ?? 'INC-001'

/**
 * IncidentDashboard — inner component (requires MSAL context).
 * TRACE: FR-065, ADR-003, TASK-036.
 */
function IncidentDashboard(): React.ReactElement {
  const { instance, accounts } = useMsal()
  const isAuthenticated = useIsAuthenticated()
  const { status, loading, isStale } = useIncidentStatusPolling(DEMO_INCIDENT_ID)

  // TRACE: FR-046, ADR-003 — prompt login if not authenticated
  if (!isAuthenticated) {
    return (
      <div className="app__login">
        <h1>Incident Triage Dashboard</h1>
        <button
          type="button"
          onClick={() => void instance.loginPopup(apiLoginRequest)}
        >
          Sign in with Azure AD
        </button>
      </div>
    )
  }

  // TRACE: FR-043, TASK-036 — submit HITL action to API
  const handleAction = async (action: HitlAction, incidentId: string): Promise<void> => {
    if (!accounts[0]) return
    const tokenResponse = await instance.acquireTokenSilent({
      ...apiLoginRequest,
      account: accounts[0],
    })
    await fetch(`/incidents/${encodeURIComponent(incidentId)}/actions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${tokenResponse.accessToken}`,
      },
      body: JSON.stringify({
        incident_id: incidentId,
        timestamp: new Date().toISOString(),
        action,
        approver_id: accounts[0].localAccountId,
        approver_email: accounts[0].username,
      }),
    })
  }

  return (
    <main className="app__main">
      <h1>Incident Triage — {DEMO_INCIDENT_ID}</h1>
      <IncidentStatusPanel
        status={status}
        isStale={isStale}
        loading={loading}
        onAction={handleAction}
      />
    </main>
  )
}

/**
 * App — root component wrapping everything in MsalProvider.
 * TRACE: FR-065, ADR-003, TASK-036.
 */
export function App(): React.ReactElement {
  return (
    <MsalProvider instance={msalInstance}>
      <IncidentDashboard />
    </MsalProvider>
  )
}

export default App
