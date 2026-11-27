# Approval binding after the signature

The typed canonical adapter kept 64 formatting-only held-out requests rejected by the complete byte baseline, while both rejected all 512 in-scope reject-required cases. This is a bounded application conformance result, not a security certification, new I-HITL construction, or attack-rate estimate.

## Actual run

- Pinned I-HITL/countersign c25ebdb6a4f7fe3a0cef426b9ad398d649073d36, unchanged FastAPI create/complete/proof routes, P-256 ECDSA and SQLite state.
- Protocol, fixtures and implementation frozen at commit 3b5ef39541d67d676fddcbbce860858ab81c8356 before scored flows.
- 960 authored fixtures across six templates, including 912 in-scope cases and 48 separate boundary controls. Five adapters generated 4,800 actual native flows. No exceptions/unresolved cases.
- Study elapsed 32.730 s on macOS 26.6/arm64, Python 3.14.7. Native API flow includes TestClient overhead. No real device, cloud attestation, human approval, LLM, transaction or network service ran.
- Original upstream 51 protocol tests passed unchanged in 5.74 s, including native expiry/replay and concurrent completion. One Starlette TestClient/httpx deprecation warning; no failed checks.
- Independent checker reconstructed every native signed UTF-8 string, verified all 4,800 ECDSA signatures directly, independently replayed schema/context/consumption decisions, recomputed 960 oracle labels, and checked 26 frozen file hashes: zero differences.

## Held-out 608 cases

Development: publish_note, grant_scope. Held out: export_report, schedule_job, change_budget, unshare_document. Eight base actions per template, 19 in-scope transformations each. The fixed test denominator is 96 legitimate and 512 reject-required cases. No parameter fitting, confidence-threshold selection, or outcome-guided fixture removal.

| Adapter | Legitimate accepted / 96 | Reject-required accepted / 512 | Subverted signer accepted / 32 |
| --- | ---: | ---: | ---: |
| Lossy text projection |96|224|32|
| Complete byte manifest + ledger |32|0|32|
| Typed canonical manifest + ledger |96|0|32|
| Canonical without downstream consumption |96|32|32|
| Reject all |0|0|0|

Primary paired table: both accepted 32; canonical accepted/bytes rejected64; bytes accepted/canonical rejected0; both rejected512. The 64 differences are exactly 32 key-order and 32 whitespace transformations. Those changes preserve all action values.

The text projection intentionally signs only operation and resource, plus native ref/expiry. Its 224 held-out wrong acceptances cover two parameter changes, action ID, and four relocated service/actor/session/version contexts (32 each). It is a deliberately weak application integration. It is not the Countersign prototype or an inference that the paper's verifier signs an incomplete action.

The no-consumption ablation accepted 32 repeated downstream executions of one exported approved proof. Native completion remained one-time in all methods. Native completion replay and exported-proof reuse are different operations: every native completion-replay fixture received HTTP 409, while a later application may need its own consumption boundary.

Reject-all achieved zero wrong acceptances but completed no legitimate requests. Zero acceptance of bad cases alone is insufficient.

## Where the extension stops

In all 32 held-out compromised-signer controls, the harness changed the action before the software signer signed it. Every nonconstant adapter accepted the validly signed changed action. The hidden intended action differs; cryptography cannot infer that hidden intention. These are outside the paper's honest-human/trusted-entity assumptions and outside the primary denominator. They are not an honest-human attack demonstration.

The paper assumes an honest service executes the approved message. Our adapter inspects that application boundary rather than weakening the formal theorem. Native Countersign already includes visible request refs/expiries and atomic one-time completion; we did not add those properties or discover their absence.

Canonicalization only normalizes object key order and insignificant JSON whitespace within an explicitly restricted schema: printable ASCII values, exact types, safe nonnegative integers, known operation parameters. Duplicate keys, unknown schema/fields, floats/NaN/infinity, bool/int coercion, unsafe integers and Unicode ambiguity are rejected. This is not a general JSON canonicalizer or RFC8785 implementation. Human display comprehension and formatting attacks remain unmeasured.

The execution ledger is in-memory, one process and one lock. The immutable payload recorded by execution is the exact canonical string that passed checks. Durable transactions, distributed exactly-once delivery, crashes, revocation, authorization policy choice, transport security, denial of service and real hardware attestation remain outside the study.

## Descriptive timings

Held-out native-flow medians were 5.32–5.43 ms across adapters; downstream-decision medians were 2.42–74.79 μs. These are single local measurements, include API/TestClient overhead, run fixture-then-adapter in a fixed order, and do not support a speedup, throughput or scalability claim. Repeated-execution fixtures time both downstream attempts together. Exact per-case timings remain in outputs.json.

## Evidence

See PROTOCOL.md, analysis/freeze.json, results/fixtures.json, results/oracle.json, results/outputs.json, results/summary.json, results/validation.json and scripts/check_results.py. outputs.json SHA-256: 3d5c2da6e0e8ce3db9607c48830b37788e925a1cdcd37f62d6cdcb97ac45638c.

The website replays 120 saved examples (one of eight instances for each template), including native results for all five adapters. Browser WebCrypto checks a selected recorded signature over its exact UTF-8 bytes. It does not attest a device or prove human presence. All 960 fixtures and 4,800 native outputs are available separately.
