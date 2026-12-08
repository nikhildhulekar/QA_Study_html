# Playwright Architecture Deep Dive — how it works and how my framework uses it

## The big picture

**The whole architecture in one picture (say this first).**
```
Spec (business steps only)
  │ asks for { carPages, testData }
  ▼
Custom fixtures (DI container)
  │ setup → use() → teardown
  ▼
Page objects (one per screen)
  │ locators + actions
  ▼
Playwright runner + library
  │ auto-wait, retries, workers
  ▼  one persistent WebSocket
Browser → BrowserContext → Page
  (Chromium / Firefox / WebKit,
   one isolated context per test)
```
→ **Interview line:** "Specs only describe the business journey. Fixtures inject ready-made page objects and data. Page objects hold every locator. Playwright handles waiting, isolation and parallelism underneath."

## 1. Why Playwright, not Selenium

**How does Playwright talk to the browser?**
Over each engine's own debugging protocol (CDP for Chromium, Playwright's own protocols for Firefox and WebKit) through one persistent WebSocket. Selenium WebDriver sends one HTTP request per command, so every action is a round trip, and it can't see browser events (console, network, dialogs) without extra wiring.
→ **Interview line:** "Because the connection stays open, events stream back to me. That's how my fixture listens to the app's console logs to capture the application reference."

**Why do the same tests behave the same on every browser?**
Playwright ships its own builds of Chromium, Firefox and WebKit, so its "wait until the element is ready" check works the same everywhere. Selenium depends on each vendor's driver (chromedriver, geckodriver), which don't always behave the same.

**Browser vs BrowserContext vs Page: why does it matter?**
Browser = the engine. BrowserContext = a private, incognito-like profile with its own cookies, storage and permissions. Page = a tab. A new context takes milliseconds, so every test gets a clean profile without restarting the browser. That's why Playwright parallelism is cheap.
→ **In my framework:** the fixture grants the camera permission on the test's own context (for face verification), so it never leaks into other tests.

## 2. Auto-waiting: what actually kills flakiness

**What does Playwright check before it clicks or types?**
That the element is attached, visible, stable (not animating), enabled, editable (for typing), and not covered by another element. It keeps checking until the test timeout. This replaces most of the explicit-wait code Selenium needs, and it's not a fixed sleep.

**So why can tests still be flaky?**
Two remaining causes:
1. App state the DOM doesn't show yet (the spinner is gone, but the data hasn't loaded).
2. A race between two of your own async operations.
→ **In my framework:** a background watcher checks for a "partner service unavailable" screen while the journey runs, and `Promise.race` makes whichever happens first win, so an outage fails the test at once with a clear message.
→ **Interview line:** "Auto-waiting handles the DOM; I handle app-level race conditions explicitly."

## 3. Locators: lazy, strict and chosen deliberately

**What makes Playwright locators different from Selenium's findElement?**
They are lazy: `page.locator(x)` doesn't search until you act on it, and it searches again every time. So there are no stale-element errors when the page re-renders. Selenium's `findElement` finds the element once and goes stale.

**What is strict mode?**
If a locator matches more than one element, the action fails instead of silently using the first one. Fix it by narrowing, for example `byTestId('option').filter({ hasText: 'Used' })`, not with `.first()`.
→ **Interview line:** "`.first()` hides bugs; `.filter()` states exactly which element I mean."

**Which locators do you prefer and why?**
Playwright recommends `getByRole` first, then `getByTestId`, then text/CSS. My framework uses `data-testid` as the main contract with the frontend team, because ARIA roles are inconsistent in a large enterprise app. That's a deliberate choice, and I justify it, rather than just following the docs.

## 4. Fixtures: dependency injection

**What makes fixtures more powerful than beforeEach?**
`test.extend()` is a dependency-injection container:
- **Scope:** `test` (fresh for each test, the default) or `worker` (shared by all tests in one worker process, for expensive setup like a logged-in session).
- **Lazy and cached:** created only if a test asks for it, and only once per scope.
- **Composable:** fixtures can depend on other fixtures.
- **Setup and teardown in one place:** code before `await use(...)` is setup, code after is teardown, and teardown runs even when the test fails.

**How does your framework use fixtures?**
The `carPages` fixture depends on the built-in `page` fixture and builds all page objects into one typed `CarPages` object. Tests just write `async ({ carPages }) => ...` and never create page objects themselves. That's POM combined with DI. Its teardown (after `use`) writes the Word evidence document for every run, pass or fail, so I don't need a separate afterEach.
Each product (accounts, cards, car loans) has its own fixture built the same way on the same base, so page setup is never duplicated.

## 5. Parallelism, isolation and sharding

**How do workers run tests?**
Workers are separate OS processes. Tests in one file run one after another in a worker unless the file sets `test.describe.configure({ mode: 'parallel' })`. My car specs set it because each data-driven scenario gets its own page and context, so they're independent. Tests that depend on each other's steps must stay serial.

**How would you scale to 10,000 tests?**
Two separate levers:
- **Sharding** (`--shard=1/4`) splits test files across CI machines.
- **Workers** run tests in parallel within each machine.
Keep fixtures context-scoped so nothing leaks across either. Add `storageState` to log in once and reuse the cookies everywhere, so tests skip the login screens.

## 6. Data-driven test architecture: my framework's differentiator

**Tell me about a complex test framework you built (lead with this).**
Most candidates describe Playwright reading rows from a CSV. Mine uses composable scenario data:
- `scenarioDefaults` in a JSON catalogue defines reusable fragments: base, new-customer, existing-customer, and each manual-review reason. Each scenario lists the fragments it `extends`, so 25 scenarios don't repeat the same fields.
- Scenario-specific overrides (vehicle condition, mileage boundary values) are applied by one pure TypeScript function before the journey starts. The JSON says what the data means; the code decides how it's used.
- The profile loader filters by scenario and skips placeholder rows without an ID. So the catalogue can document scenarios that aren't runnable yet without breaking the run. That separation of catalogue and implementation is intentional.
→ **Interview line:** "It shows data modelling discipline, not just knowing the Playwright API."

## 7. Network and browser-event interception

**How do you intercept or mock network calls?**
`page.route()` / `page.unroute()` intercept, change or mock requests: stub a flaky third-party API, force an error response to test the error screen, or check that a request was sent with the right payload.

**What browser events do you listen to, and why?**
`page.on('console' | 'dialog' | 'request' | 'response')` are passive listeners.
- **Console:** my fixture reads the app's own decrypted-response debug logs to capture the application reference number. That links every UI test run to its backend record without touching the app.
- **Dialog:** the same fixture auto-accepts native browser dialogs for the whole test.
→ **Interview line:** "Most frameworks never connect a UI run to the backend record. Mine does it automatically, so a backend engineer can trace any failure in minutes."

## 8. Resilience: retries, traces and recovery

**How do retries and traces work together?**
The `retries` setting reruns a failed test. With `trace: 'on-first-retry'` the second attempt records a full trace automatically, so you get evidence without tracing every run.

**What does the Trace Viewer give you?**
A timeline of every action with DOM snapshots, console, network and source code. It's the best answer to "how do you debug a flaky test that failed in CI?"

**Isn't a rerun enough?**
Not for long journeys. My framework adds business-aware recovery: if the session is interrupted mid-journey and the app shows "Resume your application", the framework detects which screen it landed on and continues from there instead of restarting the whole 12-screen flow.
→ **Interview line:** "Retries aren't only a config value; sometimes you need recovery that understands the business flow."

## 9. Assertions

**Why don't locator assertions need waits?**
`expect(locator).toHaveText(...)` keeps retrying until the timeout, so it polls rather than checking once.

**When do you use soft assertions?**
`expect.soft(...)` records a failure but lets the test continue, so one run reports every mismatch instead of stopping at the first. I use it for checks like price labels: the journey continues, but the test still fails at the end.

**How do you keep a long test readable in the report?**
`test.step('Vehicle details', async () => { ... })` groups actions under a named step in the trace and HTML report.

## 10. TypeScript points for senior roles

**How are fixtures typed?**
`base.extend<MyFixtures>({...})`: TypeScript works out the fixture types from the generic, so every test gets autocomplete. Test-scoped and worker-scoped fixtures are typed separately.

**Why string-literal unions instead of enums?**
`type VehicleCondition = 'new' | 'used'` is the modern choice: no runtime object, smaller output, and better type narrowing than `enum`.

**A TypeScript gotcha you've hit?**
Excess property checks only apply to object literals. Passing a variable that has an extra field into a narrower type compiles fine; passing the same data written inline as a literal fails. I hit this when passing vehicle details into an override type.

**How do you model data where some fields are optional?**
Intersection types with `Partial`: `RuntimeData = Scenario & Partial<Profile> & { ... }` means some fields are always present and others only when a fragment supplies them. I also use `import type` so type-only imports never end up in runtime code.

## 11. Newer Playwright features (shows you're current)

**What's new in Playwright that you'd mention?**
- **UI Mode** (`--ui`): write and debug tests live, with a timeline, locator picker and watch mode. Trace Viewer is for after a CI run.
- **Component testing:** mount a single React/Vue component in a real browser.
- **Clock API** (`page.clock`): fake timers in the browser, to fast-forward time-based UI without waiting.
- **API testing** (`request` fixture): create data by API and verify it in the UI in the same test.
- **Blob reports + `merge-reports`:** each CI shard writes a blob report, merged into one HTML report.
- **`test.fail()`, `test.fixme()`, `test.skip()`** with conditions: manage known issues without deleting tests.
- **Playwright MCP:** lets an AI agent drive a real browser through Playwright's locator engine. Mention it when asked about AI in testing.

## 12. Reporting and observability

**What makes your reporting production-grade?**
- **Allure:** environment, language, browser and the application reference number as parameters, and the reference in the test title.
- **Two-level logger:** debug vs key events, buffered per screen and printed only when that screen needs inspecting.
- **Word evidence document:** every journey run produces a document of all its screenshots, tied to the backend application reference.
→ **Interview line:** "I don't just run tests; I build the evidence trail a business user or backend engineer can use afterwards."
