# Claims ledger

| Statement | Evidence | Boundary |
| --- | --- | --- |
| Canonical accepted 96/96 legitimate held-out cases; bytes 32/96 | results/outputs.json, summary.json; independent check_results.py | Authored key-order/whitespace fixtures; no population-generalization claim |
| Both rejected all 512 reject-required cases | Fixed 608-case test ledger, separate oracle and exact decision replay | Passing a conformance list does not certify security |
| Text projection accepted 224 wrong actions | Actual native signatures plus lossy operation/resource integration | Deliberately weak downstream adapter; not a flaw attributed to Countersign |
| No-consumption ablation accepted 32 repeated executions | Saved first/final downstream decisions and native HTTP/proof records | Native completion still rejected its own replay |
| Every signature-based adapter accepted 32 subverted-signer controls | Separate 32-case held-out boundary ledger | Software signer approved changed action; hidden intention cannot be inferred |
| Native backend ran 4,800 flows | All per-flow HTTP results, signed bytes, signature and public key; run.json | Software enrollment; attestation skipped; no hardware or human-presence evidence |
| Original 51 upstream protocol tests passed unchanged | Local pytest and CI workflow | Simulated fixtures; selected test module, not all device suites |
| Independent validation found 0 differences | validation.json; independent parser/oracle/signature/ledger implementation | Finite checks, not a security proof or independent human replication |
| Website checks a recorded signature locally | Browser WebCrypto valid and forged-key states observed | Signature mathematics only; no device trust or action execution in browser |
| Page shows actual saved results | check_web.py compares all 600 exported native rows with full outputs | 120-example subset is explicitly labeled; full 4,800 outputs separately downloadable |

Negative results and excluded assumptions remain visible in the first screen, results figures, inspector and FINDINGS.md. No admissions, SOP, recruitment, affiliation or endorsement claim is made by the public artifact.
