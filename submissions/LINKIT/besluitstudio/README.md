# Besluitstudio

**For whom:** government bodies that send decisions shaped by an algorithm, and the residents who receive them.
OneGov #3, Challenge 4 (Open Algoritme), team LINKIT.

**What it is.** A *decision profile* (YAML) describes one type of decision:
- which data it uses and where that data comes from
- which facts were decisive
- what a resident can do about each fact
- the deadlines
- whom to contact, and how to escalate

From one profile and a case, Besluitstudio produces three things:
- a plain-language letter
- a short message
- an interactive page, **Mijn besluit**

On Mijn besluit, residents can *understand* the decision, *check* that the facts were not changed afterwards, *act* (correct a fact, add information, object), and *get help*. A simulator with fictional resident personas predicts where readers get stuck **before** a letter is sent.

**Why.** Algorithm registers explain the algorithm to experts. Residents need the explanation of *their* decision, in their language, with a way out. The profile makes that explanation reusable across decisions. The view and the API stay the same for a passport refusal (gezag), a building permit (dakkapel) and a property valuation (WOZ). No domain logic sits in the code; a test guards this.

## Run it

```bash
uv sync                      # Python 3.12+
make run                     # http://127.0.0.1:8000
```

Then open:
- http://127.0.0.1:8000/burger/GZG-LHT-2026-001/ruben_pietersen?fase=fase_1_aanvraag_en_besluit
- the dark **Besluitstudio** panel holds the system settings (case, resident, phase, language, profile version, simulation overlay, demo notices); the rest is the resident view
- add `&studio=0` for the resident view only
- on a person's first step the page opens with the **paper letter**: the body's house style, fictional addresses (`presentatie.adressen` in the profile, return address in `themes.json`) and a QR code, on A4 pages (text that does not fit continues on the next page). The QR code is decorative and cannot be scanned; clicking it opens Mijn besluit. In the studio, the **Brief | Mijn besluit** switch under Fase changes between the two (`&weergave=besluit`).
- under **Functies voor de inwoner** you switch individual resident functions off, such as letter check, "Dit klopt niet", objection or read-aloud (`&verberg=controleren,klopt_niet`). A tab disappears when all its functions are off.
- the case sets the house style (`presentatie.huisstijl` in the profile). The bodies are fictional: Gemeente Lindenhout, Gemeente Maasdelta and the Rijksdienst voor Burgerzaken. A neutral style uses NL Design System example tokens (EUPL-1.2). The studio **Huisstijl** setting overrides it (`&huisstijl=`). Themes live in `besluitstudio/web/themes/`: one CSS file and one emblem per body.
- `&taal=en` for English

For a fixed demo date, start it as `BESLUITSTUDIO_VANDAAG=2026-05-01 make run`. The demo script is in [docs/demo.md](docs/demo.md).

API documentation: `/v1/docs` and `/v1/openapi.json`. The API follows the NL GOV API Design Rules; the ADR Spectral linter reports 0 errors.

## Tests

| Command | What runs | When |
| --- | --- | --- |
| `make test` | unit and API tests (fast, < 1 s) | while developing |
| `make test-ui` | Playwright and axe accessibility tests on the view | before a commit to the view |
| `make test-all` | everything except live LLM calls, including the ADR lint (needs `npx`) | before submission |
| `uv run pytest -m llm` | live LLM smoke and simulator tests | with a provider configured |

## Where an LLM is used, and where not

The decision, the facts, the deadlines and the check codes are **deterministic** and come from the case data and the profile. An LLM never decides anything here. It is used in two places only:
1. **Drafting missing translations** of profile texts (`python -m besluitstudio.generate.draft_texts`). Drafts must keep the `{placeholders}` and pass B1 checks: at most 25 words per sentence and no jargon. The result is always a *concept*, never an approved profile.
2. **Simulated readers** (`python -m besluitstudio.sim.cli --engine basis`). A persona reads the letter and answers five questions. Our code then scores the answers against the decision record, so the model never grades itself.

Any OpenAI-compatible provider works; see `llm.toml`:
- **Ollama**: the default is the team server (`ollama-team`, Qwen4; URL in `.env` as `OLLAMA_TEAM_URL`); `ollama` is the laptop
- **vLLM**
- **OpenRouter**
- **GreenPT**

Override the provider with `BESLUITSTUDIO_LLM=provider[:model]`. Keys go in a local `.env` (see `.env.example`); never commit them. Output is validated with Instructor and pydantic. Tested model: `qwen3.8:27b-mlx` on Ollama (see [docs/assumptions.md](docs/assumptions.md)).

## The simulator is pluggable

Simulators exchange `SimInput` and `SimResult` JSON. The schema is in `sim.schema.json`, and the section ids are in [docs/sections.md](docs/sections.md). To plug one in, either:
- drop result files into `sim-results/`
- `POST /v1/simulatieresultaten`

Two engines plug into this:
- `BasisSimulator`, which is ours
- a TinyTroupe adapter, `besluitstudio_tinytroupe`

Rule checks (jargon, sentence length, missing deadline, dead ends for personas without DigiD) run without an LLM.

## Where the rules come from

Besluitstudio does not contain or run business rules. The system that made the decision applies the rules; Besluitstudio only reads what that system logged and explains it.

- **What it reads:** per case, the rule definitions (rule id, the requirement, the legal source) and the logged result per phase (met / not met). In the demo these are in the scenario JSON (`algoritme.regels` and the results per phase). In real use they come from the rule engine's trace or audit trail. Any engine that logs rule id, requirement, source and result works, for example RegelRecht (MinBZK) or a DMN engine.
- **What the profile adds:** it links each fact to the rule ids behind it (`gegevens[].regels`). It marks each rule as a requirement (`eis`, it decides the outcome) or a procedure (`procedure`, it decides the route) and gives a plain-language explanation. The profile never restates the rule itself.
- **Where each process gets its rules:**
  - **Gezag (passport for a minor):** RvIG's BRP API Gezag specifications, written as Gherkin scenarios in [`BRP-API/brp-api-gezag/features/specs`](https://github.com/BRP-API/brp-api-gezag/tree/main/features/specs) (EUPL-1.2). The profile links to them (`regels_url`) and to the Algoritmeregister entry (`register_url`). Mijn besluit shows both links.
  - **Dakkapel (building permit):** the national rules in the Besluit bouwwerken leefomgeving (Bbl, real), and the municipality's own omgevingsplan (fictional for Gemeente Lindenhout). In practice both reach the applicant as *toepasbare regels* in the DSO/Omgevingsloket. The Omgevingsloket check is simulated here.
  - **WOZ value:** the municipality's valuation model (calculation rules in the scenario, `rekenregels`). It follows the Wet WOZ and the Waarderingskamer protocols. The model and its figures are simulated.
- **Laws** are cited by article. The text of record is on [wetten.overheid.nl](https://wetten.overheid.nl).
- In this version, only the dakkapel case shows the rules under each fact in Mijn besluit.

## What is real and what is simulated

- **All persons are fictional**, and every BSN is a test number. Each scenario's `legenda` and `_SIM` fields mark what is simulated.
- The laws and the gezag rule (RvIG BRP API Gezag specifications) are real.
- **Residents log in with DigiD, which is not part of Besluitstudio.** In real use, a resident logs in with DigiD (through the body's own portal or MijnOverheid) before Mijn besluit shows their decision; the QR code on the letter leads to that login first. Besluitstudio contains no login of its own: the demo opens any fictional resident by URL, and the studio panel is for the government body only.
- **Actions are mocks.** Correction requests, objections and call-back requests return a receipt marked `mock: true`, and nothing is sent anywhere.
- **Simulation results are predictions** with simulated readers, not a test with residents. The view says so.

## Licences

- **Code:** Apache-2.0 (see `LICENSE`).
- **Decision profiles and scenario data:** CC BY 4.0. Starter data keeps its own licence (`LICENSE-DATA` in the repository root).
