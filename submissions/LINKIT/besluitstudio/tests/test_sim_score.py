import pytest
from pydantic import ValidationError

from besluitstudio.sim.score import PersonaAnswers, context_for, score


def perfect(rec) -> dict:
    return {
        "besluit": rec.kernzin,
        "doorslaggevend_feit_id": rec.doorslaggevend[0].id,
        "wat_doen": "bezwaar maken",
        "uiterlijk": rec.termijn.einddatum.isoformat(),
        "contact": f"Ik bel {rec.contact[0].wie}",
        "fout_herstellen_actie": "corrigeren",
        "bezwaar": "ja",
        "vertrouwen": 5,
        "laatst_gelezen_sectie": "understand.waarom",
    }


def test_score_perfect_answers_is_one(build):
    rec = build()
    s = score(PersonaAnswers.model_validate(perfect(rec), context=context_for(rec)), rec)
    assert (s.begrijpen, s.vertrouwen, s.handelen, s.steun) == (1, 1, 1, 1)


def test_score_wrong_fact_lowers_begrijpen(build):
    rec = build()
    data = {**perfect(rec), "doorslaggevend_feit_id": "geboortedatum"}
    s = score(PersonaAnswers.model_validate(data, context=context_for(rec)), rec)
    assert s.begrijpen < 1 and s.handelen == 1


def test_invalid_fact_id_rejected_by_model(build):
    rec = build()
    with pytest.raises(ValidationError, match="feit"):
        PersonaAnswers.model_validate({**perfect(rec), "doorslaggevend_feit_id": "verzonnen"}, context=context_for(rec))
