// TRACE: ADR-001, NFR-007, TASK-046
// openai.bicep — Azure OpenAI account with 4 model deployments
// All access via Managed Identity (Cognitive Services OpenAI User role).

param location string
param prefix string
param managedIdentityPrincipalId string

// ─────────────────────────────────────────────
// Azure OpenAI Account
// TRACE: ADR-001 — Azure OpenAI as the LLM provider for all agents
// ─────────────────────────────────────────────
resource openAIAccount 'Microsoft.CognitiveServices/accounts@2023-05-01' = {
  name: '${prefix}-openai'
  location: location
  kind: 'OpenAI'
  sku: {
    name: 'S0'
  }
  properties: {
    customSubDomainName: '${prefix}-openai'
    publicNetworkAccess: 'Enabled'
    networkAcls: {
      defaultAction: 'Allow'
    }
  }
}

// ─────────────────────────────────────────────
// Deployment 1: GPT-4o — primary model for classification, diagnosis, recommendation
// TRACE: ADR-001 — GPT-4o for high-quality reasoning on complex incidents
// ─────────────────────────="────────────────────
resource gpt4oDeployment 'Microsoft.CognitiveServices/accounts/deployments@2023-05-01' = {
  parent: openAIAccount
  name: 'gpt-4o'
  sku: {
    name: 'Standard'
    capacity: 50
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-4o'
      version: '2024-08-06'
    }
    versionUpgradeOption: 'OnceCurrentVersionExpired'
  }
}

// ─────────────────────────────────────────────
// Deployment 2: GPT-4o-mini — lightweight model for routing agent
// TRACE: ADR-001 — cheaper/faster model for deterministic routing decisions
// ─────────────────────────────────────────────
resource gpt4oMiniDeployment 'Microsoft.CognitiveServices/accounts/deployments@2023-05-01' = {
  parent: openAIAccount
  name: 'gpt-4o-mini'
  dependsOn: [gpt4oDeployment]
  sku: {
    name: 'Standard'
    capacity: 100
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-4o-mini'
      version: '2024-07-18'
    }
    versionUpgradeOption: 'OnceCurrentVersionExpired'
  }
}

// ─────────────────────────────────────────────
// Deployment 3: text-embedding-3-small — embeddings for semantic similarity in eval
// TRACE: ADR-001 — evaluation pipeline similarity scoring
// ─────────────────────────────────────────────
resource embeddingDeployment 'Microsoft.CognitiveServices/accounts/deployments@2023-05-01' = {
  parent: openAIAccount
  name: 'text-embedding-3-small'
  dependsOn: [gpt4oMiniDeployment]
  sku: {
    name: 'Standard'
    capacity: 120
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'text-embedding-3-small'
      version: '1'
    }
    versionUpgradeOption: 'OnceCurrentVersionExpired'
  }
}

// ─────────────────────────────────────────────
// Deployment 4: gpt-4o (fallback) — degraded mode fallback deployment
// TRACE: ADR-001 — separate deployment for fallback/degraded mode (FR-059)
// ─────────────────────────────────────────────
resource gpt4oFallbackDeployment 'Microsoft.CognitiveServices/accounts/deployments@2023-05-01' = {
  parent: openAIAccount
  name: 'gpt-4o-fallback'
  dependsOn: [embeddingDeployment]
  sku: {
    name: 'Standard'
    capacity: 20
  }
  properties: {
    model: {
      format: 'OpenAI'
      name: 'gpt-4o'
      version: '2024-08-06'
    }
    versionUpgradeOption: 'OnceCurrentVersionExpired'
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output accountName string = openAIAccount.name
output accountId string = openAIAccount.id
output endpoint string = openAIAccount.properties.endpoint
