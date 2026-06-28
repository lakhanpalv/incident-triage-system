// TRACE: NFR-007, ADR-001, ADR-002, TASK-046
// deploy-test.bicep — Slim test deployment for incident-triage-system.
//
// PURPOSE: Deploy only the resources not already present in the azure-open-ai
// resource group. Reuses existing Azure AI Foundry OpenAI, App Insights,
// and Key Vault via parameters. Suitable for Owner on a VS subscription.
//
// WHAT THIS DEPLOYS (new resources only):
//   - User-Assigned Managed Identity
//   - Storage Account (4 tables: incidents, agent_outputs, decision_traces,
//     evaluation_results) + Blob (audit trail with immutability policy)
//   - Azure Functions app (Consumption Y1 — free tier, no cold-start guarantee)
//   - Azure Web App B1 (React HITL dashboard)
//   - Event Hub Standard (notification-events + incident-signals hubs)
//
// WHAT THIS DOES NOT DEPLOY (already exists in azure-open-ai RG):
//   - Azure OpenAI / AI Foundry  → pass endpoint via AZURE_OPENAI_ENDPOINT .env
//   - Application Insights       → pass appInsightsConnectionString param
//   - Key Vault                  → pass existingKeyVaultName param
//
// DEPLOY COMMAND:
//   az group create -n rg-incident-triage-test -l eastus
//   az deployment group create \
//     --resource-group rg-incident-triage-test \
//     --template-file infrastructure/deploy-test.bicep \
//     --parameters infrastructure/parameters-test.bicepparam
//
// CLEANUP:
//   az group delete -n rg-incident-triage-test --yes --no-wait

targetScope = 'resourceGroup'

// ─────────────────────────────────────────────────────────────
// Parameters
// ─────────────────────────────────────────────────────────────

@description('Short prefix used to name all resources (e.g. "itstest")')
@minLength(4)
@maxLength(10)
param prefix string = 'itstest'

@description('Azure region — must match your AI Foundry project region')
param location string = resourceGroup().location

@description('Application Insights connection string from existing azure-open-ai RG')
param appInsightsConnectionString string

@description('Azure OpenAI endpoint from .env AZURE_OPENAI_ENDPOINT')
param azureOpenAIEndpoint string

@description('GPT-4o deployment name (AZURE_OPENAI_DEPLOYMENT_4o from .env)')
param azureOpenAIDeploymentName string = 'gpt-4o'

@description('HITL dashboard base URL — set after Web App is deployed')
param dashboardBaseUrl string = 'https://placeholder-update-after-deploy.azurewebsites.net'

@description('HITL timeout for Sev0 incidents (minutes)')
param hitlTimeoutSev0Minutes int = 15

@description('HITL timeout for Sev1 incidents (minutes)')
param hitlTimeoutSev1Minutes int = 30

@description('HITL timeout for security incidents (minutes)')
param hitlTimeoutSecurityMinutes int = 20

@description('App Registration client ID for Easy Auth (create one in Entra ID)')
param appRegistrationClientId string = ''

@description('Tenant ID')
param tenantId string = tenant().tenantId

// Storage account name must be globally unique — append 8 chars of RG-scoped hash.
var storageAccountName = '${take(replace(prefix, '-', ''), 8)}${take(uniqueString(resourceGroup().id), 8)}'

// ─────────────────────────────────────────────────────────────
// User-Assigned Managed Identity
// All Azure services authenticate via this identity (NFR-007).
// ─────────────────────────────────────────────────────────────
resource managedIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-mi'
  location: location
}

// ─────────────────────────────────────────────────────────────
// Storage Account
// Hosts 4 Table Storage tables + Blob for audit trail.
// Separate from the AI Foundry storage account.
// TRACE: CDR-001, ADR-002
// ─────────────────────────────────────────────────────────────

resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: storageAccountName
  location: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
  }
}

// Table Storage service — 4 tables per design.md §3.1
resource tableService 'Microsoft.Storage/storageAccounts/tableServices@2023-01-01' = {
  parent: storageAccount
  name: 'default'
}

resource incidentsTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'incidents'
}

resource agentOutputsTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'agentoutputs'
}

resource decisionTracesTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'decisiontraces'
}

resource evaluationResultsTable 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'evaluationresults'
}

// Blob service — audit trail (immutable log of ingest + override events)
// TRACE: NFR-008 — immutability policy on audit blob container
resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-01-01' = {
  parent: storageAccount
  name: 'default'
}

resource auditContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  parent: blobService
  name: 'audit-trail'
  properties: {
    publicAccess: 'None'
  }
}

// Immutability policy on audit container (NFR-008)
resource immutabilityPolicy 'Microsoft.Storage/storageAccounts/blobServices/containers/immutabilityPolicies@2023-01-01' = {
  parent: auditContainer
  name: 'default'
  properties: {
    immutabilityPeriodSinceCreationInDays: 7
    allowProtectedAppendWrites: false
  }
}

// RBAC: MI gets Storage Table Data Contributor + Storage Blob Data Contributor
resource tableRoleAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, managedIdentity.id, 'StorageTableDataContributor')
  scope: storageAccount
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      '0a9a7e1f-b9d0-4cc4-a60d-0319b160aaa3' // Storage Table Data Contributor
    )
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

resource blobRoleAssignment 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(storageAccount.id, managedIdentity.id, 'StorageBlobDataContributor')
  scope: storageAccount
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      'ba92f5b4-2d11-453d-a403-e96b0029c9fe' // Storage Blob Data Contributor
    )
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────────────────────
// Event Hub
// notification-events + incident-signals hubs
// TRACE: FR-066 — NotificationPublisher targets notification-events
// ─────────────────────────────────────────────────────────────
resource eventHubNamespace 'Microsoft.EventHub/namespaces@2023-01-01-preview' = {
  name: '${prefix}-ehns'
  location: location
  sku: {
    name: 'Standard'
    tier: 'Standard'
    capacity: 1
  }
  properties: {
    minimumTlsVersion: '1.2'
  }
}

resource notificationEventsHub 'Microsoft.EventHub/namespaces/eventhubs@2023-01-01-preview' = {
  parent: eventHubNamespace
  name: 'notification-events'
  properties: {
    partitionCount: 2
    messageRetentionInDays: 1
  }
}

resource incidentSignalsHub 'Microsoft.EventHub/namespaces/eventhubs@2023-01-01-preview' = {
  parent: eventHubNamespace
  name: 'incident-signals'
  properties: {
    partitionCount: 2
    messageRetentionInDays: 1
  }
}

resource triagePipelineConsumerGroup 'Microsoft.EventHub/namespaces/eventhubs/consumergroups@2023-01-01-preview' = {
  parent: incidentSignalsHub
  name: 'triage-pipeline'
}

// RBAC: MI gets Event Hubs Data Sender
resource eventHubSenderRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(eventHubNamespace.id, managedIdentity.id, 'EventHubsDataSender')
  scope: eventHubNamespace
  properties: {
    roleDefinitionId: subscriptionResourceId(
      'Microsoft.Authorization/roleDefinitions',
      '2b629674-e913-4c01-ae53-ef4638d8f975' // Azure Event Hubs Data Sender
    )
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────────────────────
// App Service Plan — Consumption Y1 (free tier)
// NOTE: Switch to EP1 for production (NFR-001 cold-start prevention).
// Consumption plan is sufficient for validation testing.
// ─────────────────────────────────────────────────────────────
resource consumptionPlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${prefix}-asp'
  location: location
  kind: 'functionapp'
  sku: {
    name: 'Y1'
    tier: 'Dynamic'
  }
  properties: {
    reserved: true // Required for Linux/Python
  }
}

// ─────────────────────────────────────────────────────────────
// Azure Functions App (Python 3.10)
// TRACE: ADR-001, NFR-007
// ─────────────────────────────────────────────────────────────
resource functionApp 'Microsoft.Web/sites@2023-01-01' = {
  name: '${prefix}-func'
  location: location
  kind: 'functionapp,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${managedIdentity.id}': {}
    }
  }
  properties: {
    serverFarmId: consumptionPlan.id
    reserved: true
    httpsOnly: true
    siteConfig: {
      pythonVersion: '3.10'
      linuxFxVersion: 'Python|3.10'
      minTlsVersion: '1.2'
      cors: {
        allowedOrigins: [dashboardBaseUrl]
        supportCredentials: true
      }
      appSettings: [
        // Consumption Y1 on Linux requires a plain connection string for AzureWebJobsStorage.
        // Managed identity split syntax (__accountName/__credential) only works on Premium/Dedicated.
        { name: 'AzureWebJobsStorage', value: 'DefaultEndpointsProtocol=https;AccountName=${storageAccount.name};EndpointSuffix=${environment().suffixes.storage};AccountKey=${storageAccount.listKeys().keys[0].value}' }
        { name: 'FUNCTIONS_EXTENSION_VERSION', value: '~4' }
        { name: 'FUNCTIONS_WORKER_RUNTIME', value: 'python' }
        { name: 'APPLICATIONINSIGHTS_CONNECTION_STRING', value: appInsightsConnectionString }
        { name: 'AZURE_OPENAI_ENDPOINT', value: azureOpenAIEndpoint }
        { name: 'AZURE_OPENAI_DEPLOYMENT_NAME', value: azureOpenAIDeploymentName }
        { name: 'AZURE_STORAGE_ACCOUNT_NAME', value: storageAccount.name }
        { name: 'HITL_TIMEOUT_SEV0_MINUTES', value: string(hitlTimeoutSev0Minutes) }
        { name: 'HITL_TIMEOUT_SEV1_MINUTES', value: string(hitlTimeoutSev1Minutes) }
        { name: 'HITL_TIMEOUT_SECURITY_MINUTES', value: string(hitlTimeoutSecurityMinutes) }
        { name: 'DASHBOARD_BASE_URL', value: dashboardBaseUrl }
        { name: 'AZURE_CLIENT_ID', value: managedIdentity.properties.clientId }
        // Oryx build: let Azure install Python packages on Linux at deploy time.
        // Do NOT set WEBSITE_RUN_FROM_PACKAGE here — use az webapp deploy instead.
        { name: 'SCM_DO_BUILD_DURING_DEPLOYMENT', value: 'true' }
        { name: 'ENABLE_ORYX_BUILD', value: 'true' }
        // Oryx extracts zip contents to wwwroot but does not add it to sys.path automatically.
        { name: 'PYTHONPATH', value: '/home/site/wwwroot' }
      ]
    }
  }
}

// Easy Auth — only wired when appRegistrationClientId is provided
resource functionAppAuth 'Microsoft.Web/sites/config@2023-01-01' = if (!empty(appRegistrationClientId)) {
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
          allowedAudiences: ['api://${appRegistrationClientId}']
        }
      }
    }
    login: { tokenStore: { enabled: true } }
  }
}

// ─────────────────────────────────────────────────────────────
// Azure Web App — React HITL dashboard
// TRACE: ADR-003, FR-065
// ─────────────────────────────────────────────────────────────
resource webAppPlan 'Microsoft.Web/serverfarms@2023-01-01' = {
  name: '${prefix}-webapp-asp'
  location: location
  sku: {
    name: 'B1'
    tier: 'Basic'
  }
}

resource webApp 'Microsoft.Web/sites@2023-01-01' = {
  name: '${prefix}-dashboard'
  location: location
  properties: {
    serverFarmId: webAppPlan.id
    httpsOnly: true
    siteConfig: {
      appSettings: [
        { name: 'REACT_APP_API_BASE_URL', value: 'https://${functionApp.properties.defaultHostName}' }
        { name: 'REACT_APP_TENANT_ID', value: tenantId }
        { name: 'REACT_APP_CLIENT_ID', value: appRegistrationClientId }
      ]
    }
  }
}

// ─────────────────────────────────────────────────────────────
// Outputs — values needed post-deploy
// ─────────────────────────────────────────────────────────────
output functionAppUrl string = 'https://${functionApp.properties.defaultHostName}'
output webAppUrl string = 'https://${webApp.properties.defaultHostName}'
output storageAccountName string = storageAccount.name
output eventHubNamespaceName string = eventHubNamespace.name
output managedIdentityClientId string = managedIdentity.properties.clientId

output nextSteps string = '''
Post-deploy checklist:
1. Set AZURE_OPENAI_API_KEY in Function App config (from .env) — no MI needed for Foundry
2. Update dashboardBaseUrl param with webAppUrl output, redeploy
3. Deploy Function App code: func azure functionapp publish ${prefix}-func
4. Deploy React SPA: az webapp deploy --resource-group <rg> --name ${prefix}-dashboard --src-path frontend/dist
5. (Optional) Create App Registration in Entra ID for Easy Auth + HITL role
'''
