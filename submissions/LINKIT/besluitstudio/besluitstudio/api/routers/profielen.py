from fastapi import APIRouter

from besluitstudio.api.state import get_state
from besluitstudio.profile.loader import load_profile, versions

router = APIRouter(tags=["besluitprofielen"])


@router.get("/besluitprofielen", summary="Lijst van besluitprofielen")
def list_profiles() -> list[dict]:
    return [
        {"id": p.id, "versies": versions(p.id), "status": p.status, "scenarios": p.scenarios}
        for p in get_state().profiles
    ]


@router.get("/besluitprofielen/{profielId}/versies/{versie}", summary="Eén versie van een besluitprofiel")
def get_profile(profielId: str, versie: int) -> dict:  # noqa: N803
    try:
        return load_profile(profielId, versie).model_dump(by_alias=True)
    except FileNotFoundError as e:
        raise KeyError(f"profiel {profielId} v{versie}") from e
