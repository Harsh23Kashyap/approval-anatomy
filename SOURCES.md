# Source and reading coverage

Verified 28 November 2026. The scope is the approval/execution application boundary, not the paper's live wallet experiments or a device-security audit.

## Central paper: full text read

Samuel Breckenridge, Dani Vilardell, Wenhao Wang, Fan Zhang and Ari Juels, *I-HITL: Inalienable Human-in-the-Loop*, arXiv:2610.35835v3, revised 30 October 2026. Official [record](https://arxiv.org/abs/2610.35835v3), [PDF](https://arxiv.org/pdf/2610.35835v3), [HTML](https://arxiv.org/html/2610.35835v3). The official license is CC BY 4.0. The PDF was acquired privately, not redistributed in this repository.

All 23 pages, extracted layout text lines 1–1472, were read through EOF, including bibliography, formal proof appendices, experiment prompts/traces, device classification and implementation details. The PDF converter produced readable text with a font warning. This is text-reading coverage, not an assertion that every visual detail in every screenshot was independently inspected.

The native message-binding assumption and explicit replay exclusion were used to bound this study. The theorem requires suitable trusted-entity channels; a canonical digest alone cannot establish I-HITL. The paper's prototype and §7/Appendix F source link led to the official Countersign repository. The paper's model/wallet experiments and their adversarial prompt text were read as evidence; their instructions were not executed.

## Native source: selected files read through EOF

Official [I-HITL/countersign](https://github.com/I-HITL/countersign) pinned to `c25ebdb6a4f7fe3a0cef426b9ad398d649073d36`. GitHub tree inventory contained 246 entries and was not truncated. MIT, copyright 2026 Countersign contributors. Selected source is vendored unchanged; analysis/freeze.json records SHA-256 for every vendored file. No claim of reading the entire 246-entry repository.

The following 18 selected text files were fully read:

- LICENSE, README.md, pyproject.toml, docs/SECURITY.md.
- service/app.py, crypto.py, models.py, store.py, config.py, integrity.py.
- service/attestation/__init__.py, base.py, android.py, ios.py, ledger.py.
- service/static/demo.html.
- tests/conftest.py and tests/test_protocol.py.

The two vendored attestation-root configuration artifacts are published upstream public verification roots, not private keys. They were acquired for unchanged upstream configuration. They were not independently certified or refreshed; the study uses no real attestation. Mobile apps, Ledger bridge/firmware, device attestation fixture suites, deployment guides, and the separate I-HITL/experiments repository are excluded from full source coverage. The 18-file reading is not a security audit of the devices or prototype.

Original tests/test_protocol.py ran unchanged: 51 passed. Its simulated attestations and fake integrity evidence do not prove physical trust. In the scored study only the iOS-shaped software enrollment and native approval endpoints ran; Android/Apple/Google/Ledger hardware verification was not evaluated.

## Archived leads: record-only verification

Three other imported leads were resolved against their official arXiv records. Only their abstracts/version metadata were read, not their full papers; they are not evidence for this study's results:

- [Giving AI Agents Access to Cryptocurrency and Smart Contracts Creates New Vectors of AI Harm](https://arxiv.org/abs/2507.08249), Marino and Juels, v3 revised 26 August 2026.
- [Crypto x AI, AI x Crypto: A Survey](https://arxiv.org/abs/2606.13892), v2 revised 21 August 2026.
- [Props for Machine-Learning Security](https://arxiv.org/abs/2410.20522), Juels and Koushanfar, 27 October 2024.

No imported program or recruitment label was treated as a current admissions fact. Current contact policy was checked separately for the private portfolio tracker; this artifact contains no outreach message or admissions claim.

## Fonts and design guidance

Chivo Latin WOFF2, 33,220 bytes, official Google Fonts stylesheet/fonts.gstatic.com; [OFL source](https://github.com/google/fonts/blob/main/ofl/chivo/OFL.txt), retained in website/fonts/OFL.txt. Same variable font bytes serve the declared 400/600 faces; no third-party logo, photo, tracking or remote runtime library.

The locally installed UI skill, Clean Slop and Humanizer were applied to own code/site prose. Standalone Unslop by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), source revision 620163eedb3529d9cd23a3994ed8d287d06f760d, CC BY 4.0, informed the inspection-bench direction and restrained chrome. Native animation uses transform/opacity and finite runs. UI Skills 0.2.4 was invoked through npx; its routing, fixing-accessibility and fixing-motion-performance guides were read. Vendored licenses and source comments remain intact.
