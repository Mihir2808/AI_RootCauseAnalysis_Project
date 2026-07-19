# Kafka EDR Backup Failure Runbook

## Symptoms
- `Failed to publish EDR to topic`
- `TimeoutException: Expiring records`
- EDR backup directory growth
- Record writer circuit breaker OPEN

## Likely Root Causes
1. ODF Kafka broker overload or partition leader election
2. Schema registry unavailable (HTTP 503)
3. Producer buffer/memory saturation
4. Network issues between provisioning and cgf namespace

## Immediate Actions
1. Check Kafka broker and schema registry pod health
2. Validate topic availability and ISR status
3. Inspect producer lag, batch size, and linger settings
4. Temporarily reduce ingress traffic if overload confirmed

## Long-Term Fixes
- Scale Kafka brokers and review retention/compaction
- Add schema registry HA and health checks
- Tune producer `buffer.memory`, `delivery.timeout.ms`, and circuit breaker thresholds
