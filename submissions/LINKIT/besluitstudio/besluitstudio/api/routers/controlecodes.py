from fastapi import APIRouter

from besluitstudio.api.state import get_state

router = APIRouter(tags=["controlecodes"])


@router.get("/controlecodes/{code}", summary="Controleer of een besluit echt en ongewijzigd is")
def check(code: str) -> dict:
    st = get_state()
    leaf = st.leaf_for(code)
    if leaf is None:
        raise KeyError(f"controlecode {code}")
    meta = st.codes[leaf[:12].upper()]
    proof = st.ledger.proof(leaf)
    size = len(st.ledger)
    return {
        "geldig": st.ledger.verify(leaf, proof, st.ledger.root(), size),
        **meta,
        "blad": leaf,
        "root": st.ledger.root(),
        "omvang": size,
        "proof": [p.model_dump() for p in proof],
    }
