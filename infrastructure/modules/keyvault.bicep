// TRACE: NFR-007, NFR-009, TASK-046
// keyvault.bicep — Azure Key Vault for secrets management
// All sensitive config (App Registration secrets, etc.) stored here.
// Function App reads via Managed Identity (Key Vault Secrets User role).

param location string
param prefix string
param managedIdentityPrincipalId string
param tenantId string

// ─────────────────────────────────────────────
// Key Vault
// TRACE: NFR-007, NFR-009 — no secrets in app settings; all via Key Vault references
// ─────────────────────────────────────────────
resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: '${prefix}-kv'
  location: location
  properties: {
    sku: {
      family: 'A'
      name: 'standard'
    }
    tenantId: tenantId
    enableRbacAuthorization: true   // Use RBAC instead of access policies (NFR-007)
    enableSoftDelete: true
    softDeleteRetentionInDays: 90
    enablePurgeProtection: true     // NFR-008 — prevents permanent deletion during retention
    publicNetworkAccess: 'Enabled'
    networkAcls: {
      defaultAction: 'Allow'
      bypass: 'AzureServices'
    }
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output keyVaultName string = keyVault.name
output keyVaultId string = keyVault.id
output keyVaultUri string = keyVault.properties.vaultUri
