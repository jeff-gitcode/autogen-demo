# ✗ AutoGen evidence user journey › walks the full SDLC audit evidence dashboard

`tests/autogen-evidence-journey.e2e.ts` · failed · 8.2s

Ran on: browser `chromium 159.0.8154.6` · user agent `Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/159.0.8154.6 Safari/537.36`

**ASSERTION_FAILED**

```text
expect.toHaveCount failed
locator: getByText("planner")
expected: count 4
observed: count 0 (match count 0)
```

Look at: `tests/autogen-evidence-journey.e2e.ts:22`  

## Steps

1. ✓ `app.open` `/` (682ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:12`
   - screen: 7 nodes at `/`
2. ✓ `expect.toBeVisible` `getByRole("heading", name: "AutoGen Evidence & Visualization")` (120ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:13`
   - expect passed after 2 reads in 120ms: no node (0 matches) -&gt; at 120ms default states (1 match)
3. ✓ `locator.waitFor` `getByRole("combobox", name: "Select run") → visible` (307ms, video 0:00) — `tests/autogen-evidence-journey.e2e.ts:16`
   - waitFor passed after 4 reads in 307ms: absent x3 -&gt; at 307ms visible
4. ✓ `locator.fill` `getByRole("combobox", name: "Select run")` (277ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:17`
   - fill combobox "Select run" (276ms)
   - screen: 20 changes since step 1 at `/`, 18 nodes
     - `changed document "AutoGen Evidence Dashboard" (was: document "Streamlit")`
     - `added log`
     - `added text="1 option available."`
     - `added region "Sidebar" testid="stSidebar"`
     - `added testid="stSidebarContent"`
     - `added testid="stSidebarUserContent"`
     - `added testid="stVerticalBlock"`
     - `added testid="stElementContainer"`
     - `added testid="stSelectbox"`
     - `added group`
     - `added combobox "Select run" value="sdlc-audit-rich" [expanded]`
     - `added testid="stSelectboxVirtualDropdown"`
     - 8 more
5. ✓ `expect.toBeVisible` `getByText("sdlc-audit-rich")` (10ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:18`
6. ✓ `browser.evaluate` (4ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:5`
7. ✓ `browser.evaluate` (3ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:6`
8. ✓ `browser.evaluate` (2ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:6`
9. ✓ `browser.evaluate` (3ms, video 0:01) — `tests/autogen-evidence-journey.e2e.ts:6`
10. ✓ `browser.evaluate` (2ms, video 0:02) — `tests/autogen-evidence-journey.e2e.ts:6`
11. ✓ `browser.evaluate` (2ms, video 0:03) — `tests/autogen-evidence-journey.e2e.ts:6`
12. ✓ `locator.tap` `getByText("Conversations")` (75ms, video 0:03) — `tests/autogen-evidence-journey.e2e.ts:21`
   - tap node "Conversations" (75ms)
   - screen: 113 changes since step 4 at `/`, 120 nodes
     - `added text="12 options available."`
     - `added link "Skip to main content" testid="stSkipToContent" href="/#…"`
     - `added testid="stSidebarHeader"`
     - `added testid="stLayoutWrapper"`
     - `added testid="stExpander"`
     - `added group`
     - `added testid="stMarkdownContainer"`
     - `added text="Approval gates (G1–G4)"`
     - `added testid="stWidgetLabel"`
     - `changed combobox "Select run" value="1e9d624b-1208-4bbf-862a-52d2ae1e069b" (was: combobox "Select run" value="sdlc-audit-rich" [expanded])`
     - `added button "Open"`
     - `added testid="stSidebarResizeHandle"`
     - 101 more
13. ✗ `expect.toHaveCount` `getByText("planner")` (4.0s, video 0:03) — **ASSERTION_FAILED** — `tests/autogen-evidence-journey.e2e.ts:22`
   - expect gave up after 43 reads in 4.0s: count 0 (0 matches) x43

## Screen at failure

`http://127.0.0.1:18501/` · viewport 1280x720 · 120 nodes  

![screenshot at failure](attempt-1/screenshots/001-failure.png)

The screen as the agent reads it, one node per line: `#id role "name" text="…" [states]`.

```text
#root document "AutoGen Evidence Dashboard"
 #n3004 log
  #n3005 text="1 option available."
  #n6006 text="12 options available."
 #n2 testid="stApp"
  #n3 testid="stAppViewContainer"
   #n4 link "Skip to main content" testid="stSkipToContent" href="/#…"
   #n3006 region "Sidebar" testid="stSidebar"
    #n3007 testid="stSidebarContent"
     #n6007 testid="stSidebarHeader"
     #n3008 testid="stSidebarUserContent"
      #n3009 testid="stVerticalBlock"
       #n6008 testid="stLayoutWrapper"
        #n6009 testid="stExpander"
         #n6010 group
          #n6011 testid="stMarkdownContainer"
          #n6012 text="Approval gates (G1–G4)"
       #n3010 testid="stElementContainer"
        #n3011 testid="stSelectbox"
         #n6013 testid="stWidgetLabel"
         #n3012 group
          #n3013 combobox "Select run" value="1e9d624b-1208-4bbf-862a-52d2ae1e069b"
          #n6014 button "Open"
    #n6015 testid="stSidebarResizeHandle"
   #n5 banner testid="stHeader"
    #n6016 testid="stToolbar"
     #n6017 testid="stAppDeployButton"
      #n6018 button "Deploy" testid="stBaseButton-header"
       #n6019 text="Deploy"
     #n6020 testid="stMainMenu"
      #n6021 button "Main menu" testid="stMainMenuButton"
   #n6 main testid="stMain"
    #n7 testid="stMainBlockContainer"
     #n6022 testid="stVerticalBlock"
      #n6023 testid="stElementContainer"
       #n6024 testid="stHeading"
        #n6025 testid="stMarkdownContainer"
         #n6026 testid="stHeadingWithActionElements"
          #n6027 heading "AutoGen Evidence & Visualization"
          #n6028 text="AutoGen Evidence & Visualization"
          #n6029 testid="stHeaderActionElements"
          #n6030 link "Link to heading" href="/#…"
      #n6031 testid="stTabs"
       #n6032 tablist
        #n6033 tab "Overview" testid="stTab"
         #n6034 testid="stMarkdownContainer"
          #n6035 text="Overview"
        #n6036 tab "Conversations" testid="stTab" [selected focused]
         #n6037 testid="stMarkdownContainer"
          #n6038 text="Conversations"
        #n6039 tab "Timeline" testid="stTab"
         #n6040 testid="stMarkdownContainer"
          #n6041 text="Timeline"
        #n6042 tab "LLM Observability" testid="stTab"
         #n6043 testid="stMarkdownContainer"
          #n6044 text="LLM Observability"
        #n6045 tab "Test Evidence" testid="stTab"
         #n6046 testid="stMarkdownContainer"
          #n6047 text="Test Evidence"
        #n6048 tab "Video Evidence" testid="stTab"
         #n6049 testid="stMarkdownContainer"
          #n6050 text="Video Evidence"
       #n6051 tabpanel "Conversations" testid="stTabPanel"
        #n6052 testid="stVerticalBlock"
         #n6053 testid="stElementContainer"
          #n6054 testid="stMarkdown"
          #n6055 testid="stMarkdownContainer"
          #n6056 text="human · approval_granted · ok"
         #n6057 testid="stElementContainer"
          #n6058 testid="stJson"
          #n6059 image
          #n6060 text="{"
          #n6061 text="\""
          #n6062 text="gate"
          #n6063 text="\""
          #n6064 text=":"
          #n6065 text="\"G1_requirements\""
          #n6066 text="}"
         #n6067 testid="stElementContainer"
          #n6068 testid="stMarkdown"
          #n6069 testid="stMarkdownContainer"
          #n6070 text="system · run_started · ok"
         #n6071 testid="stElementContainer"
          #n6072 testid="stJson"
          #n6073 image
          #n6074 text="{"
          #n6075 text="\""
          #n6076 text="task"
          #n6077 text="\""
          #n6078 text=":"
          #n6079 text="\"live SDLC demo\""
          #n6080 text="}"
         #n6081 testid="stElementContainer"
          #n6082 testid="stMarkdown"
          #n6083 testid="stMarkdownContainer"
          #n6084 text="human · approval_requested · ok"
         #n6085 testid="stElementContainer"
          #n6086 testid="stJson"
          #n6087 image
          #n6088 text="{"
          #n6089 text="\""
          #n6090 text="gate"
          #n6091 text="\""
          #n6092 text=":"
          #n6093 text="\"G1_requirements\""
          #n6094 text="}"
         #n6095 testid="stElementContainer"
          #n6096 testid="stMarkdown"
          #n6097 testid="stMarkdownContainer"
          #n6098 text="system · run_completed · ok"
         #n6099 testid="stElementContainer"
          #n6100 testid="stJson"
          #n6101 image
          #n6102 text="{"
          #n6103 text="\""
          #n6104 text="messages"
          #n6105 text="\""
          #n6106 text=":"
          #n6107 text="5"
          #n6108 text="}"
```

## Evidence

- [screenshot](attempt-1/screenshots/001-failure.png) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-ae1b298460220975/attempt-1/screenshots/001-failure.png`
- [screen](attempt-1/screen-at-failure.txt) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-ae1b298460220975/attempt-1/screen-at-failure.txt`
- [video](attempt-1/video/video.webm) `.e2e/results/autogen-evidence-journey-autogen-evidence-user-journey-ae1b298460220975/attempt-1/video/video.webm`

<sub>e2e 0.26.1 · run `01a2931c-a96f-796b-8f49-34def75fd4b3` · the whole run is in `report.json`</sub>
