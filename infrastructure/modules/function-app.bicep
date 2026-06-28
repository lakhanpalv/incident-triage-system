// TRACE: NFR-001, NFR-007, NFR-009, ADR-001, ADR-003, TASK-046
// function-app.bicep — Azure Functions (Elastic Premium EP1, Python 3.10)
// minimumInstanceCount=1 for cold-start prevention (NFR-001)
// Easy Auth: azureActiveDirectory provider with IncidentResponder App Role
// All env vars injected; no hardcoded credentials.

param location string
param prefix string
param managedIdentityId string
param managedIdentityPrincipalId string
param storageAccountName string
param appInsightsConnectionString string
param azureOpenAIEndpoint string
param azureOpenAIDeploymentName string
param webAppOrigin string
param appRegistrationClientId string
param tenantId string
param hitlTimeoutSev0Minutes int
param hitlTimeoutSev1Minutes int
param hitlTimeoutSecurityMinutes int
param dashboardBaseUrl string

// ─────────────────────────────────────────────
// App Service Plan — Elastic Premium EP1
// TRACE: NFR-001 — EP1 with minimumInstanceCount=1 prevents cold starts
// ─────────────────────────────────────────────
resource appServicePlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${prefix}-asp'
  location: location
  kind: 'elastic'
  sku: {
    name: 'EP1'
    tier: 'ElasticPremium'
  }
  properties: {
    maximumElasticWorkerCount: 20
    reserved: true  // Required for Linux / Python
  }
}

// ─────────────────────────────────────────────
// Function App Storage Account (internal — separate from data storage)
// ─────────────────────────────────────────────
resource funcStorageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: replace('${prefix}funcstor', '-', '')
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}

// ─────────────────────────────────────────────
// Function App
// TRACE: NFR-001, NFR-007 — Python 3.10, Elastic Premium, MI auth
// ─────────────────────────────────────────────
resource functionApp 'Microsoft.Web/sites@2023-01-01' = {
  name: '${prefix}-func'
  location: location
  kind: 'functionapp,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${managedIdentityId}': {}
    }
  }
  properties: {
    serverFarmId: appServicePlan.id
    reserved: true
    httpsOnly: true
    siteConfig: {
      pythonVersion: '3.10'
      linuxFxVersion: 'Python|3.10'
      minTlsVersion: '1.2'
      http20Enabled: true
      // TRACE: NFR-001 — minimumInstanceCount prevents cold starts on EP1
      minimumElasticInstanceCount: 1
      // TRACE: AC-030 — CORS allow Web App origin only (no wildcard)
      cors: {
        allowedOrigins: [
          webAppOrigin
        ]
        supportCredentials: true
      }
      appSettings: [
        // Function App internal plumbing — uses MI (no connection string)
        {
          name: 'AzureWebJobsStorage__accountName'
          value: funcStorageAccount.name
        }
        {
          name: 'AzureWebJobsStorage__credential'
          value: 'managedidentity'
        }
        {
          name: 'AzureWebJobsStorage__clientId'
          value: managedIdentityPrincipalId
        }
        // Azure Functions runtime
        {
          name: 'FUNCTIONS_EXTENSION_VERSION'
          value: '~4'
        }
        {
          name: 'FUNCTIONS_WORKER_RUNTIME'
          value: 'python'
        }
        // Application Insights
        {
          name: 'APPLICATIONINSIGHTS_CONNECTION_STRING'
          value: appInsightsConnectionString
        }
        // Azure OpenAI — TRACE: ADR-001
        {
          name: 'AZURE_OPENAI_ENDPOINT'
          value: azureOpenAIEndpoint
        }
        {
          name: 'AZURE_OPENAI_DEPLOYMENT_NAME'
          value: azureOpenAIDeploymentName
        }
        // Data storage — TRACE: CDR-001
        {
          name: 'AZURE_STORAGE_ACCOUNT_NAME'
          value: storageAccountName
        }
        // HITL timeouts — TRACE: AC-030 (no hardcoded timeouts in code)
        {
          name: 'HITL_TIMEOUT_SEV0_MINUTES'
          value: string(hitlTimeoutSev0Minutes)
        }
        {
          name: 'HITL_TIMEOUT_SEV1_MINUTES'
          value: string(hitlTimeoutSev1Minutes)
        }
        {
          name: 'HITL_TIMEOUT_SECURITY_MINUTES'
          value: string(hitlTimeoutSecurityMinutes)
        }
        // Dashboard base URL for HITL notification links
        {
          name: 'DASHBOARD_BASE_URL'
          value: dashboardBaseUrl
        }
        // Managed Identity client ID (for azure-identity DefaultAzureCredential)
        {
          name: 'AZURE_CLIENT_ID'
          value: managedIdentityPrincipalId
        }
      ]
    }
  }
}

// ─────────────────────────────────────────────
// host.json settings (deployed as part of function package)
// maxOutstandingRequests=200, maxConcurrentOrchestratorFunctions=10
// These are deployed via the function package, not ARM/Bicep.
// NOTE: Document in README that host.json must be present in function package.
// ─────────────────────────────────────────────

// ─────────────────────────────────────────────
// Easy Auth — azureActiveDirectory provider
// TRACE: NFR-009, TC-231, TC-232-S
// Audience = App Registration client ID; unauthenticated → 401
// ─────────────────────────────────────────────
resource functionAppAuthSettings 'Microsoft.Web/sites/config@2023-01-01' = {
  parent: functionApp
  name: 'authsettingsV2'
  properties: {
    globalValidation: {
      requireAuthentication: true
      unauthenticatedClientAction: 'Return401'
    }
    identityProviders: {
      azureActiveDirectory: {
        enabled: true
        registration: {
          clientId: appRegistrationClientId
          openIdIssuer: 'https://sts.windows.net/${tenantId}/v2.0'
        }
        validation: {
          allowedAudiences: [
            'api://${appRegistrationClientId}'
          ]
        }
      }
    }
    login: {
      tokenStore: {
        enabled: true
      }
    }
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output functionAppName string = functionApp.name
output functionAppId string = functionApp.id
output functionAppResourceId string = functionApp.id
output functionAppUrl string = 'https://${functionApp.properties.defaultHostName}'
output functionAppPrincipalId string = functionApp.identity.principalId ?? ''
