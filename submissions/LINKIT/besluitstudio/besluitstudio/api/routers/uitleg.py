from typing import Annotated

from fastapi import APIRouter, Header, Query, Response

from besluitstudio.api.state import get_state
from besluitstudio.engine.record import ExplanationRecord, canonical_facts

router = APIRouter(tags=["uitleg"])


class UitlegResponse(ExplanationRecord):
    feiten_canoniek: dict
    talen: list[str]


def taal_uit(accept_language: str | None) -> str:
    if not accept_language:
        return "nl"
    first = accept_language.split(",")[0].split(";")[0].strip()
    return (first.split("-")[0] or "nl").lower()


@router.get("/scenarios/{scenarioId}/burgers/{burgerId}/uitleg", summary="Uitleg bij het besluit voor één persoon")
def get_uitleg(
    scenarioId: str,  # noqa: N803
    burgerId: str,  # noqa: N803
    response: Response,
    fase: Annotated[str | None, Query(description="Fase-id; standaard de laatste fase van deze persoon")] = None,
    profielVersie: Annotated[int | None, Query()] = None,  # noqa: N803
    accept_language: Annotated[str | None, Header()] = None,
) -> UitlegResponse:
    taal = taal_uit(accept_language)
    state = get_state()
    r = state.record(scenarioId, burgerId, fase, taal, profielVersie)
    pres = state.profile_for(scenarioId, profielVersie).presentatie
    response.headers["Content-Language"] = "nl" if r.fallback else r.taal
    return UitlegResponse(**r.model_dump(), feiten_canoniek=canonical_facts(r), talen=pres.talen)
