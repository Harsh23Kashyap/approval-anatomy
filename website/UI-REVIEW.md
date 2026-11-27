# UI review

Audited 28 November 2026 against UI-SPEC.md using real Chrome and clean in-app browser screenshots. Latest normal phone/tablet/desktop captures and phone 200% all-details state are stored under ignored website/qa/screenshots. No local headless browser was used.

| Pillar | Score | Evidence and remaining limit |
| --- | --- | --- |
| Copy |3/4| Specific action/approval question, fixed denominators and trust limits visible. Raw schema names still require some technical familiarity. |
| Visuals |4/4| A three-layer approval interlock gives the page its subject; actual bar counts and a compact changed-field view follow. Phone uses readable HTML count rows rather than tiny chart labels. |
| Color |3/4| Initial axe found transient theme contrast failures; button color/background interpolation was removed. Dark control border was raised from 2.542:1 to 3.458:1. Final whole-document light/dark/source axe found zero violations, with manual-check nodes retained. |
| Typography |3/4| Self-hosted Chivo 400/600; data uses monospace. Large text stacks layouts and hides dense SVG with its caption retained. Shared source utility has a wider legacy size scale. |
| Spacing |4/4| Four-pixel rhythm, 44px controls, auto-height case rows and wrapped source header. True 390/768/1440 widths matched document width; 390px at 200% remained 390. |
| Experience |3/4| All 20 case buttons, six templates, five adapters, all category filters, empty Reset focus, valid/forged WebCrypto, real proof export and 404→Reload recovery exercised. Spoken screen-reader use and every editor formatting action remain untested. |

Total 20/24. Scores describe observed craft and coverage, not WCAG certification or a guarantee of subjective quality.

## Repairs made

- Replaced repeated full-field blocks with core action fields and any changed context; exact signed/submitted bytes remain available on demand.
- Kept native completion replay and exported-proof reuse separate, and retained the compromised-signer negative result alongside favorable counts.
- Replaced animated semantic button colors with immediate colors after axe exposed real low-contrast transitions. The finite SVG assembly remains.
- Raised dark input/control boundaries to 3.458:1 on the panel surface. Text pairs measured at least 5.361:1 among the declared content roles.
- Reused the full-viewport native source dialog, exact ui-page-styles ownership, 44px toolbar buttons, nonsquashed SVGs and phone 200% header wrapping.
- Made source line numbers legible (#a6adc8 against #181825) during the manual incomplete-node review. They remain decorative/aria-hidden; their overlap still prevents automatic contrast resolution.
- Official mobile PageSpeed caught a heading skip in the small-screen summary. Adapter headings now use h3 after the results h2, with the same visual size.
- Added visible Codex assistance credit. No invented authorship, project duration, novelty, affiliations or outcomes.

## Evidence limits

Clean axe 4.10.3 ran against the whole document without exclusions. Light/dark: zero violations, 49 passes, 19 incomplete SVG contrast nodes each. Source: zero violations, 21 passes,one incomplete overlapping line-number gutter. SVG tokens and source-gutter contrast were reviewed manually; incomplete is not counted as an automatic pass. First failing theme reports were preserved before repair.

The user’s Chrome has an unrelated extension that injects extra unnamed controls; its nodes were not removed or excluded to claim a clean app result. Clean in-app browser reports are the automated accessibility evidence. The browser’s AX tree and keyboard controls were inspected; no spoken VoiceOver session was performed. Clipboard, print and every WYSIWYG formatting option are not exhaustively tested. OS reduced-motion preference emulation was not performed; the code uses prefers-reduced-motion and finite motion with Replay/Pause/visibility handling.

Standalone Unslop by Damir Sokolovsky (@heydamir), CC BY 4.0, informed the direction and nine-pass craft review. UI Skills 0.2.4 fixing-accessibility and fixing-motion-performance were applied. Clean Slop and Humanizer were applied only to own comments/docs/site text; vendored source and frozen scientific implementation were preserved.
