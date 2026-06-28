// TRACE: NFR-013, NFR-015, TASK-046
// webapp.bicep — Azure Web App (Basic B1) for React SPA dashboard
// MSAL configuration injected via app settings.
// Serves the incident triage HITL dashboard (FR-040–FR-046).

param location string
param prefix string
param managedIdentityId string
param appRegistrationClientId string
param tenantId string
param apiBaseUrl string

// ─────────────────────────────────────────────
// App Service Plan — Basic B1 (React SPA hosting)
// TRACE: NFR-013 — lightweight hosting for static React SPA
// ─────────────────────────────────────────────
resource webAppPlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${prefix}-webapp-asp'
  location: location
  sku: {
    name: 'B1'
    tier: 'Basic'
  }
  properties: {
    reserved: true  // Linux
  }
}

// ─────────────────────────────────────────────
// Web App — React SPA
// TRACE: NFR-013, NFR-015 — serves dashboard; MSAL auth via app registration
// ─────────────────────────────────────────────
resource webApp 'Microsoft.Web/sites@2023-01-01' = {
  name: '${prefix}-webapp'
  location: location
  kind: 'app,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${managedIdentityId}': {}
    }
  }
  properties: {
    serverFarmId: webAppPlan.id
    httpsOnly: true
    siteConfig: {
      linuxFxVersion: 'NODE|20-lts'
      minTlsVersion: '1.2'
      http20Enabled: true
      appSettings: [
        // MSAL configuration — TRACE: NFR-009, TC-231, TC-232-S
        {
          name: 'VITE_MSAL_CLIENT_ID'
          value: appRegistrationClientId
        }
        {
          name: 'VITE_MSAL_TENANT_ID'
          value: tenantId
        }
        {
          name: 'VITE_MSAL_AUTHORITY'
          value: 'https://login.microsoftonline.com/${tenantId}'
        }
        // API base URL for Function App calls
        {
          name: 'VITE_API_BASE_URL'
          value: apiBaseUrl
        }
        // App Registration scope for API calls
        {
          name: 'VITE_API_SCOPE'
          value: 'api://${appRegistrationClientId}/IncidentResponder'
        }
      ]
    }
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output webAppName string = webApp.name
output webAppId string = webApp.id
output webAppUrl string = 'https://${webApp.properties.defaultHostName}'
