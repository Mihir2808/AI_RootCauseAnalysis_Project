# COG Camel Route Failure Runbook

## Symptoms
- `CamelExecutionException`
- Route failure in `direct:addSubscriber` or similar
- Downstream dependency errors in SBA router chain

## Likely Root Causes
1. Downstream microservice timeout (Profile Manager, CHF, Notification)
2. Invalid request payload or missing mandatory field
3. Failover/retry exhaustion in route processors
4. Misconfigured SBA router service mapping

## Immediate Actions
1. Identify failing route and processor from stack trace
2. Trace transaction across services using transactionId
3. Compare failure rate with deployment timeline
4. Validate downstream health endpoints

## Long-Term Fixes
- Add route-level timeout and bulkhead patterns
- Improve structured error logging with correlation IDs
- Create dashboards for per-route success/fail counters
