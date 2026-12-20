# ✓ app opens

`tests/example.e2e.ts` · passed · 594ms

Ran on: browser `chromium 159.0.8154.6` · user agent `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/159.0.8154.6 Safari/537.36`

## Steps

1. ✓ `app.open` `/` (45ms, video 0:00) — `tests/example.e2e.ts:5`
   - ⚠ network warning: `GET / 404 Not Found`
   - screen: 2 nodes at `/`
2. ✓ `expect.toBeVisible` `locator("body")` (40ms, video 0:00) — `tests/example.e2e.ts:6`

## App log

What the app logged, oldest first, with the step it happened in.

- step 1 · ⚠ network warning: `GET / 404 Not Found`

## Evidence

- [video](attempt-1/video/video.webm) `.e2e/results/example-app-opens-b7d57535871b62b9/attempt-1/video/video.webm`

<sub>e2e 0.26.1 · run `01a2926a-312f-70b6-93bd-d1c1342026b6` · the whole run is in `report.json`</sub>
