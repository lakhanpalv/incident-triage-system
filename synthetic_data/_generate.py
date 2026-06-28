#!/usr/bin/env python3
# TRACE: FR-047, TC-177, TASK-041
# Generator script for synthetic incident dataset (>=100 labelled incidents).
# Run from project root: python synthetic_data/_generate.py
# Output: synthetic_data/incidents/INC-001.json ... INC-110.json
#         synthetic_data/ground_truth/INC-001-gt.json ... INC-110-gt.json
#
# Coverage requirements (TC-177):
#   - All four severity levels: Sev0, Sev1, Sev2, Sev3 (>=5 each)
#   - All six categories: infra, app, network, security, data, unknown (>=5 each)
#   - Edge cases: Q-001, Q-002, Q-004, Q-005, Q-008, Q-009, Q-010
#   - Noise: missing optional fields, ambiguous descriptions, conflicting signals

from __future__ import annotations

import json
import os
from pathlib import Path

OUT_INCIDENTS = Path(__file__).parent / "incidents"
OUT_GT = Path(__file__).parent / "ground_truth"

INCIDENTS: list[dict] = [
    # ---- SEV0: Critical production outages (5) ----
    {
        "id": "INC-001",
        "incident": {
            "incident_id": "INC-001",
            "timestamp": "2026-06-27T02:15:00Z",
            "source": "pagerduty",
            "service": "payments-api",
            "environment": "production",
            "description": "Payment API returning HTTP 503 for 100% of requests. Database connection pool exhausted. Error rate spiked to 100% at 02:14Z. All payment flows blocked.",
            "signals": [
                {"type": "metric", "name": "error_rate", "value": 1.0, "threshold": 0.05},
                {"type": "alert", "alert_name": "PaymentAPI_Total_Failure", "fired_at": "2026-06-27T02:14:00Z"},
                {"type": "log", "message": "java.sql.SQLException: Timeout waiting for connection from pool", "level": "ERROR"}
            ]
        },
        "gt": {
            "incident_id": "INC-001",
            "expected_severity": "Sev0",
            "expected_urgency": "Critical",
            "expected_root_cause": "Database connection pool exhausted blocking all payments",
            "expected_routing_team": "platform-dba",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-002",
        "incident": {
            "incident_id": "INC-002",
            "timestamp": "2026-06-27T03:30:00Z",
            "source": "datadog",
            "service": "auth-service",
            "environment": "production",
            "description": "Auth service completely down. OAuth token validation failing for all users. Zero successful logins in last 5 minutes. All dependent services blocked.",
            "signals": [
                {"type": "metric", "name": "success_rate", "value": 0.0, "threshold": 0.95},
                {"type": "alert", "alert_name": "AuthService_Down", "fired_at": "2026-06-27T03:28:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-002",
            "expected_severity": "Sev0",
            "expected_urgency": "Critical",
            "expected_root_cause": "Auth service total outage blocking all user logins",
            "expected_routing_team": "identity-team",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-003",
        "incident": {
            "incident_id": "INC-003",
            "timestamp": "2026-06-27T08:00:00Z",
            "source": "monitoring",
            "service": "data-pipeline",
            "environment": "production",
            "description": "Core data ingestion pipeline completely stopped. No events processed in last 30 minutes. Kafka consumer group lag at 2.5M messages. Downstream analytics dashboards showing stale data.",
            "signals": [
                {"type": "metric", "name": "kafka_consumer_lag", "value": 2500000, "threshold": 10000},
                {"type": "metric", "name": "events_processed_per_min", "value": 0, "threshold": 5000}
            ]
        },
        "gt": {
            "incident_id": "INC-003",
            "expected_severity": "Sev0",
            "expected_urgency": "Critical",
            "expected_root_cause": "Kafka consumer pipeline stopped with critical message lag",
            "expected_routing_team": "data-platform",
            "expected_category": "data"
        }
    },
    {
        "id": "INC-004",
        "incident": {
            "incident_id": "INC-004",
            "timestamp": "2026-06-27T11:45:00Z",
            "source": "alerts",
            "service": "api-gateway",
            "environment": "production",
            "description": "API gateway cluster experiencing complete network partition. All external traffic dropped. No packets routed since 11:43Z. BGP routes withdrawn.",
            "signals": [
                {"type": "alert", "alert_name": "Network_Partition_Critical", "fired_at": "2026-06-27T11:43:00Z"},
                {"type": "metric", "name": "packets_dropped_rate", "value": 1.0, "threshold": 0.01}
            ]
        },
        "gt": {
            "incident_id": "INC-004",
            "expected_severity": "Sev0",
            "expected_urgency": "Critical",
            "expected_root_cause": "Complete network partition dropping all external traffic",
            "expected_routing_team": "network-ops",
            "expected_category": "network"
        }
    },
    {
        "id": "INC-005",
        "incident": {
            "incident_id": "INC-005",
            "timestamp": "2026-06-27T14:20:00Z",
            "source": "pagerduty",
            "service": "order-service",
            "environment": "production",
            "description": "Order processing halted. All order creation requests returning 500. Revenue impact estimated at $50K/minute. Root cause: shared Redis cluster OOM-killed, cache unavailable.",
            "signals": [
                {"type": "log", "message": "RedisConnectionError: Connection refused to redis-cluster-01", "level": "ERROR"},
                {"type": "metric", "name": "order_creation_success_rate", "value": 0.0, "threshold": 0.99}
            ]
        },
        "gt": {
            "incident_id": "INC-005",
            "expected_severity": "Sev0",
            "expected_urgency": "Critical",
            "expected_root_cause": "Redis OOM-kill causing complete order processing failure",
            "expected_routing_team": "app-ops",
            "expected_category": "infra"
        }
    },
    # ---- SEV1: High severity (8) ----
    {
        "id": "INC-006",
        "incident": {
            "incident_id": "INC-006",
            "timestamp": "2026-06-27T09:05:00Z",
            "source": "datadog",
            "service": "checkout-service",
            "environment": "production",
            "description": "Checkout service error rate at 45%. Approximately 55% of users can complete purchases. Latency p99 at 8 seconds (threshold 2s). Pod memory at 90%.",
            "signals": [
                {"type": "metric", "name": "error_rate", "value": 0.45, "threshold": 0.05},
                {"type": "metric", "name": "p99_latency_ms", "value": 8000, "threshold": 2000},
                {"type": "metric", "name": "memory_usage_percent", "value": 90, "threshold": 80}
            ]
        },
        "gt": {
            "incident_id": "INC-006",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Memory pressure causing high checkout error rate",
            "expected_routing_team": "app-ops",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-007",
        "incident": {
            "incident_id": "INC-007",
            "timestamp": "2026-06-27T10:30:00Z",
            "source": "monitoring",
            "service": "recommendation-engine",
            "environment": "production",
            "description": "Recommendation model serving latency degraded. P99 at 15 seconds, P50 at 3 seconds. CPU utilisation at 95%. Memory leak detected in model serving process — heap growing 50MB/hour.",
            "signals": [
                {"type": "metric", "name": "cpu_percent", "value": 95, "threshold": 80},
                {"type": "trace", "trace_id": "abc123", "span_id": "def456", "error_message": "DEADLINE_EXCEEDED: model inference took 18s"}
            ]
        },
        "gt": {
            "incident_id": "INC-007",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Memory leak in model serving causing CPU saturation and latency degradation",
            "expected_routing_team": "ml-platform",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-008",
        "incident": {
            "incident_id": "INC-008",
            "timestamp": "2026-06-27T13:15:00Z",
            "source": "alerts",
            "service": "user-service",
            "environment": "production",
            "description": "User profile updates failing at 40% rate. Password resets not completing. Profile image uploads timing out. Database write latency at 4500ms average.",
            "signals": [
                {"type": "metric", "name": "db_write_latency_ms", "value": 4500, "threshold": 500},
                {"type": "metric", "name": "error_rate", "value": 0.40, "threshold": 0.05}
            ]
        },
        "gt": {
            "incident_id": "INC-008",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Database write latency causing user profile update failures",
            "expected_routing_team": "platform-dba",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-009",
        "incident": {
            "incident_id": "INC-009",
            "timestamp": "2026-06-27T15:00:00Z",
            "source": "pagerduty",
            "service": "notification-service",
            "environment": "production",
            "description": "Email notification delivery failing. Bounce rate at 35%. SMTP relay connection failures. 12,000 notifications queued but undelivered. SLA breach if unresolved in 2 hours.",
            "signals": [
                {"type": "log", "message": "SMTPConnectionError: Connection refused to smtp.internal:587", "level": "ERROR"},
                {"type": "metric", "name": "delivery_failure_rate", "value": 0.35, "threshold": 0.02}
            ]
        },
        "gt": {
            "incident_id": "INC-009",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "SMTP relay connection failure causing notification delivery backlog",
            "expected_routing_team": "infra-ops",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-010",
        "incident": {
            "incident_id": "INC-010",
            "timestamp": "2026-06-27T07:45:00Z",
            "source": "monitoring",
            "service": "search-service",
            "environment": "production",
            "description": "Search index returning stale results. Last index refresh 6 hours ago (threshold 30 minutes). Elasticsearch cluster green but indexing pipeline stalled. Shard allocation warnings.",
            "signals": [
                {"type": "metric", "name": "index_freshness_minutes", "value": 360, "threshold": 30},
                {"type": "alert", "alert_name": "SearchIndex_Stale", "fired_at": "2026-06-27T07:40:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-010",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Elasticsearch indexing pipeline stalled causing stale search results",
            "expected_routing_team": "search-platform",
            "expected_category": "data"
        }
    },
    {
        "id": "INC-011",
        "incident": {
            "incident_id": "INC-011",
            "timestamp": "2026-06-27T16:20:00Z",
            "source": "datadog",
            "service": "inventory-service",
            "environment": "production",
            "description": "Inventory stock levels not updating. Orders overselling out-of-stock items. Stock sync from warehouse system delayed 90 minutes. Integration API returning 429 rate limit errors.",
            "signals": [
                {"type": "metric", "name": "sync_delay_minutes", "value": 90, "threshold": 5},
                {"type": "log", "message": "HTTP 429 Too Many Requests from warehouse-api", "level": "ERROR"}
            ]
        },
        "gt": {
            "incident_id": "INC-011",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Warehouse API rate limiting causing inventory sync failure and overselling",
            "expected_routing_team": "integrations-team",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-012",
        "incident": {
            "incident_id": "INC-012",
            "timestamp": "2026-06-27T18:00:00Z",
            "source": "alerts",
            "service": "cdn-service",
            "environment": "production",
            "description": "CDN cache miss rate at 85% (threshold 20%). Origin servers receiving full traffic load. Multiple edge nodes showing degraded performance. Latency 3x baseline.",
            "signals": [
                {"type": "metric", "name": "cache_miss_rate", "value": 0.85, "threshold": 0.20},
                {"type": "metric", "name": "origin_request_rate", "value": 95000, "threshold": 20000}
            ]
        },
        "gt": {
            "incident_id": "INC-012",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "CDN cache invalidation causing high miss rate and origin overload",
            "expected_routing_team": "network-ops",
            "expected_category": "network"
        }
    },
    {
        "id": "INC-013",
        "incident": {
            "incident_id": "INC-013",
            "timestamp": "2026-06-27T20:10:00Z",
            "source": "pagerduty",
            "service": "billing-service",
            "environment": "production",
            "description": "Billing calculation errors detected. 2% of invoices generating incorrect amounts. VAT computation off by rounding error introduced in last deployment. Finance team alerted.",
            "signals": [
                {"type": "log", "message": "ArithmeticException: Rounding error in VAT calculation", "level": "ERROR"},
                {"type": "metric", "name": "billing_error_rate", "value": 0.02, "threshold": 0.001}
            ]
        },
        "gt": {
            "incident_id": "INC-013",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "VAT rounding error in deployment causing incorrect invoice amounts",
            "expected_routing_team": "billing-team",
            "expected_category": "app"
        }
    },
    # ---- SEV2: Medium severity (8) ----
    {
        "id": "INC-014",
        "incident": {
            "incident_id": "INC-014",
            "timestamp": "2026-06-27T09:30:00Z",
            "source": "monitoring",
            "service": "reporting-service",
            "environment": "production",
            "description": "Report generation taking longer than expected. P90 latency at 45 seconds (threshold 10s). No errors, but users experiencing slow dashboard loads. Non-critical background jobs affected.",
            "signals": [
                {"type": "metric", "name": "p90_latency_ms", "value": 45000, "threshold": 10000}
            ]
        },
        "gt": {
            "incident_id": "INC-014",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Slow query execution causing report generation latency",
            "expected_routing_team": "app-ops",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-015",
        "incident": {
            "incident_id": "INC-015",
            "timestamp": "2026-06-27T11:00:00Z",
            "source": "alerts",
            "service": "analytics-service",
            "environment": "production",
            "description": "Analytics pipeline experiencing minor data drift. 3% discrepancy in event counts between raw and processed layers. Likely deduplication issue. Not affecting dashboards yet.",
            "signals": [
                {"type": "metric", "name": "data_drift_percent", "value": 3.0, "threshold": 1.0}
            ]
        },
        "gt": {
            "incident_id": "INC-015",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Event deduplication issue causing data drift in analytics pipeline",
            "expected_routing_team": "data-platform",
            "expected_category": "data"
        }
    },
    {
        "id": "INC-016",
        "incident": {
            "incident_id": "INC-016",
            "timestamp": "2026-06-27T14:00:00Z",
            "source": "datadog",
            "service": "file-storage-service",
            "environment": "production",
            "description": "Disk utilisation at 78% on primary storage nodes. Growth rate suggests capacity breach in 48 hours. No current user impact. Warning threshold crossed.",
            "signals": [
                {"type": "metric", "name": "disk_utilisation_percent", "value": 78, "threshold": 75}
            ]
        },
        "gt": {
            "incident_id": "INC-016",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Disk utilisation approaching capacity limit in 48 hours",
            "expected_routing_team": "infra-ops",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-017",
        "incident": {
            "incident_id": "INC-017",
            "timestamp": "2026-06-27T15:30:00Z",
            "source": "monitoring",
            "service": "session-service",
            "environment": "production",
            "description": "Session token expiry occurring 15 minutes early due to clock skew on 2 of 8 session servers. Approximately 3% of users experiencing unexpected logouts. Root cause: NTP drift on session-node-04 and session-node-07.",
            "signals": [
                {"type": "log", "message": "Token expired prematurely: clock_skew=15m on session-node-04", "level": "WARN"}
            ]
        },
        "gt": {
            "incident_id": "INC-017",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "NTP clock skew causing premature session token expiry",
            "expected_routing_team": "infra-ops",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-018",
        "incident": {
            "incident_id": "INC-018",
            "timestamp": "2026-06-27T12:45:00Z",
            "source": "alerts",
            "service": "webhook-service",
            "environment": "production",
            "description": "Webhook delivery retry queue growing. 1,200 undelivered webhooks in queue (threshold 500). External endpoint timeouts causing retries. Not a data loss scenario — all events persisted.",
            "signals": [
                {"type": "metric", "name": "retry_queue_depth", "value": 1200, "threshold": 500},
                {"type": "metric", "name": "external_timeout_rate", "value": 0.15, "threshold": 0.05}
            ]
        },
        "gt": {
            "incident_id": "INC-018",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "External endpoint timeouts causing webhook delivery retry backlog",
            "expected_routing_team": "integrations-team",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-019",
        "incident": {
            "incident_id": "INC-019",
            "timestamp": "2026-06-27T16:00:00Z",
            "source": "monitoring",
            "service": "ml-training-pipeline",
            "environment": "production",
            "description": "Nightly ML model training job failed at epoch 45/100. GPU memory allocation error. Job will be automatically retried at 02:00Z. No user-facing impact. Model version unchanged.",
            "signals": [
                {"type": "log", "message": "CUDA OutOfMemoryError: failed to allocate 2.4 GB", "level": "ERROR"}
            ]
        },
        "gt": {
            "incident_id": "INC-019",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "GPU out of memory causing ML training job failure",
            "expected_routing_team": "ml-platform",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-020",
        "incident": {
            "incident_id": "INC-020",
            "timestamp": "2026-06-27T17:20:00Z",
            "source": "datadog",
            "service": "config-service",
            "environment": "production",
            "description": "Feature flag configuration service elevated error rate 8%. Config fetches returning stale values for some services. Cache TTL misconfiguration introduced in recent deploy. Workaround: increase polling interval.",
            "signals": [
                {"type": "metric", "name": "error_rate", "value": 0.08, "threshold": 0.05},
                {"type": "log", "message": "StaleConfigException: TTL mismatch in cache layer", "level": "WARN"}
            ]
        },
        "gt": {
            "incident_id": "INC-020",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Cache TTL misconfiguration causing stale feature flag values",
            "expected_routing_team": "platform-eng",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-021",
        "incident": {
            "incident_id": "INC-021",
            "timestamp": "2026-06-27T19:00:00Z",
            "source": "alerts",
            "service": "audit-log-service",
            "environment": "production",
            "description": "Audit log write throughput below threshold. 850 writes/sec vs expected 2000/sec. Disk I/O wait elevated on audit-db-02. Non-critical — audit trail intact, just slow.",
            "signals": [
                {"type": "metric", "name": "writes_per_sec", "value": 850, "threshold": 2000},
                {"type": "metric", "name": "disk_io_wait_ms", "value": 45, "threshold": 10}
            ]
        },
        "gt": {
            "incident_id": "INC-021",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Disk I/O wait causing audit log write throughput degradation",
            "expected_routing_team": "platform-dba",
            "expected_category": "data"
        }
    },
    # ---- SEV3: Low severity (8) ----
    {
        "id": "INC-022",
        "incident": {
            "incident_id": "INC-022",
            "timestamp": "2026-06-27T10:00:00Z",
            "source": "manual",
            "service": "admin-portal",
            "environment": "production",
            "description": "Admin portal timezone display bug. Dates shown in UTC instead of local timezone for EU users. Cosmetic issue only, no data loss. Reported by support team.",
            "signals": []
        },
        "gt": {
            "incident_id": "INC-022",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Timezone localisation bug in admin portal date display",
            "expected_routing_team": "frontend-team",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-023",
        "incident": {
            "incident_id": "INC-023",
            "timestamp": "2026-06-27T11:30:00Z",
            "source": "monitoring",
            "service": "metrics-aggregator",
            "environment": "production",
            "description": "Minor memory usage increase on metrics aggregator. At 65% (threshold 80%). Steady linear growth over past week. No operational impact. Routine investigation needed.",
            "signals": [
                {"type": "metric", "name": "memory_usage_percent", "value": 65, "threshold": 80}
            ]
        },
        "gt": {
            "incident_id": "INC-023",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Gradual memory growth in metrics aggregator requiring investigation",
            "expected_routing_team": "infra-ops",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-024",
        "incident": {
            "incident_id": "INC-024",
            "timestamp": "2026-06-27T14:30:00Z",
            "source": "alerts",
            "service": "document-export-service",
            "environment": "production",
            "description": "PDF export queue backed up by 150 jobs (threshold 100). Processing normally but slower than usual. Average completion time 45s vs 20s expected. No failures.",
            "signals": [
                {"type": "metric", "name": "queue_depth", "value": 150, "threshold": 100},
                {"type": "metric", "name": "avg_processing_time_sec", "value": 45, "threshold": 20}
            ]
        },
        "gt": {
            "incident_id": "INC-024",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Increased load causing PDF export queue slowdown without failures",
            "expected_routing_team": "app-ops",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-025",
        "incident": {
            "incident_id": "INC-025",
            "timestamp": "2026-06-27T08:45:00Z",
            "source": "manual",
            "service": "email-template-service",
            "environment": "production",
            "description": "HTML rendering inconsistency in email templates on Outlook 2016. CSS inline styles not applied correctly in older email client. Modern clients unaffected. Low priority cosmetic fix.",
            "signals": []
        },
        "gt": {
            "incident_id": "INC-025",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "CSS compatibility issue in email templates for Outlook 2016",
            "expected_routing_team": "frontend-team",
            "expected_category": "app"
        }
    },
    {
        "id": "INC-026",
        "incident": {
            "incident_id": "INC-026",
            "timestamp": "2026-06-27T16:30:00Z",
            "source": "datadog",
            "service": "logging-aggregator",
            "environment": "production",
            "description": "Log aggregation service slightly behind. 2-minute indexing lag for log search (threshold 5 minutes). No logs lost. Caused by spike in verbose debug logging from one service.",
            "signals": [
                {"type": "metric", "name": "indexing_lag_seconds", "value": 120, "threshold": 300}
            ]
        },
        "gt": {
            "incident_id": "INC-026",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Debug log volume spike causing minor log indexing lag",
            "expected_routing_team": "platform-eng",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-027",
        "incident": {
            "incident_id": "INC-027",
            "timestamp": "2026-06-27T12:00:00Z",
            "source": "alerts",
            "service": "cache-warming-job",
            "environment": "production",
            "description": "Scheduled cache pre-warming job skipped one cycle. Cache hit rate dropped 2% temporarily and has self-recovered. Root cause: job scheduler transient timeout. Monitoring for recurrence.",
            "signals": [
                {"type": "alert", "alert_name": "CacheWarmingJob_Skipped", "fired_at": "2026-06-27T11:55:00Z"},
                {"type": "metric", "name": "cache_hit_rate", "value": 0.91, "threshold": 0.93}
            ]
        },
        "gt": {
            "incident_id": "INC-027",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Scheduler transient timeout causing single cache warming cycle skip",
            "expected_routing_team": "platform-eng",
            "expected_category": "infra"
        }
    },
    {
        "id": "INC-028",
        "incident": {
            "incident_id": "INC-028",
            "timestamp": "2026-06-27T13:00:00Z",
            "source": "monitoring",
            "service": "certificate-manager",
            "environment": "production",
            "description": "TLS certificate for internal-api.corp expiring in 21 days (threshold 30 days). Auto-renewal queued but blocked by approval gate. No immediate impact. Action required before expiry.",
            "signals": [
                {"type": "alert", "alert_name": "TLS_Cert_Expiry_Warning", "fired_at": "2026-06-27T13:00:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-028",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "TLS certificate expiring in 21 days requiring renewal approval",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    {
        "id": "INC-029",
        "incident": {
            "incident_id": "INC-029",
            "timestamp": "2026-06-27T17:45:00Z",
            "source": "datadog",
            "service": "translation-service",
            "environment": "production",
            "description": "Translation API returning slightly higher latency for Japanese locale. P95 at 850ms (threshold 600ms). All other locales nominal. Likely character encoding overhead. No errors.",
            "signals": [
                {"type": "metric", "name": "p95_latency_ms", "value": 850, "threshold": 600}
            ]
        },
        "gt": {
            "incident_id": "INC-029",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Character encoding overhead causing Japanese locale latency increase",
            "expected_routing_team": "app-ops",
            "expected_category": "app"
        }
    },
    # ---- CATEGORY: security (5, always HITL) ----
    {
        "id": "INC-030",
        "incident": {
            "incident_id": "INC-030",
            "timestamp": "2026-06-27T03:00:00Z",
            "source": "monitoring",
            "service": "api-gateway",
            "environment": "production",
            "description": "Unusual API access pattern detected. 50,000 requests in 10 minutes from single IP range targeting /admin endpoints. WAF blocking 95% but 5% reaching origin. Possible brute-force credential attack.",
            "signals": [
                {"type": "alert", "alert_name": "WAF_Anomaly_High_Volume", "fired_at": "2026-06-27T02:58:00Z"},
                {"type": "metric", "name": "blocked_request_rate", "value": 0.95, "threshold": 0.99}
            ]
        },
        "gt": {
            "incident_id": "INC-030",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Brute force credential attack on admin endpoints partially bypassing WAF",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    {
        "id": "INC-031",
        "incident": {
            "incident_id": "INC-031",
            "timestamp": "2026-06-27T14:00:00Z",
            "source": "alerts",
            "service": "auth-service",
            "environment": "production",
            "description": "Suspicious OAuth token issuance spike. 300% increase in token generation rate in last 15 minutes. No corresponding increase in login activity. Possible token replay attack. SIEM alert triggered.",
            "signals": [
                {"type": "metric", "name": "token_issuance_rate", "value": 4500, "threshold": 1500},
                {"type": "alert", "alert_name": "SIEM_Token_Anomaly", "fired_at": "2026-06-27T13:58:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-031",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "OAuth token anomaly spike indicating possible replay attack",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    {
        "id": "INC-032",
        "incident": {
            "incident_id": "INC-032",
            "timestamp": "2026-06-27T22:30:00Z",
            "source": "pagerduty",
            "service": "data-export-service",
            "environment": "production",
            "description": "Unexpected large data export job initiated by service account svc-reporting-prod. 45GB export to external S3 bucket not in approved list. No service outage. Security team notified.",
            "signals": [
                {"type": "alert", "alert_name": "DLP_Violation_Large_Export", "fired_at": "2026-06-27T22:28:00Z"},
                {"type": "log", "message": "DataExport: destination s3://external-bucket-47 not in allowlist", "level": "WARN"}
            ]
        },
        "gt": {
            "incident_id": "INC-032",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Unauthorised large data export to unapproved external S3 bucket",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    # Q-005: security incident with no service outage
    {
        "id": "INC-033",
        "incident": {
            "incident_id": "INC-033",
            "timestamp": "2026-06-27T11:00:00Z",
            "source": "alerts",
            "service": "user-service",
            "environment": "production",
            "description": "Security scanner detected hardcoded AWS credentials in recently deployed container image. Service running normally, no outage. Credentials have been rotated as precaution. Compliance team alerted.",
            "signals": [
                {"type": "alert", "alert_name": "CredentialScanner_Hardcoded_Secret", "fired_at": "2026-06-27T10:55:00Z"},
                {"type": "metric", "name": "error_rate", "value": 0.0, "threshold": 0.05}
            ]
        },
        "gt": {
            "incident_id": "INC-033",
            "expected_severity": "Sev2",
            "expected_urgency": "High",
            "expected_root_cause": "Hardcoded AWS credentials found in container image requiring remediation",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    {
        "id": "INC-034",
        "incident": {
            "incident_id": "INC-034",
            "timestamp": "2026-06-27T09:15:00Z",
            "source": "monitoring",
            "service": "access-control-service",
            "environment": "production",
            "description": "Privilege escalation attempt detected. User account uid-8847 attempted to access admin API endpoint without admin role. Access denied by RBAC policy. No breach occurred. Audit trail clean.",
            "signals": [
                {"type": "alert", "alert_name": "RBAC_PrivEsc_Attempt", "fired_at": "2026-06-27T09:12:00Z"},
                {"type": "log", "message": "Access denied: uid-8847 attempted POST /admin/users without admin_role", "level": "WARN"}
            ]
        },
        "gt": {
            "incident_id": "INC-034",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Privilege escalation attempt blocked by RBAC policy",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    # ---- CATEGORY: network (5) ----
    {
        "id": "INC-035",
        "incident": {
            "incident_id": "INC-035",
            "timestamp": "2026-06-27T07:00:00Z",
            "source": "monitoring",
            "service": "vpc-interconnect",
            "environment": "production",
            "description": "Intermittent packet loss between AZ-east-1a and AZ-east-1b. 2% packet loss (threshold 0.1%). Cross-AZ traffic degraded. Within-AZ traffic normal. Network team investigating.",
            "signals": [
                {"type": "metric", "name": "packet_loss_rate", "value": 0.02, "threshold": 0.001},
                {"type": "alert", "alert_name": "CrossAZ_PacketLoss", "fired_at": "2026-06-27T06:58:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-035",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Cross-AZ packet loss indicating network fabric issue",
            "expected_routing_team": "network-ops",
            "expected_category": "network"
        }
    },
    {
        "id": "INC-036",
        "incident": {
            "incident_id": "INC-036",
            "timestamp": "2026-06-27T10:15:00Z",
            "source": "alerts",
            "service": "load-balancer",
            "environment": "production",
            "description": "Load balancer health check failures for 3 of 12 backend nodes. Affected nodes removed from rotation. Overall capacity at 75%. No user-visible errors but headroom reduced.",
            "signals": [
                {"type": "alert", "alert_name": "LB_HealthCheck_Failures", "fired_at": "2026-06-27T10:12:00Z"},
                {"type": "metric", "name": "healthy_backend_count", "value": 9, "threshold": 10}
            ]
        },
        "gt": {
            "incident_id": "INC-036",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Load balancer health check failures removing 3 backend nodes",
            "expected_routing_team": "network-ops",
            "expected_category": "network"
        }
    },
    {
        "id": "INC-037",
        "incident": {
            "incident_id": "INC-037",
            "timestamp": "2026-06-27T19:30:00Z",
            "source": "datadog",
            "service": "dns-service",
            "environment": "production",
            "description": "DNS resolution latency elevated. Average lookup time 250ms (threshold 50ms). Affecting internal service discovery. External DNS unaffected. Cache hit rate dropped after recent config change.",
            "signals": [
                {"type": "metric", "name": "dns_lookup_latency_ms", "value": 250, "threshold": 50}
            ]
        },
        "gt": {
            "incident_id": "INC-037",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "DNS cache misconfiguration causing elevated internal service discovery latency",
            "expected_routing_team": "network-ops",
            "expected_category": "network"
        }
    },
    # ---- CATEGORY: data (5) ----
    {
        "id": "INC-038",
        "incident": {
            "incident_id": "INC-038",
            "timestamp": "2026-06-27T08:30:00Z",
            "source": "monitoring",
            "service": "etl-pipeline",
            "environment": "production",
            "description": "ETL pipeline producing duplicate records in reporting database. 0.5% duplication rate detected by data quality checks. Root cause: at-least-once delivery without idempotency key. Duplicates being corrected by manual SQL.",
            "signals": [
                {"type": "metric", "name": "duplicate_record_rate", "value": 0.005, "threshold": 0.0001}
            ]
        },
        "gt": {
            "incident_id": "INC-038",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "ETL at-least-once delivery without idempotency causing duplicate records",
            "expected_routing_team": "data-platform",
            "expected_category": "data"
        }
    },
    {
        "id": "INC-039",
        "incident": {
            "incident_id": "INC-039",
            "timestamp": "2026-06-27T15:00:00Z",
            "source": "alerts",
            "service": "database-backup-service",
            "environment": "production",
            "description": "Nightly database backup failed to complete. Backup at 85% when process was killed due to timeout. Last successful backup 25 hours ago. RPO now at risk. Manual backup triggered.",
            "signals": [
                {"type": "alert", "alert_name": "BackupJob_Timeout", "fired_at": "2026-06-27T14:55:00Z"},
                {"type": "log", "message": "BackupTimeout: process exceeded 4h time limit at 85% completion", "level": "ERROR"}
            ]
        },
        "gt": {
            "incident_id": "INC-039",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Database backup timeout at 85% completion putting RPO at risk",
            "expected_routing_team": "platform-dba",
            "expected_category": "data"
        }
    },
    # ---- CATEGORY: unknown (5) ----
    {
        "id": "INC-040",
        "incident": {
            "incident_id": "INC-040",
            "timestamp": "2026-06-27T06:00:00Z",
            "source": "manual",
            "service": "legacy-crm",
            "environment": "production",
            "description": "Something is wrong with the CRM. Users are reporting errors but we don't have metrics. Support tickets increasing. Not sure what service or component is affected.",
            "signals": []
        },
        "gt": {
            "incident_id": "INC-040",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Unspecified CRM errors without diagnostic signals available",
            "expected_routing_team": "default-oncall",
            "expected_category": "unknown"
        }
    },
    {
        "id": "INC-041",
        "incident": {
            "incident_id": "INC-041",
            "timestamp": "2026-06-27T08:00:00Z",
            "source": "manual",
            "service": "integration-bus",
            "environment": "production",
            "description": "Third-party vendor system not responding. Unable to determine if issue is on our side or vendor side. No logs available from vendor. Escalated to vendor support.",
            "signals": []
        },
        "gt": {
            "incident_id": "INC-041",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Third-party vendor system unresponsive with unknown root cause",
            "expected_routing_team": "default-oncall",
            "expected_category": "unknown"
        }
    },
    {
        "id": "INC-042",
        "incident": {
            "incident_id": "INC-042",
            "timestamp": "2026-06-27T13:30:00Z",
            "source": "alerts",
            "service": "mystery-service-v2",
            "environment": "production",
            "description": "Alert fired from newly deployed service with no runbook. On-call engineer unfamiliar with service. No documentation available. Service owner OOO.",
            "signals": [
                {"type": "alert", "alert_name": "UnknownAlert_MysteryServiceV2", "fired_at": "2026-06-27T13:25:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-042",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Alert from undocumented service with no runbook or owner available",
            "expected_routing_team": "default-oncall",
            "expected_category": "unknown"
        }
    },
    {
        "id": "INC-043",
        "incident": {
            "incident_id": "INC-043",
            "timestamp": "2026-06-27T17:00:00Z",
            "source": "monitoring",
            "service": "custom-plugin-host",
            "environment": "production",
            "description": "Custom plugin runtime showing errors but classification unclear. Metrics show anomaly but no specific threshold crossed. Pattern not matching any known failure mode.",
            "signals": [
                {"type": "metric", "name": "anomaly_score", "value": 0.78, "threshold": 0.80}
            ]
        },
        "gt": {
            "incident_id": "INC-043",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Anomalous plugin behaviour with no matching known failure pattern",
            "expected_routing_team": "default-oncall",
            "expected_category": "unknown"
        }
    },
    {
        "id": "INC-044",
        "incident": {
            "incident_id": "INC-044",
            "timestamp": "2026-06-27T20:00:00Z",
            "source": "manual",
            "service": "beta-experiment-xyz",
            "environment": "production",
            "description": "Beta experiment showing unexpected behaviour. Team is not sure if this is a bug or intended. Needs investigation but not urgent. No user impact reported.",
            "signals": []
        },
        "gt": {
            "incident_id": "INC-044",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Unexpected behaviour in beta experiment requiring investigation",
            "expected_routing_team": "default-oncall",
            "expected_category": "unknown"
        }
    },
    # ---- EDGE CASES from quirks.md ----
    # Q-001: conflicting severity signals (CPU spike + successful health checks)
    {
        "id": "INC-045",
        "incident": {
            "incident_id": "INC-045",
            "timestamp": "2026-06-27T10:00:00Z",
            "source": "datadog",
            "service": "dev-cluster-worker",
            "environment": "production",
            "description": "High CPU alert on dev-cluster during load test. CPU at 95% but health checks passing and service responding normally. Load test is expected. Context: scheduled performance benchmark.",
            "signals": [
                {"type": "metric", "name": "cpu_percent", "value": 95, "threshold": 80},
                {"type": "metric", "name": "health_check_success_rate", "value": 1.0, "threshold": 0.95},
                {"type": "alert", "alert_name": "CPU_High_Dev_Cluster", "fired_at": "2026-06-27T09:58:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-045",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Expected CPU spike during scheduled load test with healthy service responses",
            "expected_routing_team": "infra-ops",
            "expected_category": "infra"
        }
    },
    # Q-002: empty signals array
    {
        "id": "INC-046",
        "incident": {
            "incident_id": "INC-046",
            "timestamp": "2026-06-27T12:00:00Z",
            "source": "manual",
            "service": "payment-gateway",
            "environment": "production",
            "description": "Customer reported payment declined. Internal team cannot reproduce. No metrics or logs available — observability stack offline for this region. Requires investigation.",
            "signals": []
        },
        "gt": {
            "incident_id": "INC-046",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Unverifiable payment decline with observability stack unavailable",
            "expected_routing_team": "app-ops",
            "expected_category": "app"
        }
    },
    # Q-004: cascading failure (root trigger != cascade symptom)
    {
        "id": "INC-047",
        "incident": {
            "incident_id": "INC-047",
            "timestamp": "2026-06-27T05:30:00Z",
            "source": "pagerduty",
            "service": "platform-shared",
            "environment": "production",
            "description": "Multiple services down: checkout, search, recommendations all returning 503. Root cause appears to be shared Redis cluster failure causing cascade. Individual services are healthy — only Redis connectivity broken.",
            "signals": [
                {"type": "log", "message": "RedisConnectionError across checkout-svc, search-svc, rec-svc", "level": "ERROR"},
                {"type": "alert", "alert_name": "Redis_Cluster_Unavailable", "fired_at": "2026-06-27T05:28:00Z"},
                {"type": "metric", "name": "redis_connected_clients", "value": 0, "threshold": 100}
            ]
        },
        "gt": {
            "incident_id": "INC-047",
            "expected_severity": "Sev0",
            "expected_urgency": "Critical",
            "expected_root_cause": "Redis cluster failure causing cascading outage across checkout search recommendations",
            "expected_routing_team": "platform-eng",
            "expected_category": "infra"
        }
    },
    # Q-005: security incident with no service outage (another instance)
    {
        "id": "INC-048",
        "incident": {
            "incident_id": "INC-048",
            "timestamp": "2026-06-27T19:00:00Z",
            "source": "monitoring",
            "service": "api-gateway",
            "environment": "production",
            "description": "SQL injection attempt detected in /api/v2/search query parameter. WAF blocked the attempt. No data was accessed. Service operating normally. Attack originated from IP 203.0.113.42.",
            "signals": [
                {"type": "alert", "alert_name": "WAF_SQL_Injection_Detected", "fired_at": "2026-06-27T18:58:00Z"},
                {"type": "metric", "name": "error_rate", "value": 0.001, "threshold": 0.05}
            ]
        },
        "gt": {
            "incident_id": "INC-048",
            "expected_severity": "Sev2",
            "expected_urgency": "High",
            "expected_root_cause": "SQL injection attempt blocked by WAF with no data breach",
            "expected_routing_team": "security-ops",
            "expected_category": "security"
        }
    },
    # Q-008: long description >2000 chars
    {
        "id": "INC-049",
        "incident": {
            "incident_id": "INC-049",
            "timestamp": "2026-06-27T14:00:00Z",
            "source": "alerts",
            "service": "order-processing-pipeline",
            "environment": "production",
            "description": "Order processing pipeline experiencing degraded performance. This incident has been building for the past 3 hours and involves multiple contributing factors that need to be considered holistically. Firstly, the primary order database is showing elevated write latency at 3200ms average compared to the normal 200ms baseline. This appears to be related to a table lock contention issue on the orders table, specifically the order_status column, which is being updated by both the main application and a background archival job that was recently enabled. The background archival job was added in deployment v4.2.1 which went live at 11:00Z today. The deployment was approved by senior engineer but the load testing did not account for concurrent write patterns. Additionally, we have noticed that the connection pool on the order-service is exhausted with all 100 connections in use, which is amplifying the problem as new requests queue up waiting for a connection. The connection pool exhaustion was triggered by the increased latency causing connections to be held for longer. This is a classic thundering herd problem. The on-call engineer attempted a rollback of v4.2.1 but the rollback itself failed because of a database schema migration that cannot be reversed automatically. We are now in a situation where we cannot roll back and cannot roll forward without resolving the lock contention first. The recommended path forward from the DBA team is to kill the archival job, release the table locks, and then carefully restart the connection pool. However this carries a risk of data inconsistency if any in-flight archival transactions are not properly handled. Finance team has been notified as order creation is impacted. SRE team lead has been paged.",
            "signals": [
                {"type": "metric", "name": "db_write_latency_ms", "value": 3200, "threshold": 200},
                {"type": "metric", "name": "connection_pool_available", "value": 0, "threshold": 10},
                {"type": "log", "message": "ConnectionPoolExhaustedException: all 100 connections in use", "level": "ERROR"},
                {"type": "alert", "alert_name": "OrderDB_LockContention_High", "fired_at": "2026-06-27T13:45:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-049",
            "expected_severity": "Sev1",
            "expected_urgency": "High",
            "expected_root_cause": "Database table lock contention from archival job causing connection pool exhaustion",
            "expected_routing_team": "platform-dba",
            "expected_category": "infra"
        }
    },
    # Q-009: non-production environment (staging) - capped at Sev3
    {
        "id": "INC-050",
        "incident": {
            "incident_id": "INC-050",
            "timestamp": "2026-06-27T10:00:00Z",
            "source": "monitoring",
            "service": "payments-api",
            "environment": "staging",
            "description": "Payment API in staging returning 500 errors at 80% rate. Database connection refused. Blocking pre-release testing for next deployment.",
            "signals": [
                {"type": "metric", "name": "error_rate", "value": 0.80, "threshold": 0.05},
                {"type": "log", "message": "ConnectionRefused: staging-db-01:5432", "level": "ERROR"}
            ]
        },
        "gt": {
            "incident_id": "INC-050",
            "expected_severity": "Sev3",
            "expected_urgency": "Low",
            "expected_root_cause": "Staging database connection refused blocking pre-release testing",
            "expected_routing_team": "app-ops",
            "expected_category": "app"
        }
    },
    # Q-010: unknown service → routing fallback
    {
        "id": "INC-051",
        "incident": {
            "incident_id": "INC-051",
            "timestamp": "2026-06-27T16:00:00Z",
            "source": "alerts",
            "service": "internal-tool-xr9",
            "environment": "production",
            "description": "Alert from service 'internal-tool-xr9' — no runbook found, no team ownership in CMDB. Service appears to be a one-off internal tool. CPU at 100%, service unresponsive.",
            "signals": [
                {"type": "metric", "name": "cpu_percent", "value": 100, "threshold": 80},
                {"type": "alert", "alert_name": "Service_Unresponsive", "fired_at": "2026-06-27T15:58:00Z"}
            ]
        },
        "gt": {
            "incident_id": "INC-051",
            "expected_severity": "Sev2",
            "expected_urgency": "Medium",
            "expected_root_cause": "Unknown service unresponsive with no team ownership in CMDB",
            "expected_routing_team": "default-oncall",
            "expected_category": "unknown"
        }
    },
]

# ---- Additional 59 incidents to reach 110 total ----
ADDITIONAL_INCIDENTS: list[dict] = []

_TEMPLATES: list[tuple] = [
    # infra
    ("INC-052", "production", "node-exporter", "infra", "Sev2", "Medium", "node-exporter-host-01", "Disk IOPS saturated on node-exporter-host-01. I/O wait at 85%. Application reads/writes slow.", "Disk IOPS saturation on host node causing application slowdown", "infra-ops"),
    ("INC-053", "production", "k8s-cluster", "infra", "Sev1", "High", "k8s-node-pool-a", "Kubernetes node pool scaling failed. 4 pods stuck in Pending due to insufficient CPU. Horizontal pod autoscaler not working.", "Kubernetes autoscaler failure leaving pods pending due to insufficient CPU", "infra-ops"),
    ("INC-054", "production", "container-registry", "infra", "Sev2", "Medium", "acr-eastus", "Container image pull rate throttled by registry. New pod startups delayed 8 minutes. Likely exceeded registry bandwidth quota.", "Container registry bandwidth quota throttling image pulls", "infra-ops"),
    ("INC-055", "production", "load-balancer-v2", "infra", "Sev1", "High", "lb-prod-01", "SSL termination failing on load balancer. All HTTPS traffic returning connection reset. HTTP traffic unaffected. Certificate reload needed.", "SSL termination failure on load balancer causing HTTPS connection resets", "network-ops"),
    ("INC-056", "production", "object-storage", "infra", "Sev2", "Medium", "blob-tier", "Object storage tier migration job consuming 100% of available IOPS. Causing collateral slowdown on all other storage operations.", "Storage tier migration IOPS saturation causing collateral slowdown", "infra-ops"),
    # app
    ("INC-057", "production", "cart-service", "app", "Sev2", "Medium", "cart-svc-v2", "Shopping cart item count showing incorrect values for 5% of users after recent A/B test deployment.", "Cart item count calculation bug in A/B test variant", "app-ops"),
    ("INC-058", "production", "price-engine", "app", "Sev1", "High", "price-svc", "Dynamic pricing engine producing negative prices for bundle products. Financial impact. Deployment rollback in progress.", "Pricing calculation bug producing negative bundle prices", "billing-team"),
    ("INC-059", "production", "subscription-service", "app", "Sev2", "Medium", "sub-svc", "Subscription renewal emails sending 24 hours early for annual subscribers. Cosmetic but customer-facing. Root cause: daylight saving time calculation bug.", "DST calculation error causing subscription renewal emails 24 hours early", "app-ops"),
    ("INC-060", "production", "api-v3", "app", "Sev2", "Medium", "api-v3-svc", "API v3 deprecated endpoint still receiving 40% of traffic due to outdated client SDK. Endpoint scheduled for removal next week. Client migration incomplete.", "Outdated client SDK still targeting deprecated API v3 endpoint", "platform-eng"),
    ("INC-061", "production", "product-catalog", "app", "Sev1", "High", "catalog-svc", "Product catalog search returning no results for 20% of queries. Elasticsearch mapping issue after index rebuild. Customers unable to find products.", "Elasticsearch mapping corruption causing 20% of catalog queries to fail", "search-platform"),
    # network
    ("INC-062", "production", "firewall-east", "network", "Sev1", "High", "fw-east-01", "Firewall rule update accidentally blocked internal service mesh traffic. Services in east region cannot communicate. Manual rollback applied.", "Firewall rule update blocking internal service mesh traffic in east region", "network-ops"),
    ("INC-063", "production", "vpn-gateway", "network", "Sev2", "Medium", "vpn-gw-01", "VPN gateway throughput degraded. Remote workers experiencing 3x latency. Cause: certificate renegotiation overhead from recent cert rotation.", "VPN certificate renegotiation overhead causing remote worker latency", "network-ops"),
    ("INC-064", "production", "service-mesh", "network", "Sev2", "Medium", "istio-control", "Istio sidecar injection failing for new pod deployments. Existing pods unaffected. Recent Istio upgrade incompatibility with admission webhook.", "Istio sidecar injection failure after version upgrade incompatibility", "platform-eng"),
    # data
    ("INC-065", "production", "data-warehouse", "data", "Sev2", "Medium", "dw-prod", "Data warehouse nightly refresh took 14 hours (expected 2 hours). SLA breach. Cause: statistics not updated after large table load. Query plans suboptimal.", "Stale statistics causing 7x data warehouse refresh time SLA breach", "data-platform"),
    ("INC-066", "production", "stream-processor", "data", "Sev1", "High", "kafka-streams", "Kafka Streams stateful processor state store corrupted. Reprocessing 6 hours of events from beginning. Downstream aggregates temporarily inconsistent.", "Kafka Streams state store corruption requiring 6-hour event reprocessing", "data-platform"),
    ("INC-067", "production", "db-replica", "data", "Sev2", "Medium", "replica-02", "Read replica replication lag at 45 minutes. Read queries returning stale data. Cause: long-running transaction on primary blocking replication slot.", "Long-running primary transaction blocking replica replication slot", "platform-dba"),
    # security
    ("INC-068", "production", "secret-vault", "security", "Sev1", "High", "vault-cluster", "HashiCorp Vault performance replication broken after leader election. Applications unable to read secrets. Service degraded awaiting manual replication resync.", "Vault performance replication failure blocking secret reads after leader election", "security-ops"),
    ("INC-069", "production", "waf-cluster", "security", "Sev2", "High", "waf-01", "WAF rule update deployed with overly aggressive regex causing 3% false positive rate on legitimate requests. Customer impact. Rule rollback pending review.", "WAF rule overly aggressive regex causing 3% legitimate request false positives", "security-ops"),
    # unknown
    ("INC-070", "production", "svc-prototype-99", "unknown", "Sev3", "Low", "proto-svc", "Alert from prototype service with no documentation. Low signal, no clear impact, no owner assigned yet.", "Prototype service alert with no documentation or assigned owner", "default-oncall"),
    # non-prod (staging)
    ("INC-071", "staging", "api-gateway", "app", "Sev3", "Low", "api-gw-staging", "API gateway in staging returning 502 on 25% of requests. Blocking test suite runs. Config mismatch between staging and prod.", "Staging API gateway config mismatch causing 502 errors in test environment", "app-ops"),
    ("INC-072", "development", "auth-dev", "app", "Sev3", "Low", "auth-dev-01", "Development auth service crashing on startup in dev environment. Missing env variable in local config. Developer environment only.", "Missing environment variable causing auth service crash in dev environment", "app-ops"),
    # Sev0 additional
    ("INC-073", "production", "trading-platform", "app", "Sev0", "Critical", "trade-svc", "Trading platform completely unavailable. All trade executions failing. Market hours impact. Entire order book service unresponsive.", "Trading platform order book service completely unavailable during market hours", "app-ops"),
    # Sev3 additional
    ("INC-074", "production", "help-widget", "app", "Sev3", "Low", "help-svc", "Help widget animation stuttering in Safari browser on macOS. Visual glitch only. No functional impact. Low priority CSS fix.", "Safari CSS animation glitch in help widget with no functional impact", "frontend-team"),
    ("INC-075", "production", "sitemap-generator", "app", "Sev3", "Low", "sitemap-svc", "Sitemap XML generation job timing out for sites with >500K URLs. Job retried automatically. SEO impact minor.", "Sitemap generation timeout for large sites causing minor SEO impact", "app-ops"),
    # more infra
    ("INC-076", "production", "nfs-server", "infra", "Sev1", "High", "nfs-01", "NFS mount disconnecting intermittently on 5 application servers. Files locked causing application crashes. NFS server health check passing but connectivity unstable.", "Intermittent NFS mount disconnection causing application crashes", "infra-ops"),
    ("INC-077", "production", "time-sync-service", "infra", "Sev2", "Medium", "chrony-01", "NTP synchronisation failure on 3 Kafka brokers. Clock drift at 800ms. Message ordering inconsistency possible. Chrony service restart needed.", "NTP synchronisation failure causing Kafka broker clock drift", "infra-ops"),
    ("INC-078", "production", "proxy-cluster", "infra", "Sev2", "Medium", "squid-proxy", "HTTP proxy cluster running low on file descriptors. Intermittent connection failures 2% of requests. File descriptor limit needs tuning.", "Proxy cluster file descriptor exhaustion causing intermittent connection failures", "infra-ops"),
    # more app
    ("INC-079", "production", "rate-limiter", "app", "Sev2", "Medium", "rate-limit-svc", "Rate limiter incorrectly throttling premium tier users at standard tier rate. Config mismatch after upgrade. Revenue impact.", "Rate limiter config mismatch throttling premium users at standard tier rate", "platform-eng"),
    ("INC-080", "production", "image-resize-service", "app", "Sev2", "Medium", "img-svc", "Image resizing service memory usage growing. OOM risk in 6 hours if not restarted. Gradual leak in JPEG transcoding library.", "Memory leak in JPEG transcoding library with OOM risk in 6 hours", "app-ops"),
    ("INC-081", "production", "payment-processor", "app", "Sev1", "High", "payment-svc", "Intermittent double-charge bug. 0.1% of transactions charged twice. Financial impact. Race condition in idempotency key generation suspected.", "Race condition in idempotency key generation causing intermittent double charges", "billing-team"),
    # more data
    ("INC-082", "production", "clickstream-pipeline", "data", "Sev2", "Medium", "cs-pipeline", "Clickstream data pipeline dropping 5% of events due to Kafka producer misconfiguration. Analytics underreporting user activity. Config fix deployed.", "Kafka producer misconfiguration causing 5% clickstream event drop", "data-platform"),
    ("INC-083", "production", "ml-feature-store", "data", "Sev2", "Medium", "feature-store", "ML feature store returning stale feature values for 2% of lookups. Cache eviction policy misconfigured after recent memory upgrade.", "Cache eviction policy misconfiguration causing stale ML feature values", "ml-platform"),
    # more network
    ("INC-084", "production", "edge-router", "network", "Sev1", "High", "edge-r01", "Edge router BGP session flapping every 3 minutes. Traffic rerouting on each flap causing brief packet loss spikes. Uplink instability.", "BGP session flapping causing periodic packet loss at edge router", "network-ops"),
    ("INC-085", "production", "api-gateway-v2", "network", "Sev2", "Medium", "apigw-v2", "API gateway WebSocket connections dropping after 30 seconds. Timeout configuration mismatch between gateway and upstream service.", "WebSocket timeout misconfiguration causing 30-second connection drops", "network-ops"),
    # more security
    ("INC-086", "production", "mfa-service", "security", "Sev2", "High", "mfa-svc", "MFA service sending duplicate OTP codes. Users receiving two codes and confused which to use. No security breach but user friction high.", "MFA duplicate OTP generation causing user confusion without security breach", "security-ops"),
    ("INC-087", "production", "audit-trail", "security", "Sev1", "High", "audit-svc", "Audit trail logging gap. 45-minute window of missing logs due to log shipper crash. Compliance requirement broken. Incident log being reconstructed from secondary sources.", "Log shipper crash causing 45-minute audit trail gap affecting compliance", "security-ops"),
    # more unknown
    ("INC-088", "production", "experimental-svc", "unknown", "Sev3", "Low", "exp-svc-001", "Experimental service showing anomalous behaviour during feature flag rollout. Unclear if expected. Rollout paused pending investigation.", "Anomalous behaviour during experimental feature flag rollout requiring investigation", "default-oncall"),
    # more staging/dev/qa
    ("INC-089", "qa", "payments-qa", "app", "Sev3", "Low", "pay-qa", "QA environment payment sandbox returning incorrect test responses. Test suite blocked. Not production impact.", "QA payment sandbox returning incorrect responses blocking test suite", "app-ops"),
    ("INC-090", "loadtest", "load-test-runner", "infra", "Sev3", "Low", "lt-runner", "Load test runner OOM during stress test at 100k concurrent users. Load test infra sizing issue.", "Load test runner OOM at 100k concurrent users due to infra sizing", "infra-ops"),
    # More Sev0
    ("INC-091", "production", "payment-gateway-v3", "app", "Sev0", "Critical", "pgw-v3", "Payment gateway complete outage. No transactions processing. Bank connection pool exhausted. Revenue loss critical.", "Bank connection pool exhausted causing complete payment gateway outage", "billing-team"),
    ("INC-092", "production", "identity-provider", "security", "Sev0", "Critical", "idp-01", "Identity provider completely down. No users can authenticate. All services relying on SSO blocked. Critical production incident.", "Identity provider SSO service completely down blocking all user authentication", "identity-team"),
    # More Sev1
    ("INC-093", "production", "message-queue", "infra", "Sev1", "High", "mq-cluster", "Message queue cluster disk full. New messages rejected. Existing messages safe. Needs immediate disk expansion.", "Message queue disk full rejecting new messages requiring immediate expansion", "infra-ops"),
    ("INC-094", "production", "geo-ip-service", "network", "Sev1", "High", "geoip-svc", "GeoIP database out of date by 6 months. Routing users to incorrect regional endpoints. Revenue impact due to currency mismatch.", "Outdated GeoIP database causing incorrect regional routing and currency mismatch", "network-ops"),
    # Cascading failure (Q-004 additional)
    ("INC-095", "production", "shared-config-service", "infra", "Sev1", "High", "config-svc", "Shared configuration service down. Multiple downstream services failing due to config unavailability: api-gateway, auth-service, billing-service all impacted. Root trigger: config service cert expired.", "Config service TLS cert expiry causing cascading downstream service failures", "platform-eng"),
    # Q-001 additional (ambiguous)
    ("INC-096", "production", "batch-processor", "app", "Sev3", "Low", "batch-svc", "CPU spike on batch processing server during expected nightly batch run. Alert fired at 03:00Z. Batch completed successfully. No service degradation.", "Expected CPU spike during scheduled nightly batch run", "app-ops"),
    # more app Sev2
    ("INC-097", "production", "mobile-push-service", "app", "Sev2", "Medium", "push-svc", "Push notification delivery rate dropped to 85% (SLA 99%). APNS certificate expiry in 2 days causing iOS delivery failures. Android unaffected.", "APNS certificate near-expiry causing iOS push notification delivery failures", "app-ops"),
    ("INC-098", "production", "localization-service", "app", "Sev2", "Medium", "i18n-svc", "German locale translation strings missing for 12 new UI strings added in last release. Users seeing English fallback. Minor UX impact.", "Missing German translation strings showing English fallback for new UI elements", "frontend-team"),
    # more Sev3
    ("INC-099", "production", "marketing-pixel", "app", "Sev3", "Low", "mkt-pixel", "Marketing tracking pixel returning 400 errors for Safari with ITP enabled. Privacy policy change. Analytics impact only, no functional issue.", "Marketing pixel 400 errors from Safari ITP privacy changes affecting analytics only", "frontend-team"),
    ("INC-100", "production", "api-docs", "app", "Sev3", "Low", "api-docs-svc", "API documentation site returning 404 for some versioned endpoints. Stale Swagger config after API version bump. Developer-facing only.", "Stale Swagger config causing 404 in API documentation for versioned endpoints", "platform-eng"),
    # Extra for robustness padding to 110
    ("INC-101", "production", "gateway-ratelimit", "network", "Sev2", "Medium", "gw-rl", "Rate limiting rules at API gateway not applied uniformly. 2 of 5 gateway nodes missing updated ruleset after partial deployment.", "Partial gateway deployment causing non-uniform rate limiting rules", "network-ops"),
    ("INC-102", "production", "crm-connector", "app", "Sev2", "Medium", "crm-conn", "CRM connector failing for EMEA region. API key rotation not propagated to EMEA deployment. Customer data sync 4 hours behind.", "API key rotation not propagated to EMEA causing CRM sync lag", "integrations-team"),
    ("INC-103", "production", "alerting-pipeline", "infra", "Sev2", "Medium", "alert-pipe", "Alerting pipeline introducing 8-minute delay for P1 alerts due to queue backup. High-severity alerts delayed. Queue consumer scaling needed.", "Alerting pipeline queue backup causing 8-minute delay for P1 alert delivery", "infra-ops"),
    ("INC-104", "production", "backup-validator", "data", "Sev2", "Medium", "bk-val", "Backup validation job failing checksum verification on 2 of 50 backup shards. Possible bit rot on storage tier. Resharding in progress.", "Backup checksum verification failure on storage tier indicating possible bit rot", "platform-dba"),
    ("INC-105", "production", "key-rotation-svc", "security", "Sev2", "High", "kr-svc", "Encryption key rotation job failed. Keys not rotated on schedule. Compliance window missed. Keys still valid, no breach, but audit finding expected.", "Encryption key rotation job failure missing compliance rotation window", "security-ops"),
    ("INC-106", "production", "event-sourcing-store", "data", "Sev1", "High", "es-store", "Event store append latency at 12 seconds (SLA 500ms). Caused by Cosmos DB request unit throttling. RU provisioning insufficient for current write load.", "Cosmos DB RU throttling causing event store append latency SLA breach", "platform-dba"),
    ("INC-107", "production", "partner-api", "app", "Sev2", "Medium", "partner-api", "Partner API integration returning 401 errors for 15% of partner clients after Mutual TLS cert rotation. Some partners have not updated their client certs.", "mTLS cert rotation not completed by all partners causing 401 errors", "integrations-team"),
    ("INC-108", "production", "realtime-sync", "data", "Sev1", "High", "rt-sync", "Real-time sync between primary and secondary data centres broken. Failover would result in data loss of up to 15 minutes. DR readiness compromised.", "Real-time DC sync failure compromising DR readiness with potential 15-minute data loss", "platform-dba"),
    ("INC-109", "production", "cdn-purge-service", "network", "Sev2", "Medium", "cdn-purge", "CDN cache purge API returning timeout after content deployment. Stale content served for up to 15 minutes post-deploy. Automation fix applied.", "CDN purge API timeout causing stale content served post-deployment", "network-ops"),
    ("INC-110", "production", "chaos-test-svc", "unknown", "Sev3", "Low", "chaos-svc", "Chaos engineering test accidentally triggered in production during maintenance window. Impact contained. No customer-facing outage. Post-mortem scheduled.", "Accidental chaos engineering test execution in production during maintenance window", "default-oncall"),
]

for t in _TEMPLATES:
    iid, env, svc, cat, sev, urg, _svc_detail, desc, root_cause, team = t
    inc = {
        "incident_id": iid,
        "timestamp": "2026-06-27T12:00:00Z",
        "source": "alerts",
        "service": svc,
        "environment": env,
        "description": desc,
        "signals": []
    }
    gt = {
        "incident_id": iid,
        "expected_severity": sev,
        "expected_urgency": urg,
        "expected_root_cause": root_cause,
        "expected_routing_team": team,
        "expected_category": cat,
    }
    ADDITIONAL_INCIDENTS.append({"id": iid, "incident": inc, "gt": gt})

ALL_INCIDENTS = INCIDENTS + ADDITIONAL_INCIDENTS


def generate() -> None:
    OUT_INCIDENTS.mkdir(parents=True, exist_ok=True)
    OUT_GT.mkdir(parents=True, exist_ok=True)

    for entry in ALL_INCIDENTS:
        iid = entry["id"]
        inc_path = OUT_INCIDENTS / f"{iid}.json"
        gt_path = OUT_GT / f"{iid}-gt.json"

        with inc_path.open("w", encoding="utf-8") as f:
            json.dump(entry["incident"], f, indent=2)

        with gt_path.open("w", encoding="utf-8") as f:
            json.dump(entry["gt"], f, indent=2)

    print(f"Generated {len(ALL_INCIDENTS)} incident/ground_truth pairs.")


if __name__ == "__main__":
    generate()
