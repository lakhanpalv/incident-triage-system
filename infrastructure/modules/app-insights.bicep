// TRACE: NFR-012, NFR-013, TASK-046
// app-insights.bicep — Application Insights + Log Analytics Workspace
// All agent outputs, orchestrator state transitions, and HITL events are traced here.

param location string
param prefix string
param managedIdentityPrincipalId string

// ─────────────────────────────────────────────
// Log Analytics Workspace
// TRACE: NFR-012 — workspace-based Application Insights for structured log queries
// ─────────────────────────────────────────────
resource logAnalyticsWorkspace 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: '${prefix}-law'
  location: location
  properties: {
    sku: {
      name: 'PerGB2018'
    }
    retentionInDays: 90
    features: {
      enableLogAccessUsingOnlyResourcePermissions: true
    }
  }
}

// ─────────────────────────────────────────────
// Application Insights
// TRACE: NFR-012, NFR-013 — distributed tracing for all pipeline stages
// Linked to Log Analytics workspace for structured query support
// ─────────────────────────────────────────────
resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: '${prefix}-appinsights'
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logAnalyticsWorkspace.id
    IngestionMode: 'LogAnalytics'
    publicNetworkAccessForIngestion: 'Enabled'
    publicNetworkAccessForQuery: 'Enabled'
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output instrumentationKey string = appInsights.properties.InstrumentationKey
output connectionString string = appInsights.properties.ConnectionString
output appInsightsId string = appInsights.id
output workspaceId string = logAnalyticsWorkspace.id
