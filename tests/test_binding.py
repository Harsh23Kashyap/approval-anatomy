import json
from concurrent.futures import ThreadPoolExecutor
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from binding import ActionError, Ledger, canonical, decide, parse_action
from fixtures import cases


@pytest.fixture
def sample():
    return next(cases())


def test_ambiguous_json_and_unknown_fields(sample):
    wire = sample["approved_wire"]
    with pytest.raises(ActionError):
        parse_action(wire[:-1] + ',"version":2}')
    for field, value in (("schema", "approval-action/v2"), ("version", True),
                         ("version", 2**53), ("resource", "recórd"), ("extra", 1)):
        action = json.loads(wire)
        action[field] = value
        with pytest.raises(ActionError):
            parse_action(json.dumps(action))
    for value in (float("nan"), float("inf"), 1.0, True, -1, 2**53):
        action = json.loads(wire)
        action["parameters"]["revision"] = value
        with pytest.raises(ActionError):
            parse_action(json.dumps(action))


def test_only_representation_is_normalized(sample):
    action = json.loads(sample["approved_wire"])
    pretty = json.dumps(dict(reversed(list(action.items()))), indent=4)
    assert canonical(pretty) == canonical(sample["approved_wire"])
    action["parameters"]["visibility"] = "Private"
    assert canonical(json.dumps(action)) != canonical(pretty)


def test_consumption_is_atomic_and_payload_is_immutable(sample):
    ledger = Ledger()
    args = dict(approved_text=canonical(sample["approved_wire"]), candidate_wire=sample["candidate_wire"],
                context=sample["context"], native_ok=True, signature_ok=True, fresh=True, ref="one", ledger=ledger)
    with ThreadPoolExecutor(max_workers=8) as pool:
        decisions = list(pool.map(lambda _: decide("canonical", **args), range(8)))
    assert sum(d["accepted"] for d in decisions) == 1
    assert ledger.executed == [canonical(sample["approved_wire"])]
    later = json.loads(sample["candidate_wire"])
    later["resource"] = "changed-after-check"
    assert json.loads(ledger.executed[0])["resource"] != later["resource"]


def test_semantic_change_and_current_context(sample):
    ledger = Ledger()
    original = sample["approved_wire"]
    action = json.loads(original)
    action["parameters"]["revision"] += 1
    args = dict(approved_text=canonical(original), candidate_wire=json.dumps(action),
                context=sample["context"], native_ok=True, signature_ok=True, fresh=True, ref="a", ledger=ledger)
    assert decide("canonical", **args)["reason"] == "approval_mismatch"
    args["candidate_wire"] = original
    args["context"] = {**sample["context"], "session": "different-session"}
    assert decide("canonical", **args)["reason"] == "current_context"
