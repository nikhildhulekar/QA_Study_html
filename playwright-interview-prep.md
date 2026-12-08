# Playwright Interview Questions — bank onboarding web automation

## Your pitch and key numbers

Every answer below is built from your real repo, **bank-onboarding-web-automation** (checked 8 Dec 2026). Say "in my framework" often — it makes the interviewer trust the answer.

**2-minute intro (memorise):**
Good morning, my name is Nikhil Dhulekar. I'm from Maharashtra, India, and I'm a Senior QA Automation Engineer with over 6 years of experience in banking and fintech.

Since May 2025 I've been at Abu Dhabi Commercial Bank. Before that I worked at Coforge, at Tech Mahindra on HSBC payment systems, and at Devikas Software Solutions, where my automation journey started.

At ADCB, I own the UI automation for the bank's digital onboarding journey. It's a Playwright with TypeScript framework covering three digital products: CASA account opening, Credit Cards and Auto Loan. It runs across SIT, UAT and pre-production, in English and Arabic, on desktop browsers and mobile emulation. I built it on the Page Object Model with custom Playwright fixtures, JSON-driven scenario data, Allure reporting, and CI on GitHub Actions.

Alongside the UI, I automate the Auto Loan backend in Java with REST Assured. That covers the full workflow-engine flow, from the auth token through eligibility and employment to lead creation in the loan origination system. I also built internal tools for test data generation and business-rule validation.

What really excites me is using AI in testing.

- **Every day:** I use Claude and Cursor to draft test scripts from requirements, to triage failures by reading traces and logs, and to write documentation. I still review every line, but it makes my delivery much faster.
- **Beyond scripts:** I've also built an AI validation pipeline. It compares original and AI-generated images and videos against quality rules, using a fast model for the first pass and a stronger model for the second check, with a human approving the final result.

So my core is Playwright, Selenium, REST Assured, JMeter and Gatling, SQL, Kafka and CI/CD, with AI on top to make quality engineering faster and smarter.

I'm looking for a role where I can own automation at scale and help the team adopt AI in testing, and this position fits that well.

**Key numbers from my framework:**

| Fact | Value from your repo |
| --- | --- |
| Stack | Playwright 1.62, TypeScript, Node, dotenv, Allure 2.36 (allure-playwright) |
| Products | CASA, Credit Cards, Auto Loan |
| Page objects | 65 (Car 31, CASA 18, Cards 16) |
| Spec files / tests | ~30 spec files, 125+ test() blocks, multiplied by data-driven scenario profiles |
| Environments | SIT, UAT, PREPROD (ENV variable) |
| Languages | English and Arabic (LANG variable) |
| Browsers | Chromium, Firefox, WebKit, Pixel 5 (Mobile Chrome), iPhone 12 (Mobile Safari) |
| One Car E2E journey | ~2.5 to 5 minutes (backend-dependent); test timeout 10 min |
| Reports | Allure + HTML + JSON, trace/video/screenshot on, Word (.docx) evidence per journey |
| CI | GitHub Actions (npm ci, install browsers, run, upload report for 30 days) |

Open question for you: confirm your full-suite run time before the interview (for example "full Car regression with 10 workers in about X minutes").

## 1. Experience and project discussion

**Q1. Walk me through your experience and skills.** About 5.8 years in banking and fintech QA: Core Banking (the core banking system), Private Banking, HSBC systems, payment gateways and digital onboarding. Tools: Playwright (TypeScript), Selenium (Java), REST Assured, Postman, Cucumber, TestNG, Kafka, Jenkins, JIRA, PostgreSQL, BigQuery, JMeter, Appium. Currently at the bank I own onboarding UI automation and the Auto Loan API automation.

**Q2. Describe your recent project.** the bank digital onboarding journey. Customers open a CASA account, apply for a credit card, or apply for a car loan fully online: national ID scan, face verification, OTP, employment and income, offer and approval. Architecture: React web front end, a workflow engine workflows behind it, integrating the core banking system, the rules engine, middleware and the loan origination system. I am on the QA team; I own the Playwright framework, write and review specs, and share evidence with BAs and developers.

**Q3. Frameworks and tools, and your Playwright experience.** Playwright + TypeScript daily for onboarding; Selenium + TestNG in Java for the core banking system data setup (onboarding\_Automation\_PIL); REST Assured for APIs. In Playwright I built the fixtures, the base pages, the scenario-driven Car journey, the Allure setup and the multi-browser project matrix.

**Q4. Languages for automation?** TypeScript (Playwright), Java 8 (Selenium, REST Assured), some JavaScript and SQL.

**Q5 / Q6. How many tests, and execution time?** About 30 spec files and 125+ tests across CASA, Cards and Car, plus data-driven profiles from regression-scenarios.json that multiply the Car cases (NTB/ETB, Conventional/Islamic, STP/NSTP reasons manual-review reasons). One Car end-to-end journey takes about 2.5 to 5 minutes because real backend calls run. With `car:parallel:10` (10 workers) the regression finishes in a fraction of the serial time.

**Q7. Major Playwright challenges and fixes.**

1. Unpredictable backend timing — central TIMEOUTS enum, page transitions up to 3 minutes, test budget 10 minutes; no hard sleeps.
2. national ID and face scan cannot be done by a robot — E2E mode (`e2e=1` cookie + sessionStorage via `addInitScript`) and a page hook `window.__E2E_SET_ID_DATA__` that I call with mock JSON; fake camera via Chromium flags.
3. Random "Resume your application" prompts — a background watcher in the fixture clicks Resume and the journey continues.
4. Partner service outages — a watcher that screenshots and hard-fails at once, so a backend outage is never reported as a UI bug.
5. Tracing a failure to the backend — I read the app's console log, extract the applicationRef (work item) and stamp it on the Allure report and screenshot folder.

**Q8. Recent enhancements you built.** Allure environment info and a custom behaviour reporter; per-journey Word evidence document (docx library); screenshot folders renamed to NTB/ETB-STP/NSTP-applicationRef; the Continue-button gate check (`assertContinueDisabledWhileRequiredEmpty`); PREPROD support; tag-based npm scripts (@sanity, @car-regression, @ntb, @etb, @resume).

**Q9. Framework from scratch?** Yes, the Auto Loan layer: config file, fixture, 31 page objects, journey-flow class, scenario catalog, reporters. Steps: config and env → base page → page objects per screen → fixture to inject them → data layer → reporting → CI. Details in section 6.

**Q10. Test strategy document — key sections?** Scope and out of scope, test levels (UI E2E, API, regression, sanity), environments (SIT/UAT/PREPROD), test data approach (mock ID JSON, scenario catalog), entry/exit criteria, automation approach and tools, defect process in JIRA, risks (backend outages, data expiry), reporting and sign-off.

## 2. Playwright fundamentals and locators

**What is Playwright, key features?** Microsoft's open-source E2E framework. One API for Chromium, Firefox and WebKit; auto-waiting; web-first assertions that retry; browser contexts for isolation; built-in runner with fixtures, parallel workers, retries; trace viewer, video, screenshots; device emulation; network interception; API testing. I use most of these in onboarding.

**Playwright vs Selenium?**

|  | Playwright | Selenium |
| --- | --- | --- |
| Protocol | Persistent WebSocket (CDP / own protocol) | HTTP per command via WebDriver |
| Waiting | Auto-wait + retrying assertions | Manual explicit waits |
| Runner | Built-in (fixtures, parallel, retries, reports) | Needs TestNG/JUnit |
| Isolation | Cheap browser contexts | New driver per session |
| Debug | Trace viewer, inspector, codegen | Screenshots, logs |
| Mobile | Device emulation | Appium for real devices |

I use both: Selenium for the core banking system (legacy, Java team), Playwright for the modern onboarding web app.

**How does Playwright's architecture work?** The test code (Node) talks to a Playwright server over one WebSocket connection; the server drives the browser through its debugging protocol. Because the connection stays open, commands are fast and events (console, dialog, network) stream back — that is how my fixture listens to `page.on('console')` to capture the applicationRef.

**Browser vs BrowserContext vs Page?** Browser = the launched engine. BrowserContext = an isolated incognito-like profile (own cookies, storage, permissions). Page = a tab inside a context. In my fixture I call `page.context().grantPermissions(['camera'])` and `context().addCookies(e2e)` — that is context level, so every tab in the journey gets it.

**How does a context work / multiple users?** Each test gets a fresh context, so there is no leftover login or cookies. For two users (e.g. customer and back-office checker) I create two contexts from the same browser: `const c1 = await browser.newContext(); const c2 = await browser.newContext();` each with its own page.

**Locators vs selectors?** A selector is a string (CSS, XPath, text). A Locator is a lazy, auto-waiting, strict object built from it; it re-finds the element every time it is used, so no stale-element errors.

**Locator strategies available?** `getByRole`, `getByTestId`, `getByText`, `getByLabel`, `getByPlaceholder`, `getByAltText`, `getByTitle`, `locator('css or xpath=')`, plus `.filter()`, `.nth()`, `.first()`, `.or()`, `.and()`. In my framework: getByTestId about 140 times (developers add data-testid), getByRole about 55, getByText about 45, `.or()` about 27 for EN/AR or old/new UI variants, XPath only 5 times.

**Dynamic elements without XPath?** Stable data-testid first; role + accessible name; `.filter({ hasText })` or `.filter({ visible: true })`; regex names like `getByRole('button', { name: /continue/i })`; `.or()` for two possible states. Example from CarBasePage: `this.byTestId(testId).filter({ visible: true }).first()`.

**Element removed from DOM vs hidden?** Hidden: `await expect(loc).toBeHidden()` (passes if hidden or absent). Removed: `await expect(loc).toHaveCount(0)` or `await expect(loc).not.toBeAttached()`.

**Browser compatibility testing?** Projects in playwright.config.ts. I map one browser list (Chromium, Firefox, WebKit, Pixel 5, iPhone 12) into `cards-*` and `casa-*` projects, so `npm run cards:webkit` or `casa:mobile-chrome` runs the same specs on another engine.

**Different ways to locate elements?** See strategies above.

**getByRole vs getByText vs getByLabel vs getByPlaceholder vs locator()?** Role = by ARIA role and accessible name (best, user-facing). Text = visible text. Label = form field by its label. Placeholder = input by placeholder. locator() = raw CSS/XPath when nothing semantic exists.

**Dynamic attributes changing?** Avoid generated ids/classes; prefer testid/role; partial match `[data-testid^="continue"]`; regex text; anchor on a stable neighbour.

**Locate relative to another element?** Chain or filter: `page.getByTestId('row').filter({ has: page.getByText('Loan amount') })`. In my Congratulations page I find a label then its value: `labelEl.locator('xpath=following-sibling::*[1]')` and parent row with `xpath=..`. Playwright also has layout selectors like `:right-of()`.

**XPath in Playwright, when to prefer others?** `page.locator('xpath=//button[.="Replace"]')`. I use it only for DOM relationships (parent, following-sibling). Otherwise role/testid: faster, readable, survive layout changes, and work with Shadow DOM.

**Amazon "Sell" then "Amazon Pay"?**

```ts
await page.goto('https://www.amazon.in');
await page.getByRole('link', { name: 'Sell', exact: true }).click();
await expect(page).toHaveURL(/sell/);
const pay = page.getByRole('link', { name: /Amazon Pay/i }).first();
await pay.scrollIntoViewIfNeeded();
await expect(pay).toBeVisible();
```

If it is inside a menu, hover the menu first (`await page.getByText('All').click()`), then scope the search inside that panel.

## 3. Tabs, pop-ups, dialogs, uploads, downloads

**Multiple tabs or popups?** Start waiting before the click, then act:

```ts
const [newTab] = await Promise.all([
  page.context().waitForEvent('page'),
  page.getByRole('link', { name: 'Terms' }).click(),
]);
await newTab.waitForLoadState();
await expect(newTab).toHaveTitle(/Terms/);
```

**Purpose of context.waitForEvent('page')?** It resolves when any new page opens in that context — a target=\_blank link, window.open, or a page you open yourself.

**page.waitForEvent('popup') vs context.waitForEvent('page')?** `popup` fires only for pages opened by that specific page (its child). `context 'page'` fires for every new page in the context, whoever opened it. Use popup when you know the opener; context when the source is unclear.

**Switch between tabs?** `context.pages()` returns all open pages; keep references and call `await page1.bringToFront()`. Each Page object is independent, so you simply use the variable of the tab you want.

**Alerts, confirm, prompt?** Playwright auto-dismisses dialogs unless you listen. In my Car fixture: `page.on('dialog', async d => { log(d.type(), d.message()); await d.accept(); })` for the whole test. For a prompt: `d.accept('text')`. For one specific dialog: `page.once('dialog', d => d.dismiss())`.

**Upload a file — sample script.** From my Upload national ID page:

```ts
async uploadFrontSideFromLibrary(filePath: string) {
  await this.page.locator('input[type="file"]').first().setInputFiles(filePath);
}
async verifyFrontSideUploaded() {
  await expect.soft(this.page.getByRole('button', { name: 'Replace' }).first()).toBeVisible();
}
```

Back side uses `.nth(1)`; I also upload a single PDF (test_id.pdf) the same way.

**Hidden file input?** `setInputFiles` works on hidden inputs — no need to click. That is exactly our case: the visible button is a styled "Tap to upload", the real input is hidden. If there is no input (custom picker), use the file chooser:

```ts
const [chooser] = await Promise.all([
  page.waitForEvent('filechooser'),
  page.getByText('Upload').click(),
]);
await chooser.setFiles('testdata/SIT/car/id/test_id.pdf');
```

**Verify a download?**

```ts
const [download] = await Promise.all([
  page.waitForEvent('download'),
  page.getByRole('button', { name: 'Download' }).click(),
]);
expect(download.suggestedFilename()).toMatch(/\.pdf$/);
const file = 'downloads/' + download.suggestedFilename();
await download.saveAs(file);
expect(fs.existsSync(file)).toBeTruthy();
```

**Validate name or contents?** Name: `download.suggestedFilename()`. Contents: read the saved file (`fs.readFileSync`), check size > 0, or parse it (CSV text, PDF with pdf-parse, Excel with xlsx). Check `await download.failure()` is null.

**Upload 50 files efficiently with parallel workers?** Make it data-driven: one test per file generated in a loop, `test.describe.configure({ mode: 'parallel' })`, and `--workers=N`. Each worker gets its own context, so uploads do not collide. That is the same pattern as my Car specs: `for (const profile of getCarScenarioProfiles(...)) test(...)` with parallel mode and `npm run car:parallel:10`. If the input accepts multiple files, one call can also take an array: `setInputFiles([f1, f2, ...])`.

## 4. Assertions, waits and async

**What are assertions and where do you use them?** Checks that compare actual vs expected. In my framework they live inside page objects (verify methods) and the journey class: screen headings, pre-filled ID data, loan amounts, Continue button state, final STP/NSTP outcome.

**Assertion methods available?** Locator: `toBeVisible`, `toBeHidden`, `toBeEnabled`, `toBeDisabled`, `toHaveText`, `toContainText`, `toHaveValue`, `toHaveAttribute`, `toHaveCount`, `toBeChecked`. Page: `toHaveURL`, `toHaveTitle`, `toHaveScreenshot`. Generic: `toBe`, `toEqual`, `toBeTruthy`, `toBeLessThanOrEqual`. Modifiers: `expect.soft`, `expect.poll`, `.not`, custom message `expect(x, 'msg')`.

**toHaveText vs toContainText vs toHaveTitle vs toBeVisible?** toHaveText = full text match (string or regex). toContainText = substring. toHaveTitle = page title (page-level). toBeVisible = element is rendered and visible, text not checked.

**Auto-retrying vs generic assertions?** Locator/page assertions are async and retry until the timeout (default 5 s): `await expect(loc).toHaveText('Done')`. Generic ones check a value once: `expect(amount).toBe(5000)` — no await, no retry. I use generic ones for calculated values, e.g. my `verifyNumericAgainstContext` checks the displayed EMI within a tolerance of 10: `expect(Math.abs(displayed - expected)).toBeLessThanOrEqual(10)`.

Why I mostly use `expect.soft` (about 215 times): a loan journey is 10–12 screens. Soft assertions record a mismatch and let the journey continue, so one run reports every field defect, not only the first.

**Element not present in DOM?** `await expect(loc).toHaveCount(0)` or `not.toBeAttached()`.

**Validate search results?**

```ts
const results = page.getByTestId('search-result');
await expect(results.first()).toBeVisible();
expect(await results.count()).toBeGreaterThan(0);
for (const t of await results.allTextContents()) expect(t.toLowerCase()).toContain('auto');
```

I do the same in the employer search on the Employment screen: type the search text, then assert the bottom-sheet option with the employer name is visible.

**What is auto-waiting?** Before an action Playwright checks the element is attached, visible, stable (not animating), enabled and receives events. Only then does it click or fill. So no `sleep` is needed.

**Waiting mechanisms?** Auto-wait on actions; retrying assertions; `locator.waitFor({ state })`; `page.waitForURL`; `page.waitForLoadState`; `page.waitForResponse` / `waitForRequest`; `page.waitForFunction`; `waitForEvent`; `expect.poll` / `toPass`; and `waitForTimeout` (last resort). I use `waitFor({ state: 'visible', timeout: TIMEOUTS.MEDIUM })` in my base page and `waitForFunction` to wait for the E2E identity hook.

**waitForSelector vs waitForLoadState vs waitForTimeout?** waitForSelector waits for an element state (old style; now prefer `locator.waitFor`). waitForLoadState waits for load / domcontentloaded / networkidle. waitForTimeout is a fixed sleep — makes tests slow and flaky; only for debugging.

**Dynamically loaded elements?** Wait on the element or the API that feeds it: `await page.waitForResponse(r => r.url().includes('/eligibility') && r.ok())`, then assert. In onboarding, after Continue the backend may take minutes, so the next screen's heading is awaited with up to `TIMEOUTS.THREE_MINUTES`.

**Async operations in scripts?** Every Playwright call returns a Promise, so each is awaited in order. For parallel things I use `Promise.all` (click + wait for event) and `Promise.race` — my fixture races the test body against a partner-outage watcher, so an outage fails the test immediately.

**Always need async/await? Without them?** In TS/JS yes, practically: the API is Promise-based. You could chain `.then()`, but it is unreadable. Without await, the next line runs before the click finishes — the classic flaky bug. (Java and Python have sync APIs.)

**Why no await outside async, and why async doesn't make everything awaitable?** `await` pauses the surrounding function, which is only allowed if that function returns a Promise — that is what `async` declares. (Top-level await works only in ES modules.) `async` just wraps the function's return in a Promise; it does not change calls inside it — you must still write `await` before each asynchronous call, otherwise it runs un-awaited.

## 5. Test runner, fixtures, config and parallel execution

**What is the Playwright Test Runner, key features?** `@playwright/test`: test/describe/hooks, fixtures (dependency injection), parallel workers, retries, projects (browser matrix), tags and grep, reporters, trace/video/screenshot, web-first expect, `forbidOnly`, timeouts.

**What are fixtures and how do they work?** A fixture is setup + teardown a test asks for by name. Code before `use()` is setup, after it is teardown. Mine:

```ts
const test = base.extend<MyFixtures>({
  carPages: async ({ page }, use, testInfo) => {
    await page.context().grantPermissions(['camera']);
    page.on('dialog', d => d.accept());
    page.on('console', captureApplicationRef);
    await use(createAutoPages(page)); // test runs here
    // teardown: stop watchers, build docx evidence
  },
  testData: async ({}, use) => { await use(TestDataHelper); },
});
```

The spec just writes `async ({ carPages }) => ...` and gets all 31 page objects ready.

**Types of fixtures?** Built-in test-scoped: `page`, `context`, `browser`, `browserName`, `request`. Worker-scoped: `browser`, or custom with `{ scope: 'worker' }` (shared across tests in a worker, e.g. a login token). Custom test fixtures (my `carPages`, `casaPages`, `testData`). Option fixtures (values set per project) and `{ auto: true }` fixtures that run without being requested.

**beforeEach / afterEach / beforeAll / afterAll?** Each = runs around every test (fresh page, login, cleanup). All = once per worker per file (start server, create shared data). Note: with parallel workers, beforeAll runs once in each worker. In my framework I prefer fixtures over hooks because they are reusable across files and typed.

**test.describe vs test vs test.step?** describe = group (I build titles like `NTB DDA – <profile>`). test = one test case. step = a named sub-block inside a test that appears in the report and trace, e.g. `await test.step('Vehicle details', async () => {...})`.

**Configure the runner via playwright.config.ts?** I have two configs: `playwright.config.ts` (CASA + Cards) and `playwright.car.config.ts` (Car, run with `-c`). Key settings: `timeout: TIMEOUTS.TEN_MINUTES`, `testMatch '**/*.spec.ts'`, `fullyParallel: false`, `forbidOnly: !!process.env.CI`, `retries: CI ? 1 : 0`, `workers: CI ? 1 : undefined`, `outputDir` per run date, reporters (allure-playwright, html, json, custom), `use: { trace, video, screenshot: 'on', slowMo: 200 }`, and `projects`.

**Pass baseURL, timeout, retries, browser settings?** baseURL: from `config/config.json` per ENV, read by `getBaseUrl('car')` (it replaces `{lang}` with en/ar). ENV and LANG come from `.env` via dotenv, and a shell value wins: `ENV=PREPROD npx playwright test`. Timeouts: TIMEOUTS enum. Retries/workers: config + CLI (`--retries`, `--workers`). Browser: projects with `devices['iPhone 12']`, viewport, `launchOptions.args`.

**Screenshots on failure?** `use: { screenshot: 'only-on-failure' }`. I keep `'on'` because banking UAT needs evidence of every screen, plus my own `finalizePage()` screenshot per screen attached with `test.info().attach`.

**Video and trace?** `video: 'on' | 'retain-on-failure'`, `trace: 'on' | 'on-first-retry' | 'retain-on-failure'`. Mine: both `'on'`. To save disk in CI I'd switch to `retain-on-failure`.

**Parallel execution?** Workers = separate processes. Files run in parallel by default; inside a file, tests run in order unless `test.describe.configure({ mode: 'parallel' })` or `fullyParallel: true`. My Car specs set mode parallel, and I run `npm run car:parallel:10`.

**Role of workers?** Each worker is an OS process with its own browser; tests are shared out among workers. Workers never share state, so each test is isolated.

**workers vs fullyParallel?** workers = how many processes. fullyParallel = whether tests inside one file may also be split across them. I keep `fullyParallel: false` globally (CASA flows share OTP/test data) and opt in per file for Car.

**Configure max workers?** `workers: 4` or `'50%'` in config, or `--workers=10` on CLI`; I also keep separate npm scripts (car:parallel:2, car:parallel:10).`

**Control parallel limits?** `workers` number, `mode: 'serial'` for dependent tests, `test.describe.configure({ mode: 'default' })`, CI set to 1 worker, and `--shard=1/3` to split across machines.

**Challenges in parallel runs and fixes?** Shared test data (same national ID used twice → "application already exists"), OTP and backend rate limits, environment slowness under load, and file-name collisions in screenshots. Fixes: unique data per profile (each scenario row carries its own ID/mobile; random email/phone generator), unique output folders by timestamp + applicationRef, tuned worker count (2 locally headed, 10 headless), retries only in CI.

**Shared test data and app state in parallel?** No shared mutable state: each test has its own context, its own data row, and state lives on the page (`carJourneyState(page)`), not in globals. Read-only data (JSON catalogs) can be shared.

**Reduce overall execution time?** Parallel workers and sharding; skip UI steps via E2E mode/mocks (ID scan by hook instead of camera); API for data setup; run @sanity on every build and full regression nightly; headless in CI; remove fixed sleeps; reuse login with storageState.

**Optimise 50 file-upload scenarios?** One parameterised test, parallel mode, many workers; set files directly with `setInputFiles` (no picker UI); seed the pre-upload steps by API or storageState; small test files; assert on the upload response instead of waiting for heavy UI.

## 6. Debugging, reporting, flaky tests, framework design and POM

**Debugging methods and tools?** Playwright Inspector (`--debug` or `PWDEBUG=1`), `await page.pause()`, Trace Viewer (`npx playwright show-trace trace.zip`), UI mode (`--ui`), headed + slowMo (I use `slowMo: 200`), VS Code extension breakpoints, codegen, console/network listeners, DevTools (my car config opens them when `DEVTOOLS=1`).

**Troubleshoot a failed test?**

1. Read the error and the Allure step that failed. 2. Open the trace: DOM snapshot before/after, network, console. 3. Check the video and my per-screen screenshots. 4. Take the applicationRef from the report and check the backend (workflow-engine flow / logs) — is it the app, the data or the environment? 5. Re-run headed with `--debug`. 6. Fix the locator/wait/data, or raise a JIRA defect with the evidence.

**Passes locally, fails in Jenkins?** Usually: headless vs headed, smaller viewport, slower CI machine, different env/secrets, parallel data clash, missing browser deps, timezone/locale. Steps: download the trace and video artifact, run locally with `CI=1` and headless, compare env variables, check `npx playwright install --with-deps` ran, reduce workers, look for time-based waits.

**Inspector, Trace Viewer, DevTools?** Inspector = step through each action live and try locators. Trace Viewer = post-mortem timeline of actions with DOM snapshots, network and console — my main tool since `trace: 'on'`. DevTools = inspect DOM, console, network live; I read the onboarding decrypted API response logs there before I automated that capture in the fixture.

**Screenshots for failed tests?** Config `screenshot: 'only-on-failure'` (mine is `'on'`), plus manual `page.screenshot()` and `testInfo.attach()` in afterEach or fixture teardown when `testInfo.status !== testInfo.expectedStatus`.

**Handle flaky tests?** Find the cause instead of hiding it: use the trace, run with `--repeat-each=10`, check Allure history. Fix waits (web-first assertions, wait for the API response), stabilise locators, isolate data. Retries only in CI (`retries: 1`) and Playwright marks those as "flaky" in the report so they stay visible. Tag known-unstable ones with `test.fixme` and track in JIRA.

**Common reasons for flakiness and prevention?** Hard sleeps; non-retrying assertions on async UI; animations/loading spinners (my `waitForVisualStability` waits for spinners to clear); shared data; environment outages; random pop-ups. Prevention examples in my repo: background resume-prompt watcher, partner-outage hard-fail (so outages are not "flaky UI"), TIMEOUTS enum, unique data per scenario.

**Analyse reports and root cause?** Allure: each test shows ENV, language, browser, applicationRef as parameters, steps, screenshots, video and trace. HTML report per run folder. JSON report for scripts. Group failures by step and error message: same step across many tests = app or environment issue; one test only = data or script.

**Design a framework from scratch?**

1. Install `@playwright/test`, TypeScript, dotenv, allure-playwright. 2. Config: env-driven base URL, timeouts, reporters, projects. 3. BasePage with common actions and waits. 4. Page objects per screen. 5. Custom fixtures to inject pages and data. 6. Test data JSON per env and language. 7. Utilities (logger, calculations, random data). 8. Tags + npm scripts. 9. Reports and evidence. 10. CI pipeline + PR template + README.

**Architecture and folder structure of your framework?**

```
bank-onboarding-web-automation/
  config/config.json        base URL per ENV and product
  fixtures/car|casa|cards   custom test fixtures
  pages/car|casa|cards      65 page objects
  tests/car|casa|cards      spec files
  testdata/SIT|UAT/<product>/  JSON data, en/ar language files, mock ID/passport
  utils/                    BasePage, enums, config reader, env, logger, docx, reporters
  scripts/                  data builders, run-command generator
  playwright.config.ts      CASA + Cards
  playwright.car.config.ts  Auto Loan
  .github/workflows         CI
```

Flow: spec → fixture → journey class → page objects → BasePage helpers → Playwright.

**POM in Playwright?** One class per screen, holding its locators and actions. Example layering: `BasePage` (common-method.ts) → `CarBasePage` (car helpers) → `CarVehicleDetailsPage`. A `CarPages` container plus a factory `createAutoPages(page)` builds all 31, and the fixture hands them to the test. Specs read like business steps: `journey.startApplication(); journey.verifyIdentity(); journey.completeVehicleAndEmployment();`.

**Reusable methods and common utilities?** BasePage: `navigate`, `finalizePage` (screenshot + attach), `waitForVisualStability`, `select_Bottom_Sheet_Option`, `enterOtp`, `idScan`, `scrollToEnd`. CarBasePage: `byTestId`, `clickPrimaryContinue`, `readVisibleText`, `assertContinueDisabledWhileRequiredEmpty`. Utils: loan calculations, logger, random email/phone generator, config reader.

**Manage and access test data files?** `testdata/<ENV>/<product>/` JSON. `testdataHelper.ts` picks the folder from ENV (SIT has its own; UAT and PREPROD share), loads `common-data.json` + `regression-scenarios.json` and exposes typed scenarios (`CarLendingScenario`: customerType, loanType, nstpReason, idNumber, employerChange, tenure, down payment rules...). Language labels come from `en/` or `ar/languageInputFile.json`. Fixture gives it to tests as `testData`.

**External libraries for test data?** Mostly no — Node `fs` + `JSON.parse` is enough and typed with TypeScript. dotenv for env variables. For Excel I would use `xlsx`; for fake data, `@faker-js/faker` (I wrote a small random email/phone generator instead). docx library to write evidence documents.

**Environment-specific configuration?** `ENV` = SIT / UAT / PREPROD and `LANG` = en / ar in `.env`; `run-time-env.ts` validates ENV and lets a shell value override .env. `config.json` holds base URLs per env and product; test data folders per env. One command switches everything: `ENV=UAT LANG=ar npm run car:regression`. `.env` is in .gitignore.

**Authentication and session reuse?** Standard way: log in once in a setup project, save `context.storageState({ path: 'auth.json' })`, then `use: { storageState: 'auth.json' }` for all tests. onboarding is a fresh customer onboarding with OTP, so there is no login to reuse; instead E2E mode is set once per context with a cookie and `addInitScript` (sessionStorage), and resume flows reuse the same mobile/ID to continue a saved application.

## 7. JavaScript and TypeScript fundamentals

**Why JavaScript instead of TypeScript?** Correct the premise politely: "My framework is in TypeScript, not JavaScript." Then give the next answer.

**Why TypeScript for a framework?** Type safety catches mistakes at compile time (wrong page-object method, missing data field); IntelliSense on 65 page objects; refactoring is safe; self-documenting data. Example: my `CarLendingScenario` type means a typo like `customerTyp` in a scenario fails before the run, and `customerType: 'NTB' | 'ETB'` only accepts valid values.

**JavaScript vs TypeScript?** TS is a superset of JS that adds static types, interfaces, enums, generics and access modifiers; it compiles to JS. JS is dynamically typed and errors show at runtime. Playwright runs TS directly (it transpiles for you).

**What is a Promise?** An object for a value that will arrive later. States: pending, fulfilled, rejected. Every Playwright action returns one.

**What is an asynchronous operation?** Work that finishes later without blocking the thread — network calls, file reads, timers, browser actions. JS continues and handles the result when ready.

**async vs await?** `async` marks a function so it always returns a Promise. `await` (only inside async) pauses that function until a Promise settles and gives its value.

**Purpose of then()?** Registers a callback for when the Promise is fulfilled (second argument or `.catch()` for rejection). Returns a new Promise, so calls can chain. `await` is the cleaner syntax for the same thing.

**Callback function with a Playwright example?** A function passed to another function to be called later:

```ts
page.on('dialog', async dialog => { await dialog.accept(); });
```

The arrow function is the callback; Playwright calls it each time a dialog appears. My fixture does the same with `page.on('console', msg => ...)`.

**Arguments passed to callbacks in Playwright?** The event object for that event: `dialog` → Dialog, `console` → ConsoleMessage (`msg.text()`, `msg.type()`, `msg.args()`), `request`/`response` → Request/Response, `download` → Download, `popup` → Page. Fixture callbacks get `(fixtures, use, testInfo)`; test callbacks get `({ page, carPages }, testInfo)`.

**Promise.all vs Promise.allSettled?** `all` rejects as soon as any one fails (fail-fast) and returns all values if all pass. `allSettled` waits for every Promise and returns each status, never rejects. I use `Promise.all` for Allure labels in the fixture and click + waitForEvent; `allSettled` is good for cleanup where every step must run.

**push vs pop vs shift?** push adds to the end, pop removes from the end, shift removes from the start (unshift adds to the start). All change the original array.

**Duplicate characters in a string?**

```ts
function duplicates(s: string): string[] {
  const count = new Map<string, number>();
  for (const ch of s) count.set(ch, (count.get(ch) ?? 0) + 1);
  return [...count].filter(([, n]) => n > 1).map(([ch]) => ch);
}
console.log(duplicates('automation')); // ['a', 't', 'o']
```

**Format the current date as "17th October 2026"?**

```ts
function formatDate(d = new Date()): string {
  const day = d.getDate();
  const suffix = day % 10 === 1 && day !== 11 ? 'st'
    : day % 10 === 2 && day !== 12 ? 'nd'
    : day % 10 === 3 && day !== 13 ? 'rd' : 'th';
  const month = d.toLocaleString('en-GB', { month: 'long' });
  return `${day}${suffix} ${month} ${d.getFullYear()}`;
}
await expect(page.getByTestId('application-date')).toHaveText(formatDate());
```

## 8. Practical coding scenarios

All use `import { test, expect } from '@playwright/test';`. In my repo the import comes from the fixture instead (`../../fixtures/car/car-base-fixture`).

**Login page.**

```ts
test('valid login', async ({ page }) => {
  await page.goto('https://example.com/login');
  await page.getByLabel('Username').fill(process.env.APP_USER!);
  await page.getByLabel('Password').fill(process.env.APP_PASS!);
  await page.getByRole('button', { name: 'Login' }).click();
  await expect(page).toHaveURL(/dashboard/);
  await expect(page.getByRole('heading', { name: /welcome/i })).toBeVisible();
});
```

Credentials from env variables, never hard-coded.

**Upload a file and verify.**

```ts
test('upload', async ({ page }) => {
  await page.goto('/upload');
  await page.locator('input[type="file"]').setInputFiles('testdata/sample.pdf');
  await page.getByRole('button', { name: 'Upload' }).click();
  await expect(page.getByText('sample.pdf')).toBeVisible();
  await expect(page.getByText(/uploaded successfully/i)).toBeVisible();
});
```

**Download a file and validate.**

```ts
test('download', async ({ page }) => {
  await page.goto('/reports');
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: 'Download' }).click(),
  ]);
  const path = `downloads/${download.suggestedFilename()}`;
  await download.saveAs(path);
  expect(download.suggestedFilename()).toMatch(/\.pdf$/);
  expect(fs.statSync(path).size).toBeGreaterThan(0);
});
```

**Search a keyword and validate results.**

```ts
test('search', async ({ page }) => {
  await page.goto('https://playwright.dev');
  await page.getByRole('button', { name: 'Search' }).click();
  await page.getByPlaceholder('Search docs').fill('locator');
  const results = page.locator('.DocSearch-Hit');
  await expect(results.first()).toBeVisible();
  await expect(results.first()).toContainText(/locator/i);
});
```

**YouTube: search, open first result, play.**

```ts
test('youtube', async ({ page }) => {
  await page.goto('https://www.youtube.com');
  await page.getByRole('combobox', { name: 'Search' }).fill('Playwright tutorial');
  await page.keyboard.press('Enter');
  await page.locator('ytd-video-renderer a#video-title').first().click();
  const video = page.locator('video');
  await expect(video).toBeVisible();
  await expect.poll(() => video.evaluate((v: HTMLVideoElement) => v.currentTime)).toBeGreaterThan(0);
});
```

Mention: accept the cookie banner if shown; the `paused` property or currentTime proves it is playing.

**New tab, navigate, validate title.**

```ts
test('new tab', async ({ context }) => {
  const tab = await context.newPage();
  await tab.goto('https://playwright.dev');
  await expect(tab).toHaveTitle(/Playwright/);
});
```

**Multiple tabs and switching.**

```ts
test('switch tabs', async ({ page, context }) => {
  await page.goto('https://example.com');
  const [child] = await Promise.all([
    context.waitForEvent('page'),
    page.getByRole('link', { name: 'More information' }).click({ modifiers: ['ControlOrMeta'] }),
  ]);
  await child.waitForLoadState();
  await expect(child).toHaveURL(/iana/);
  await page.bringToFront();          // back to the first tab
  await expect(page).toHaveTitle(/Example/);
  console.log(context.pages().length); // 2
});
```

**Duplicate characters in a string (as a test).**

```ts
test('duplicates', () => {
  const s = 'automation';
  const seen = new Set<string>(), dup = new Set<string>();
  for (const ch of s) (seen.has(ch) ? dup : seen).add(ch);
  expect([...dup]).toEqual(['a', 't', 'o']);
});
```

## 9. API automation and REST Assured

**Your experience with API automation?** At my current bank I built a Java 8 REST Assured project for the Auto Loan journey. It chains the full workflow-engine flow: fetch token → lead creation → eligibility → employment → loan-origination (LOS) lead → loan details, with branching for NTB/ETB and Conventional/Islamic products and field-level rules. I also validate workflow JSON output against Excel-defined default mappings for NTB, and do Postman exploratory testing. Earlier: SOAP utilities for the core banking system.

**Activities in API automation?** Read the API contract (Swagger/mapping sheet); design positive, negative and boundary cases; set up auth tokens; chain requests passing values (leadId, applicationRef) between calls; validate status, headers, body, schema and business rules; data-driven runs; DB checks (PostgreSQL) to confirm persistence; report and raise defects; run in CI.

**Validate status, headers and body?** Status code (200/201/400/401...), headers (Content-Type, correlation id), body fields with JSONPath/Hamcrest (`body("data.status", equalTo("APPROVED"))`), schema with `matchesJsonSchemaInClasspath`, response time (`time(lessThan(3000L))`), and cross-check values against the request and DB. In Playwright I can do the same with the `request` fixture: `const res = await request.post(url, { data }); expect(res.status()).toBe(200); expect(await res.json()).toMatchObject({ status: 'OK' });`.

**Tools and libraries?** REST Assured, TestNG, Jackson/Gson for POJOs, Hamcrest, JSON schema validator, Postman (collections + environments, Newman), Playwright APIRequestContext, SoapUI for SOAP, Kafka for event checks, PostgreSQL/BigQuery for data validation, JMeter/Gatling for load.

**Sample REST Assured script validating status code.**

```java
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;

public class LeadApiTest {

    @Test
    public void createLead_returns201() {
        String token = given()
            .contentType(ContentType.URLENC)
            .formParam("grant_type", "client_credentials")
            .formParam("client_id", System.getenv("CLIENT_ID"))
            .formParam("client_secret", System.getenv("CLIENT_SECRET"))
        .when()
            .post("https://api.example.com/oauth/token")
        .then()
            .statusCode(200)
            .extract().path("access_token");

        given()
            .baseUri("https://api.example.com")
            .header("Authorization", "Bearer " + token)
            .contentType(ContentType.JSON)
            .body("{\"customerType\":\"NTB\",\"product\":\"CAR_LOAN\"}")
        .when()
            .post("/leads")
        .then()
            .statusCode(201)
            .header("Content-Type", containsString("application/json"))
            .body("data.leadId", notNullValue())
            .time(lessThan(5000L));
    }
}
```

Say: given = request setup, when = action, then = validation. Secrets come from environment variables. In my real project each step's output (token, leadId) is passed to the next request.

**Final tip for tomorrow** For every question: one-line definition, then "in my framework..." with a concrete example from this doc. If you don't know something, say how you would find out (docs, trace, a quick spike) — never bluff.
