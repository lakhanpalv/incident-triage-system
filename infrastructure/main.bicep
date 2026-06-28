// TRACE: NFR-007, NFR-008, ADR-001, ADR-002, TASK-046
// main.bicep — Orchestrator template for Incident Triage System Azure infrastructure
// Provisions all 11 Azure services from design.md §3.1
// Deploy: az deployment group create --template-file main.bicep --parameters parameters.bicepparam

targetScope = 'resourceGroup'

// ─────────────────────────────────────────────
// Parameters
// ─────────────────────────────────────────────

@description('Environment name (staging | production)')
param environment string

@description('Azure region for all resources')
param location string = resourceGroup().location

@description('Azure OpenAI endpoint (e.g. https://<name>.openai.azure.com/)')
param azureOpenAIEndpoint string

@description('Azure OpenAI GPT-4o deployment name')
param azureOpenAIDeploymentName string = 'gpt-4o'

@description('Web App origin URL for CORS (e.g. https://staging.incident-triage.example.com)')
param webAppOrigin string

@description('App Registration client ID for Easy Auth audience validation')
param appRegistrationClientId string

@description('Tenant ID for Azure AD authentication')
param tenantId string = subscription().tenantId

@description('HITL timeout for SEV-0 incidents (minutes)')
param hitlTimeoutSev0Minutes int = 5

@description('HITL timeout for SEV-1 incidents (minutes)')
param hitlTimeoutSev1Minutes int = 15

@description('HITL timeout for security incidents (minutes)')
param hitlTimeoutSecurityMinutes int = 10

@description('Dashboard base URL for HITL notification links')
param dashboardBaseUrl string

// ─────────────────────────────────────────────
// Resource name prefix
// ─────────────────────────────────────────────
var prefix = 'its-${environment}'

// ─────────────────────────────────────────────
// Module: Managed Identity
// TRACE: NFR-007 — all resources authenticate via managed identity; no connection strings
// ─────────────────────────────────────────────
module identity 'modules/managed-identity.bicep' = {
  name: 'identity'
  params: {
    location: location
    prefix: prefix
  }
}

// ─────────────────────────────────────────────
// Module: Storage (Table Storage + Blob)
// TRACE: NFR-008 — immutability policy + retention lock on Blob
// ─────────────────────────────────────────────
module storage 'modules/storage.bicep' = {
  name: 'storage'
  params: {
    location: location
    prefix: prefix
    managedIdentityPrincipalId: identity.outputs.principalId
  }
}

// ─────────────────────────────────────────────
// Module: Event Hub
// TRACE: ADR-002 — async event-driven ingestion via Event Hub
// ─────────────────────────────────────────────
module eventhub 'modules/eventhub.bicep' = {
  name: 'eventhub'
  params: {
    location: location
    prefix: prefix
    managedIdentityPrincipalId: identity.outputs.principalId
  }
}

// ─────────────────────────────────────────────
// Module: Azure OpenAI
// TRACE: ADR-001 — Azure OpenAI as LLM provider
// ─────────────────────────────────────────────
module openai 'modules/openai.bicep' = {
  name: 'openai'
  params: {
    location: location
    prefix: prefix
    managedIdentityPrincipalId: identity.outputs.principalId
  }
}

// ─────────────────────────────────────────────
// Module: Application Insights
// TRACE: NFR-012 — observability and distributed tracing
// ─────────────────────────────────────────────
module appInsights 'modules/app-insights.bicep' = {
  name: 'appInsights'
  params: {
    location: location
    prefix: prefix
    managedIdentityPrincipalId: identity.outputs.principalId
  }
}

// ─────────────────────────────────────────────
// Module: Key Vault
// TRACE: NFR-007, NFR-009 — secrets managed via Key Vault; no plaintext credentials
// ─────────────────────────────────────────────
module keyvault 'modules/keyvault.bicep' = {
  name: 'keyvault'
  params: {
    location: location
    prefix: prefix
    managedIdentityPrincipalId: identity.outputs.principalId
    tenantId: tenantId
  }
}

// ─────────────────────────────────────────────
// Module: Function App
// TRACE: NFR-001 — minimumInstanceCount=1 for cold-start prevention
// ─────────────────────────────────────────────
module functionApp 'modules/function-app.bicep' = {
  name: 'functionApp'
  params: {
    location: location
    prefix: prefix
    managedIdentityId: identity.outputs.identityId
    managedIdentityPrincipalId: identity.outputs.principalId
    storageAccountName: storage.outputs.storageAccountName
    appInsightsConnectionString: appInsights.outputs.connectionString
    azureOpenAIEndpoint: azureOpenAIEndpoint
    azureOpenAIDeploymentName: azureOpenAIDeploymentName
    webAppOrigin: webAppOrigin
    appRegistrationClientId: appRegistrationClientId
    tenantId: tenantId
    hitlTimeoutSev0Minutes: hitlTimeoutSev0Minutes
    hitlTimeoutSev1Minutes: hitlTimeoutSev1Minutes
    hitlTimeoutSecurityMinutes: hitlTimeoutSecurityMinutes
    dashboardBaseUrl: dashboardBaseUrl
  }
}

// ─────────────────────────────────────────────
// Module: Web App (React SPA)
// TRACE: NFR-013 — React dashboard hosted on Azure Web App
// ─────────────────────────────────────────────
module webapp 'modules/webapp.bicep' = {
  name: 'webapp'
  params: {
    location: location
    prefix: prefix
    managedIdentityId: identity.outputs.identityId
    appRegistrationClientId: appRegistrationClientId
    tenantId: tenantId
    apiBaseUrl: functionApp.outputs.functionAppUrl
  }
}

// ─────────────────────────────────────────────
// Module: API Management
// TRACE: ADR-003 — APIM as API gateway with MI-based auth injection
// ─────────────────────────────────────────────
module apim 'modules/apim.bicep' = {
  name: 'apim'
  params: {
    location: location
    prefix: prefix
    functionAppUrl: functionApp.outputs.functionAppUrl
    functionAppResourceId: functionApp.outputs.functionAppResourceId
    appRegistrationClientId: appRegistrationClientId
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output functionAppUrl string = functionApp.outputs.functionAppUrl
output webAppUrl string = webapp.outputs.webAppUrl
output storageAccountName string = storage.outputs.storageAccountName
output eventhubNamespace string = eventhub.outputs.namespaceName
output apimGatewayUrl string = apim.outputs.gatewayUrl
output managedIdentityClientId string = identity.outputs.clientId
