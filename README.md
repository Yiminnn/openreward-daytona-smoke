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

After the OpenReward GitHub App is authorized for the repository and a
deployment exists:

```bash
cd openreward/daytona_smoke
OPENREWARD_API_KEY=... DAYTONA_API_KEY=... python hosted_smoke.py
```

The hosted smoke prints one JSON object and exercises `get_environment`,
`list_tasks`, session creation, `get_prompt`, Daytona-backed `bash`, and
deterministic `submit`.
