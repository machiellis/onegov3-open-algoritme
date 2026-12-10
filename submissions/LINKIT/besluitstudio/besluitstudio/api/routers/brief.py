from typing import Annotated

from fastapi import APIRouter, Header, Query
from fastapi.responses import HTMLResponse

from besluitstudio.api.routers.uitleg import taal_uit
from besluitstudio.api.state import get_state
from besluitstudio.render.letter import render_letter, render_message

router = APIRouter(tags=["uitleg"])


@router.get("/scenarios/{scenarioId}/burgers/{burgerId}/brief", summary="De brief en het berichtje (HTML of JSON)")
def get_brief(
    scenarioId: str,  # noqa: N803
    burgerId: str,  # noqa: N803
    fase: Annotated[str | None, Query()] = None,
    profielVersie: Annotated[int | None, Query()] = None,  # noqa: N803
    huisstijl: Annotated[str | None, Query(description="Andere huisstijl dan die van het profiel")] = None,
    accept: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
):
    r = get_state().record(scenarioId, burgerId, fase, taal_uit(accept_language), profielVersie)
    html = render_letter(r, huisstijl)
    if accept and "text/html" in accept:
        return HTMLResponse(html, headers={"Content-Language": "nl" if r.fallback else r.taal})
    return {"html": html, "bericht": render_message(r)}
