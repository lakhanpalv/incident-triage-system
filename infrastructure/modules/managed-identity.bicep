// TRACE: NFR-007, ADR-001, ADR-002, ADR-003, TASK-046
// managed-identity.bicep — User-Assigned Managed Identity + role assignments
// All Azure services authenticate via this identity; zero connection strings in templates.

param location string
param prefix string

// ─────────────────────────────────────────────
// User-Assigned Managed Identity
// TRACE: NFR-007 — single identity used across all resources
// ─────────────────────────────────────────────
resource managedIdentity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${prefix}-identity'
  location: location
}

// ─────────────────────────────────────────────
// Built-in role definition IDs
// ─────────────────────────────────────────────
var storageTableDataContributorRole = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '0a9a7e1f-b9d0-4cc4-a60d-0319b160aaa3')
var eventHubsDataSenderRole = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '2b629674-e913-4c01-ae53-ef4638d8f975')
var cognitiveServicesOpenAIUserRole = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '5e0bd9bd-7b93-4f28-af87-19fc36ad61bd')
var monitoringMetricsPublisherRole = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '3913510d-42f4-4e42-8a64-420c390055eb')
var keyVaultSecretsUserRole = subscriptionResourceId('Microsoft.Authorization/roleDefinitions', '4633458b-17de-408a-b874-0445c86b69e6')

// ─────────────────────────────────────────────
// Role: Storage Table Data Contributor
// TRACE: NFR-007, CDR-001 — MI writes to Table Storage (incidents, agent_outputs, decision_traces, evaluation_results)
// ─────────────────────────────────────────────
resource storageTableRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(managedIdentity.id, storageTableDataContributorRole, resourceGroup().id, 'storage-table')
  scope: resourceGroup()
  properties: {
    roleDefinitionId: storageTableDataContributorRole
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────
// Role: Event Hubs Data Sender
// TRACE: ADR-002 — MI sends events to Event Hub
// ─────────────────────────────────────────────
resource eventHubSenderRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(managedIdentity.id, eventHubsDataSenderRole, resourceGroup().id, 'eventhub-sender')
  scope: resourceGroup()
  properties: {
    roleDefinitionId: eventHubsDataSenderRole
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────
// Role: Cognitive Services OpenAI User
// TRACE: ADR-001 — MI calls Azure OpenAI APIs
// ─────────────────────────────────────────────
resource openAIUserRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(managedIdentity.id, cognitiveServicesOpenAIUserRole, resourceGroup().id, 'openai-user')
  scope: resourceGroup()
  properties: {
    roleDefinitionId: cognitiveServicesOpenAIUserRole
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────
// Role: Monitoring Metrics Publisher
// TRACE: NFR-012 — MI publishes metrics to Application Insights
// ─────────────────────────────────────────────
resource metricsPublisherRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(managedIdentity.id, monitoringMetricsPublisherRole, resourceGroup().id, 'metrics-publisher')
  scope: resourceGroup()
  properties: {
    roleDefinitionId: monitoringMetricsPublisherRole
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────
// Role: Key Vault Secrets User
// TRACE: NFR-007, NFR-009 — MI reads secrets from Key Vault
// ─────────────────────────────────────────────
resource keyVaultSecretsRole 'Microsoft.Authorization/roleAssignments@2022-04-01' = {
  name: guid(managedIdentity.id, keyVaultSecretsUserRole, resourceGroup().id, 'keyvault-secrets')
  scope: resourceGroup()
  properties: {
    roleDefinitionId: keyVaultSecretsUserRole
    principalId: managedIdentity.properties.principalId
    principalType: 'ServicePrincipal'
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output identityId string = managedIdentity.id
output principalId string = managedIdentity.properties.principalId
output clientId string = managedIdentity.properties.clientId
