// TRACE: FR-065, ADR-003, NFR-015, TASK-036
// MSAL configuration — reads Azure AD credentials from Vite env vars.
// No hardcoded credentials — all values injected via VITE_ environment variables.

import type { Configuration, PopupRequest } from '@azure/msal-browser'

/**
 * MSAL configuration object.
 * Reads VITE_AZURE_CLIENT_ID, VITE_AZURE_TENANT_ID from Vite environment.
 * TRACE: FR-065, ADR-003, TASK-036.
 */
export const msalConfig: Configuration = {
  auth: {
    clientId: import.meta.env.VITE_AZURE_CLIENT_ID as string,
    authority: `https://login.microsoftonline.com/${import.meta.env.VITE_AZURE_TENANT_ID as string}`,
    redirectUri: window.location.origin,
  },
  cache: {
    cacheLocation: 'sessionStorage',
    storeAuthStateInCookie: false,
  },
}

/**
 * Scopes for the HITL API access token.
 * Reads VITE_AZURE_API_SCOPE from Vite environment.
 * TRACE: FR-046, ADR-003, TASK-036.
 */
export const apiLoginRequest: PopupRequest = {
  scopes: [(import.meta.env.VITE_AZURE_API_SCOPE as string) ?? 'api://default/.default'],
}
