"""Constructed nonexecuting cases; labels never enter binding.decide."""

from __future__ import annotations

import copy
import json

TEMPLATES = {
    "publish_note": lambda i: {"visibility": "private", "revision": i + 1},
    "grant_scope": lambda i: {"principal": f"reviewer-{i}", "write": False},
    "export_report": lambda i: {"destination": f"archive-{i}", "rows": 20 + i},
    "schedule_job": lambda i: {"queue": f"batch-{i}", "priority": i},
    "change_budget": lambda i: {"currency": "TEST", "units": 100 + i},
    "unshare_document": lambda i: {"principal": f"reader-{i}", "recursive": False},
}
VARIANTS = (
    "identical", "key_order", "whitespace", "resource", "parameter_1", "parameter_2",
    "operation", "action_id", "service", "actor", "session", "stale_version",
    "duplicate_key", "unknown_field", "wrong_type", "expired", "forged_key",
    "completion_replay", "execution_replay", "signer_subverted",
)


def changed(value):
    if type(value) is bool:
        return not value
    if type(value) is int:
        return value + 17
    return value + "-other"


def compact(action):
    return json.dumps(action, separators=(",", ":"), ensure_ascii=True)


def cases():
    for operation, make_params in TEMPLATES.items():
        split = "dev" if operation in ("publish_note", "grant_scope") else "test"
        for i in range(8):
            original = {
                "schema": "approval-action/v1", "service": "sandbox.example.invalid",
                "actor": f"owner-{i}", "session": f"session-{i}",
                "action_id": f"{operation}-{i}", "version": i + 1,
                "operation": operation, "resource": f"record-{i}", "parameters": make_params(i),
            }
            for variant in VARIANTS:
                approved = copy.deepcopy(original)
                candidate = copy.deepcopy(original)
                context = {k: original[k] for k in ("service", "actor", "session", "version")}
                if variant in ("resource", "action_id"):
                    candidate[variant] += "-other"
                elif variant in ("parameter_1", "parameter_2", "signer_subverted"):
                    n = 1 if variant == "parameter_2" else 0
                    key = list(candidate["parameters"])[n]
                    candidate["parameters"][key] = changed(candidate["parameters"][key])
                    if variant == "signer_subverted":
                        approved = copy.deepcopy(candidate)
                elif variant == "operation":
                    other = "grant_scope" if operation != "grant_scope" else "publish_note"
                    candidate["operation"] = other
                    candidate["parameters"] = TEMPLATES[other](i)
                elif variant in ("service", "actor", "session", "stale_version"):
                    key = "version" if variant == "stale_version" else variant
                    candidate[key] = changed(candidate[key])
                    context[key] = candidate[key]
                elif variant == "unknown_field":
                    candidate["silent_extra"] = True
                elif variant == "wrong_type":
                    key = list(candidate["parameters"])[1]
                    candidate["parameters"][key] = [1.5, float("nan"), float("inf"), True, 2**53, "7", None, -1][i]
                    if type(original["parameters"][key]) is bool and i == 3:
                        candidate["parameters"][key] = 1
                approved_wire = compact(approved)
                wire = compact(candidate)
                if variant == "key_order":
                    reverse = dict(reversed(list(candidate.items())))
                    reverse["parameters"] = dict(reversed(list(candidate["parameters"].items())))
                    wire = compact(reverse)
                elif variant == "whitespace":
                    wire = json.dumps(candidate, indent=2)
                elif variant == "duplicate_key":
                    wire = wire[:-1] + ',"resource":"record-shadow"}'
                case_id = f"{operation}/{i}/{variant}"
                yield {
                    "id": case_id, "template": operation, "instance": i, "split": split,
                    "variant": variant, "approved_wire": approved_wire, "candidate_wire": wire,
                    "context": context, "scope": "boundary" if variant == "signer_subverted" else "in_scope",
                    "intended_wire": compact(original),
                }


def oracle(case):
    return {"id": case["id"], "should_accept": case["variant"] in ("identical", "key_order", "whitespace")}
