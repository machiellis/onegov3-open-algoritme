import re

from besluitstudio.engine.record import canonical_facts
from besluitstudio.ledger.merkle import Ledger, check_code, leaf_hash, seal


def test_code_is_12_upper_hex(build):
    r = seal(build(), Ledger())
    assert re.fullmatch(r"[0-9A-F]{12}", r.controlecode)


def test_same_code_across_languages(build):
    ledger = Ledger()
    assert seal(build(taal="nl"), ledger).controlecode == seal(build(taal="en"), ledger).controlecode


def test_proof_verifies(build):
    ledger = Ledger()
    leaves = [ledger.append({"n": i}) for i in range(5)]
    for leaf in leaves:
        assert Ledger.verify(leaf, ledger.proof(leaf), ledger.root(), len(ledger))


def test_tampered_fact_fails(build):
    ledger = Ledger()
    for i in range(3):
        ledger.append({"n": i})
    facts = canonical_facts(build())
    leaf = ledger.append(facts)
    facts["feiten"]["gezagsaantekening"] = "gezamenlijk gezag"
    tampered = leaf_hash(facts)
    assert ledger.find(check_code(tampered)) is None
    assert not Ledger.verify(tampered, ledger.proof(leaf), ledger.root(), len(ledger))


def test_append_idempotent():
    ledger = Ledger()
    a = ledger.append({"x": 1})
    root = ledger.root()
    assert ledger.append({"x": 1}) == a and ledger.root() == root


def test_find_by_code_with_dashes(build):
    ledger = Ledger()
    r = seal(build(), ledger)
    code = r.controlecode
    assert ledger.find(f"{code[:4]}-{code[4:8]}-{code[8:]}".lower()) is not None


def test_single_leaf_root_is_leaf():
    ledger = Ledger()
    leaf = ledger.append({"x": 1})
    assert ledger.root() == leaf and Ledger.verify(leaf, ledger.proof(leaf), leaf, 1)


def test_interior_node_not_accepted_as_leaf():
    ledger = Ledger()
    leaves = [ledger.append({"n": i}) for i in range(4)]
    proof_l0 = ledger.proof(leaves[0])
    interior = Ledger.node(leaves[0], leaves[1])
    # Present the interior node as if it were a leaf, with the remaining (shorter) proof.
    assert not Ledger.verify(interior, proof_l0[1:], ledger.root(), len(ledger))


def test_leaf_and_node_hashes_are_domain_separated():
    import hashlib
    import json

    facts = {"x": 1}
    plain = hashlib.sha256(json.dumps(facts, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert leaf_hash(facts) != plain
