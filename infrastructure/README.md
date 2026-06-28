# Infrastructure — Incident Triage System

Azure Bicep templates for provisioning all 11 Azure services from design.md §3.1.

**TRACE:** NFR-007, NFR-008, NFR-009, ADR-001, ADR-002, ADR-003, TASK-046

---

## Structure

```
infrastructure/
  main.bicep              # Orchestrator — calls all modules
  parameters.bicepparam   # Parameter file for staging/prod
  modules/
    function-app.bicep        # Azure Functions (Elastic Premium EP1)
    storage.bicep             # Azure Table Storage (4 tables) + Blob Storage
    eventhub.bicep            # Event Hub namespace (2 hubs)
    openai.bicep              # Azure OpenAI (4 deployments)
    app-insights.bicep        # Application Insights + Log Analytics
    webapp.bicep              # Azure Web App (React SPA, Basic B1)
    apim.bicep                # Azure API Management (Consumption)
    keyvault.bicep            # Key Vault
    managed-identity.bicep    # User-Assigned Managed Identity + role assignments
  README.md               # This file
```

---

## Prerequisites

1. **Azure CLI** — [Install](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)
2. **Bicep CLI** — included with Azure CLI 2.20+, or `az bicep install`
3. **Logged in**: `az login`
4. **Resource group created**:
   ```bash
   az group create --name its-staging-rg --location australiaeast
   ```

---

## Deployment

### Staging

Update `parameters.bicepparam` with real values (App Registration client ID, tenant ID, etc.), then:

```bash
az deployment group create \
  --resource-group its-staging-rg \
  --template-file infrastructure/main.bicep \
  --parameters infrastructure/parameters.bicepparam
```

### Production

Copy `parameters.bicepparam` to `parameters.prod.bicepparam`, update all values, then:

```bash
az deployment group create \
  --resource-group its-prod-rg \
  --template-file infrastructure/main.bicep \
  --parameters infrastructure/parameters.prod.bicepparam
```

---

## Post-Deployment Checklist

### 1. App Registration Setup (Easy Auth)

After deploying the Function App, configure the App Registration in Azure AD:

- [ ] Create App Registration: `its-<env>-func` in Azure AD
- [ ] Add App Role: `IncidentResponder` (Value: `IncidentResponder`, Type: Users/Groups)
- [ ] Set redirect URI: `https://<functionapp>.azurewebsites.net/.auth/login/aad/callback`
- [ ] Note the **Application (client) ID** — update `appRegistrationClientId` parameter
- [ ] Assign the `IncidentResponder` role to test users in Enterprise Application

### 2. APIM Policy Application

The APIM policy in `modules/apim.bicep` injects a Managed Identity token on all Function App calls. After deployment:

- [ ] Verify APIM System-Assigned MI has `Azure AD Directory Reader` rights if needed
- [ ] Test ingestion endpoint via APIM gateway URL (should return 401 without auth token)
- [ ] Confirm Authorization header is injected by checking Function App invocation logs

### 3. host.json Configuration

The `host.json` settings (`maxOutstandingRequests: 200`, `maxConcurrentOrchestratorFunctions: 10`) are deployed as part of the Function App code package — not via Bicep. Ensure the function package includes:

```json
{
  "version": "2.0",
  "extensions": {
    "http": {
      "maxOutstandingRequests": 200
    },
    "durableTask": {
      "maxConcurrentOrchestratorFunctions": 10
    }
  }
}
```

### 4. Event Hub Consumer Setup

- [ ] Confirm `triage-pipeline` consumer group exists on `incident-signals` hub
- [ ] Wire Function App Event Hub trigger to `incident-signals` with consumer group `triage-pipeline`

### 5. Blob Immutability Lock

After deploying storage, the immutability policy is created but may need to be **locked** for NFR-008 compliance:

```bash
az storage container immutability-policy lock \
  --account-name <storageAccountName> \
  --container-name incident-archives \
  --if-match "*"
```

### 6. orchestration_instance_id Write-Back

**Note:** `orchestration_instance_id` write-back in `src/orchestrator/ingest.py` requires Azure Functions adapter wiring. This is a Wave 6 deployment prerequisite — currently a placeholder in the code. The Durable Functions orchestration instance ID must be written back to the `incidents` Table Storage record after `runtime_handle_incident()` starts the orchestrator.

---

## Service Summary

| Service | Module | SKU | Purpose |
|---------|--------|-----|---------|
| Azure Functions | function-app.bicep | Elastic Premium EP1 | Orchestrator + agents runtime |
| Table Storage | storage.bicep | Standard LRS | Incident state persistence (4 tables) |
| Blob Storage | storage.bicep | Standard LRS | Immutable audit log (NFR-008) |
| Event Hub | eventhub.bicep | Standard | Async ingestion + notifications |
| Azure OpenAI | openai.bicep | S0 | LLM provider (4 deployments) |
| Application Insights | app-insights.bicep | Per-GB | Distributed tracing + metrics |
| Key Vault | keyvault.bicep | Standard | Secrets management (NFR-007) |
| Web App | webapp.bicep | Basic B1 | React SPA dashboard |
| API Management | apim.bicep | Consumption | API gateway + MI auth injection |
| Managed Identity | managed-identity.bicep | N/A | Zero-credential auth across all services |
| Log Analytics | app-insights.bicep | Per-GB | Structured log queries |

---

## Security Notes

- All services authenticate via **User-Assigned Managed Identity** — zero connection strings in templates (NFR-007)
- Blob Storage has **immutability policy + retention lock** (30 days, NFR-008)
- Function App **Easy Auth** enforces authentication; unauthenticated requests return 401 (TC-231)
- `IncidentResponder` App Role enforced — requests without role return 403 (TC-232-S)
- Key Vault has **soft delete + purge protection** enabled
- APIM policy injects MI token — APIM never stores Function App credentials
- TLS 1.2+ enforced on all services (NFR-009)
