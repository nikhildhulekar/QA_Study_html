# What's New in Playwright 1.66 — interview talking points

## Playwright 1.66 (latest release)

**What's new in Playwright 1.66, in one line each?**
1. Retries can depend on the error message, and a new `'deferred'` retry strategy.
2. Web servers can be configured per project.
3. `locateOnlyVisible` makes locators ignore hidden elements.
4. `connectOverCDP()` can attach to your real Chrome profile through the Playwright Extension.
5. Chromium can record MP4 video without FFmpeg.
6. Smaller additions: Blink mode for screenshot diffs, JUnit file paths, background pages, and new info on projects and locks.
→ **Interview line:** "I follow the release notes each version. 1.66 is mostly about smarter retries and less config noise, which directly helps flaky-test control."

**How do conditional retries work?**
`retries` (in the config, a project, or `test.describe.configure()`) can now be a list of rules. Each rule has a `count` and an optional `condition` regex matched against the error message. The highest matching count wins, based on the latest failed attempt:
```ts
export default defineConfig({
  retries: [
    { count: 1 },
    { count: 3, condition: /Target crashed|worker process exited unexpectedly/ },
  ],
});
```
→ **Interview line:** "Infrastructure errors get more retries; real assertion failures get one, so genuine bugs aren't hidden by blind retries. In my loan journeys I'd give backend-timeout errors extra retries and keep business-rule failures at one."

**What is the `'deferred'` retry strategy?**
`retryStrategy: 'deferred'` puts failed tests at the back of the queue, after the tests that haven't run yet. Unlike `'isolated'`, deferred retries can still run in parallel up to the worker limit:
```ts
export default defineConfig({ retries: 2, retryStrategy: 'deferred' });
```
→ **Interview line:** "A temporary backend blip often clears by the time the retry runs at the end, and the suite doesn't stall waiting on it."

**What are project-specific web servers?**
`webServer` can now sit inside a project. It starts only when that project (or one that depends on it) is selected. For example, a `local` project starts `npm run start` on localhost, while running `--project=production` starts no server at all. Project servers start after `globalSetup` and stop before `globalTeardown`, so those hooks can't use them.
→ **Interview line:** "One config can test both a local build and a deployed environment without starting servers you don't need, which saves CI time."

**What does `locateOnlyVisible` do?**
With `test.use({ locateOnlyVisible: true })`, locators only find visible elements, and `first()`, `last()` and `nth()` pick among visible ones. Explicit visibility filters still win. It's off by default.
```ts
test.use({ locateOnlyVisible: true });
// <div hidden>One</div><div>Two</div><div>Three</div>
await expect(page.locator('div')).toHaveCount(2);
await expect(page.locator('div').first()).toHaveText('Two');
```
→ **Interview line:** "Responsive apps often render the desktop and mobile versions of a button, with one hidden. Today my framework handles that with `.filter({ visible: true })` on each locator; this option makes it the default for a whole suite."

**How can Playwright connect to a real browser profile now?**
`chromium.connectOverCDP('extension://chrome')` connects through the Playwright Extension. The browser shows a page where you pick which tabs to share; `extension://chrome/Profile 1` picks another profile. New `remote-debugging://` URLs (e.g. `remote-debugging://msedge`) connect to a browser started with remote debugging.
→ **Interview line:** "Useful for debugging with an already signed-in session, or SSO-heavy apps, without scripting the login."

**What changed in video recording?**
`page.screencast.start({ path: 'video.mp4' })` records AV1 video into MP4 with Chromium's built-in encoder, without an external FFmpeg process. It's Chromium-only; use `.webm` (VP9) for other browsers. The `quality` option doesn't apply to MP4.
→ **Interview line:** "MP4 plays everywhere, including in Jira and email, so sharing evidence of a failed run gets easier."

**Which smaller 1.66 additions are worth mentioning?**
- **Blink mode** in the HTML report and Trace Viewer flips between the expected and actual screenshot, which makes visual diffs easier to spot.
- **JUnit reporter:** `addFileAttribute` and `fileRoot` options add test file paths, which helps Jenkins/GitLab link failures to files.
- **Background pages:** a new `background` option opens a page without bringing it to the front.
- **`getByLabel()`** now works with labels on form-associated custom elements.
- **Project and test info:** `fullProject.workers` (worker limit as a number), `fullProject.webServer`, and `testInfo.locks`.
- **Browser servers:** `launchOptions` and `allowedHosts` for remote browser servers, e.g. behind a reverse proxy.

**What breaking changes in 1.66 should you check before upgrading?**
- `locator.waitForFunction()` now waits for a promise returned by the predicate; an async predicate that resolves to `false` keeps waiting, and a rejected promise fails the call.
- ARIA snapshots now include `[required]` for required controls, and `<option>`/`<optgroup>` names use their `label` attribute, so snapshot expectations may need updating.
- AI-mode ARIA snapshots shorten link URLs relative to the page's base URI.
- Cookies added with a `url` now use the RFC 6265 default path (`/api/login` → path `/api`, not `/api/`); set `path` and `domain` explicitly if you need a specific scope.
→ **Interview line:** "Before upgrading I read the breaking changes, run the full suite on a branch with the new version, and only then bump it in `package.json`."

**Which browser versions ship with 1.66?**
Chromium 160, Firefox 162 and WebKit 27.2; also tested against stable Google Chrome 159 and Microsoft Edge 159. Google Chrome can now be installed on Linux arm64 with `npx playwright install chrome`.

**How do you keep up with Playwright releases?**
Read the GitHub release notes for each version, try new features on a branch, and bring the useful ones to the team (e.g. conditional retries for infrastructure errors). Upgrade on a schedule rather than letting the version fall far behind.
