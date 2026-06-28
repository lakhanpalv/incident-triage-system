// TRACE: ADR-003, NFR-007, NFR-009, TASK-046
// apim.bicep — Azure API Management (Consumption tier)
// System-Assigned MI acquires token and injects as Authorization header on Function App calls.
// Acts as the secure API gateway for incident ingestion (FR-001, FR-002).

param location string
param prefix string
param functionAppUrl string
param functionAppResourceId string
param appRegistrationClientId string

// ─────────────────────────────────────────────
// APIM Instance — Consumption tier
// TRACE: ADR-003, NFR-007 — consumption tier with System-Assigned MI for token injection
// ─────────────────────────────────────────────
resource apimService 'Microsoft.ApiManagement/service@2023-03-01-preview' = {
  name: '${prefix}-apim'
  location: location
  sku: {
    name: 'Consumption'
    capacity: 0
  }
  identity: {
    type: 'SystemAssigned'  // System-Assigned MI for token acquisition
  }
  properties: {
    publisherEmail: 'ops@incident-triage.example.com'
    publisherName: 'Incident Triage Ops'
    customProperties: {
      'Microsoft.WindowsAzure.ApiManagement.Gateway.Security.Protocols.Tls10': 'false'
      'Microsoft.WindowsAzure.ApiManagement.Gateway.Security.Protocols.Tls11': 'false'
      'Microsoft.WindowsAzure.ApiManagement.Gateway.Security.Backend.Protocols.Tls10': 'false'
      'Microsoft.WindowsAzure.ApiManagement.Gateway.Security.Backend.Protocols.Tls11': 'false'
    }
  }
}

// ─────────────────────────────────────────────
// APIM Backend — Function App
// TRACE: ADR-003 — APIM proxies all ingestion calls to the Function App
// ─────────────────────────────────────────────
resource functionBackend 'Microsoft.ApiManagement/service/backends@2023-03-01-preview' = {
  parent: apimService
  name: 'incident-triage-func'
  properties: {
    description: 'Incident Triage Function App backend'
    url: functionAppUrl
    protocol: 'http'
    tls: {
      validateCertificateChain: true
      validateCertificateName: true
    }
  }
}

// ─────────────────────────────────────────────
// APIM API — Incident Triage API
// TRACE: FR-001, FR-002, ADR-003
// ─────────────────────────────────────────────
resource incidentTriageApi 'Microsoft.ApiManagement/service/apis@2023-03-01-preview' = {
  parent: apimService
  name: 'incident-triage-api'
  properties: {
    displayName: 'Incident Triage API'
    description: 'API for incident ingestion and HITL operations'
    path: 'api'
    protocols: [
      'https'
    ]
    subscriptionRequired: false
    serviceUrl: functionAppUrl
  }
}

// ─────────────────────────────────────────────
// APIM Policy — Acquire MI token, inject as Authorization header
// TRACE: ADR-003, NFR-007, NFR-009
// APIM System-Assigned MI acquires bearer token for the Function App App Registration
// and injects it as Authorization header on all backend calls.
// ─────────────────────────────────────────────
resource apiPolicy 'Microsoft.ApiManagement/service/apis/policies@2023-03-01-preview' = {
  parent: incidentTriageApi
  name: 'policy'
  properties: {
    format: 'xml'
    value: '''
<policies>
  <inbound>
    <base />
    <!--
      TRACE: ADR-003, NFR-007
      Acquire MI token for Function App App Registration audience
      and inject as Authorization: Bearer header on Function App calls.
      This allows APIM to call the Function App without storing credentials.
    -->
    <authentication-managed-identity resource="api://${appRegistrationClientId}"
                                      output-token-variable-name="msiToken"
                                      ignore-error="false" />
    <set-header name="Authorization" exists-action="override">
      <value>@("Bearer " + (string)context.Variables["msiToken"])</value>
    </set-header>
    <set-backend-service backend-id="incident-triage-func" />
  </inbound>
  <backend>
    <base />
  </backend>
  <outbound>
    <base />
  </outbound>
  <on-error>
    <base />
  </on-error>
</policies>
'''
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output apimName string = apimService.name
output apimId string = apimService.id
output gatewayUrl string = apimService.properties.gatewayUrl
output apimPrincipalId string = apimService.identity.principalId
