# JD Interview Questions — Playwright/TS role + BFSI Test Automation role + resume

## 1. Playwright framework and flake reduction (JD: Playwright/TypeScript)

**How would you scale a Playwright suite from 50 to 1,000 tests?**
Keep one framework, many specs. Page objects plus custom fixtures, so a spec only states business steps. Tag tests (`@sanity`, `@regression`) and run the right set per pipeline stage. Parallel workers on each machine and `--shard=1/4` across CI machines. Test data per test (never shared), API-based setup instead of UI clicks, and `storageState` to skip repeated logins. Review flaky-test reports every week.

**How do you mock or stub a network call in Playwright?**
`page.route()` intercepts requests:
```ts
await page.route('**/api/eligibility', route =>
  route.fulfill({ status: 200, json: { eligible: false, reason: 'DBR exceeded' } }));
```
`route.abort()` simulates a network failure, `route.continue({ headers })` changes the request, and `route.fetch()` lets you change a real response. I use it to test error screens and edge cases the backend can't produce on demand.

**How do you wait for or assert on an API call the page makes?**
```ts
const [res] = await Promise.all([
  page.waitForResponse(r => r.url().includes('/loan/submit') && r.request().method() === 'POST'),
  page.getByRole('button', { name: 'Submit' }).click(),
]);
expect(res.status()).toBe(200);
expect(await res.json()).toMatchObject({ status: 'SUBMITTED' });
```

**What makes a locator resilient?**
User-facing and stable: `getByRole` with an accessible name, `getByLabel`, `getByTestId` (agree a `data-testid` convention with developers). Avoid long CSS/XPath chains, indexes like `nth(3)` and auto-generated classes. Scope inside a parent (`card.getByRole('button', { name: 'Copy' })`). Playwright locators are strict, so an ambiguous match fails loudly instead of clicking the wrong element.

**Top causes of flaky tests and how you remove them.**
1. Hard waits: replace with web-first assertions (`await expect(x).toBeVisible()`).
2. Shared data: unique data per test.
3. Test order dependency: every test sets up its own state.
4. Animations or slow backend: wait for the response or a loading spinner to disappear.
5. Environment outages: detect them and fail with a clear message, not as a UI bug.
I track flakiness with `--repeat-each=20` locally and the Playwright "flaky" status in CI (passed on retry).

**How did you speed up execution?**
Parallel workers plus sharding, API data setup instead of UI, `storageState` login reuse, blocking heavy third-party calls with `page.route`, running headless in CI, smaller focused specs, and running only `@sanity` on each commit with full regression nightly.

**Visual testing in Playwright?**
`await expect(page).toHaveScreenshot('home.png', { maxDiffPixels: 100 })`. The first run creates the baseline; later runs compare. Mask dynamic parts with the `mask: [locator]` option, and update baselines with `--update-snapshots`.

**How do you handle authentication across many tests?**
A setup project logs in once and saves `storageState`; other projects depend on it and reuse the saved cookies. Different roles get different state files (`maker.json`, `checker.json`).

**Page Object Model vs fixtures: why both?**
POM holds locators and actions for one screen. Fixtures create and inject those objects (and data, logins, API clients) into every test with setup and teardown, so tests have no boilerplate.

## 2. CI/CD quality gates (GitHub Actions, GitLab CI, Jenkins)

**How do you run Playwright on every commit?**
A pipeline job: install dependencies, install browsers, run tests headless, publish the report, and fail the pipeline if tests fail (that is the quality gate, so a merge request can't merge on red).

**Show a GitHub Actions workflow.**
```yaml
name: e2e
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix: { shard: [1, 2, 3, 4] }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20 }
      - run: npm ci
      - run: npx playwright install --with-deps
      - run: npx playwright test --shard=${{ matrix.shard }}/4
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: report-${{ matrix.shard }}, path: playwright-report }
```

**And GitLab CI?**
```yaml
e2e:
  image: mcr.microsoft.com/playwright:v1.49.0-jammy
  stage: test
  parallel: 4
  script:
    - npm ci
    - npx playwright test --shard=$CI_NODE_INDEX/$CI_NODE_TOTAL
  artifacts:
    when: always
    paths: [playwright-report/]
    expire_in: 14 days
```
The official Playwright Docker image already has browsers, which makes jobs faster and identical to local runs.

**And Jenkins?**
A `Jenkinsfile` with stages Checkout → Install → Test → Report. Run inside the Playwright Docker image, use `junit 'results.xml'` (Playwright's junit reporter) so Jenkins shows pass/fail trends, and publish the HTML or Allure report.

**Where do secrets (passwords, tokens) go?**
In CI secret variables (GitHub Secrets, GitLab masked variables, Jenkins credentials), read through `process.env`. Never in the repo; `.env` stays in `.gitignore`.

**Which tests run at which stage?**
Commit / merge request: lint + `@sanity` (minutes). Nightly: full regression on all browsers. Before release: regression + API + smoke on the staging environment.

**A test passes locally but fails in CI. What do you check?**
Headless vs headed, viewport size, slower CI machine (timeouts), missing environment variables, test data clash from parallel runs, timezone/locale. Download the trace from the CI artifact and open it with `npx playwright show-trace`.

## 3. API and data verification (REST, JSON, SQL)

**How do you test REST APIs with Playwright?**
The `request` fixture:
```ts
test('create lead', async ({ request }) => {
  const res = await request.post('/api/leads', { data: { customerType: 'NTB', amount: 80000 } });
  expect(res.status()).toBe(201);
  const body = await res.json();
  expect(body).toMatchObject({ status: 'CREATED' });
  expect(body.leadId).toBeTruthy();
});
```
Same runner, same reports as UI tests. I also use it to create data before a UI test.

**What do you check in an API test?**
Status code, response time, headers (content type, correlation id), body fields and types, schema, business rules (e.g. eligible amount ≤ salary × multiplier), negative cases (missing fields → 400, no token → 401, wrong role → 403), and data persisted in the database.

**How do you validate a JSON schema?**
With a schema validator such as Ajv in TypeScript (`ajv.compile(schema)(body)`) or `matchesJsonSchemaInClasspath` in REST Assured. It catches renamed or missing fields that value checks can miss.

**How do you chain API calls?**
Extract a value from one response and pass it on: token → create lead → eligibility (leadId) → employment → loan details. I built this chain for a loan workflow in Java with REST Assured, including different branches for new vs existing customers.

**How do you verify data in the database from a test?**
After the UI or API step, query the database and compare:
```ts
const { rows } = await db.query('SELECT status, amount FROM loan_application WHERE app_ref = $1', [appRef]);
expect(rows[0]).toEqual({ status: 'SUBMITTED', amount: '80000.00' });
```
Using the `pg` client for PostgreSQL. Read-only test user, parameterised queries (never string-concatenated SQL).

**SQL questions to expect.**
- Second highest salary: `SELECT MAX(salary) FROM emp WHERE salary < (SELECT MAX(salary) FROM emp);`
- Duplicates: `SELECT email, COUNT(*) FROM customer GROUP BY email HAVING COUNT(*) > 1;`
- INNER JOIN = matching rows only; LEFT JOIN = all left rows + matches (NULL if none).
- WHERE filters rows before grouping; HAVING filters groups after.
- DELETE removes rows (can roll back); TRUNCATE empties the table fast; DROP removes the table.

**PUT vs PATCH vs POST? Status codes 200/201/204/400/401/403/404/409/500?**
POST creates, PUT replaces the whole resource, PATCH updates part of it. 200 OK, 201 Created, 204 No Content, 400 bad request, 401 not authenticated, 403 authenticated but not allowed, 404 not found, 409 conflict (e.g. duplicate), 500 server error.

## 4. Git, Jira and collaboration

**Your Git workflow?**
Feature branch from `main` (`feature/loan-eligibility-tests`), small commits, push, open a pull/merge request, code review, CI must pass, squash merge. Rebase on `main` before merging to keep history clean.

**How do you resolve a merge conflict?**
`git pull --rebase origin main`, open the conflicted files, keep the right changes between the `<<<<<<<` / `>>>>>>>` markers, run the tests, `git add`, `git rebase --continue`, push.

**merge vs rebase? `git stash`? `git cherry-pick`?**
Merge keeps both histories with a merge commit; rebase replays your commits on top for a straight history (never rebase shared branches). Stash parks unfinished changes. Cherry-pick copies one commit to another branch (e.g. a fix into a release branch).

**Defect life cycle in Jira?**
New → Assigned → In Progress → Fixed → Ready for Retest → Closed, or Reopened if it fails retest; also Rejected / Duplicate / Deferred. A good bug has steps, expected vs actual, environment, test data, logs, trace or screenshot, severity and priority.

**Severity vs priority?**
Severity = impact on the system; priority = how soon to fix. A typo in the bank's logo on the home page: low severity, high priority. A crash in a rarely used admin report: high severity, lower priority.

**How do you turn a complex business flow into automated tests?**
Walk the flow with the BA and developer, draw the paths (happy path, each decision branch, error paths), agree expected results, pick the high-value paths for automation, and get the BA to review the scenario list. For a loan journey that meant branches like new vs existing customer, product type, and straight-through vs manual-review outcomes.

**A developer says "it's not a bug". What do you do?**
Show evidence (trace, video, logs, the requirement line), and if the requirement is unclear, bring the BA or product owner in to decide. The goal is the right behaviour, not winning.

## 5. BFSI and non-functional testing (JD: Test Engineer, BFSI)

**Script-based vs model-based automation?**
Script-based: tests are code (Selenium, Playwright), very flexible, needs coding skill. Model-based (Tosca): you scan the application once into reusable modules and build tests by combining them with data, less code and easier for non-coders. My Playwright page objects follow the same idea: one model per screen, reused by many tests.

**Have you used UFT, Tosca, LoadRunner or NeoLoad?**
Be honest: "Not in production, but the concepts map directly: UFT's object repository = my page objects, Tosca modules + test case design = POM + data-driven scenarios, LoadRunner/NeoLoad = what I do in JMeter and Gatling (scripts, correlation, scenarios, analysis). I pick up tools fast; I moved from Selenium to Playwright on a live project."

**Keyword-driven vs data-driven vs hybrid framework?**
Keyword-driven: steps are keywords in a table (`Login`, `EnterAmount`) mapped to code. Data-driven: the same script runs over many data rows. Hybrid: both, plus page objects. My frameworks are hybrid: page objects + JSON scenario catalogues that drive many customer types through one journey.

**How do you choose test cases for the automated regression baseline?**
High business risk (payments, loan approval, onboarding), run every release, stable UI, many data combinations, painful to run by hand. Leave out one-time tests, very unstable screens and tests needing human judgment.

**How do you automate test data preparation?**
API calls to create customers and accounts, SQL inserts or lookups for existing data, a data generator for unique IDs, emails and phone numbers, and mock JSON for identity documents. In core banking I automated customer (CIF) creation through the UI with Selenium so testers get fresh data on demand.

**Load vs stress vs soak vs spike testing?**
Load: expected peak users, check SLAs. Stress: beyond peak until it breaks, find the limit. Soak (endurance): normal load for hours, find memory leaks. Spike: sudden jump in users, check recovery.

**How do you plan a performance test?**
Agree SLAs (e.g. 95% of loan submissions under 3 s at 200 users), build the workload model from production volumes, prepare data, script the flows (JMeter/Gatling) with correlation for tokens/session IDs, ramp up gradually, monitor server CPU/memory/DB, then report response-time percentiles (90th/95th), throughput, error rate and bottlenecks.

**JMeter basics they may ask.**
Thread Group (users, ramp-up, loop), HTTP samplers, CSV Data Set Config for data, extractors (JSON/Regex) for correlation, assertions, timers for think time, listeners for results. Run large tests in non-GUI mode (`jmeter -n -t plan.jmx -l results.jtl`) and distributed for high load.

**What is failover and recovery testing?**
Under load, deliberately fail a component (kill an app node, switch the database to standby, drop a network link) and check: the system switches over within the agreed time, no transactions are lost or duplicated, users see a clean error or retry, and everything recovers when the component returns. In banking, data integrity after failover matters most (no double debit).

**Explain an end-to-end banking flow you tested.**
Digital loan: customer applies online → ID scan and face check → eligibility rules engine → employment and income → loan offer → loan origination system → approval (straight-through) or manual review → account and disbursement in core banking. I tested the UI journey with Playwright and the backend chain with API tests.

**What is special about testing in banking?**
Regulation and audit evidence, masked production-like data, many integrated systems (core banking, rules engine, payment switches), batch jobs (end of day, interest), maker-checker approvals, and strict environments with downtime windows.

**How do you estimate automation effort?**
Break scope into scripts and rate each simple / medium / complex (e.g. 2 / 4 / 8 hours), add framework setup, test data, review, CI integration, and 15–20% for maintenance and risk. Re-estimate after the first sprint using real numbers.

**What would you bring to a Testing Centre of Excellence?**
Shared reusable libraries and templates, coding standards and review checklists, metrics (automation coverage, pass rate, flaky rate, execution time), a CI template every team can copy, and pilots of new ideas such as AI-assisted test generation and self-healing locators.

**SDLC: Waterfall vs Agile vs DevOps — where does testing fit?**
Waterfall: testing is a phase after build. Agile: testing every sprint, automation in the same sprint as the feature. DevOps: tests run automatically in the pipeline on every change (shift left), with monitoring in production (shift right).

## 6. Questions from your resume

**Tell me about yourself.**
"I'm a Senior QA Automation Engineer with about 5.8 years in banking and fintech. I design and maintain automation frameworks — Playwright with TypeScript for digital onboarding and loan journeys, Selenium with Java for core banking, and REST Assured for API chains — running in CI. I've worked across core banking, private banking, payment gateways and digital onboarding, and I also do performance testing with JMeter and Gatling."

**How have you tested Kafka?**
Produce a test event to a topic and assert the consumer's result (database row, API state, next event), or consume from an output topic and check the message: key, schema, fields, order. Watch for async timing: poll with a timeout instead of sleeping.

**What did you do with BigQuery?**
Data validation: compare source vs target counts and values with SQL after a pipeline run, check for duplicates, nulls and wrong transformations, and automate those checks as scheduled queries or tests.

**Appium experience?**
iOS app automation: desired capabilities, locating by accessibility id, gestures, running on simulators and real devices. Same POM idea as web.

**JMeter vs Gatling?**
JMeter: GUI-based, huge plugin ecosystem, easy for any tester. Gatling: tests are code (Scala/Java/Kotlin), very efficient for high load, nice HTML reports, fits code review and CI.

**Cucumber BDD: when is it worth it?**
When BAs or business users read or write the scenarios (Given/When/Then in feature files, step definitions in code). If only engineers read tests, plain Playwright/TestNG tests are simpler.

**TestNG vs JUnit?**
Both are Java test runners. TestNG adds groups, dependencies, data providers, parallel suites via `testng.xml`, and listeners (retry, reporting), which suits large suites; JUnit 5 is simpler and also supports parameterised and parallel tests.

**Biggest challenge in your current project?**
"Unpredictable backend timing and outages in a multi-system loan journey made tests flaky. I added proper waits on backend responses, a watcher that fails fast with a clear 'partner service unavailable' message, and captured the application reference from the app logs so every failure could be traced in the backend in minutes."

**Why are you looking for a change, and why this role?**
Positive and forward-looking: "I want to work on automation at a larger scale, with modern Playwright and CI practices, in a regional team where I can grow into framework ownership." Never criticise the current employer.

**Do you have questions for us?**
"What does your current automation stack and pipeline look like?", "What is the biggest quality challenge the team is facing?", "How do you measure success for this role in the first 3 months?"
