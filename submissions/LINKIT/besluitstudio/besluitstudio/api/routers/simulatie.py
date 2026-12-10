import hmac
import json
import os
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Query, Response

from besluitstudio.sim.contract import SimResult, results_dir

router = APIRouter(tags=["simulatie"])


def _load_all() -> list[SimResult]:
    d = results_dir()
    return [SimResult.model_validate(json.loads(p.read_text(encoding="utf-8"))) for p in sorted(d.glob("*.json"))]


@router.post(
    "/simulatieresultaten", status_code=201, summary="Resultaten van een simulatierun opslaan (gesimuleerde lezers)"
)
def post_resultaten(
    body: SimResult, response: Response, authorization: Annotated[str | None, Header()] = None
) -> SimResult:
    token = os.environ.get("BESLUITSTUDIO_SIM_TOKEN")
    if token and not hmac.compare_digest(authorization or "", f"Bearer {token}"):
        raise HTTPException(401, "Geen geldig token voor het opslaan van simulatieresultaten")
    d = results_dir()
    d.mkdir(parents=True, exist_ok=True)
    try:
        with (d / f"{body.run.id}.json").open("x", encoding="utf-8") as f:
            f.write(body.model_dump_json(indent=2))
    except FileExistsError:
        raise HTTPException(409, f"Run {body.run.id} bestaat al; kies een nieuw run-id") from None
    response.headers["Location"] = f"/v1/simulatieresultaten/{body.run.id}"
    return body


@router.get("/simulatieresultaten", summary="Simulatieresultaten, gefilterd op zaak en profielversie")
def get_resultaten(
    scenarioId: Annotated[str | None, Query()] = None,  # noqa: N803
    profielVersie: Annotated[int | None, Query()] = None,  # noqa: N803
) -> list[SimResult]:
    out = []
    for r in _load_all():
        if profielVersie is not None and r.run.profielVersie != profielVersie:
            continue
        bev = [b for b in r.bevindingen if scenarioId is None or b.scenarioId == scenarioId]
        if bev:
            out.append(r.model_copy(update={"bevindingen": bev}))
    return out
