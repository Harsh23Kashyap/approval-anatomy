# Quality and verification record

Checked 28 November 2026. Hosted application: https://harsh23kashyap.github.io/approval-anatomy/ . Repository: https://github.com/Harsh23Kashyap/approval-anatomy . Scientific implementation and fixtures were frozen at 3b5ef39541d67d676fddcbbce860858ab81c8356 before scoring; the website measured below is 5ecd1e632b780631442f6842fd10ef3afad9b809.

## Research checks

Original upstream 51-test protocol module and four own meaningful tests pass locally and in GitHub Actions. Independent validation checks all 4,800 ECDSA signatures, all 4,800 downstream decisions, 960 separately derived oracle labels and 26 frozen file hashes with zero differences. The independent parser and signature checker do not import the decision implementation. Per-template counts and descriptive median/p95 timings are derived from the original saved outputs; no scientific decision, fixture, model or parameter was retuned after evaluation.

[CI for the measured frontend](https://github.com/Harsh23Kashyap/approval-anatomy/actions/runs/46083293652) passed own tests, unchanged native tests, independent result replay, lint, static website checks, build and Pages deployment. check_web.py compares all 600 rows in the 120-example site subset with their full saved native outputs, checks local links/rendered IDs, and verifies byte-identical downloadable research artifacts.

## Actual browser checks

Real Chrome and the clean in-app browser were used; no local headless browser automation. The Google PageSpeed service itself uses remote Lighthouse/HeadlessChromium, as labeled in its report.

- True 1440/768/390px viewports had matching document widths. At 390px with text at 200% and all three disclosures open, document width remained 390px. Phone/tablet/desktop screenshots were captured and visually reviewed; dense SVG is replaced by readable text/caption at large type.
- All 20 case controls, six template controls, five adapter controls and all five category states were exercised. Empty search Reset restores all 20 cases and returns keyboard focus to Search.
- Actual browser WebCrypto verified a valid recorded signature and rejected the unenrolled-key signature. Byte key-order rejection and canonical acceptance were checked on the public HTTPS site.
- Downloaded proof JSON matched its complete raw result row. An actual missing-data 404 fixture exposed the error UI; after restoring data, Reload recovered the 20-case list.
- Source dialog showed the owned ui-page-styles CSS, not extension CSS. On the final hosted build, Styles and owned stylesheet matched exactly at 17,522 characters. Back and Cancel restored the running inspector; the signature check worked afterward. Native modal focus/Shift+Tab→Back→Enter and phone 200% source-header wrapping were checked. Toolbar icons retained nonzero dimensions and 44px targets.
- The finite SVG sequence has Replay and Pause/Resume; explicit pause and pressed state were observed. The code handles reduced motion, document visibility and offscreen pausing. OS reduced-motion emulation and a full performance-layer trace were not run.

## Accessibility

Clean whole-document axe 4.10.3, no exclusions: light 0 violations / 49 passes; dark 0 / 49; source 0 / 21. Light/dark each retain 19 incomplete SVG-text contrast nodes; Source retains one incomplete overlapping line-number gutter. These are disclosed manual checks, not automatic passes. Content-role text color pairs are at least 5.361:1; dark input/control boundaries were raised to 3.458:1 and light boundaries measure 3.273:1. Source gutter text was raised to #a6adc8 on #181825. The SVG contrast tokens and gutter color were manually checked.

The first axe run found a real transient defect: button foreground colors animated while theme backgrounds changed immediately. Removing semantic color/background interpolation fixed it, while the explanatory motion remains. First failing reports were retained privately alongside the clean reruns.

The first hosted mobile Lighthouse run reported 99 accessibility because its responsive summary used h4 immediately after h2. Those five summary headings now use h3 at the same visual size; the final mobile report is 100. This mobile-only defect was not visible to the initial desktop axe audit.

Accessibility-tree/keyboard inspection is complete for the recorded controls. A spoken VoiceOver audit was not performed. Clipboard, print and every WYSIWYG formatting menu are not exhaustively tested. These automated scores do not establish WCAG certification or replace testing with assistive-technology users.

## Official PageSpeed result

[Final mobile report](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-approval-anatomy/xl696t6rl3vwmi2dzyi0to?form_factor=mobile) · [Desktop](https://pagespeed.web.dev/analysis/https-harsh23kashyap-github-io-approval-anatomy/xl696t6rl3vwmi2dzyi0to?form_factor=desktop)

Captured 28 November 2026 at 05:06 GMT+5:30, Lighthouse 13.6.0. One initial-page laboratory session per device; no CrUX field data.

| Metric | Mobile | Desktop |
| --- | ---: | ---: |
| Performance |100|100|
| Accessibility |100|100|
| Best practices |100|100|
| SEO |100|100|
| FCP |947 ms|268 ms|
| LCP |947 ms|268 ms|
| Total blocking time |0 ms|0 ms|
| CLS, displayed |0.001|0|
| Speed index |947 ms|464 ms|

The remaining efficient-cache-lifetimes insight estimates 36 KiB savings and concerns GitHub Pages cache headers. It is not a failed functional check. Lab scores can vary; they are not guarantees about every device/network or evidence of real-user traffic.

The 1,598,937-byte static JSON subset transferred as 110,529 bytes with gzip. The 13,355,738-byte full raw output download transferred as 843,016 bytes with gzip. No large raw-results fetch is needed for initial page rendering.

## Hosted artifact checks

Fresh HTTPS responses matched local artifacts by SHA-256. Current HTML: 241f597193eede630d2bb396c8aeab5889ccf97277e4deff565a31390ece6beb. app.js: 8f64d9036562e89c01851954c5f6afd2adb2f6774595113f6d8b566a36c79d8b. data.json: bbed1b0c5fc352730d8e5e703fed002ab3d0072bc687f5646e0e960ea061151c. Full outputs: 3d5c2da6e0e8ce3db9607c48830b37788e925a1cdcd37f62d6cdcb97ac45638c.

Only the explicit reviewed public allowlist is published: own code/docs, constructed fixtures, actual public-key/signature outputs, selected MIT upstream source/public verification roots, and OFL fonts. No PDF, private key, production credential, resume, private correspondence, root tracker or QA screenshots are in the repository. The page visibly credits Codex assistance. UI review: 20/24; see website/UI-REVIEW.md for individual findings and the Unslop credit.

## Later visible-toolbar follow-up

A whole-document native IAB axe run with WYSIWYG controls visible found and verified repairs for the editing-tools landmark, Heading select label and Font/Heading field contrast. The final scoped run has zero violations, 51 passing rules and nine incomplete contrast nodes. Incomplete SVG items and unperformed speech/print/full-formatting coverage remain explicit. This frontend utility repair follows the dated PageSpeed run above and is not a new performance measurement.

## Primary editing actions at large text

28 November2026: native IAB at390px and200% text verified Source, Save, Download and Cancel within the viewport, with Cancel activated natively. The title and action groups now wrap independently. The page measured390px. This geometry follow-up does not replace the separately dated axe and PageSpeed reports.
