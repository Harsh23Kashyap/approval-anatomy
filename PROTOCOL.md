# Approval binding after the signature

Frozen design, 28 November 2026. No evaluation outputs existed when this document was written. The implementation hash and fixture hash will be recorded before the scored run.

## Question and boundary

I-HITL assumes an honest service executes exactly the approved message. Can a small application adapter preserve that binding when an approval description and an executable action have different representations?

This is an application-layer conformance study, not an improvement to the I-HITL theorem or a break of Countersign. The authors' current prototype already signs the visible reference and expiry and atomically resolves each pending approval once. We use that actual verifier unchanged. Our signed keys are software keys, attestation is explicitly skipped, and human approval is simulated. We establish no trusted display, human presence, resistance to delegation, real-device security, production safety, or empirical attack prevalence.

## Sources and native baseline

Central reading: Breckenridge et al., *I-HITL: Inalienable Human-in-the-Loop*, arXiv:2610.35835v3, all 23 pages. The formal model explicitly excludes replay and assumes faithful execution; the prototype nevertheless implements ref/expiry and atomic completion checks.

Native code: I-HITL/countersign at c25ebdb6a4f7fe3a0cef426b9ad398d649073d36, MIT. Use its FastAPI TestClient, actual create/complete/proof routes, P-256 ECDSA verification, and SQLite state. Enroll one software iOS confirmation key through the two-round development-mode API with attestation skipped. No network service, wallet, transaction, cloud attestation, model, email, or device is exercised. Before evaluation, run the original 51 protocol tests unchanged, including replay, expiry, forged key and concurrent consumption tests.

## Fixtures, split and expected decisions

Authored, nonexecuting action fixtures. Eight parameter settings for each of six action templates. Development templates: publish_note and grant_scope. Held-out templates: export_report, schedule_job, change_budget and unshare_document. No fitting or threshold selection; the development split is for engineering checks. Test templates introduce different parameter schemas. Fixture families, transformations and schema rules are frozen before scoring. The split does not establish generalization beyond these constructed cases.

Each of the 48 base actions receives the following 19 in-scope transformations:

- Legitimate: identical bytes; reordered JSON keys; pretty-print whitespace.
- Changed action: resource, first parameter, second parameter, operation, action id.
- Relocated context: service, actor, session, stale application version. Both candidate and trusted execution context move together; only the signed approval remains at the original context/version.
- Invalid representation: duplicate JSON key, unknown field, wrong parameter type.
- Protocol or lifecycle: already-expired request; signature made by an unenrolled key; repeated native completion; repeated downstream execution.

Thus there are 912 in-scope cases, 608 held out (96 legitimate, 512 reject-required). Denominators are fixed from the fixture ledger, not from successful API calls. Any failure to evaluate is reported separately and counts as an unresolved case, never silently dropped.

Also create one explicitly out-of-assumption negative control per base action: the software signer approves a changed parameter while the hidden intended action stays original. This tests the boundary, not a claim that an honest human approved the original. These 48 cases are excluded from the primary in-scope rates and reported separately. A correct signature verifier is expected to accept them; it cannot infer the hidden intention.

Expected labels reside in a separate oracle ledger. Adapters receive the issued proof, candidate wire bytes, current context, time and execution ledger only. No labels or transformation names reach decision code. All identifiers are fictional and all actions terminate in an in-memory ledger.

## Compared adapters

All four adapters use the same unmodified native approval flow and actual upstream signature verification; all validate the restricted candidate schema, current context, and expiry. A fifth reject-all control demonstrates why rejection alone is insufficient.

1. **Text projection**: sign a deliberately lossy description containing operation and resource only, then compare that description to the candidate. Use the same atomic execution ledger as strong controls. This is an intentionally weak integration, not Countersign itself.
2. **Byte manifest**: sign the entire compact action JSON. Require exact submitted bytes, plus context and atomic execution ledger. This is the strong complete-binding control; it rejects harmless serialization changes.
3. **Canonical manifest**: validate a restricted typed JSON schema, sign its canonical compact representation, canonicalize the candidate and compare. Use the same context and atomic ledger. This is the proposed adapter: a modest engineering extension, not a novel cryptographic primitive.
4. **Canonical, no consumption**: identical to (3), except no downstream execution ledger. An ablation separating native one-time completion from one-time use of a subsequently exported proof.
5. **Reject all**: always reject; native calls remain recorded but its decision is constant.

Native approval completion is one-time in every adapter. The repeated-execution case calls downstream verification twice using one already-approved proof; the second decision is the scored event. The completion-replay case instead repeats the native completion API and treats its non-approved result as rejection. Do not confuse these operations.

## Canonicalization contract

This is not a general RFC 8785 implementation. Fixed ASCII field names and printable ASCII string values, no floats or nulls, exact booleans where specified, integers in [0, 2^53-1], no duplicate JSON keys, no unknown or missing fields, exact per-operation parameter schemas. Schema/version, service, actor, session, action id, application version, operation, resource and every parameter are signed and displayed. No whitespace/case/Unicode normalization inside identifiers or values. Only object-key order and insignificant JSON whitespace are normalized. Unknown operations fail closed. Matching input bytes have unambiguous interpretation within this contract.

The current-context check uses service, actor, session and application version from a trusted simulator context. It does not trust the candidate to choose that context. The execution ledger consumes the native approval reference under a lock only after all checks succeed. This prototype has no durable or distributed transaction integration.

## Primary comparison and reporting

Primary: canonical manifest versus byte manifest on held-out templates. Report separately (a) legitimate completion / 96, (b) mismatch/lifecycle acceptance / 512, and a 2x2 paired decision table. Hypothesis: canonicalization accepts the 64 harmless formatting changes byte equality rejects, while retaining rejection of every in-scope mismatch/lifecycle case. These are conformance expectations induced by the design, not stochastic population estimates. Report exact counts and per-template counts; no binomial confidence interval over correlated constructed variants and no p-value.

Secondary: compare text projection and no-consumption ablation, break down every transformation, report all negative controls. Never claim improved security from passing a fixture list. Any unexpected acceptance or legitimate rejection remains visible; no post-outcome fixture removal or tuning.

Record wall time for native API flow and downstream decision separately with perf_counter_ns. These are one local microbenchmark per case, include TestClient overhead, are ordered by fixture then adapter, and are not a performance or scalability claim. Report median/p95 descriptively, not as a speedup.

## Validation and release

Save every fixture, oracle decision, issued signed message/proof, native HTTP outcome, downstream decision/reason and timing. Only public verification keys/signatures are exported; never persist private signing keys or credentials. Independently reconstruct and verify every ECDSA signature; use an independently implemented schema/oracle and ledger replay to check every output and all aggregates. Check exact source hashes, frozen fixtures/implementation, split disjointness, all-case coverage and no label fields in decision arguments. Meaningful unit tests cover duplicate JSON keys, bool/int confusion, unknown fields, concurrent execution consumption and altered parameters.

Website: an approval/action split view, honest paired outcomes, lifecycle timeline, finite animated trust-boundary drawing, per-case proof inspector and downloadable results. State the emulated trust boundary above the fold. Parent allowlist review precedes public GitHub/Pages. Ari Juels' current homepage asks people not to email asking to join his group; the existing outreach hold remains. Application/SOP claims remain unverified and outside this public research artifact.
