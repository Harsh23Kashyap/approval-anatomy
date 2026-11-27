"""Run native approval flows and nonexecuting downstream adapters offline."""

from __future__ import annotations

import base64
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from fastapi.testclient import TestClient

from binding import Ledger, POLICIES, approval_text, decide
from fixtures import cases, oracle

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor/countersign"))
os.environ.update({
    "COUNTERSIGN_ENABLED_PLATFORMS": "ios", "COUNTERSIGN_DEV_MODE": "1",
    "COUNTERSIGN_SKIP_ATTESTATION": "1", "COUNTERSIGN_DB_PATH": ":memory:",
    "COUNTERSIGN_API_TOKEN": "test-device-token", "COUNTERSIGN_ADMIN_API_TOKEN": "test-admin-token",
})
from service.app import app  # noqa: E402
from service import crypto  # noqa: E402

ADMIN = {"Authorization": "Bearer test-admin-token"}


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def signing_key(client):
    begin = client.post("/v1/enroll/begin", json={"platform": "ios"}).json()
    ref = begin["enrollment_id"]
    challenge = client.post(f"/v1/enroll/{ref}/attestation", json={
        "key_id": "software-test-key", "attestation_b64": base64.b64encode(b"simulated").decode(),
    }).json()["binding_challenge_b64"]
    key = ec.generate_private_key(ec.SECP256R1())
    public = key.public_key().public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
    signature = key.sign(public + base64.b64decode(challenge), ec.ECDSA(hashes.SHA256()))
    enrolled = client.post(f"/v1/enroll/{ref}/binding", json={
        "confirmation_public_key_der_b64": base64.b64encode(public).decode(),
        "confirmation_signature_b64": base64.b64encode(signature).decode(),
        "assertion_b64": base64.b64encode(b"not-attested").decode(),
    })
    assert enrolled.status_code == 200, enrolled.text
    device = enrolled.json()["device_id"]
    approved = client.post(f"/v1/admin/enrollments/{device}/approve", headers=ADMIN,
                           json={"administrator": "local-conformance-harness"})
    assert approved.status_code == 200, approved.text
    return device, key


def run_case(client, key, device, case, policy):
    text = approval_text(policy, case["approved_wire"])
    ttl = -1 if case["variant"] == "expired" else 300
    before = time.perf_counter_ns()
    created = client.post("/v1/approvals", headers=ADMIN,
                          json={"device_id": device, "text": text, "ttl_seconds": ttl})
    assert created.status_code == 200, created.text
    request = created.json()
    signer = ec.generate_private_key(ec.SECP256R1()) if case["variant"] == "forged_key" else key
    signature = base64.b64encode(signer.sign(request["message"].encode(), ec.ECDSA(hashes.SHA256()))).decode()
    response = client.post(f"/v1/approvals/{request['ref']}/complete", json={"signature_b64": signature})
    first_status = response.status_code
    first_body = response.json()
    if case["variant"] == "completion_replay":
        response = client.post(f"/v1/approvals/{request['ref']}/complete", json={"signature_b64": signature})
    proof_response = client.get(f"/v1/admin/approvals/{request['ref']}/proof", headers=ADMIN)
    proof = proof_response.json() if proof_response.status_code == 200 else None
    elapsed = time.perf_counter_ns() - before
    native_ok = response.status_code == 200 and response.json().get("status") == "approved"
    # Even native rejections retain their attempted signed bytes for independent checks.
    key_pem = crypto.public_key_to_pem(key.public_key())
    signature_ok = crypto.verify_signature(key_pem, request["message"], signature)
    now = dt.datetime.now(dt.timezone.utc)
    fresh = now <= dt.datetime.fromisoformat(request["expires_at"])
    ledger = Ledger()
    kwargs = dict(approved_text=text, candidate_wire=case["candidate_wire"],
                  context=case["context"], native_ok=native_ok, signature_ok=signature_ok,
                  fresh=fresh, ref=request["ref"], ledger=ledger)
    before = time.perf_counter_ns()
    first_decision = decide(policy, **kwargs)
    decision = decide(policy, **kwargs) if case["variant"] == "execution_replay" else first_decision
    decision_ns = time.perf_counter_ns() - before
    return {
        "case_id": case["id"], "policy": policy, "approved_text": text,
        "native": {"ref": request["ref"], "message": request["message"], "expires_at": request["expires_at"],
                   "first_http": first_status, "first_body": first_body,
                   "http": response.status_code, "body": response.json(), "proof_http": proof_response.status_code},
        "public_key_pem": key_pem, "signature_b64": signature, "signature_ok": signature_ok,
        "proof": proof, "checked_at": now.isoformat(), "fresh": fresh,
        "first_decision": first_decision, "decision": decision,
        "executed_ledger": ledger.executed, "native_ns": elapsed, "decision_ns": decision_ns,
    }


def main():
    fixture_list = list(cases())
    expected = [oracle(c) for c in fixture_list]
    if "--freeze" in sys.argv:
        dump(ROOT / "results/fixtures.json", fixture_list)
        dump(ROOT / "results/oracle.json", expected)
        files = ["PROTOCOL.md", "scripts/binding.py", "scripts/fixtures.py", "scripts/study.py",
                 "results/fixtures.json", "results/oracle.json"]
        source_files = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "vendor/countersign").rglob("*")
                              if p.is_file() and "__pycache__" not in p.parts and ".pytest_cache" not in p.parts)
        dump(ROOT / "analysis/freeze.json", {
            "frozen_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "upstream_revision": "c25ebdb6a4f7fe3a0cef426b9ad398d649073d36",
            "files": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files + source_files},
        })
        print("Frozen fixtures and implementation; no scored flows run")
        return
    freeze = json.loads((ROOT / "analysis/freeze.json").read_text())
    for path, sha in freeze["files"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha, path
    assert fixture_list == json.loads((ROOT / "results/fixtures.json").read_text())
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    clock = time.perf_counter()
    outputs = []
    with TestClient(app, headers={"Authorization": "Bearer test-device-token"}) as client:
        device, key = signing_key(client)
        for i, case in enumerate(fixture_list):
            for policy in POLICIES:
                outputs.append(run_case(client, key, device, case, policy))
            if (i + 1) % 160 == 0:
                print(f"{i + 1}/{len(fixture_list)} fixtures", flush=True)
    dump(ROOT / "results/outputs.json", outputs)
    dump(ROOT / "results/run.json", {
        "started": started, "finished": dt.datetime.now(dt.timezone.utc).isoformat(),
        "elapsed_seconds": time.perf_counter() - clock, "python": platform.python_version(),
        "platform": platform.platform(), "machine": platform.machine(),
        "fixtures": len(fixture_list), "decisions": len(outputs), "exceptions": 0,
        "freeze_sha256": hashlib.sha256((ROOT / "analysis/freeze.json").read_bytes()).hexdigest(),
    })
    print(f"Saved {len(outputs)} actual native flows / downstream decisions")


if __name__ == "__main__":
    main()
