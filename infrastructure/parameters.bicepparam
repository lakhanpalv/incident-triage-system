// TRACE: TASK-046, NFR-007
// Parameter file for staging environment deployment
// Usage: az deployment group create --template-file main.bicep --parameters parameters.bicepparam

using 'main.bicep'

param environment = 'staging'
param location = 'australiaeast'

// Azure OpenAI — replace with actual staging endpoint after provisioning
param azureOpenAIEndpoint = 'https://its-staging-openai.openai.azure.com/'
param azureOpenAIDeploymentName = 'gpt-4o'

// Web App origin — replace with actual staging Web App URL
param webAppOrigin = 'https://its-staging-webapp.azurewebsites.net'

// App Registration — replace with actual client ID from Azure AD app registration
param appRegistrationClientId = '00000000-0000-0000-0000-000000000000'

// Tenant ID — replace with actual Azure AD tenant ID
param tenantId = '00000000-0000-0000-0000-000000000000'

// HITL timeouts (minutes)
param hitlTimeoutSev0Minutes = 5
param hitlTimeoutSev1Minutes = 15
param hitlTimeoutSecurityMinutes = 10

// Dashboard base URL for HITL notification links
param dashboardBaseUrl = 'https://its-staging-webapp.azurewebsites.net/incidents'
