# Observability

OpenTelemetry spans are emitted with `run_id` attributes (`src/observability/tracing.py`). Langfuse is optional via `LANGFUSE_HOST`; without credentials the platform records `trace_url: null` and continues. Live Langfuse delivery is unverified in this environment.
