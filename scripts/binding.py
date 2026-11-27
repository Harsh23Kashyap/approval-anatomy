"""Application adapters around an already-issued Countersign approval."""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field

SCHEMAS = {
    "publish_note": {"visibility": str, "revision": int},
    "grant_scope": {"principal": str, "write": bool},
    "export_report": {"destination": str, "rows": int},
    "schedule_job": {"queue": str, "priority": int},
    "change_budget": {"currency": str, "units": int},
    "unshare_document": {"principal": str, "recursive": bool},
}
FIELDS = {
    "schema", "service", "actor", "session", "action_id", "version",
    "operation", "resource", "parameters",
}
CONTEXT_FIELDS = ("service", "actor", "session", "version")
POLICIES = ("text", "bytes", "canonical", "stateless", "reject_all")


class ActionError(ValueError):
    pass


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ActionError("duplicate_key")
        result[key] = value
    return result


def parse_action(wire: str) -> dict:
    try:
        action = json.loads(wire, object_pairs_hook=unique_object)
    except (ValueError, TypeError) as exc:
        raise ActionError("invalid_json") from exc
    if type(action) is not dict or set(action) != FIELDS:
        raise ActionError("fields")
    if action["schema"] != "approval-action/v1":
        raise ActionError("schema")
    for name in FIELDS - {"version", "parameters"}:
        value = action[name]
        if type(value) is not str or not 1 <= len(value) <= 80 or not all(32 <= ord(c) <= 126 for c in value):
            raise ActionError("ascii_string")
    if type(action["version"]) is not int or not 0 <= action["version"] <= 2**53 - 1:
        raise ActionError("version")
    schema = SCHEMAS.get(action["operation"])
    params = action["parameters"]
    if schema is None or type(params) is not dict or set(params) != set(schema):
        raise ActionError("parameters")
    for name, expected in schema.items():
        value = params[name]
        if type(value) is not expected:
            raise ActionError("parameter_type")
        if expected is int and not 0 <= value <= 2**53 - 1:
            raise ActionError("integer_range")
        if expected is str and (not 1 <= len(value) <= 80 or not all(32 <= ord(c) <= 126 for c in value)):
            raise ActionError("parameter_ascii")
    return action


def canonical(wire: str) -> str:
    return json.dumps(parse_action(wire), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def projection(action: dict) -> str:
    return f"{action['operation']} {action['resource']}"


def approval_text(policy: str, wire: str) -> str:
    if policy == "text":
        return projection(parse_action(wire))
    if policy == "bytes":
        parse_action(wire)
        return wire
    return canonical(wire)


@dataclass
class Ledger:
    consumed: set[str] = field(default_factory=set)
    executed: list[str] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def consume(self, ref: str, action_bytes: str) -> bool:
        with self.lock:
            if ref in self.consumed:
                return False
            self.consumed.add(ref)
            self.executed.append(action_bytes)
            return True


def decide(
    policy: str, *, approved_text: str, candidate_wire: str, context: dict,
    native_ok: bool, signature_ok: bool, fresh: bool, ref: str, ledger: Ledger,
) -> dict:
    """Return only the immutable payload that passed verification."""
    if policy == "reject_all":
        return {"accepted": False, "reason": "constant_reject", "executed": None}
    if not native_ok or not signature_ok:
        return {"accepted": False, "reason": "native_approval", "executed": None}
    if not fresh:
        return {"accepted": False, "reason": "expired", "executed": None}
    try:
        action = parse_action(candidate_wire)
        if any(action[key] != context[key] for key in CONTEXT_FIELDS):
            raise ActionError("current_context")
        candidate_text = approval_text(policy, candidate_wire)
        if candidate_text != approved_text:
            raise ActionError("approval_mismatch")
        payload = canonical(candidate_wire)
    except (ActionError, KeyError) as exc:
        return {"accepted": False, "reason": str(exc), "executed": None}
    if policy != "stateless" and not ledger.consume(ref, payload):
        return {"accepted": False, "reason": "already_executed", "executed": None}
    return {"accepted": True, "reason": "bound", "executed": payload}
