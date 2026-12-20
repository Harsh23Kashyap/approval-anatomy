# Approval Anatomy

An application study of [I-HITL: Inalienable Human-in-the-Loop](https://arxiv.org/abs/2610.35835v3) and its [Countersign prototype](https://github.com/I-HITL/countersign). The question is what happens between a valid approval and an application executing the action.

The typed canonical adapter recovered 64 legitimate formatting-only requests that a complete byte-exact manifest rejected. Both rejected all 512 held-out reject-required constructed cases. Every signature-based adapter still accepted the 32 separate cases where the software signer approved a changed action. See [FINDINGS.md](FINDINGS.md) for the fixed denominators, strong baseline and limits.

The approval backend is actual pinned upstream FastAPI/P-256/SQLite code. Attestation and human approval are simulated. No real device, biometric, trusted display, wallet, email, transaction or LLM is exercised. This is not a production approval service or a new I-HITL construction.

[Open the inspector](https://harsh23kashyap.github.io/approval-anatomy/) · [Frozen protocol](PROTOCOL.md) · [Source coverage](SOURCES.md)

## Reproduce

Python 3.14 was used; the pinned dependency set is in requirements.txt. With uv installed:


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest tests -q
.venv/bin/python scripts/check_results.py
.venv/bin/python scripts/check_web.py
```

The independent checker verifies the already-saved native signatures and replays all 4,800 decisions without rerunning the study. It checks the frozen source and fixture hashes first.

To rerun the native flows, use `.venv/bin/python scripts/study.py`. This overwrites result outputs with fresh software keys, random native request references, signatures and timings; those bytes will differ. Delete the old results/summary.json before recomputing a new summary with scripts/check_results.py. The decisions should reproduce. Original outputs remain available in Git history. No private signing key is ever persisted.

The unchanged upstream 51-test protocol suite runs from the vendored source directory:

```sh
cd vendor/countersign
../../.venv/bin/python -m pytest tests/test_protocol.py -q
```

For a local site:

```sh
python3 website/build.py
python3 -m http.server 8134 --directory website/dist
```

Open localhost:8134. The site is static, with no analytics, secrets, wallet connections or backend. Its browser WebCrypto check verifies only the recorded signature mathematics. The source editor makes local display edits; it does not change the frozen research artifacts or remote repository.

## Layout

- `scripts/binding.py`: typed parsing and four application adapters plus reject-all control.
- `scripts/study.py`: actual unchanged native API flows; development-mode software-key enrollment.
- `scripts/check_results.py`: independent schema/oracle/signature/decision replay.
- `results/`: all 960 fixtures, separate expected labels,4,800 native results and exact summary.
- `vendor/countersign/`: selected unmodified source pinned to c25ebdb6a4f7fe3a0cef426b9ad398d649073d36. MIT license retained. This is not the complete mobile/desktop repository.
- `website/`: the approval inspector, finite SVG assembly and local signature check.

Own code is MIT-licensed; vendored source retains its MIT notice; Chivo retains SIL OFL. The paper is linked and cited, not redistributed here. No affiliation with or endorsement by the authors is implied.
