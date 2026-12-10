"""NL GOV API Design Rules: headers, problem+json, OpenAPI 3.0 post-processing."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from besluitstudio.engine.record import NotARecipient

API_VERSION = "0.1.0"
PROBLEM = "application/problem+json"
SECURITY_HEADERS = {
    "API-Version": API_VERSION,
    "Cache-Control": "no-store",
    "Content-Security-Policy": "frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Strict-Transport-Security": "max-age=31536000",
}
TITLES = {400: "Ongeldig verzoek", 404: "Niet gevonden", 422: "Ongeldige invoer", 500: "Interne fout"}


def problem(request: Request, status: int, detail: str, type_: str | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type=PROBLEM,
        content={
            "type": type_ or f"https://besluitstudio.example/problemen/{status}",
            "title": TITLES.get(status, "Fout"),
            "status": status,
            "detail": detail,
            "instance": request.url.path,
        },
    )


def install(app: FastAPI) -> None:
    @app.middleware("http")
    async def _headers(request: Request, call_next):
        response = await call_next(request)
        for k, v in SECURITY_HEADERS.items():
            response.headers.setdefault(k, v)
        return response


def install_errors(app: FastAPI) -> None:
    @app.exception_handler(NotARecipient)
    async def _not_recipient(request: Request, exc: NotARecipient):
        return problem(request, 404, "Deze persoon ontvangt geen documenten in deze zaak")

    @app.exception_handler(KeyError)
    async def _key(request: Request, exc: KeyError):
        return problem(request, 404, f"Niet gevonden: {exc.args[0] if exc.args else ''}")

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException):
        return problem(request, exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError):
        detail = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
        return problem(request, 422, detail)


PROBLEM_SCHEMA = {
    "type": "object",
    "properties": {k: {"type": "string"} for k in ("type", "title", "detail", "instance")}
    | {"status": {"type": "integer"}},
}


def _to_oas30(node: Any) -> Any:
    """Turn the few OAS 3.1 constructs FastAPI emits into OAS 3.0 equivalents."""
    if isinstance(node, list):
        return [_to_oas30(n) for n in node]
    if not isinstance(node, dict):
        return node
    node = {k: _to_oas30(v) for k, v in node.items()}
    for key in ("anyOf", "oneOf"):
        options = node.get(key)
        if isinstance(options, list) and {"type": "null"} in options:
            rest = [o for o in options if o != {"type": "null"}]
            node.pop(key)
            node["nullable"] = True
            if len(rest) == 1:
                node.update(rest[0])
            else:
                node[key] = rest
    if node.get("type") == "null":
        node.pop("type")
        node["nullable"] = True
    if "const" in node:
        node["enum"] = [node.pop("const")]
    if "examples" in node and isinstance(node["examples"], list):
        node["example"] = node.pop("examples")[0] if node["examples"] else None
    if "$ref" in node and len(node) > 1:
        ref = node.pop("$ref")
        node["allOf"] = [{"$ref": ref}]
    return node


def adr_openapi(spec: dict) -> dict:
    spec = _to_oas30(spec)
    spec["openapi"] = "3.0.3"
    version_header = {"API-Version": {"description": "Volledige versie van de API", "schema": {"type": "string"}}}
    tags: set[str] = set()
    for path, ops in spec.get("paths", {}).items():
        for op in ops.values():
            tags.update(op.get("tags", []))
            op.setdefault("description", op.get("summary", ""))
            responses = op.setdefault("responses", {})
            responses.pop("422", None)
            responses["400"] = {
                "description": "Ongeldig verzoek",
                "content": {PROBLEM: {"schema": {"$ref": "#/components/schemas/Probleem"}}},
            }
            responses["404"] = {
                "description": "Niet gevonden",
                "content": {PROBLEM: {"schema": {"$ref": "#/components/schemas/Probleem"}}},
            }
            for code, resp in responses.items():
                if code.startswith(("2", "3")):
                    resp.setdefault("headers", {}).update(version_header)
                    if path == "/openapi.json":
                        resp["headers"]["access-control-allow-origin"] = {"schema": {"type": "string"}}
    spec["tags"] = [{"name": t} for t in sorted(tags)]
    schemas = spec.setdefault("components", {}).setdefault("schemas", {})
    schemas.pop("HTTPValidationError", None)
    schemas.pop("ValidationError", None)
    schemas["Probleem"] = PROBLEM_SCHEMA
    return spec
