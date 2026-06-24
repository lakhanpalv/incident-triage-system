# Incident Triage System — Target Operational State

> **⚠ IMPORTANT — TARGET STATE DOCUMENT, NOT CURRENT STATE**
>
> This document describes how the system will operate once implemented. As of 2026-06-22,
> **no implementation code exists**. The `func start` commands, endpoint URLs, and module
> paths described below are the intended target — not a description of anything currently runnable.
>
> Current build status: Phase 1 complete (schemas). Phase 2 (synthetic data) is next.
> See [`build-plan.md`](../build-plan.md) for current phase status.

---

## Purpose

This document describes the intended operational model for the **Incident Triage System** once implemented.

It provides instructions for:

- local development
- environment configuration
- running the Azure Function
- testing the triage endpoint
- debugging failures
- running the evaluation framework

This guide ensures the system can be **reliably executed outside the development context**.

---

# System Runtime Overview

The Incident Triage System runs as an **Azure Function HTTP service**.

Primary endpoint:

```
POST /api/triage
```

Runtime flow:

```
HTTP Request
     ↓
Azure Function Trigger
     ↓
Runtime Orchestrator
(runtime_handle_incident)
     ↓
LLM Analysis (Azure OpenAI)
     ↓
Schema Validation
     ↓
Human-in-the-Loop Policy Evaluation
     ↓
Structured JSON Response
```

---

# Prerequisites

The following tools must be installed.

### Python

Recommended version:

```
Python 3.10+
```

Verify installation:

```
python --version
```

---

### Azure Functions Core Tools

Required to run the function locally.

Install:

```
npm install -g azure-functions-core-tools@4 --unsafe-perm true
```

Verify:

```
func --version
```

---

### Azure Account

You must have access to:

- Azure OpenAI
- Azure workspace resources (optional for future log queries)

---

# Environment Configuration

The system uses **environment variables for configuration**.

Configuration can be provided through:

```
.env
local.settings.json
```

---

## Example `.env` File

```
AZURE_OPENAI_ENDPOINT=https://your-openai-endpoint.openai.azure.com
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT=gpt-4o

RUN_MODE=dev
LLM_TEMPERATURE=0.2
MAX_TOKENS=1000
```

---

## Example `local.settings.json`

```
{
  "IsEncrypted": false,
  "Values": {
    "AZURE_OPENAI_ENDPOINT": "https://your-openai-endpoint.openai.azure.com",
    "AZURE_OPENAI_API_KEY": "your_api_key",
    "AZURE_OPENAI_API_VERSION": "2024-02-15-preview",
    "AZURE_OPENAI_DEPLOYMENT": "gpt-4o",
    "RUN_MODE": "dev"
  }
}
```

Do not commit real credentials to version control.

---

# Running the System Locally

Navigate to the project root directory.

Start the Azure Function runtime:

```
func start
```

Expected output:

```
Functions:

triage: [POST] http://localhost:7071/api/triage
```

The system is now ready to accept requests.

---

# Testing the Triage Endpoint

You can test the system using **curl**, **Postman**, or **VSCode REST client**.

---

## Example Curl Request

```
curl -X POST http://localhost:7071/api/triage \
  -H "Content-Type: application/json" \
  -d '{
        "input_text": "Database latency spike observed in production cluster"
      }'
```

---

## Expected Response

```
{
  "incident_summary": "...",
  "severity": "Sev1",
  "urgency": "High",
  "triage_outcome": "escalate",
  "primary_signals": [
    "database latency spike"
  ],
  "risks_or_unknowns": [
    "potential service degradation"
  ]
}
```

All responses must conform to the **incident schema model**.

---

# Debugging the System

If the system does not behave as expected, check the following.

---

## 1. Function Runtime Errors

If the function fails to start:

```
func start
```

Common causes:

- missing environment variables
- syntax errors
- dependency issues

Check console logs for stack traces.

---

## 2. LLM Connection Issues

Verify that:

```
AZURE_OPENAI_ENDPOINT
AZURE_OPENAI_API_KEY
AZURE_OPENAI_DEPLOYMENT
```

are correctly configured.

Test connectivity by adding temporary logging in:

```
infrastructure/llm_client.py
```

---

## 3. Schema Validation Failures

If the LLM response fails validation:

Check the following:

- prompt instructions
- JSON output format
- required schema fields

Schema models are located in:

```
domain/models.py
```

---

## 4. Unexpected Triage Output

Possible causes:

- prompt drift
- model behavior changes
- insufficient context

Solutions:

- adjust prompt instructions
- lower temperature
- improve evaluation coverage

---

# Running Evaluation Tests

Evaluation tests ensure that system behavior remains stable.

Navigate to the evaluation directory.

Run regression tests:

```
python eval/run_regression.py
```

Evaluation pipeline:

```
Golden Inputs
      ↓
Runtime Execution
      ↓
Schema Validation
      ↓
Policy Evaluation
      ↓
Assertions
```

Failures indicate behavioral drift.

---

# Telemetry and Observability

Telemetry schemas are located in:

```
telemetry_schema/
```

Telemetry may capture:

- model used
- token usage
- inference latency
- escalation decisions

Future improvements may include integration with:

- Azure Application Insights
- Azure Monitor

---

# Log Query System (Future Capability)

The system contains scaffolding for log enrichment.

Relevant modules:

```
infrastructure/log_query_executor.py
domain/query_renderer.py
domain/template_registry.py
```

These modules will allow the system to query **Azure Log Analytics** for additional incident context.

Log queries must follow strict safety rules.

---

# Deployment (Future Phase)

Planned deployment target:

```
Azure Functions
```

Typical deployment workflow:

```
Local Testing
     ↓
Evaluation Regression
     ↓
Deployment to Azure
     ↓
Monitoring and Telemetry
```

Deployment automation may later integrate with CI/CD pipelines.

---

# Operational Safety Principles

The Incident Triage System follows strict operational boundaries.

The system **only performs triage analysis**.

It does NOT:

- execute infrastructure changes
- run operational commands
- restart services
- modify deployments

Human operators remain responsible for operational decisions.

---

# Quick Start Summary

```
1. Configure environment variables
2. Start the function runtime

   func start

3. Send a test request

   POST http://localhost:7071/api/triage

4. Verify structured output

5. Run regression tests

   python eval/run_regression.py
```

---

# Troubleshooting Checklist

If the system fails to operate correctly:

- verify environment variables
- confirm Azure OpenAI connectivity
- inspect function runtime logs
- validate schema models
- run evaluation regression tests

These steps resolve most runtime issues.

---

# Operational Goal

The Incident Triage System aims to provide **structured incident intelligence** that helps engineering teams:

- understand incidents faster
- prioritize correctly
- escalate appropriately
- maintain consistent triage decisions

The system supports human operators but **does not replace operational judgment**.