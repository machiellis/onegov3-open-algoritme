from fastapi import APIRouter

from besluitstudio.api.state import get_state

router = APIRouter(tags=["scenarios"])


@router.get("/scenarios", summary="Lijst van zaken (fictief)")
def list_scenarios() -> list[dict]:
    st = get_state()
    return [
        {
            "id": s.id,
            "titel": s.titel,
            "domein": s.domein,
            "burgers": [{"id": b, "fases": f} for b, f in st.recipients(s).items()],
        }
        for s in st.scenarios.values()
    ]


def _public(node):
    if isinstance(node, dict):
        if node.get("intern") is True:
            return None
        return {k: v for k, v in ((k, _public(v)) for k, v in node.items()) if v is not None or k != "_"}
    if isinstance(node, list):
        return [x for x in (_public(v) for v in node) if x is not None]
    return node


@router.get("/scenarios/{scenarioId}", summary="Eén zaak, zonder interne documenten")
def get_scenario(scenarioId: str) -> dict:  # noqa: N803 - ADR path parameter naming
    return _public(get_state().scenario(scenarioId).raw)
