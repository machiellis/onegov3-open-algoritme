from typing import Annotated

from fastapi import APIRouter, Header
from pydantic import BaseModel, Field

from besluitstudio.api.routers.uitleg import taal_uit
from besluitstudio.api.state import get_state
from besluitstudio.engine.vooraf import PrecheckResult, precheck
from besluitstudio.profile.loader import load_profile

router = APIRouter(tags=["vooraf"])


class VoorafVraag(BaseModel):
    profielId: str = Field(pattern=r"^[a-z0-9-]{1,64}$")  # noqa: N815
    profielVersie: int | None = None  # noqa: N815
    antwoorden: dict[str, str]


@router.post(
    "/vooraf-checks", summary="Niet-bindende check vooraf: wat gebeurt er als ik aanvraag? Er wordt niets bewaard"
)
def post_vooraf(body: VoorafVraag, accept_language: Annotated[str | None, Header()] = None) -> PrecheckResult:
    try:
        profile = load_profile(body.profielId, body.profielVersie)
    except FileNotFoundError as e:
        raise KeyError(body.profielId) from e
    scenarios = list(get_state().scenarios.values())
    return precheck(profile, scenarios, body.antwoorden, taal_uit(accept_language))
