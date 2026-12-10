# Besluitstudio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A decision profile (YAML) drives a deterministic engine, an ADR-compliant API and an interactive decision view per citizen per phase, with a pluggable resident simulator behind a JSON contract.

**Architecture:** Case scenarios (JSON, existing format) + a decision profile per decision type → `engine.build_record()` → `ExplanationRecord` (language-independent facts + localized texts) → Merkle ledger check code → served by FastAPI (`/v1`) → rendered by a vanilla-JS view refactored from the HTML proposal. Simulators plug in via a `Simulator` protocol and the shared `SimResult` model.

**Tech Stack:** Python 3.12, uv, FastAPI, pydantic v2, PyYAML, Jinja2, pytest, Playwright (Python) + axe-core, Spectral CLI (npx), openai + instructor (LLM tasks only).

**Spec:** `submissions/linkit/docs/specs/2026-12-09-besluitstudio-design.md`

## Global Constraints

- All code, data and docs under `submissions/linkit/`; package `besluitstudio`; tests in `submissions/linkit/tests/`. All commands below run from `submissions/linkit/`.
- Work on branch `linkit/besluitstudio` (create it before Task 1: `git switch -c linkit/besluitstudio`). Never commit `.env`.
- Code licence Apache-2.0; texts/templates/profiles CC BY 4.0 (header comment in YAML files).
- No domain words in code: `gezag`, `woz`, `dakkapel`, `paspoort` must not appear in `besluitstudio/**/*.py` (enforced in Task 11).
- Facts and outcomes come only from scenario data; an LLM never sets an outcome or a fact.
- Internal documents (`intern: true`) are never returned to a citizen.
- Resident-facing text = `LText` (language map). Languages now: `nl`, `en`; fallback `nl` with `fallback: true`.
- API: base `/v1`, kebab-case paths, camelCase query params, header `API-Version: 0.1.0`, ADR security headers, `application/problem+json` errors, spec at `/v1/openapi.json` with contact `{name: "Team LINKIT", url: "https://github.com/govtechnl/onegov3-open-algoritme"}`.
- Check code = first 12 uppercase hex chars of the record's Merkle leaf hash.
- Demo "today": `BESLUITSTUDIO_VANDAAG` env (ISO date) overrides the system date for deadlines; default system date.
- Mock integrations (Terugmelding, Logboek Dataverwerkingen, MijnOverheid) are labelled `"mock": true` in API output and visibly labelled in the UI.
- Test markers: `ui` (Playwright), `slow` (all-scenario sweeps), `llm` (needs a provider). `make test` runs `-m "not ui and not slow and not llm"`.

## Review Focus

1. **Expired deadlines in the demo:** the gezag decision date is 2026-04-28, so on 2026-12-10 the objection term is long over. Expect the countdown to use `BESLUITSTUDIO_VANDAAG`, and to show "termijn verlopen" (not a negative number) when it's past. → tests in Task 4.
2. **Citizen without documents in a phase** (Lotte in `fase_1_aanvraag_en_besluit`): expect an empty `documenten` list and a timeline entry, not an error. → Task 4.
3. **Non-recipient citizen** (`noor_jansen`, who only has `alle_fases`): expect `404` problem+json "Deze persoon ontvangt geen documenten in deze zaak", not a crash. → Task 6.
4. **Document with `inhoud` instead of `tekst`** (WOZ `Taxatieverslag`): expect it loads, and the view shows its structured content as a table. → Task 1 and Task 9.
5. **Unknown language** (`Accept-Language: ar`): expect Dutch text with `fallback: true` and `Content-Language: nl`. → Task 6.

---

### Task 1: Project scaffold and scenario loader

**Files:**
- Create: `pyproject.toml`, `Makefile`, `README.md` (stub: run instructions), `LICENSE` (Apache-2.0), `besluitstudio/__init__.py`, `besluitstudio/scenario/__init__.py`, `besluitstudio/scenario/model.py`, `besluitstudio/scenario/loader.py`
- Test: `tests/test_scenario.py`, `tests/conftest.py`

**Interfaces:**
- Produces:
  - `Document(BaseModel)`: `document: str`, `tekst: str | None`, `inhoud: dict | list | None`, `intern: bool = False`, `ontvangers: list[Ontvanger]`, `bron: str | None`
  - `Ontvanger(BaseModel)`: `burger: str`, `rol_bij_ontvangst: str`
  - `Fase(BaseModel)`: `id: str`, `datum: date | None`, `uitkomst: dict | None`, `communicatie: list[Document]`, `audit_trail: list[dict]`, `data: dict` (the remaining keys of the phase block)
  - `Scenario(BaseModel)`: `id: str` (from `scenario_id`), `titel`, `domein`, `legenda: dict[str,str]`, `betrokkenen: dict`, `wettelijk_kader: list[str]`, `algoritme: dict` (from `algoritme` or `algoritme_SIM`), `fases: list[Fase]` (ordered by key, keys starting with `fase`), `burgers: dict[str, dict]` (from `burgercontext.burgers`), `raw: dict`
  - `load_scenario(path: Path) -> Scenario`, `load_all(directory: Path) -> dict[str, Scenario]`, `Scenario.documenten_voor(burger_id: str, fase_id: str) -> list[Document]` (non-internal, burger in `ontvangers`), `Scenario.fase(fase_id: str) -> Fase` (raises `KeyError`)
  - `conftest.py` fixture `scenarios` → `load_all(Path("data/onegov3-scenarios"))`
- Audit trail key differs per scenario: take the first of `proces_audit_trail`, `proces_audit_trail_SIM`, `heroverweging_audit_trail`. `datum` = `uitkomst.datum` if present, else phase `datum`.

- [ ] **Step 1: Write failing tests**

```python
def test_loads_three_scenarios(scenarios):
    assert set(scenarios) == {"GZG-LHT-2026-001", "DAK-LHT-2026-001", "WOZ-RTD-2026-001"}

def test_phases_in_order(scenarios):
    ids = [f.id for f in scenarios["DAK-LHT-2026-001"].fases]
    assert ids == ["fase_0_vergunningcheck", "fase_1_aanvraag_en_vergunning", "fase_2_bezwaar", "fase_3_beslissing_op_bezwaar"]

def test_documents_for_ruben_phase1(scenarios):
    docs = scenarios["GZG-LHT-2026-001"].documenten_voor("ruben_pietersen", "fase_1_aanvraag_en_besluit")
    assert [d.document for d in docs] == ["Verzoek aanvullen aanvraag", "Besluit op aanvraag"]

def test_internal_never_returned(scenarios):
    s = scenarios["GZG-LHT-2026-001"]
    for b in s.burgers:
        for f in s.fases:
            assert all(not d.intern for d in s.documenten_voor(b, f.id))

def test_lotte_has_no_docs_in_phase1(scenarios):
    assert scenarios["GZG-LHT-2026-001"].documenten_voor("lotte_jansen", "fase_1_aanvraag_en_besluit") == []

def test_document_with_inhoud_loads(scenarios):
    docs = scenarios["WOZ-RTD-2026-001"].documenten_voor("inge_verhoeven", "fase_1_beschikking")
    tax = next(d for d in docs if d.document == "Taxatieverslag")
    assert tax.tekst is None and tax.inhoud

def test_decision_date(scenarios):
    assert scenarios["GZG-LHT-2026-001"].fase("fase_1_aanvraag_en_besluit").datum == date(2026, 4, 28)
```

- [ ] **Step 2: Run** `uv run pytest tests/test_scenario.py -v` → FAIL (module not found)
- [ ] **Step 3: Create `pyproject.toml`** (deps: fastapi, uvicorn, pydantic>=2, pyyaml, jinja2; dev: pytest, ruff, httpx, playwright, pytest-playwright; extra `llm`: openai, instructor), ruff `line-length=120`, `target-version="py312"`, pytest markers `ui`, `slow`, `llm`. `Makefile` targets: `test` (`uv run pytest -m "not ui and not slow and not llm"`), `test-ui` (`-m ui`), `test-all` (`-m "not llm"`), `run` (`uv run uvicorn besluitstudio.api.app:app --reload`), `lint` (`uv run ruff check .`).
- [ ] **Step 4: Implement models and loader** in `scenario/model.py` and `scenario/loader.py`.
- [ ] **Step 5: Run** `make test` → PASS
- [ ] **Step 6: Commit** `git add -A submissions/linkit && git commit -m "feat(besluitstudio): scaffold and scenario loader"`

---

### Task 2: Decision profile schema, language maps and loader

**Files:**
- Create: `besluitstudio/profile/__init__.py`, `besluitstudio/profile/i18n.py`, `besluitstudio/profile/schema.py`, `besluitstudio/profile/loader.py`, `profile.schema.json` (generated)
- Test: `tests/test_profile.py`

**Interfaces:**
- Produces:
  - `LText = str | dict[str, str]`; `resolve(text: LText, taal: str) -> Resolved` where `Resolved(BaseModel)`: `tekst: str`, `taal: str`, `fallback: bool`. A plain string counts as `nl`. Unknown language → `nl`, `fallback=True`.
  - `fill(template: str, values: Mapping[str, str]) -> str` — `{placeholder}` substitution; missing key raises `KeyError` naming the placeholder.
  - Pydantic models (field names as in spec §5.1): `Herkomst`, `Termijn(soort: str, weken: int, vanaf: str, wet: str | None)`, `FaseProfiel(documenten: list[str], kernzin: LText | None, acties: list[str], termijn: Termijn | None)`, `Gegeven(id, label: LText, pad: str, bron: dict, doorslaggevend: bool, acties: list[str], wat_als: LText | None, herkomst: Herkomst | None)`, `Actie(label: LText, route: str | None, standaard: str | None, termijn_stopt: bool = False, accepteert: list[str] = [], kanalen: list[str] = [], vooringevuld: bool = False, anoniem: bool = False, bindend: bool = True)`, `Contact(niveau: int, wie: str, kanalen: list[str] = [], wanneer: LText | None)`, `ContactBlok(niveaus: list[Contact], hulp: list[str], machtigen: bool)`, `Presentatie(talen: list[str], niveau: str, vormen: list[str])`, `Besluitprofiel(schema_: str = Field(alias="schema"), id, versie: int, status: Literal["concept","goedgekeurd"], domein: str, bestuursorgaan: str, algoritme: dict, verantwoordelijk: list[dict], fases: dict[str, FaseProfiel], gegevens: list[Gegeven], acties: dict[str, Actie], geschiedenis: dict, contact: ContactBlok, presentatie: Presentatie)`
  - Validators on `Besluitprofiel`: every `FaseProfiel.acties` and `Gegeven.acties` item exists in `acties`; if `status == "goedgekeurd"`, every `LText` dict contains every language in `presentatie.talen`.
  - `load_profile(profiel_id: str, versie: int | None = None, root: Path = Path("profiles")) -> Besluitprofiel` (latest version if `None`); `export_schema(path: Path) -> None`.
  - Note: spec §5.1 YAML shows `contact` as a list plus `hulp`/`machtigen`; the model nests them as `contact: {niveaus: [...], hulp: [...], machtigen: true}`.

- [ ] **Step 1: Write failing tests**: `test_resolve_plain_string_is_nl`, `test_resolve_unknown_language_falls_back` (`resolve({"nl":"a","en":"b"},"ar") == Resolved(tekst="a", taal="nl", fallback=True)`), `test_fill_missing_placeholder_raises`, `test_unknown_action_rejected` (profile dict with fase action `"vliegen"` → `ValidationError`), `test_approved_profile_requires_all_languages`, `test_concept_profile_allows_missing_en`, `test_schema_export_is_valid_json`.
- [ ] **Step 2: Run** `uv run pytest tests/test_profile.py -v` → FAIL
- [ ] **Step 3: Implement** `i18n.py`, `schema.py`, `loader.py`; add `make schema` target writing `profile.schema.json`.
- [ ] **Step 4: Run** `make test` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): decision profile schema and language maps`

---

### Task 3: Profile generator (deterministic) and curated gezag profile v1

**Files:**
- Create: `besluitstudio/generate/__init__.py`, `besluitstudio/generate/build_profile.py`, `profiles/reisdocument-minderjarige/v1.yaml`, `docs/generation-log.md`
- Test: `tests/test_generate.py`

**Interfaces:**
- Consumes: `load_scenario`, `Besluitprofiel`
- Produces: `draft_profile(scenario: Scenario, profiel_id: str) -> dict` (YAML-ready, `status: concept`); CLI `python -m besluitstudio.generate --scenario <path> --profiel <id> --out profiles/<id>/v1.yaml` that also appends a log entry (UTC timestamp, input file SHA-256, output path) to `docs/generation-log.md`.
- Deterministic fill: `fases` (one entry per scenario phase, `documenten` = non-internal document names), `termijn` from a phase whose `uitkomst` has `rechtsmiddel` or that leads to a bezwaar phase (`weken: 6`, `vanaf: "uitkomst.datum"`), `algoritme` block from scenario `algoritme`, `gegevens` candidates: one per entry of `algoritme.gebruikte_gegevens` with `doorslaggevend: false`, `herkomst.gegenereerd: false, gecureerd: false`.
- Curated v1 (hand-edited after generation, committed): `status: goedgekeurd`, `nl` + `en` for all texts. Must contain at least: `gegevens` ids `erkenning` (`doorslaggevend: true`, acties `[corrigeren]`, `wat_als` about gezagsregister), `gezagsaantekening` (`doorslaggevend: true`, acties `[corrigeren, aanvullen]`), `huwelijk_ouders` (`doorslaggevend: true`); fase `fase_1_aanvraag_en_besluit` with `kernzin` nl: "U kunt nu geen paspoort voor {minderjarige} krijgen. Daarvoor is toestemming nodig van {gezaghouder}, want {gezaghouder} heeft het gezag." and fase acties `[aanvullen, corrigeren, bezwaar, contact]`; contact levels 1–3 as in spec §5.1. Placeholders `{minderjarige}`, `{gezaghouder}`, `{aanvrager}`, `{vader}`, `{datum_erkenning}` are filled from `betrokkenen` and `brp_gegevens` by the engine (Task 4).

- [ ] **Step 1: Write failing tests**: `test_draft_has_all_phases` (keys equal scenario phase ids), `test_draft_excludes_internal_documents` ("Notitie baliemedewerker" not in any `documenten`), `test_draft_validates_as_concept` (`Besluitprofiel.model_validate(draft)` passes), `test_curated_v1_loads_and_is_approved` (`load_profile("reisdocument-minderjarige").status == "goedgekeurd"`).
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement generator**; run it; hand-curate `v1.yaml` per the list above.
- [ ] **Step 4: Run** `make test` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): profile generator and gezag profile v1`

---

### Task 4: Engine — ExplanationRecord

**Files:**
- Create: `besluitstudio/engine/__init__.py`, `besluitstudio/engine/record.py`, `besluitstudio/engine/values.py`, `besluitstudio/engine/clock.py`
- Modify: `besluitstudio/profile/schema.py` (add `waarden`), `profiles/reisdocument-minderjarige/v1.yaml` (add `waarden`)
- Test: `tests/test_engine.py`

**Interfaces:**
- Consumes: `Scenario`, `Besluitprofiel`, `resolve`, `fill`
- Produces:
  - `today() -> date` (env `BESLUITSTUDIO_VANDAAG` or `date.today()`)
  - `values_for(scenario: Scenario) -> dict[str, str]` — placeholder values. Generic mapping: every string leaf of `betrokkenen.<rol>.naam` → `{rol}`; plus `{datum_erkenning}` etc. from a profile-declared `waarden: dict[str, str]` (key → dotted path into `scenario.raw`). Add optional field `waarden: dict[str, str] = {}` to `Besluitprofiel` (Task 2 model) for this; the gezag profile declares `minderjarige: betrokkenen.minderjarige.naam`, `gezaghouder: betrokkenen.gezaghouder.naam`, `aanvrager: betrokkenen.aanvrager.naam`, `vader: betrokkenen.aanvrager.naam`, `datum_erkenning: fase_1_aanvraag_en_besluit.brp_gegevens.minderjarige.ouder2.datum_erkenning`.
  - `ExplanationRecord(BaseModel)`: `scenario_id`, `burger_id`, `fase_id`, `profiel_id`, `profiel_versie`, `taal`, `fallback: bool` (any text fell back), `kernzin: str | None`, `uitkomst: dict | None`, `doorslaggevend: list[FeitRegel]`, `overige_gegevens: list[FeitRegel]`, `documenten: list[Document]`, `acties: list[ActieRegel]`, `termijn: TermijnRegel | None`, `tijdlijn: list[TijdlijnStap]`, `contact: list[ContactRegel]`, `hulp: list[str]`, `inzage: list[InzageRegel]`, `algoritme: AlgoritmeRegel`, `verantwoording: list[Bron]`, `controlecode: str | None` (filled in Task 5), `labels: dict[str,str]` (legenda SIM/ECHT)
  - `FeitRegel(id, tekst, waarde: Any, bron: dict, acties: list[str], wat_als: str | None)`; value read from `scenario.raw` at `Gegeven.pad` (missing path → `waarde=None`, still listed).
  - `TermijnRegel(soort, einddatum: date, dagen_over: int, verlopen: bool)` — `einddatum = fase.datum + weken*7 days`; `dagen_over = max(0, (einddatum - today()).days)`; `verlopen = today() > einddatum`.
  - `TijdlijnStap(fase_id, status: Literal["klaar","nu","later"], datum: date | None, documenten: list[str])` — over all scenario phases where the citizen has a `burgercontext` entry.
  - `InzageRegel(datum, actie, resultaat_kort: str, mock: bool = True)` from `fase.audit_trail` (dict results → `"(gegevens opgevraagd)"`).
  - `Bron(zin: str, soort: Literal["feit","regel","sjabloon"], ref: str)` — every resident-facing sentence in the record has one entry; `ref` = scenario path, rule ref, or `profiles/<id>/v<n>#<yaml path>`.
  - `canonical_facts(record: ExplanationRecord) -> dict` — the language-independent part: ids, scenario/burger/fase/profile ids and version, `uitkomst`, fact ids + `waarde`, document names, `termijn.einddatum`.
  - `build_record(scenario: Scenario, profile: Besluitprofiel, burger_id: str, fase_id: str, taal: str = "nl") -> ExplanationRecord`; raises `NotARecipient` if `burger_id` has no `fases` entry other than `alle_fases`, `KeyError` for unknown fase.

- [ ] **Step 1: Write failing tests** (set `monkeypatch.setenv("BESLUITSTUDIO_VANDAAG", ...)`):

```python
def test_kernzin_filled(rec_ruben_f1): assert "Noor Jansen" in rec_ruben_f1.kernzin and "Lotte Jansen" in rec_ruben_f1.kernzin
def test_deadline(rec_ruben_f1): assert rec_ruben_f1.termijn.einddatum == date(2026, 6, 9)
def test_deadline_expired_not_negative(monkeypatch, ...):  # VANDAAG=2026-12-10
    assert rec.termijn.verlopen and rec.termijn.dagen_over == 0
def test_deadline_running(...):  # VANDAAG=2026-05-01 → dagen_over == 39 and not verlopen
def test_decisive_facts_max_four(rec_ruben_f1): assert 1 <= len(rec_ruben_f1.doorslaggevend) <= 4
def test_lotte_phase1_empty_docs(...): assert rec.documenten == [] and any(s.fase_id == "fase_1_aanvraag_en_besluit" for s in rec.tijdlijn)
def test_timeline_status(...):  # Ruben fase_2 → [klaar, nu, later]
def test_child_not_recipient(...): with pytest.raises(NotARecipient): build_record(s, p, "noor_jansen", "fase_1_aanvraag_en_besluit")
def test_every_sentence_has_source(rec_ruben_f1): assert rec_ruben_f1.kernzin in {b.zin for b in rec_ruben_f1.verantwoording}
def test_facts_language_independent(...): assert canonical_facts(rec_nl) == canonical_facts(rec_en)
def test_deterministic(...): assert build_record(...) == build_record(...)
```
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement** `clock.py`, `values.py`, `record.py`.
- [ ] **Step 4: Run** `make test` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): deterministic explanation record`

---

### Task 5: Merkle ledger and check codes

**Files:**
- Create: `besluitstudio/ledger/__init__.py`, `besluitstudio/ledger/merkle.py`
- Test: `tests/test_ledger.py`

**Interfaces:**
- Consumes: `canonical_facts`, `ExplanationRecord`
- Produces:
  - `leaf_hash(facts: dict) -> str` — SHA-256 hex of `json.dumps(facts, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)`.
  - `check_code(leaf: str) -> str` — `leaf[:12].upper()`.
  - `class Ledger`: `append(facts: dict) -> str` (returns leaf; idempotent for an identical leaf), `root() -> str`, `proof(leaf: str) -> list[ProofStep]` (`ProofStep(hash: str, left: bool)`), `find(code: str) -> str | None`, `verify(leaf: str, proof: list[ProofStep], root: str) -> bool` (staticmethod). Combine as `sha256(left + right)` on hex strings, odd node duplicated — the same scheme as `verifyProof` in `design/sample-interactive-view.html` (`p.left ? sha256(p.h + h) : sha256(h + p.h)`).
  - `seal(record: ExplanationRecord, ledger: Ledger) -> ExplanationRecord` — appends and returns the record with `controlecode` set.
  - Module-level `LEDGER = Ledger()`, in-memory; the API seeds it at startup with every (scenario, recipient, phase) of every profile (Task 6).

- [ ] **Step 1: Write failing tests**: `test_code_is_12_upper_hex`, `test_same_code_across_languages` (nl vs en record → same code), `test_proof_verifies`, `test_tampered_fact_fails` (change one `waarde` → new leaf not found and proof of the old leaf fails against a root computed with the tampered leaf), `test_append_idempotent`, `test_find_by_code`.
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement** `merkle.py`.
- [ ] **Step 4: Run** `make test` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): merkle ledger and check codes`

---

### Task 6: ADR-compliant API (read endpoints)

**Files:**
- Modify: `besluitstudio/profile/schema.py` (add `scenarios: list[str] = []`), `profiles/reisdocument-minderjarige/v1.yaml` (add `scenarios: [GZG-LHT-2026-001]`)
- Create: `besluitstudio/api/__init__.py`, `besluitstudio/api/app.py`, `besluitstudio/api/adr.py` (middleware + problem handler), `besluitstudio/api/state.py` (loads scenarios/profiles, seeds ledger), `besluitstudio/api/routers/scenarios.py`, `besluitstudio/api/routers/profielen.py`, `besluitstudio/api/routers/uitleg.py`, `besluitstudio/api/routers/controlecodes.py`, `tests/spectral/.spectral.yaml` (extends `https://static.developer.overheid.nl/adr/ruleset.yaml`)
- Test: `tests/test_api.py`, `tests/test_openapi_lint.py`

**Interfaces:**
- Consumes: Tasks 1–5.
- Produces:
  - `app: FastAPI` with `openapi_url="/v1/openapi.json"`, `servers=[{"url": "http://localhost:8000/v1"}]`; routes mounted under `/v1`.
  - Scenario → profile mapping: `profiles/<id>/v*.yaml` declares `scenarios: list[str]` (add optional field to `Besluitprofiel`); `state.profile_for(scenario_id) -> Besluitprofiel`.
  - `GET /v1/scenarios` → `[{id, titel, domein, burgers: [{id, fases}]}]`; `GET /v1/scenarios/{scenarioId}` → scenario incl. `burgercontext` (internal documents removed).
  - `GET /v1/besluitprofielen`, `GET /v1/besluitprofielen/{profielId}/versies/{versie}`.
  - `GET /v1/scenarios/{scenarioId}/burgers/{burgerId}/uitleg?fase=&profielVersie=` → sealed `ExplanationRecord`; language from `Accept-Language` (first tag's primary subtag); response header `Content-Language` = `record.taal` if `record.fallback` is false, else `nl`. Default `fase` = last phase the citizen has.
  - `GET /v1/controlecodes/{code}` → `{geldig: bool, scenarioId, burgerId, faseId, root, proof}`; unknown → `404`.
  - Errors: `NotARecipient` → 404 problem+json with `detail` "Deze persoon ontvangt geen documenten in deze zaak"; unknown scenario/burger/fase → 404; all with `type`, `title`, `status`, `detail`, `instance`.
  - Headers on every response: `API-Version: 0.1.0`, `Cache-Control: no-store`, `Content-Security-Policy: frame-ancestors 'none'`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Strict-Transport-Security: max-age=31536000`.

- [ ] **Step 1: Write failing tests** (FastAPI `TestClient`): `test_list_scenarios`, `test_uitleg_ruben_phase1` (200, `controlecode` 12 chars), `test_uitleg_en` (`Accept-Language: en` → `Content-Language: en`), `test_unknown_language_falls_back` (`ar` → `Content-Language: nl`, `fallback` true), `test_child_404_problem_json` (media type `application/problem+json`, detail text as above), `test_internal_doc_not_in_scenario_response`, `test_controlecode_roundtrip`, `test_adr_headers_present`.
- [ ] **Step 2: Write lint test** `test_openapi_passes_adr_lint` (`@pytest.mark.slow`): dump `app.openapi()` to a temp file, run `npx -y @stoplight/spectral-cli lint <file> --ruleset tests/spectral/.spectral.yaml --fail-severity error`, assert return code 0.
- [ ] **Step 3: Run** → FAIL
- [ ] **Step 4: Implement** app, middleware, routers, state.
- [ ] **Step 5: Run** `make test` and `uv run pytest tests/test_openapi_lint.py -v` → PASS
- [ ] **Step 6: Commit** `feat(besluitstudio): ADR-compliant read API`

---

### Task 7: Action endpoints (mock submissions)

**Files:**
- Create: `besluitstudio/api/routers/acties.py`, `besluitstudio/api/models_acties.py`
- Test: `tests/test_acties.py`

**Interfaces:**
- Produces: `POST /v1/correctieverzoeken` (`{scenarioId, burgerId, feitId, toelichting}`), `POST /v1/aanvullingen` (`{scenarioId, burgerId, soort, toelichting}`; `soort` must be in the action's `accepteert` → else 422 problem+json), `POST /v1/bezwaren` (`{scenarioId, burgerId, faseId, gronden}`; returns `vooringevuld` fields: name, decision name, date, case id), `POST /v1/terugbelverzoeken` (`{scenarioId, burgerId, dagdeel: "ochtend"|"middag", telefoon}`). All return `201` with `Ontvangstbewijs(id: str, ontvangen: datetime, route: str, standaard: str | None, termijn_stopt: bool, mock: True)` and `Location` header; stored in memory. `feitId` must exist in the record and the fact must list `corrigeren` → else 422.
- `bezwaar` against a phase whose `termijn.verlopen` → `201` with `waarschuwing: "De bezwaartermijn is verlopen. Leg uit waarom u te laat bent."` (Awb 6:11), not a rejection.

- [ ] **Step 1: Write failing tests**: one success test per endpoint, `test_correction_on_non_actionable_fact_422`, `test_aanvulling_wrong_type_422`, `test_late_objection_warns`, `test_receipt_says_mock`.
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run** `make test` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): mock action endpoints`

---

### Task 8: Letter and MijnOverheid message renderers

**Files:**
- Create: `besluitstudio/render/__init__.py`, `besluitstudio/render/letter.py`, `besluitstudio/render/templates/brief.html.j2`, `besluitstudio/render/templates/bericht.txt.j2`, `besluitstudio/api/routers/brief.py`
- Test: `tests/test_render.py`

**Interfaces:**
- Consumes: `ExplanationRecord`
- Produces: `render_letter(record: ExplanationRecord) -> str` (HTML with `@media print` CSS, `lang` attribute = `record.taal`; sections in order: kernzin, waarom, gegevens, wat kunt u doen + termijn, contact, controlecode, "Dit besluit is gemaakt met hulp van een computer" block from `record.algoritme`); `render_message(record) -> str` (≤ 300 chars + link `/burger/{scenarioId}/{burgerId}`, prefixed "[Voorbeeld – geen echt bericht]"). `GET /v1/scenarios/{scenarioId}/burgers/{burgerId}/brief?fase=` returns HTML for `Accept: text/html`, otherwise `{"html": ..., "bericht": ...}` JSON.

- [ ] **Step 1: Write failing tests**: `test_letter_contains_kernzin_and_code`, `test_letter_lang_attribute_en`, `test_letter_has_no_internal_doc_text` (no substring from "Notitie baliemedewerker" `tekst`), `test_message_length_and_mock_label`, `test_brief_endpoint_html`.
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run** `make test` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): letter and message renderers`

---

### Task 9: Interactive view "Mijn besluit"

**Files:**
- Create: `besluitstudio/web/burger/index.html`, `besluitstudio/web/burger/app.js`, `besluitstudio/web/burger/style.css`, `besluitstudio/web/locales/nl.json`, `besluitstudio/web/locales/en.json`, `besluitstudio/api/routers/pages.py`, `docs/sections.md`
- Reference (do not modify): `design/sample-interactive-view.html`
- Test: `tests/ui/test_view.py` (`@pytest.mark.ui`), `tests/ui/conftest.py` (starts uvicorn on a free port with `BESLUITSTUDIO_VANDAAG=2026-05-01`)

**Interfaces:**
- Consumes: `/v1/scenarios/...` endpoints (Tasks 6–8).
- Produces:
  - Page `GET /burger/{scenarioId}/{burgerId}?fase=&taal=` serving `index.html`; static files under `/static/`; locales under `/static/locales/<lang>.json`.
  - Port from the HTML proposal: CSS variables/colours, tabs (`understand`, `trust`, `act`, `support`, `whatif`), deadline bar (levels ok/soon ≤14 days/urgent ≤7/over), fact rows with "Dit klopt niet" form, Merkle verify UI + tamper toggle (recomputes leaf client-side from `canonical_facts` returned by the API → add `feiten_canoniek` field to the `/uitleg` response), access log, call-me, helper access, read-aloud (`speechSynthesis`, voice by `lang`), font-size buttons, focus styles. Replace `L(nl,en)` with `t(key)` over the locale file; all case content from the API.
  - New: timeline at top (`record.tijdlijn`; click a phase reloads with `?fase=`), "Originele brief" toggle per document (shows `tekst`, or `inhoud` as a table), language switcher listing `presentatie.talen`, fallback notice when `record.fallback`, SIM/ECHT label from `record.labels`, "Voorbeeld met verzonnen personen" banner.
  - Every section root has `data-sectie="<tab>.<onderdeel>"`; the list goes in `docs/sections.md` (e.g. `understand.kernzin`, `understand.waarom`, `understand.gegevens`, `understand.wat_als`, `understand.wat_nu`, `understand.computer`, `trust.controlecode`, `trust.inzage`, `act.corrigeren`, `act.aanvullen`, `act.bezwaar`, `support.contact`, `support.status`, `support.hulp`, `support.vorm`).
  - `<html lang dir>` from the locale; CSS uses logical properties.
- The `whatif` tab is a placeholder in this task ("Binnenkort"); filled in Task 13.

- [ ] **Step 1: Write failing Playwright tests**: `test_decision_above_fold` (`[data-sectie="understand.kernzin"]` within the 1280×720 viewport), `test_every_actionable_fact_has_button`, `test_countdown_shows_39_days`, `test_switch_to_english`, `test_lotte_phase1_shows_no_documents_message`, `test_timeline_navigates_phases`, `test_check_code_verifies_and_tamper_fails`, `test_correction_submit_shows_mock_receipt`, `test_original_letter_toggle`, `test_axe_no_serious_violations` (inject axe-core from `node_modules` or CDN; assert no `serious`/`critical`).
- [ ] **Step 2: Run** `uv run playwright install chromium && make test-ui` → FAIL
- [ ] **Step 3: Implement** view, locales, page router, `docs/sections.md`.
- [ ] **Step 4: Run** `make test-ui` → PASS; manually open `/burger/GZG-LHT-2026-001/ruben_pietersen` and read it once as Ruben.
- [ ] **Step 5: Commit** `feat(besluitstudio): interactive decision view`

---

### Task 10: Simulation contract, results endpoint and overlay

**Files:**
- Create: `besluitstudio/sim/__init__.py`, `besluitstudio/sim/contract.py`, `besluitstudio/sim/export.py`, `besluitstudio/api/routers/simulatie.py`, `sim-results/.gitkeep`, `sim-results/example.json` (hand-written, 3 findings for Ruben fase 1, `run.provider: "voorbeeld"`), `sim.schema.json` (generated)
- Modify: `besluitstudio/web/burger/app.js`, `style.css` (overlay)
- Test: `tests/test_sim_contract.py`, `tests/ui/test_overlay.py`

**Interfaces:**
- Produces:
  - Pydantic models exactly as spec §6: `Run(id, engine: str, provider, model, profielId, profielVersie, variant: Literal["origineel","profiel"], gestart: datetime)`, `Score(begrijpen, vertrouwen, handelen, steun: float in [0,1])`, `Suggestie(pad: str, nieuw: str)`, `Bevinding(scenarioId, burgerId, fase, persona, sectie, zin, vraag, antwoord, score: Score, bump: Literal["jargon","doodlopend","termijn_gemist","feit_gemist","route_onduidelijk"] | None, suggestie: Suggestie | None)`, `SimResult(run: Run, bevindingen: list[Bevinding])`. Add `engine` to `Run` (spec §6.1 records which engine).
  - Validators: `sectie` must be in the ids from `docs/sections.md` (load the list from `besluitstudio/web/sections.txt`, one id per line, generated alongside the doc); `suggestie.pad` must resolve in the profile.
  - `SimInput(BaseModel)`: `scenario: dict`, `burgers: dict`, `uitleg: list[ExplanationRecord]`, `origineel: list[Document]`; `export_inputs(scenario_id: str, out: Path) -> Path` + CLI `python -m besluitstudio.sim.export --scenario <id> --out sim-input/`.
  - `POST /v1/simulatieresultaten` (validates `SimResult`, stores under `sim-results/<run.id>.json`), `GET /v1/simulatieresultaten?scenarioId=&profielVersie=` (loads all files in `sim-results/`). `make sim-schema` writes `sim.schema.json` for the teammate.
  - Overlay: toggle "Toon simulatie" (hidden unless `?officier=1`); markers on `[data-sectie]` with count of bumps, popover with persona, quote and suggestion; label "Voorspelling met gesimuleerde lezers, geen test met inwoners".

- [ ] **Step 1: Write failing tests**: `test_example_results_validate`, `test_unknown_section_rejected`, `test_bad_suggestion_path_rejected`, `test_post_and_get_results`, `test_export_inputs_has_no_internal_docs`; UI: `test_overlay_hidden_for_residents`, `test_overlay_marks_sections`.
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run** `make test && make test-ui` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): simulation contract and overlay`
- [ ] **Step 6: Share** `sim.schema.json`, `docs/sections.md` and `sim-results/example.json` with the teammate (out-of-band) before they build against it.

---

### Task 11: Reuse proof — dakkapel and WOZ profiles + domain-word guard

**Files:**
- Create: `profiles/omgevingsvergunning-dakkapel/v1.yaml`, `profiles/woz-beschikking/v1.yaml`
- Test: `tests/test_reuse.py`

**Interfaces:**
- Consumes: generator (Task 3), engine, API, view.
- Generate both with the Task 3 CLI, then curate to `status: concept` (nl complete, en optional → fallback in the view). `algoritme.echt_of_sim: sim` for both. Henk (`henk_de_wit`, third party) gets `acties` `[bezwaar, contact]` in `fase_1_aanvraag_en_vergunning`; the Bakkers get `[contact, status]` there.

- [ ] **Step 1: Write failing tests**: `test_all_recipients_all_phases_build` (`@pytest.mark.slow`: every scenario × every recipient × every phase they have × `nl`,`en` → `build_record` + `seal` succeed), `test_neighbour_and_applicant_differ` (Henk vs Bakkers in dakkapel phase 1 → different `acties`), `test_woz_inhoud_document_in_record`, `test_no_domain_words_in_code` (scan `besluitstudio/**/*.py`, case-insensitive, for `gezag|woz|dakkapel|paspoort` → none).
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Generate and curate profiles**; fix any engine assumptions that broke (no domain branches).
- [ ] **Step 4: Run** `make test-all` → PASS (UI tests included; add a parametrized Playwright smoke test that opens each scenario/recipient view and asserts `understand.kernzin` or a "no decision in this phase" message is visible).
- [ ] **Step 5: Commit** `feat(besluitstudio): dakkapel and WOZ profiles prove reuse`

---

### Task 11b: More situations (data only)

**Files:**
- Create: `data/onegov3-scenarios/build_gezag_varianten.py`, `data/onegov3-scenarios/scenario_gezag_niet_te_bepalen.json`, `scenario_gezag_gegevens_onjuist.json`, `scenario_gezag_gezamenlijk.json`
- Modify: `profiles/reisdocument-minderjarige/v1.yaml` → `v2.yaml` (`scenarios` list + any new `gegevens`/`wat_als`)
- Test: `tests/test_situations.py`

**Interfaces:**
- Consumes: the existing `build_gezag.py` structure and `burgercontext.SCHEMA` (same format; reuse its helper `koppel_ontvangers`).
- Situations, in this order (spec §4, items 4–6): **niet te bepalen** (child registered in RNI, facts from starter case `gezag-meerderjarige/meerderjarige-rni:18`; phase 1 ends with "can we check before you decide?" request, no objection phase); **gegevens onjuist** (joint authority in gezagsregister not visible in BRP; resident uses "Dit klopt niet"; phase 2 = correction, not objection); **gezamenlijk gezag** (both parents consent; single phase, no objection). Each: fictional names, test BSNs, `legenda.SIM`, `zorgvuldigheid` note.
- No code changes in `besluitstudio/`; if one is needed, it must be generic and covered by a test in Task 11's style.

- [ ] **Step 1: Write failing test** `test_new_situations_render` (`@pytest.mark.slow`): each new scenario loads, maps to the gezag profile, and every recipient × phase builds and seals; the "gegevens onjuist" record has a decisive fact with action `corrigeren`.
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Write the build script and generate the three JSON files; update the profile to v2.**
- [ ] **Step 4: Run** `make test-all` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): three more gezag situations`

---

### Task 12: LLM client config and profile text drafting

**Files:**
- Create: `llm.toml`, `.env.example`, `besluitstudio/llm/__init__.py`, `besluitstudio/llm/config.py`, `besluitstudio/llm/client.py`, `besluitstudio/llm/smoke.py`, `besluitstudio/generate/draft_texts.py`
- Modify: `.gitignore` (add `.env`, `.llm-cache/`), `Makefile` (`llm-smoke`)
- Test: `tests/test_llm_config.py`, `tests/test_draft_texts.py` (`@pytest.mark.llm` for the live part)

**Interfaces:**
- Produces:
  - `llm.toml` with providers `greenpt` (`base_url` placeholder `"SET_FROM_docs.greenpt.ai"`), `ollama` (`http://localhost:11434/v1`, mode `MD_JSON`), `vllm` (`http://localhost:8000/v1`, mode `JSON`), `openrouter` (`https://openrouter.ai/api/v1`, mode `TOOLS`); `[models]` roles `persona`, `extractor`, `suggester`, `drafter` as `"<provider>:<model>"`.
  - `LlmConfig.load(path=Path("llm.toml"), override: str | None = env BESLUITSTUDIO_LLM) -> LlmConfig`; `LlmConfig.client(role: str) -> tuple[instructor.Instructor, str]` (client + model name). Missing key env → `LlmUnavailable` with the env var name in the message.
  - `structured(role: str, response_model: type[T], messages: list[dict], max_retries: int = 2) -> T | None` — Instructor call; on final failure logs and returns `None`; caches responses in `.llm-cache/` keyed by sha256(provider, model, role, messages, schema).
  - `DraftLabels(BaseModel)`: `label: dict[str,str]`, `wat_als: dict[str,str] | None`, `kernzin: dict[str,str] | None`, validator: every value ≤ 25 words per sentence and contains no word from `besluitstudio/generate/jargon.txt`.
  - `draft_texts(profile: Besluitprofiel, talen: list[str]) -> Besluitprofiel` — fills empty `LText` entries only, marks `herkomst.gegenereerd = True`, sets `status = "concept"`; CLI `python -m besluitstudio.generate.draft_texts --profiel <id> --talen nl,en`; appends prompt/model/output to `docs/generation-log.md`.
  - `make llm-smoke PROVIDER=x` → one Dutch prompt returning `DraftLabels`; prints provider, model, latency, pass/fail.

- [ ] **Step 1: Write failing tests**: `test_config_parses_all_providers`, `test_missing_key_names_env_var`, `test_override_selects_provider`, `test_draft_labels_rejects_jargon`, `test_draft_only_fills_empty_fields` (with a fake `structured` monkeypatched), live `test_smoke_default_provider` (`llm`).
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run** `make test` → PASS; `make llm-smoke PROVIDER=<available>` → pass (record result in `docs/assumptions.md`).
- [ ] **Step 5: Commit** `feat(besluitstudio): LLM provider config and text drafting`

---

### Task 13: "Wat als…?" pre-check

**Files:**
- Create: `besluitstudio/engine/vooraf.py`, `besluitstudio/api/routers/vooraf.py`
- Modify: `besluitstudio/profile/schema.py` (optional `vooraf: list[VraagProfiel]`), `profiles/reisdocument-minderjarige/v1.yaml` → `v2.yaml`, `besluitstudio/web/burger/app.js`
- Test: `tests/test_vooraf.py`, `tests/ui/test_whatif.py`

**Interfaces:**
- Produces: `VraagProfiel(id, vraag: LText, opties: list[str], gegeven_id: str)`, `VraagAntwoorden = dict[str, str]`; `precheck(profile, scenarios: list[Scenario], antwoorden) -> PrecheckResult(match: str | None, kernzin: str | None, wat_regelen: list[str], bindend: False, uitleg: str)` — picks the scenario whose curated `gegevens` values equal all answers; none → `match=None`, `uitleg` "Dit kunnen we met deze vragen niet voorspellen. Neem contact op." `POST /v1/vooraf-checks` (no burger id, nothing stored). View tab `whatif` renders the questions from the profile and the result with "Dit is geen besluit".
- Gezag v2 asks 3 questions: married at birth (ja/nee), recognised before 2023 (ja/nee), joint authority registered in gezagsregister (ja/nee/weet niet). With only one gezag scenario, "weet niet" or unmatched combinations return `match=None` — that is the expected honest result.

- [ ] **Step 1: Write failing tests**: `test_matching_answers_return_case_outcome`, `test_unmatched_answers_say_cannot_tell`, `test_precheck_is_never_binding`, UI `test_whatif_tab_shows_result_and_disclaimer`.
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run** `make test && make test-ui` → PASS
- [ ] **Step 5: Commit** `feat(besluitstudio): non-binding pre-check`

---

### Task 14: Pluggable simulator — rule checks and BasisSimulator (build last; skip if teammate's results arrive)

**Files:**
- Create: `data/resident_personas.csv` (export from the Oodle board table `resident_personas.csv`, 9 rows), `besluitstudio/sim/personas.py`, `besluitstudio/sim/protocol.py`, `besluitstudio/sim/checks.py`, `besluitstudio/sim/basis.py`, `besluitstudio/sim/score.py`, `besluitstudio/sim/cli.py`, `besluitstudio/generate/jargon.txt` (if not created in Task 12)
- Test: `tests/test_sim_checks.py`, `tests/test_sim_score.py`, `tests/test_sim_basis.py` (`llm` for live)

**Interfaces:**
- Consumes: `SimInput`, `SimResult`, `Bevinding` (Task 10), `structured` (Task 12), `ExplanationRecord`.
- Produces:
  - `Persona(BaseModel)` from CSV columns `persona, situation, reading_level, language, digital_access, channel, what_we_test, likely_bump`; `load_personas(path) -> list[Persona]`.
  - `class Simulator(Protocol): name: str; def run(self, inputs: SimInput, personas: list[Persona], llm: LlmConfig | None) -> SimResult`.
  - `rule_checks(record: ExplanationRecord, persona: Persona | None) -> list[Bevinding]` (no LLM): jargon hits (`jargon.txt`) → `bump="jargon"` on the section containing the word; termijn missing on a phase with a profile termijn → `termijn_gemist`; persona `digital_access` contains "No DigiD" and every route of an action is online-only → `doodlopend`; sentence > 25 words → `jargon` (B1 proxy).
  - `PersonaAnswers(BaseModel)`: `besluit: str`, `doorslaggevend_feit_id: str | None` (validator: in record fact ids or None), `wat_doen: str`, `uiterlijk: date | None`, `contact: str`, `fout_herstellen_actie: str | None` (validator: an action id or None), `bezwaar: Literal["ja","nee","weet_niet"]`, `vertrouwen: int` (1–5), `laatst_gelezen_sectie: str`.
  - `score(answers: PersonaAnswers, record: ExplanationRecord) -> Score` (deterministic: `begrijpen` = mean of decisive-fact match and kernzin keyword overlap ≥ 0.5; `handelen` = mean of deadline match and correction action match; `steun` = 1 if `contact` mentions any `record.contact[].wie`; `vertrouwen` = (vertrouwen-1)/4).
  - `BasisSimulator(Simulator)`: name `"basis"`; for persona × recipient × phase × variant builds one prompt (persona row + `burgercontext` for that phase + rendered text: original document text for `origineel`, letter text for `profiel`), calls `structured("persona", PersonaAnswers, ...)`, scores, emits a `Bevinding` per weak dimension (< 0.5) with `sectie = laatst_gelezen_sectie`; `None` answer → finding with `bump=None` and `antwoord="(niet gescoord)"`.
  - CLI `python -m besluitstudio.sim.cli --engine basis|tinytroupe --scenario <id> --llm <provider> --personas 5` → writes `sim-results/<run-id>.json`. `--engine tinytroupe` imports `besluitstudio_tinytroupe` (teammate's adapter) or exits with "TinyTroupe-adapter niet geïnstalleerd".

- [ ] **Step 1: Write failing tests**: `test_jargon_detected_in_original_letter`, `test_dead_end_for_no_digid_persona`, `test_score_perfect_answers_is_one`, `test_score_wrong_fact_lowers_begrijpen`, `test_invalid_fact_id_rejected_by_model`, `test_basis_with_fake_llm_produces_valid_simresult` (monkeypatch `structured`), live `test_basis_one_persona` (`llm`).
- [ ] **Step 2: Run** → FAIL
- [ ] **Step 3: Implement**
- [ ] **Step 4: Run** `make test` → PASS; one live run with the available provider → results visible in the overlay.
- [ ] **Step 5: Commit** `feat(besluitstudio): rule checks and basis simulator`

---

### Task 15: Submission readiness

**Files:**
- Modify: `README.md`, `Makefile`
- Create: `docs/assumptions.md`, `docs/demo.md`

**Interfaces:** none new.

- [ ] **Step 1: Write `README.md`**: what it is (2 paragraphs, for whom, why), how to run (`uv sync`, `make run`, open `/burger/GZG-LHT-2026-001/ruben_pietersen`), test tiers, LLM use (where, why, which model; provider config), licences, "all persons are fictional", what is simulated (mocks, SIM labels).
- [ ] **Step 2: Write `docs/assumptions.md`**: scope, mocks, demo date via `BESLUITSTUDIO_VANDAAG`, excluded starter scenarios (tagged `to-do`/`skip-verify`), coverage counts from `make test-all` (scenarios × recipients × phases × languages), simulation is a prediction not a resident test, TLS out of scope locally.
- [ ] **Step 3: Write `docs/demo.md`**: the 4-step 3-minute script from spec §8 with exact URLs (`?officier=1` for overlay), and the offline fallback (`BESLUITSTUDIO_VANDAAG=2026-05-01 make run`, cached `sim-results/`).
- [ ] **Step 4: Run** `make test-all` and `make lint` → all PASS; paste the summary line into `docs/assumptions.md`.
- [ ] **Step 5: Commit** `docs(besluitstudio): README, assumptions and demo script`

---

## Drop order if time runs out

Task 14 (basis simulator) → Task 13 (pre-check) → Task 11b (more situations; keep at least one) → Task 12 live drafting (keep config) → Task 8 PDF/print polish → extra Playwright cases. Never drop: Tasks 1–7, 9, 10, 11, 15.
