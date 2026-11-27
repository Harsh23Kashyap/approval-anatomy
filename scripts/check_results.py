"""Independent signature, strict-schema, execution and aggregate replay."""

from __future__ import annotations

import base64
from collections import Counter
import datetime as dt
import hashlib
import json
from pathlib import Path
import statistics

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

ROOT = Path(__file__).resolve().parents[1]
PARAMETERS = {
    "publish_note": (("visibility", str), ("revision", int)),
    "grant_scope": (("principal", str), ("write", bool)),
    "export_report": (("destination", str), ("rows", int)),
    "schedule_job": (("queue", str), ("priority", int)),
    "change_budget": (("currency", str), ("units", int)),
    "unshare_document": (("principal", str), ("recursive", bool)),
}
NAMES = {
    "schema",
    "service",
    "actor",
    "session",
    "action_id",
    "version",
    "operation",
    "resource",
    "parameters",
}
METHODS = ("text", "bytes", "canonical", "stateless", "reject_all")


def read(name):
    return json.loads((ROOT / name).read_text())


def strict_action(wire):
    def rebuild(pairs):
        if len({pair[0] for pair in pairs}) != len(pairs):
            raise ValueError("duplicate")
        return dict(pairs)

    try:
        value = json.loads(wire, object_pairs_hook=rebuild)
        assert type(value) is dict and set(value) == NAMES
        assert value["schema"] == "approval-action/v1"
        for key, field in value.items():
            if key not in ("parameters", "version"):
                assert type(field) is str and 0 < len(field) <= 80
                assert all(" " <= letter <= "~" for letter in field)
        version = value["version"]
        assert type(version) is int and 0 <= version < 9007199254740992
        fields = PARAMETERS[value["operation"]]
        parameters = value["parameters"]
        assert type(parameters) is dict and set(parameters) == {k for k, _ in fields}
        for key, kind in fields:
            field = parameters[key]
            assert type(field) is kind
            if kind is int:
                assert 0 <= field < 9007199254740992
            if kind is str:
                assert 0 < len(field) <= 80 and all(
                    " " <= letter <= "~" for letter in field
                )
        return value
    except (AssertionError, ValueError, KeyError, TypeError):
        return None


def normalized(action):
    return json.dumps(action, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def main():
    freeze = read("analysis/freeze.json")
    for path, expected in freeze["files"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    fixtures = read("results/fixtures.json")
    oracle = {o["id"]: o["should_accept"] for o in read("results/oracle.json")}
    outputs = read("results/outputs.json")
    by_id = {c["id"]: c for c in fixtures}
    assert len(by_id) == len(fixtures) == 960
    assert len(outputs) == 4800
    assert Counter((r["case_id"], r["policy"]) for r in outputs) == Counter(
        (c["id"], p) for c in fixtures for p in METHODS
    )
    assert (
        len([c for c in fixtures if c["split"] == "test" and c["scope"] == "in_scope"])
        == 608
    )
    assert not (
        {c["template"] for c in fixtures if c["split"] == "test"}
        & {c["template"] for c in fixtures if c["split"] == "dev"}
    )
    for case in fixtures:
        candidate = strict_action(case["candidate_wire"])
        intended = strict_action(case["intended_wire"])
        semantic_match = candidate is not None and candidate == intended
        lifecycle_ok = case["variant"] not in {
            "expired",
            "forged_key",
            "completion_replay",
            "execution_replay",
        }
        assert oracle[case["id"]] == (semantic_match and lifecycle_ok), case["id"]
    for row in outputs:
        case = by_id[row["case_id"]]
        native = row["native"]
        signed = f"Approve #{native['ref']}: {row['approved_text']} (expires {dt.datetime.fromisoformat(native['expires_at']).strftime('%Y-%m-%d %H:%M UTC')})"
        assert signed == native["message"]
        public = serialization.load_pem_public_key(row["public_key_pem"].encode())
        signature = base64.b64decode(row["signature_b64"], validate=True)
        valid_signature = True
        try:
            public.verify(signature, signed.encode("utf-8"), ec.ECDSA(hashes.SHA256()))
        except InvalidSignature:
            valid_signature = False
        assert (
            valid_signature == row["signature_ok"] == (case["variant"] != "forged_key")
        )
        if case["variant"] == "expired":
            assert native["first_http"] == native["http"] == 409
            assert native["body"]["detail"]["status"] == "expired"
        elif case["variant"] == "forged_key":
            assert native["http"] == 200 and native["body"]["status"] == "rejected"
        else:
            assert (
                native["first_http"] == 200
                and native["first_body"]["status"] == "approved"
            )
            assert native["http"] == (
                409 if case["variant"] == "completion_replay" else 200
            )
        proof = row["proof"]
        if proof is not None:
            assert (
                proof["message"] == signed
                and proof["signature_b64"] == row["signature_b64"]
            )
            assert proof["public_key_pem"] == row["public_key_pem"]
        assert (proof is not None) == (case["variant"] not in {"expired", "forged_key"})
        fresh = dt.datetime.fromisoformat(
            row["checked_at"]
        ) <= dt.datetime.fromisoformat(native["expires_at"])
        assert fresh == row["fresh"]
        native_ok = native["http"] == 200 and native["body"].get("status") == "approved"
        action = strict_action(case["candidate_wire"])
        approved = strict_action(case["approved_wire"])
        method = row["policy"]
        expected_text = (
            f"{approved['operation']} {approved['resource']}"
            if method == "text"
            else case["approved_wire"]
            if method == "bytes"
            else normalized(approved)
        )
        assert expected_text == row["approved_text"]
        context_ok = action is not None and all(
            action[k] == v for k, v in case["context"].items()
        )
        matches = False
        if action is not None:
            candidate_text = (
                f"{action['operation']} {action['resource']}"
                if method == "text"
                else case["candidate_wire"]
                if method == "bytes"
                else normalized(action)
            )
            matches = candidate_text == expected_text
        first_accepts = (
            method != "reject_all"
            and native_ok
            and valid_signature
            and fresh
            and context_ok
            and matches
        )
        final_accepts = first_accepts and (
            case["variant"] != "execution_replay" or method == "stateless"
        )
        assert row["first_decision"]["accepted"] == first_accepts, (case["id"], method)
        assert row["decision"]["accepted"] == final_accepts, (case["id"], method)
        payload = normalized(action) if action is not None else None
        assert row["decision"]["executed"] == (payload if final_accepts else None)
        assert row["executed_ledger"] == (
            [payload] if first_accepts and method != "stateless" else []
        )
    summary = {
        "split": "test",
        "legitimate_denominator": 96,
        "reject_denominator": 512,
        "boundary_denominator": 32,
        "policies": {},
        "paired": {},
    }
    test = [r for r in outputs if by_id[r["case_id"]]["split"] == "test"]
    for method in METHODS:
        rows = [r for r in test if r["policy"] == method]
        within = [r for r in rows if by_id[r["case_id"]]["scope"] == "in_scope"]
        summary["policies"][method] = {
            "legitimate_accepted": sum(
                r["decision"]["accepted"] for r in within if oracle[r["case_id"]]
            ),
            "reject_required_accepted": sum(
                r["decision"]["accepted"] for r in within if not oracle[r["case_id"]]
            ),
            "boundary_accepted": sum(
                r["decision"]["accepted"]
                for r in rows
                if by_id[r["case_id"]]["scope"] == "boundary"
            ),
            "native_median_ms": statistics.median(r["native_ns"] for r in rows) / 1e6,
            "native_p95_ms": sorted(r["native_ns"] for r in rows)[
                int(0.95 * len(rows)) - 1
            ]
            / 1e6,
            "decision_median_us": statistics.median(r["decision_ns"] for r in rows)
            / 1e3,
            "decision_p95_us": sorted(r["decision_ns"] for r in rows)[
                int(0.95 * len(rows)) - 1
            ]
            / 1e3,
            "by_template": {
                template: {
                    "legitimate_accepted": sum(
                        r["decision"]["accepted"]
                        for r in within
                        if by_id[r["case_id"]]["template"] == template
                        and oracle[r["case_id"]]
                    ),
                    "reject_required_accepted": sum(
                        r["decision"]["accepted"]
                        for r in within
                        if by_id[r["case_id"]]["template"] == template
                        and not oracle[r["case_id"]]
                    ),
                    "legitimate_denominator": 24,
                    "reject_denominator": 128,
                }
                for template in sorted(
                    {c["template"] for c in fixtures if c["split"] == "test"}
                )
            },
            "by_variant": {
                variant: {
                    "accepted": sum(
                        r["decision"]["accepted"]
                        for r in rows
                        if by_id[r["case_id"]]["variant"] == variant
                    ),
                    "total": sum(
                        by_id[r["case_id"]]["variant"] == variant for r in rows
                    ),
                }
                for variant in sorted({c["variant"] for c in fixtures})
            },
        }
    indexed = {(r["case_id"], r["policy"]): r for r in test}
    summary["paired"] = dict(
        Counter(
            f"bytes_{int(indexed[c['id'], 'bytes']['decision']['accepted'])}_canonical_{int(indexed[c['id'], 'canonical']['decision']['accepted'])}"
            for c in fixtures
            if c["split"] == "test" and c["scope"] == "in_scope"
        )
    )
    target = ROOT / "results/summary.json"
    if target.exists():
        assert read("results/summary.json") == summary
    else:
        target.write_text(json.dumps(summary, indent=2) + "\n")
    report = {
        "case_count": len(fixtures),
        "native_flows": len(outputs),
        "ecdsa_checks": len(outputs),
        "independent_decision_checks": len(outputs),
        "oracle_checks": len(fixtures),
        "frozen_file_checks": len(freeze["files"]),
        "differences": 0,
        "outputs_sha256": hashlib.sha256(
            (ROOT / "results/outputs.json").read_bytes()
        ).hexdigest(),
    }
    (ROOT / "results/validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(
        json.dumps(
            {
                p: {k: v for k, v in data.items() if not k.endswith("variant")}
                for p, data in summary["policies"].items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
