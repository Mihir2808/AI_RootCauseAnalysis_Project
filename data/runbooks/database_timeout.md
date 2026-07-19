# Database Connection Timeout Runbook

## Symptoms
- `JDBC connection timeout`
- `HikariPool connection is not available`
- Profile Manager client failures from COG routes

## Likely Root Causes
1. VoltDB node down or cluster degraded
2. Connection pool size too low for traffic spike
3. Network partition between provisioning and profile-manager namespaces
4. Long-running queries blocking pool checkout

## Immediate Actions
1. Check VoltDB cluster pod health and `HOST_DOWN` alarms
2. Validate profile-manager service endpoints and readiness probes
3. Inspect connection pool metrics and active connection count
4. Review recent deployment or config change in last 60 minutes

## Long-Term Fixes
- Tune Hikari maximum pool size and timeout values
- Add pool saturation alerts before customer impact
- Implement bulkhead isolation for read vs write routes
