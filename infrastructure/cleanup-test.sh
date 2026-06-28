#!/usr/bin/env bash
# cleanup-test.sh — Delete the incident-triage-system test deployment.
#
# Deletes resource group rg-incident-triage-test and all resources inside it.
# Resources in the existing azure-open-ai RG (OpenAI, App Insights, Key Vault)
# are NOT touched — this script only removes what deploy-test.bicep created.
#
# Usage:
#   bash infrastructure/cleanup-test.sh
#   bash infrastructure/cleanup-test.sh --force   # skip confirmation prompt

set -euo pipefail

RESOURCE_GROUP="rg-incident-triage-test"
PROTECTED_GROUP="azure-open-ai"   # never deleted — Foundry, App Insights, Storage, Key Vault live here
FORCE=false

for arg in "$@"; do
  [[ "$arg" == "--force" ]] && FORCE=true
done

echo ""
echo "═══════════════════════════════════════════════════════"
echo "  Incident Triage System — Test Deployment Cleanup"
echo "═══════════════════════════════════════════════════════"
echo ""

# ── Safety guard — refuse to delete protected resource group ────────────────
if [[ "$RESOURCE_GROUP" == "$PROTECTED_GROUP" ]]; then
  echo "ERROR: Refusing to delete '$PROTECTED_GROUP' — it contains your AI Foundry project,"
  echo "       Application Insights, Storage Account, and Key Vault."
  exit 1
fi

# ── Verify the resource group exists ────────────────────────────────────────
if ! az group show -n "$RESOURCE_GROUP" &>/dev/null; then
  echo "✓ Resource group '$RESOURCE_GROUP' does not exist — nothing to delete."
  exit 0
fi

# ── Confirm protected group is intact before proceeding ─────────────────────
echo "Protected resources (will NOT be deleted):"
az resource list -g "$PROTECTED_GROUP" \
  --query "[?contains('Microsoft.CognitiveServices/accounts Microsoft.Storage/storageAccounts Microsoft.KeyVault/vaults Microsoft.Insights/components', type)].{Name:name, Type:type}" \
  -o table 2>/dev/null || echo "  (azure-open-ai group — untouched)"
echo ""

# ── List what will be deleted ────────────────────────────────────────────────
echo "The following resources will be permanently deleted:"
echo ""
az resource list -g "$RESOURCE_GROUP" \
  --query "[].{Name:name, Type:type, Location:location}" \
  -o table 2>/dev/null || echo "  (could not list resources)"
echo ""

# ── Confirm ──────────────────────────────────────────────────────────────────
if [[ "$FORCE" == false ]]; then
  read -r -p "Delete resource group '$RESOURCE_GROUP' and all resources above? [y/N] " confirm
  echo ""
  if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
    echo "Cancelled — no resources deleted."
    exit 0
  fi
fi

# ── Delete ───────────────────────────────────────────────────────────────────
echo "Deleting resource group '$RESOURCE_GROUP'..."
az group delete \
  --name "$RESOURCE_GROUP" \
  --yes \
  --no-wait

echo ""
echo "✓ Deletion triggered (running in background — takes 2-5 minutes)."
echo ""
echo "To check status:"
echo "  az group show -n $RESOURCE_GROUP --query properties.provisioningState -o tsv"
echo ""
echo "Resources NOT deleted (pre-existing in azure-open-ai RG):"
echo "  • v-sample-ai              (Azure AI Foundry / OpenAI)"
echo "  • appi-azureaivsampleai*   (Application Insights)"
echo "  • stazureaivsa*            (Storage Account)"
echo "  • kv-azureaiv*             (Key Vault)"
