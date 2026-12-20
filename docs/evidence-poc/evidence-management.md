# Evidence management

Each run writes `evidence/runs/{run_id}/`: `run.json`, `events.jsonl`, `execution-summary.json`, `manifest.json`, plus `agents/`, `observability/`, `tests/`, `screenshots/`, `videos/`, `artifacts/`. The manifest records SHA-256 for every file and is validated before export; `GET /runs/{id}/export` produces a ZIP.
