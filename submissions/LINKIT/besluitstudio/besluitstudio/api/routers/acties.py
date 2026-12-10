"""Mock submissions: correction (Terugmelding), more information, objection, call-back. Nothing is sent."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Response
from fastapi.exceptions import RequestValidationError

from besluitstudio.api.models_acties import (
    Aanvulling,
    Bezwaar,
    Correctieverzoek,
    Ontvangstbewijs,
    Terugbelverzoek,
    Vooringevuld,
)
from besluitstudio.api.state import get_state

router = APIRouter(tags=["acties"])
ONTVANGEN: dict[str, dict] = {}


def _invalid(field: str, msg: str) -> RequestValidationError:
    return RequestValidationError([{"loc": ("body", field), "msg": msg, "type": "value_error"}])


def _receipt(kind: str, response: Response, **fields) -> Ontvangstbewijs:
    rid = uuid.uuid4().hex[:12]
    bewijs = Ontvangstbewijs(id=rid, ontvangen=datetime.now(UTC), **fields)
    ONTVANGEN[rid] = {"soort": kind, **bewijs.model_dump()}
    response.headers["Location"] = f"/v1/{kind}/{rid}"
    return bewijs


def _action(body, action_id: str):
    st = get_state()
    record = st.record(body.scenarioId, body.burgerId, body.faseId, "nl")
    action = next((a for a in record.acties if a.id == action_id), None)
    if action is None:
        raise _invalid("faseId", f"actie '{action_id}' is niet mogelijk in deze fase")
    return record, action


@router.post("/correctieverzoeken", status_code=201, summary="Melden dat een gegeven niet klopt (Terugmelding, mock)")
def correctie(body: Correctieverzoek, response: Response) -> Ontvangstbewijs:
    record, action = _action(body, "corrigeren")
    feit = next((f for f in [*record.doorslaggevend, *record.overige_gegevens] if f.id == body.feitId), None)
    if feit is None or "corrigeren" not in feit.acties:
        raise _invalid("feitId", f"gegeven '{body.feitId}' kan hier niet worden gecorrigeerd")
    return _receipt(
        "correctieverzoeken",
        response,
        route=action.route,
        standaard=action.standaard,
        termijn_stopt=action.termijn_stopt,
    )


@router.post("/aanvullingen", status_code=201, summary="Extra informatie sturen (mock)")
def aanvulling(body: Aanvulling, response: Response) -> Ontvangstbewijs:
    _, action = _action(body, "aanvullen")
    if body.soort not in action.accepteert:
        raise _invalid("soort", f"soort moet een van {action.accepteert} zijn")
    return _receipt("aanvullingen", response, route=action.route)


@router.post("/bezwaren", status_code=201, summary="Bezwaar maken met een vooraf ingevuld formulier (mock)")
def bezwaar(body: Bezwaar, response: Response) -> Ontvangstbewijs:
    record, action = _action(body, "bezwaar")
    scenario = get_state().scenario(body.scenarioId)
    fp = get_state().profile_for(body.scenarioId, record.profiel_versie).fases.get(body.faseId)
    besluit = (fp and fp.besluit_document) or (record.uitkomst or {}).get("besluit") or record.kernzin
    naam = scenario.naam_van(body.burgerId)
    waarschuwing = None
    if record.termijn and record.termijn.verlopen:
        waarschuwing = "De bezwaartermijn is verlopen. Leg uit waarom u te laat bent (artikel 6:11 Awb)."
    return _receipt(
        "bezwaren",
        response,
        route=action.route,
        waarschuwing=waarschuwing,
        vooringevuld=Vooringevuld(naam=naam, besluit=besluit, datum=scenario.fase(body.faseId).datum, zaak=scenario.id),
    )


@router.post("/terugbelverzoeken", status_code=201, summary="Vragen om teruggebeld te worden (mock)")
def terugbellen(body: Terugbelverzoek, response: Response) -> Ontvangstbewijs:
    st = get_state()
    if body.burgerId not in st.recipients(st.scenario(body.scenarioId)):
        raise KeyError(f"persoon {body.burgerId}")
    return _receipt("terugbelverzoeken", response, route="behandelaar", termijn_stopt=False)
