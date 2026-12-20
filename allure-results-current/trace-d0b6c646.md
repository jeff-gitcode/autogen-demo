# ✓ AutoGen evidence user journey › records the live agent evidence dashboard

`tests/autogen-evidence-journey.e2e.ts` · passed · 1.8s

Ran on: browser `chromium 159.0.8154.6` · user agent `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/159.0.8154.6 Safari/537.36`

## Steps

1. ✓ `app.open` `/` (680ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:6`
   - screen: 7 nodes at `/`
2. ✓ `expect.toBeVisible` `getByRole("heading", name: "AutoGen Evidence & Visualization")` (127ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:7`
   - expect passed after 3 reads in 126ms: no node (0 matches) x2 -&gt; at 126ms default states (1 match)
3. ✓ `locator.waitFor` `getByRole("combobox", name: "Select run") → visible` (308ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:10`
   - waitFor passed after 4 reads in 308ms: absent x3 -&gt; at 308ms visible
4. ✓ `expect.toBeVisible` `getByText("Overview")` (14ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:14`
5. ✓ `expect.toBeVisible` `getByText("Conversations")` (12ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:15`
6. ✓ `expect.toBeVisible` `getByText("Timeline")` (10ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:16`
7. ✓ `expect.toBeVisible` `getByText("LLM Observability")` (4ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:17`
8. ✓ `expect.toBeVisible` `getByText("Test Evidence")` (4ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:18`
9. ✓ `expect.toBeVisible` `getByText("Video Evidence")` (4ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:19`
10. ✓ `expect.toBeVisible` `getByText("Approval gates (G1–G4)")` (169ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:20`

## Evidence

- [video](attempt-1/video/video.webm) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-d0b6c646af5c4c8e/attempt-1/video/video.webm`

<sub>e2e 0.26.1 · run `01a292af-6545-7740-bb44-5ebd9092136f` · the whole run is in `report.json`</sub>
