// TRACE: ADR-002, NFR-007, TASK-046
// eventhub.bicep — Azure Event Hub namespace with 2 hubs
// incident-signals (consumer group: triage-pipeline) + notification-events

param location string
param prefix string
param managedIdentityPrincipalId string

// ─────────────────────────────────────────────
// Event Hub Namespace — Standard tier
// TRACE: ADR-002 — async event-driven ingestion; decouples ingestion from orchestration
// ─────────────────────────────────────────────
resource eventHubNamespace 'Microsoft.EventHub/namespaces@2023-01-01-preview' = {
  name: '${prefix}-ehns'
  location: location
  sku: {
    name: 'Standard'
    tier: 'Standard'
    capacity: 1
  }
  properties: {
    isAutoInflateEnabled: false
    maximumThroughputUnits: 0
    minimumTlsVersion: '1.2'
  }
}

// ─────────────────────────────────────────────
// Hub 1: incident-signals
// TRACE: ADR-002, FR-001 — inbound incident signals from monitoring tools
// ─────────────────────────────────────────────
resource incidentSignalsHub 'Microsoft.EventHub/namespaces/eventhubs@2023-01-01-preview' = {
  parent: eventHubNamespace
  name: 'incident-signals'
  properties: {
    messageRetentionInDays: 7
    partitionCount: 4
  }
}

// Consumer group: triage-pipeline — used by Function App to consume incident signals
resource triagePipelineConsumerGroup 'Microsoft.EventHub/namespaces/eventhubs/consumergroups@2023-01-01-preview' = {
  parent: incidentSignalsHub
  name: 'triage-pipeline'
}

// ─────────────────────────────────────────────
// Hub 2: notification-events
// TRACE: FR-047, AC-027 — outbound notifications (5 event types)
// Event types: incident_ingested, triage_complete, hitl_requested, hitl_timeout, hitl_resolved
// ─────────────────────────────────────────────
resource notificationEventsHub 'Microsoft.EventHub/namespaces/eventhubs@2023-01-01-preview' = {
  parent: eventHubNamespace
  name: 'notification-events'
  properties: {
    messageRetentionInDays: 7
    partitionCount: 2
  }
}

// ─────────────────────────────────────────────
// Outputs
// ─────────────────────────────────────────────
output namespaceName string = eventHubNamespace.name
output namespaceId string = eventHubNamespace.id
output incidentSignalsHubName string = incidentSignalsHub.name
output notificationEventsHubName string = notificationEventsHub.name
