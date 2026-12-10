"""FastAPI app: /v1 API (NL GOV API Design Rules) and resident pages."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from besluitstudio.api import adr
from besluitstudio.api.routers import acties, brief, controlecodes, profielen, scenarios, simulatie, uitleg, vooraf

CONTACT = {
    "name": "Team LINKIT (OneGov #3)",
    "url": "https://github.com/govtechnl/onegov3-open-algoritme",
    "email": "besluitstudio@example.org",
}

api = FastAPI(
    title="Besluitstudio API",
    version=adr.API_VERSION,
    description="Uitleg bij besluiten waaraan een algoritme bijdroeg. Alle personen zijn verzonnen.",
    contact=CONTACT,
    license_info={"name": "Apache-2.0", "url": "https://www.apache.org/licenses/LICENSE-2.0"},
    servers=[{"url": "/v1"}],
    openapi_url=None,
    docs_url="/docs",
)
adr.install_errors(api)
for r in (
    scenarios.router,
    profielen.router,
    uitleg.router,
    controlecodes.router,
    acties.router,
    brief.router,
    simulatie.router,
    vooraf.router,
):
    api.include_router(r)


def openapi_document() -> dict:
    return adr.adr_openapi(api.openapi())


@api.get("/openapi.json", tags=["documentatie"], summary="OpenAPI-specificatie van deze API")
def openapi_json() -> JSONResponse:
    return JSONResponse(openapi_document(), headers={"access-control-allow-origin": "*"})


api.openapi_url = "/openapi.json"  # Swagger UI at /v1/docs reads it

app = FastAPI(title="Besluitstudio", docs_url=None, redoc_url=None, openapi_url=None)
adr.install(app)
app.mount("/v1", api)

WEB = Path(__file__).resolve().parent.parent / "web"


@app.get("/burger/{scenarioId}/{burgerId}", include_in_schema=False)
def burger_page(scenarioId: str, burgerId: str) -> FileResponse:  # noqa: N803
    return FileResponse(WEB / "burger" / "index.html", headers={"Cache-Control": "no-store"})


app.mount("/static", StaticFiles(directory=WEB), name="static")
