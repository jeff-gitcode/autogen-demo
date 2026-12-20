# Testing

- Unit: event schema, redaction, approval gates, retries, stream capture, tracing.
- Integration: run service, evidence manifest, unified app, Todo API.
- API: `/todos`, `/runs` endpoints via ASGITransport.
- Browser: Playwright dashboard journey with video/trace/screenshot.
- Commands: `.venv/bin/python -m pytest -q`; `npx playwright test --config playwright/playwright.config.ts`.
