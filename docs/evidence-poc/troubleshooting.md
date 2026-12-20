# Troubleshooting

- No runs in dashboard: POST /runs first and ensure evidence/runs is mounted.
- Langfuse trace missing: LANGFUSE_HOST not set; local evidence still valid.
- Playwright video missing: check `playwright/evidence/playwright-results`.
- Manifest invalid: regenerate with `src.evidence.manifest.build_manifest(run_dir)` after copying artifacts.
