# ✗ AutoGen evidence user journey › shows the live agent evidence dashboard

`tests/autogen-evidence-journey.e2e.ts` · failed · 7.4s

Ran on: browser `chromium 159.0.8154.6` · user agent `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/159.0.8154.6 Safari/537.36`

**ASSERTION_FAILED**

```text
expect.toHaveCount failed
locator: getByText("run_start")
expected: count 1
observed: count 0 (match count 0)
```

Look at: `tests/autogen-evidence-journey.e2e.ts:25`  

## Steps

1. ✓ `app.open` `/` (650ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:6`
   - screen: 7 nodes at `/`
2. ✓ `expect.toBeVisible` `getByRole("heading", name: "AutoGen Evidence & Visualization")` (150ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:7`
   - expect passed after 2 reads in 150ms: no node (0 matches) -&gt; at 150ms default states (1 match)
3. ✓ `locator.waitFor` `getByRole("combobox", name: "Select run") → visible` (312ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:10`
   - waitFor passed after 4 reads in 311ms: absent x3 -&gt; at 311ms visible
4. ✓ `expect.toBeVisible` `getByText("Overview")` (18ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:14`
5. ✓ `expect.toBeVisible` `getByText("Conversations")` (22ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:15`
6. ✓ `expect.toBeVisible` `getByText("Timeline")` (12ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:16`
7. ✓ `expect.toBeVisible` `getByText("LLM Observability")` (5ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:17`
8. ✓ `expect.toBeVisible` `getByText("Test Evidence")` (5ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:18`
9. ✓ `expect.toBeVisible` `getByText("Video Evidence")` (5ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:19`
10. ✓ `expect.toBeVisible` `getByText("Approval gates (G1–G4)")` (17ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:20`
11. ✓ `locator.tap` `getByText("Conversations")` (354ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:22`
   - tap node "Conversations" (353ms)
   - screen: 111 changes since step 1 at `/`, 117 nodes
     - `changed document "AutoGen Evidence Dashboard" (was: document "Streamlit")`
     - `added region "Sidebar" testid="stSidebar"`
     - `added testid="stSidebarContent"`
     - `added testid="stSidebarHeader"`
     - `added testid="stSidebarUserContent"`
     - `added testid="stVerticalBlock"`
     - `added testid="stLayoutWrapper"`
     - `added testid="stExpander"`
     - `added group`
     - `added testid="stMarkdownContainer"`
     - `added text="Approval gates (G1–G4)"`
     - `added testid="stElementContainer"`
     - 99 more
12. ✓ `expect.toHaveCount` `getByText("system")` (7ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:23`
13. ✓ `locator.tap` `getByText("Timeline")` (93ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:24`
   - tap node "Timeline" (93ms)
   - screen: 52 changes since step 11 at `/`, 77 nodes
     - `changed tab "Conversations" testid="stTab" (was: tab "Conversations" testid="stTab" [selected])`
     - `changed tab "Timeline" testid="stTab" [selected] (was: tab "Timeline" testid="stTab")`
     - `added tabpanel "Timeline" testid="stTabPanel"`
     - `added text="1 2026-12-20T08:36:41.941176+00:00 — human/approval_granted"`
     - `added text="2 2026-12-20T08:36:41.941563+00:00 — system/run_started"`
     - `added text="3 2026-12-20T08:36:41.941580+00:00 — human/approval_requested"`
     - `added text="4 2026-12-20T08:36:41.948600+00:00 — system/run_completed"`
     - `removed tabpanel "Conversations" testid="stTabPanel"`
     - `removed testid="stElementContainer"`
     - `removed text="human · approval_granted · ok"`
     - `removed testid="stElementContainer"`
     - `removed testid="stJson"`
     - 40 more
14. ✗ `expect.toHaveCount` `getByText("run_start")` (5.0s, video 0:01) — **ASSERTION_FAILED** — `tests/autogen-evidence-journey.e2e.ts:25`
   - expect gave up after 53 reads in 5.0s: count 0 (0 matches) x53

## Screen at failure

`http://127.0.0.1:18501/` · viewport 1280x720 · 77 nodes  

![screenshot at failure](attempt-1/screenshots/001-failure.png)

The screen as the agent reads it, one node per line: `#id role "name" text="…" [states]`.

```text
#root document "AutoGen Evidence Dashboard"
 #n2 testid="stApp"
  #n3 testid="stAppViewContainer"
   #n4 link "Skip to main content" testid="stSkipToContent" href="/#…"
   #n3012 region "Sidebar" testid="stSidebar"
    #n3013 testid="stSidebarContent"
     #n3014 testid="stSidebarHeader"
     #n3015 testid="stSidebarUserContent"
      #n3016 testid="stVerticalBlock"
       #n3017 testid="stLayoutWrapper"
        #n3018 testid="stExpander"
         #n3019 group
          #n3020 testid="stMarkdownContainer"
          #n3021 text="Approval gates (G1–G4)"
       #n3022 testid="stElementContainer"
        #n3023 testid="stSelectbox"
         #n3024 testid="stWidgetLabel"
         #n3025 group
          #n3026 combobox "Select run" value="ef199948-c63b-4e2f-acc4-1c67ad8a37e9"
          #n3027 button "Open"
    #n3028 testid="stSidebarResizeHandle"
   #n5 banner testid="stHeader"
    #n3029 testid="stToolbar"
     #n3030 testid="stAppDeployButton"
      #n3031 button "Deploy" testid="stBaseButton-header"
       #n3032 text="Deploy"
     #n3033 testid="stMainMenu"
      #n3034 button "Main menu" testid="stMainMenuButton"
   #n6 main testid="stMain"
    #n7 testid="stMainBlockContainer"
     #n3035 testid="stVerticalBlock"
      #n3036 testid="stElementContainer"
       #n3037 testid="stHeading"
        #n3038 testid="stMarkdownContainer"
         #n3039 testid="stHeadingWithActionElements"
          #n3040 heading "AutoGen Evidence & Visualization"
          #n3041 text="AutoGen Evidence & Visualization"
          #n3042 testid="stHeaderActionElements"
          #n3043 link "Link to heading" href="/#…"
      #n3044 testid="stTabs"
       #n3045 tablist
        #n3046 tab "Overview" testid="stTab"
         #n3047 testid="stMarkdownContainer"
          #n3048 text="Overview"
        #n3049 tab "Conversations" testid="stTab"
         #n3050 testid="stMarkdownContainer"
          #n3051 text="Conversations"
        #n3052 tab "Timeline" testid="stTab" [selected focused]
         #n3053 testid="stMarkdownContainer"
          #n3054 text="Timeline"
        #n3055 tab "LLM Observability" testid="stTab"
         #n3056 testid="stMarkdownContainer"
          #n3057 text="LLM Observability"
        #n3058 tab "Test Evidence" testid="stTab"
         #n3059 testid="stMarkdownContainer"
          #n3060 text="Test Evidence"
        #n3061 tab "Video Evidence" testid="stTab"
         #n3062 testid="stMarkdownContainer"
          #n3063 text="Video Evidence"
       #n6015 tabpanel "Timeline" testid="stTabPanel"
        #n6016 testid="stVerticalBlock"
         #n6017 testid="stElementContainer"
          #n6018 testid="stMarkdown"
          #n6019 testid="stMarkdownContainer"
          #n6020 text="1 2026-12-20T08:36:41.941176+00:00 — human/approval_granted"
         #n6021 testid="stElementContainer"
          #n6022 testid="stMarkdown"
          #n6023 testid="stMarkdownContainer"
          #n6024 text="2 2026-12-20T08:36:41.941563+00:00 — system/run_started"
         #n6025 testid="stElementContainer"
          #n6026 testid="stMarkdown"
          #n6027 testid="stMarkdownContainer"
          #n6028 text="3 2026-12-20T08:36:41.941580+00:00 — human/approval_requested"
         #n6029 testid="stElementContainer"
          #n6030 testid="stMarkdown"
          #n6031 testid="stMarkdownContainer"
          #n6032 text="4 2026-12-20T08:36:41.948600+00:00 — system/run_completed"
```

## Evidence

- [screenshot](attempt-1/screenshots/001-failure.png) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-09ef7387055066c4/attempt-1/screenshots/001-failure.png`
- [screen](attempt-1/screen-at-failure.txt) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-09ef7387055066c4/attempt-1/screen-at-failure.txt`
- [video](attempt-1/video/video.webm) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-09ef7387055066c4/attempt-1/video/video.webm`

<sub>e2e 0.26.1 · run `01a292ae-af16-7ecc-804e-ec8f23c820d4` · the whole run is in `report.json`</sub>
