"""Append-only Merkle log for explanation records (same scheme as the HTML proposal).

Domain-separated (as RFC 6962): leaf = SHA-256("\x00" + canonical JSON), node = SHA-256("\x01" + left_hex +
right_hex). An odd node at the end of a level is paired with itself. A proof must have exactly the tree's depth,
so an interior node can't be presented as a leaf. Check code = first 12 hex chars of the leaf.
"""

from __future__ import annotations

import hashlib
import json
import re

from pydantic import BaseModel

from besluitstudio.engine.record import ExplanationRecord, canonical_facts


class ProofStep(BaseModel):
    hash: str
    left: bool


def _h(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


LEAF, NODE = "\x00", "\x01"


def depth(size: int) -> int:
    d = 0
    while size > 1:
        size = (size + 1) // 2
        d += 1
    return d


def leaf_hash(facts: dict) -> str:
    return _h(LEAF + json.dumps(facts, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str))


def check_code(leaf: str) -> str:
    return leaf[:12].upper()


def _normalize(code: str) -> str:
    return re.sub(r"[^0-9A-F]", "", code.upper())


class Ledger:
    def __init__(self) -> None:
        self._leaves: list[str] = []
        self._index: dict[str, int] = {}

    def __len__(self) -> int:
        return len(self._leaves)

    def append(self, facts: dict) -> str:
        leaf = leaf_hash(facts)
        if leaf not in self._index:
            self._index[leaf] = len(self._leaves)
            self._leaves.append(leaf)
        return leaf

    def _levels(self) -> list[list[str]]:
        level = list(self._leaves)
        levels = [level]
        while len(level) > 1:
            if len(level) % 2:
                level = [*level, level[-1]]
                levels[-1] = level
            level = [Ledger.node(level[i], level[i + 1]) for i in range(0, len(level), 2)]
            levels.append(level)
        return levels

    def root(self) -> str:
        return self._levels()[-1][0] if self._leaves else ""

    def proof(self, leaf: str) -> list[ProofStep]:
        idx = self._index[leaf]
        steps = []
        for level in self._levels()[:-1]:
            sib = idx ^ 1
            steps.append(ProofStep(hash=level[sib], left=sib < idx))
            idx >>= 1
        return steps

    def find(self, code: str) -> str | None:
        want = _normalize(code)
        if len(want) != 12:
            return None
        return next((leaf for leaf in self._leaves if check_code(leaf) == want), None)

    @staticmethod
    def node(left: str, right: str) -> str:
        return _h(NODE + left + right)

    @staticmethod
    def verify(leaf: str, proof: list[ProofStep], root: str, size: int) -> bool:
        if len(proof) != depth(size):
            return False
        h = leaf
        for p in proof:
            h = Ledger.node(p.hash, h) if p.left else Ledger.node(h, p.hash)
        return h == root


def seal(record: ExplanationRecord, ledger: Ledger) -> ExplanationRecord:
    leaf = ledger.append(canonical_facts(record))
    return record.model_copy(update={"controlecode": check_code(leaf)})


LEDGER = Ledger()
