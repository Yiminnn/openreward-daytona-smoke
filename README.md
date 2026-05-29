# Daytona Smoke ORS Environment

Minimal ORS environment for proving hosted OpenReward can create a Daytona
sandbox, run a bash command, and return a deterministic reward.

Local smoke:

```bash
cd openreward/daytona_smoke
DAYTONA_API_KEY=... python server.py
DAYTONA_API_KEY=... python local_smoke.py
```

Hosted smoke should use OpenReward environment secrets for `daytona_api_key`.
