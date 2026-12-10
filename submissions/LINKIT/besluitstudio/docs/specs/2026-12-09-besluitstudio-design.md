# Besluitstudio: decision profile → interactive decision view (+ resident simulator)

*Design, OneGov #3 Challenge 4 (Open Algoritme). Status: draft for approval. Deadline: Thu 10 Dec 2026, 14:00 (Alkemio).*

## 1. Intent

Government bodies send decisions that an algorithm contributed to, but residents rarely understand them well enough to judge whether to accept, correct or object. We build a loop that a government body can run **before** a decision goes out:

```
source (rules, register entry, decision file, law) + case scenario (phases, documents, citizens)
   │ ① generate (offline, agent-assisted)  → officer reviews/approves
   ▼
decision profile (YAML, versioned, per decision type, per phase)
   │ ② render (deterministic engine)
   ├─► letter (B1, print/PDF)
   ├─► MijnOverheid message (labelled mock)
   └─► interactive decision view "Mijn besluit" (understand · trust · act · support), per citizen, per phase
   │ ③ simulate (teammate, TinyTroupe)
   ▼
resident simulator: personality persona × citizen's case role reads what that citizen receives
   │ findings + suggested profile changes (JSON contract, §6)
   └─► officer accepts ─► new profile version ─► re-render ─► shown in the view (before/after)
```

**Two users** (from the challenge): the **resident** (understand, trust, act, get support) and the **government body / algorithm owner** (configure once, see where residents get stuck, improve before sending).

**Team split (2 people, parallel versions):**
- **This design's builder:** decision profile + schema, engine + ledger, ADR API, **interactive view**, letter.
- **Teammate:** TinyTroupe resident simulator. Connected through the contract in §6, so neither blocks the other.

Sources: Oodle board "OpenAlg" (*What a resident needs* — 17 notes; *7. Proposed design*; *9. Resident simulator*; `resident_personas.csv`), the HTML proposal `submissions/linkit/design/sample-interactive-view.html`, and the case scenarios in `submissions/linkit/data/onegov3-scenarios/`.

## 2. Goals, non-goals, anti-goals

**Goals (by 14:00)**
- G1. **Gezag case end-to-end** (`GZG-LHT-2026-001`, Ruben/Lotte/Noor): every phase and every document a citizen receives, rendered from the profile and explorable in the interactive view, for both Ruben (applicant, later objector) and Lotte (gezag holder, interested party).
- G2. **More situations as data, not code:** the dakkapel (`DAK-LHT-2026-001`, third-party objector) and WOZ (`WOZ-RTD-2026-001`) cases load into the **same profile format and view**; further situations are added from the backlog (§4) as time allows.
- G3. A **decision profile** YAML + JSON Schema that is domain-agnostic (no gezag/WOZ/dakkapel in code) → S3, C4.
- G4. Interactive view covering the 17 needs, driven only by profile + case record; multilingual by design.
- G5. Every sentence a resident reads is traceable to a fact, a rule at a pinned version, or a template at a profile version (S1, S4).
- G6. API conforms to NL GOV API Design Rules 2.1.0, linted with Spectral.
- G7. The view can show the teammate's simulation findings on the sections where personas got stuck (§6).

**Non-goals**
- Live code/rule parsing in the demo (step ① runs offline; we show output + log).
- The TinyTroupe simulator internals (teammate). A separate officer studio (if time remains: a simple findings page). Our own fallback simulator (§6.1) is in scope but scheduled **last**.
- Real BRP data/BSNs, real sending, DigiD/auth, real Terugmelding/MijnOverheid/Logboek integrations (labelled mocks).
- Hosting (to be decided; default local laptop demo).

**Anti-goals**
- The LLM determines an outcome or states a fact not in the record.
- Claiming "tested with residents" based on simulation.
- A watertight text that explains nothing (X1); hard-coded motiveringen (X3); a view that only works for gezag.

## 3. Constraints

- Inputs: the three case scenarios (format by `build_*.py` + `burgercontext.py`), starter data (`data/rvig-gezag/scenarios.json`, `data/algoritmeregister/gezag-61781447.json`, `data/uitleg/gezag.yaml`, `data/besluiten/*.yaml`).
- Reuse starter tooling where it fits (`tooling/openalgoritme`: `specs`, `explain`, `register`, `check`).
- Fictional persons only; gezag is sensitive (scenario's `zorgvuldigheid` note: no conflict about care for the child; difference is knowledge of the rules). Respect that tone in all texts and demo.
- Every scenario value is marked `SIM` (simulated) or `ECHT` (real) by the scenario's `legenda`; the view shows that label where it matters (e.g. WOZ algorithm is SIM).
- Licences: code Apache-2.0 (as starter tooling); texts/templates CC BY 4.0. All work in `submissions/linkit/`.
- LLM use (profile drafting, translation drafts) via any OpenAI-compatible endpoint (§5.6); README states where/why/which model.

## 4. Scenarios and situations

**Scenario = one case narrative** (existing format): `betrokkenen`, `wettelijk_kader`, `algoritme`, phases `fase_N_*` (each with data, `proces_audit_trail`, `uitkomst`, `communicatie[]` with `document`, `tekst`, `intern`, `ontvangers[{burger, rol_bij_ontvangst}]`), and `burgercontext.burgers.<id>.fases.<fase>` (rol, wat_wil_de_burger, wat_staat_op_het_spel, informatiepositie, omkeerbaarheid_en_tijdsdruk, relatie_tot_andere_partijen, ontvangt_in_deze_fase).

**Situation = scenario + decision profile + citizen + phase.** The view URL is `/burger/{scenarioId}/{burgerId}?fase=<fase>&taal=<lang>`; it shows that citizen's timeline across phases and only the documents they received.

**Situation backlog (in order; each is a new scenario JSON via a `build_*.py`, no code changes):**
1. ✅ Gezag/passport — father without gezag (existing; demo).
2. Dakkapel — applicant and **third-party objector** see different views of the same decision (existing).
3. WOZ — valuation objection with comparison properties (existing).
4. Gezag — **"gezag niet te bepalen"** (child registered in RNI; from starter `gezag-meerderjarige/meerderjarige-rni:18`): the "information missing → can we check before you decide?" path.
5. Gezag — **data is wrong**: gezag recorded in the gezagsregister but not visible in BRP → "Dit klopt niet" / correction route instead of objection.
6. Gezag — **joint authority** happy path (consent from both parents needed; no objection).
7. A resident with **no DigiD / paper only** in any of the above (tests the paper + phone routes; pairs with persona Ria).

## 5. Architecture (this builder's scope)

```
submissions/linkit/
  pyproject.toml           # fastapi, uvicorn, pydantic, jinja2, pyyaml, instructor, openai; ../../tooling editable
  besluitstudio/
    scenario/   loader.py (scenario JSON → typed model, pydantic), validate
    profile/    schema.py (pydantic) → profile.schema.json ; loader ; versions
    generate/   build_profile.py (offline step ①)
    engine/     record.py (scenario + profile + burger + fase → ExplanationRecord, deterministic)
    ledger/     merkle.py (append-only Merkle log, inclusion proofs, check codes)
    render/     letter.py, message.py, templates/ (Jinja)
    api/        app.py (FastAPI, ADR middleware, problem+json), routers/
    web/        burger/ (interactive view: HTML/CSS/vanilla JS), locales/<lang>.json
  profiles/     <profielId>/v1.yaml ...
  data/         onegov3-scenarios/ (inputs), resident_personas.csv (exported from board)
  sim-results/  findings JSON from the teammate's simulator (contract §6)
  tests/        pytest + playwright
  docs/         specs/, generation-log.md, assumptions.md
```

### 5.1 Decision profile (YAML) — the core abstraction

One file per **decision type** per version; reusable across all cases of that type. Every field may carry `herkomst`: `{bron, pad, gegenereerd: bool, gecureerd: bool, goedgekeurd_door}`. Resident-facing texts are **language maps** (§5.5).

```yaml
schema: besluitprofiel/1
id: reisdocument-minderjarige
versie: 1
status: concept | goedgekeurd
domein: gezag                          # label only; no code branches on it
bestuursorgaan: "{scenario.betrokkenen.bestuursorgaan}"
algoritme:
  register_id: "61781447"
  rol: { nl: "Wie het gezag heeft, bepaalt het algoritme ... Het algoritme neemt zelf geen besluit.", en: "..." }
  regels: { repo: BRP-API/brp-api-gezag, commit: <pinned> }
  echt_of_sim: echt                    # WOZ/dakkapel profiles: sim
verantwoordelijk:
  - { wie: "{bestuursorgaan}", rol: { nl: "neemt het besluit" } }
  - { wie: RvIG, rol: { nl: "levert de uitkomst van de gezagsbepaling" } }
fases:                                 # per phase: what the citizen gets and can do
  fase_1_aanvraag_en_besluit:
    documenten: [Verzoek aanvullen aanvraag, Besluit op aanvraag]   # match scenario communicatie.document
    kernzin: { nl: "U kunt geen paspoort voor {minderjarige} aanvragen zonder toestemming van {gezaghouder}.", en: "..." }
    acties: [aanvullen, corrigeren, bezwaar, contact]
    termijn: { soort: bezwaar, weken: 6, vanaf: uitkomst.datum, wet: "Awb 6:6/6:7" }
  fase_2_bezwaar:
    acties: [aanvullen, contact, status]
  fase_3_beslissing_op_bezwaar:
    acties: [beroep, contact]
    termijn: { soort: beroep, weken: 6, vanaf: uitkomst.datum }
gegevens:                              # what data is available; which elements are actionable
  - id: erkenning
    label: { nl: "{vader} heeft {minderjarige} erkend op {datum_erkenning}", en: "..." }
    pad: fase_1_aanvraag_en_besluit.brp_gegevens.minderjarige.ouder2      # where in the scenario
    bron: { register: BRP, houder: "gemeente van inschrijving" }
    doorslaggevend: true
    acties: [corrigeren]
    wat_als: { nl: "Hebben jullie samen het gezag laten vastleggen bij de rechtbank? Dan staat dat in het gezagsregister. Stuur een uittreksel.", en: "..." }
acties:                                # catalogue of actions and where they go
  corrigeren: { label: { nl: "Dit klopt niet" }, route: gemeente_inschrijving, standaard: Terugmelding, termijn_stopt: false }
  aanvullen:  { label: { nl: "Ik heb meer informatie" }, accepteert: [uittreksel_gezagsregister, verklaring_toestemming] }
  bezwaar:    { label: { nl: "Ik ben het niet eens" }, vooringevuld: true }
  beroep:     { label: { nl: "Naar de rechter" }, route: rechtbank }
  contact:    { label: { nl: "Ik wil iemand spreken" }, kanalen: [telefoon, terugbelverzoek, balie] }
  status:     { label: { nl: "Waar staat mijn zaak?" } }
  vooraf_checken: { anoniem: true, bindend: false }
geschiedenis:                          # sources and immutable history of facts
  grootboek: merkle
  controlecode: true
  inzage_log: { standaard: "Logboek Dataverwerkingen", bron: proces_audit_trail }
contact:                               # contact, escalation, handover
  - { niveau: 1, wie: behandelaar, kanalen: [telefoon, terugbelverzoek] }
  - { niveau: 2, wie: klachtencoordinator }
  - { niveau: 3, wie: Nationale ombudsman, wanneer: { nl: "na afhandeling van uw klacht" } }
  - { niveau: 3, wie: advocaat, wanneer: { nl: "bij beroep" } }
  hulp: [Juridisch Loket, IDO bibliotheek]
  machtigen: true
presentatie: { talen: [nl, en], niveau: B1, vormen: [web, papier, voorlezen] }
```

Profiles to write: `reisdocument-minderjarige` (gezag), `omgevingsvergunning-dakkapel`, `woz-beschikking`. The JSON Schema is generated from pydantic and committed.

### 5.2 Step ① — generating a profile (offline)

`python -m besluitstudio.generate --scenario <file> --profiel <id>` reads the scenario (+ starter files for gezag) and:
- **Deterministically** fills: phases, documents per phase, recipients, legal framework, algorithm block, deadlines from `uitkomst`/`rechtsmiddel`, audit-trail source.
- **Lists candidate `gegevens`** from the scenario's data blocks (`brp_gegevens`, `object`, `algoritme.gebruikte_gegevens`); a human curates (`gecureerd: true`).
- **LLM drafts only** B1 labels, `kernzin`, `wat_als` and translations (`gegenereerd: true`, need approval). Structured via Instructor (§5.6).
- Writes `profiles/<id>/v1.yaml`, appends inputs (hashes), prompts, model and outputs to `docs/generation-log.md`.

### 5.3 Step ② — engine, ledger, renderers

`engine.record.build(scenario, profile, burger_id, fase, taal) → ExplanationRecord` — pure, deterministic:
- `uitkomst` and facts come from the scenario, never from an LLM.
- `documenten`: only those with this citizen in `ontvangers` (internal documents never shown).
- `kernzin`, `waarom` (doorslaggevende gegevens, max 4), `wat_als`, `acties` per fact and per phase, `termijn` (date + days left), `contact`, `bronnen`, `regel` (for gezag: rule text + pinned URL via starter `explain`).
- `tijdlijn`: all phases with status done/now/next for this citizen.
- `inzage`: who processed the data, from `proces_audit_trail` (Logboek Dataverwerkingen-shaped, labelled mock).
- `verantwoording`: each sentence → fact path / rule@commit / template@profile-version.

**Ledger:** append-only Merkle log (as in the HTML proposal). Leaf = SHA-256 of canonical JSON of the language-independent record; inclusion proof against a published root; **controlecode** = 12 hex chars of the leaf (HTML's format). Same code in every language.

**Renderers** (read the record only): letter (HTML + print CSS → PDF via browser), MijnOverheid message (short text + link, labelled mock), and the interactive view.

### 5.4 Interactive view "Mijn besluit"

Based on `design/sample-interactive-view.html`; its hard-coded `FACTS`, `REC`, `DEADLINE`, `ACCESS`, `TABS` texts and `simulate()` logic are replaced by the API record and locale files. Keeps: tabs in the board's colours, deadline bar + countdown, fact rows with source and "Dit klopt niet", Merkle check + tamper demo, access log, call-me, helper access, read-aloud, font size, focus styles.

| Group | Elements |
|---|---|
| Timeline (new, top) | this citizen's phases (application → decision → objection → decision on objection), current phase highlighted; documents received per phase, original text one click away |
| Try first | "Wat gebeurt er als ik aanvraag?" — answers map to curated `gegevens`; the engine picks the matching situation; if none matches it says it can't tell |
| Understand | decision sentence · why · data used (source + date) · what would change it · what now (who, by when) · computer involved / who's responsible (register link; SIM label where applicable) |
| Trust | check-code verification · who looked at my data |
| Act | "Dit klopt niet" per fact · send more information · bezwaar/beroep with pre-filled form + countdown · check before decision |
| Support | person / call-me (doesn't stop the deadline) · case status · free help + give someone access · paper / read aloud / languages |
| Simulation overlay (toggle, officer only) | markers on sections where personas got stuck, with quote and suggested change (§6) |

Different citizens in the same case see different views (e.g. dakkapel: applicants vs neighbour; gezag: Ruben vs Lotte). Forms post to mock endpoints and show a receipt.

### 5.5 Languages (multilingual by design)

Now **nl (B1) and en**; later any language **without code changes**.
- Resident-facing profile texts are language maps; a plain string = `nl`. Approved profiles must cover all `presentatie.talen`; otherwise fallback to `nl` with a visible "not yet available in your language" notice (allowed in the demo).
- UI strings in `web/locales/<lang>.json` (HTML's `L(nl,en)` → key lookup). Outcome templates per language (`data/uitleg/gezag.<lang>.yaml`, fallback Dutch).
- Facts/outcome are language-independent; only rendering is localized. Legal terms keep the Dutch term in brackets.
- RTL-ready (`lang`/`dir` from locale, CSS logical properties). API: `Accept-Language` → `Content-Language`. Read-aloud uses the browser voice for that language.
- Original scenario documents stay in Dutch (they are the "before"); the view offers the explained version in the chosen language.

### 5.6 LLM providers and structured output

Only used offline (profile drafting, translation drafts) in this scope; the teammate's simulator uses the **same config**.
- One OpenAI-compatible client; named providers in `llm.toml`: **GreenPT, Ollama, vLLM, OpenRouter** (base URLs in config, keys only via `.env`). Model per role. Provider + model stored with each output; cache key includes both.
- **Instructor** for every call we make: returns pydantic models (`DraftLabels`, `ProfilePatch`), validation errors fed back, max 2 retries; mode per provider (`TOOLS` or `JSON`/`MD_JSON` for small local models). Failure → logged, field left empty, never guessed.
- Validators carry domain rules (a patch path must exist in the schema; a fact reference must exist in the scenario). The same pydantic models define API input validation and the OpenAPI spec. Pydantic AI not used (agent framework overlaps TinyTroupe).
- `make llm-smoke PROVIDER=x` checks a provider (Dutch prompt + structured output) before use.

### 5.7 API (NL GOV API Design Rules 2.1.0)

Base `/v1`, Dutch resource names, kebab-case paths, camelCase query params, `API-Version` header, ADR security headers, `application/problem+json`, `/v1/openapi.json` with contact info. Spectral lint (`https://static.developer.overheid.nl/adr/ruleset.yaml`) in tests. TLS out of scope locally (noted in assumptions).

| Method & path | Purpose |
|---|---|
| `GET /v1/scenarios` · `GET /v1/scenarios/{scenarioId}` | list / read case scenarios |
| `GET /v1/besluitprofielen` · `GET /v1/besluitprofielen/{profielId}/versies/{versie}` | list / read profiles |
| `POST /v1/besluitprofielen/{profielId}/versies` | new version from accepted patches |
| `GET /v1/scenarios/{scenarioId}/burgers/{burgerId}/uitleg?fase=&profielVersie=` | ExplanationRecord (`Accept-Language`) |
| `GET /v1/scenarios/{scenarioId}/burgers/{burgerId}/brief?fase=` | letter (`Accept: text/html`) |
| `GET /v1/controlecodes/{code}` | verify check code + Merkle proof |
| `POST /v1/vooraf-checks` | pre-check (anonymous, non-binding) |
| `POST /v1/correctieverzoeken` · `/v1/aanvullingen` · `/v1/bezwaren` · `/v1/terugbelverzoeken` | mock submissions → receipt |
| `POST /v1/simulatieresultaten` · `GET /v1/simulatieresultaten?scenarioId=&profielVersie=` | teammate posts / view reads findings (§6) |

Pages (not API): `/burger/{scenarioId}/{burgerId}`. Dutch standards as **labelled mocks**: Terugmelding (correction), Logboek Dataverwerkingen (inzage). CloudEvents for status only if time remains.

## 6. Contract with the simulator (teammate)

**Simulator reads:** `GET /v1/scenarios/{id}` (incl. `burgercontext`), `GET .../burgers/{burgerId}/uitleg` and `.../brief` per phase — or the same JSON from files if the API isn't up yet (`besluitstudio export --out sim-input/`). Simulated resident = **personality** (`resident_personas.csv`, 9 rows) × **case role** (`burgercontext.burgers.<id>.fases.<fase>`). A/B: **original** scenario documents vs **profile-rendered** versions.

**Simulator writes** (JSON file in `sim-results/` or `POST /v1/simulatieresultaten`), pydantic-defined, shared schema:
```json
{ "run": {"id": "...", "provider": "greenpt", "model": "...", "profielId": "reisdocument-minderjarige", "profielVersie": 1,
          "variant": "origineel|profiel", "gestart": "2026-12-10T01:00:00Z"},
  "bevindingen": [
    { "scenarioId": "GZG-LHT-2026-001", "burgerId": "ruben_pietersen", "fase": "fase_1_aanvraag_en_besluit",
      "persona": "Tom", "sectie": "understand.waarom", "zin": "…", "vraag": "Waarom?", "antwoord": "…",
      "score": {"begrijpen": 0.4, "vertrouwen": 0.6, "handelen": 0.2, "steun": 1.0},
      "bump": "jargon|doodlopend|termijn_gemist|feit_gemist|route_onduidelijk|null",
      "suggestie": {"pad": "gegevens[erkenning].wat_als.nl", "nieuw": "…"} } ] }
```
`sectie` ids are stable `data-sectie` attributes in the view, published in `docs/sections.md`. The view's simulation overlay reads this; accepted `suggestie`s become a new profile version.

### 6.1 Pluggable simulator — we can run it ourselves if needed

The contract is backed by a small interface in our package, so the simulator is a plug-in, not a dependency:

```python
class Simulator(Protocol):
    name: str
    def run(self, inputs: SimInput, personas: list[Persona], llm: LlmConfig) -> SimResult: ...
```
- `SimInput`, `Persona`, `SimResult` are the shared pydantic models from §6 (one source of truth; the teammate imports them or validates against the exported JSON Schema).
- **`TinyTroupeSimulator`** — the teammate's work, plugged in as an adapter (or their JSON files dropped into `sim-results/`).
- **`BasisSimulator`** — our own fallback, deliberately thin (~200 lines): for each (persona × citizen role × phase × variant) it builds one prompt from the personality row + `burgercontext` + the rendered text, asks the five tasks (what was decided, why, what can you do by when, whom to contact, how to fix a wrong fact) plus object yes/no and trust 1–5, gets `PersonaAnswers` via **Instructor** from any configured provider, and **scores deterministically** against the ExplanationRecord. No multi-agent world, no navigation simulation.
- Rule-based checks (jargon list, deadline present, dead-end per persona channel vs. routes, B1 proxy) live in our package and run for **both** simulators, without an LLM.
- Selected with `besluitstudio simulate --engine basis|tinytroupe --llm <provider>`; the run records which engine was used. The view and the contract don't care which one produced the findings.
- Order: build only after the view + API work end-to-end; skip if the teammate's results arrive on time.

## 7. Quality

| Tier | When | Scope | Budget |
|---|---|---|---|
| `make test` | every change | unit tests; engine + ledger on the gezag case (all citizens × phases) + ~10 starter scenarios; schema; Spectral; no LLM, no browser | < 30 s |
| `make test-ui` | after UI changes | Playwright + axe-core on Ruben and Lotte views, nl + en | < 2 min |
| `make test-all` | once before freeze (~Thu 11:00), CI | **all** scenarios × all citizens × all phases × all languages; engine determinism over all verified starter scenarios; Playwright over every situation; grep test: no domain words in `besluitstudio/` code | minutes |

Key assertions: decision sentence above the fold; every actionable fact has "Dit klopt niet"; deadline + countdown correct; internal documents never shown; a citizen only sees documents addressed to them; check code verifies and tamper demo fails verification; same check code across languages; missing translation shows the fallback notice. LLM-drafted resident text is accepted only if facts re-extracted from it match the record. Pytest markers `slow`/`ui` keep the big tiers out of the default run; coverage of "all" is reported in `docs/assumptions.md`.

## 8. Demo (3 min) and fallback

1. Ruben receives "Besluit op aanvraag": original letter (left) vs interactive view (right) — decision, why (recognition ≠ gezag since 2023), what would change it (gezagsregister), deadline countdown, "Dit klopt niet", call-me.
2. Switch to Lotte in the objection phase: different view of the same case.
3. Toggle simulation overlay: where Tom/Ahmed got stuck; accepted suggestion → v2 → the improved section.
4. Switch to dakkapel (neighbour Henk) and WOZ (Inge): same view, same profile format → reusable.
Fallback: local laptop, all data and simulation results as files; no network needed.

## 9. Decided by the user

- Approach A (FastAPI app; static export fallback). TinyTroupe for simulation (teammate). YAML decision profile. Loop ①→②→③, improvements shown in the interactive view.
- Step ① offline, from the repo's examples. HTML proposal is the base of the view.
- NL GOV API standards. Multilingual by design (nl + en now). Any OpenAI-compatible LLM (GreenPT, Ollama, vLLM, OpenRouter). Instructor for structured output.
- Test everything, but in tiers so development stays fast.
- 2 builders: this scope = profile, engine, API, interactive view; teammate = simulator.
- Start with the gezag case (a), add more situations.
- The simulator must be pluggable so we can run our own if needed (§6.1).

## 10. Builder's calls (correctable)

- Package `besluitstudio`, folder `submissions/linkit/`; Python 3.12, uv, ruff, pytest (no `PYTHON.md` found).
- Simulation contract and section ids as in §6 (to confirm with the teammate before either side builds against it).
- Persona table exported from the board to `data/resident_personas.csv`.
- `gegevens` curated with generator assistance; only verified starter scenarios used for determinism tests.
- Demo local; hosting decided separately.
- Situation backlog order as in §4.

## 11. Left to the builder

Exact CSS and layout, jargon list, B1-proxy thresholds, test fixtures, letter typography.
