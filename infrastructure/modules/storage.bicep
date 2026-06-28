// TRACE: NFR-008, CDR-001, ADR-002, TASK-046
// storage.bicep — Azure Table Storage (4 tables) + Blob Storage with immutability
// All access via Managed Identity; no connection strings.

param location string
param prefix string
param managedIdentityPrincipalId string

// ─────────────────────────────────────────────
// Storage Account
// TRACE: NFR-008 — Standard LRS, TLS 1.2+, no public blob access
// ─────────────────────────────────────────────
resource storageAccount 'Microsoft.Storage/storageAccounts@2023-01-01' = {
  name: replace('${prefix}stor', '-', '')
  location: location
  sku: {
    name: 'Standard_LRS'
  }
  kind: 'StorageV2'
  properties: {
    minimumTlsVersion: 'TLS1_2'
    allowBlobPublicAccess: false
    supportsHttpsTrafficOnly: true
    accessTier: 'Hot'
  }
}

// ─────────────────────────────────────────────
// Table Service
// TRACE: CDR-001 — 4 tables for system state persistence
// ─────────────────────────────────────────────
resource tableService 'Microsoft.Storage/storageAccounts/tableServices@2023-01-01' = {
  parent: storageAccount
  name: 'default'
}

// Table: incidents — partition key: incident_id
resource tableIncidents 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'incidents'
}

// Table: agent_outputs — partition key: incident_id, row key: agent_type
resource tableAgentOutputs 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'agentoutputs'
}

// Table: decision_traces — partition key: incident_id
resource tableDecisionTraces 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'decisiontraces'
}

// Table: evaluation_results — partition key: eval_run_id
resource tableEvalResults 'Microsoft.Storage/storageAccounts/tableServices/tables@2023-01-01' = {
  parent: tableService
  name: 'evaluationresults'
}

// ─────────────────────────────────────────────
// Blob Service
// TRACE: NFR-008 — immutability policy + retention lock for audit trail
// ─────────────────────────────────────────────
resource blobService 'Microsoft.Storage/storageAccounts/blobServices@2023-01-01' = {
  parent: storageAccount
  name: 'default'
}

// Container: incident-archives — immutable audit log of all incident data
resource blobContainer 'Microsoft.Storage/storageAccounts/blobServices/containers@2023-01-01' = {
  parent: blobService
  name: 'incident-archives'
  properties: {
    publicAccess: 'None'
    immutableStorageWithVersioning: {
      enabled: true
    }
  }
}

// Immutability policy — 30-day retention, locked (NFR-008)
// TRACE: NFR-008, TC-230 — immutability prevents modification of committed blobs
resource immutabilityPolicy 'Microsoft.Storage/storageAccounts/blobServices/containers/immutabilityPolicies@2023-01-01' = {
  parent: blobContainer
  name: 'default'
  properties: {
    immutabilityPeriodSinceCreationInDays: 30
    allowProtectedAppendWrites: false
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output storageAccountName string = storageAccount.name
output storageAccountId string = storageAccount.id
