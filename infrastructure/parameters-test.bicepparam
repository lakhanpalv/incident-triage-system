// parameters-test.bicepparam
// Test deployment parameters — Visual Studio subscription, eastus region.
//
// Pre-filled with values from existing azure-open-ai resource group.
// Get appInsightsConnectionString via:
//   az monitor app-insights component show \
//     -g azure-open-ai \
//     --app appi-azureaivsampleai867767949157 \
//     --query connectionString -o tsv

using 'deploy-test.bicep'

param prefix = 'itstest'
param location = 'eastus'

// ── Existing resources from azure-open-ai RG ──────────────────────────────
// Run this to get the App Insights connection string:
//   az monitor app-insights component show -g azure-open-ai --app appi-azureaivsampleai867767949157 --query connectionString -o tsv
param appInsightsConnectionString = 'InstrumentationKey=9e026095-121b-41d4-9709-0626bb11d1e4;IngestionEndpoint=https://eastus-8.in.applicationinsights.azure.com/;LiveEndpoint=https://eastus.livediagnostics.monitor.azure.com/;ApplicationId=7a4332b3-bb2b-441a-968a-067e6cbc761b'

param existingKeyVaultName = 'kv-azureaiv867767949157'

// ── Azure AI Foundry (from .env) ──────────────────────────────────────────
// NOTE: AZURE_OPENAI_API_KEY is NOT set here — it goes into Function App
// config manually after deploy (never in Bicep parameters — NFR-007).
param azureOpenAIEndpoint = 'https://v-sample-ai.services.ai.azure.com/api/projects/v-sample-ai-project/openai/v1/'
param azureOpenAIDeploymentName = 'gpt-4o'

// ── HITL timeouts ─────────────────────────────────────────────────────────
param hitlTimeoutSev0Minutes = 15
param hitlTimeoutSev1Minutes = 30
param hitlTimeoutSecurityMinutes = 20

// ── Update after first deploy (use webAppUrl output) ─────────────────────
param dashboardBaseUrl = 'https://itstest-dashboard.azurewebsites.net'

// ── App Registration (optional for initial test — leave empty to skip Easy Auth) ──
param appRegistrationClientId = ''
