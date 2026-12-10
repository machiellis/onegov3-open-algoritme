# Demo script (3 minutes)

**Start:** `BESLUITSTUDIO_VANDAAG=2026-05-01 make run`. The dark **Besluitstudio** panel on the left holds the system settings: case, resident, phase, language, profile version, simulation and demo notices. Everything to its right is what the resident sees. Add `&studio=0` to show only the resident view. Use **Functies voor de inwoner** to hide functions that a body does not offer; the choice is kept in the link (`&verberg=`). The case sets the house style: gezag uses the Rijksdienst voor Burgerzaken, dakkapel uses Gemeente Lindenhout and WOZ uses Gemeente Maasdelta. Use **Huisstijl** to show the same case in another body's style. Fixing the date makes the countdown show "nog 39 dagen". Base URL: http://127.0.0.1:8000

## 1. Ruben gets his decision (60 s)

Open http://127.0.0.1:8000/burger/GZG-LHT-2026-001/ruben_pietersen?fase=fase_1_aanvraag_en_besluit

- **Top:** the decision in one sentence, plus the objection countdown (39 days).
- **Waarom?** Three decisive facts with their sources:
  - recognition was before 2023
  - the parents never married
  - there is no entry in the gezagsregister
- **Wat verandert de uitkomst?** It names the gezagsregister.
- **Brieven:** open the original letter to compare it with the view.
- **Dit klopt niet** on a fact: type a reason, press Verstuur, and a receipt appears. Tick **Toon demo-meldingen** in the studio to show that nothing is actually sent.
- **Controleren** tab:
  1. Press "Neem over", then "Controleer". The page shows "De code klopt".
  2. Open "Hoe werkt dit?" and tick the tamper box. The page shows "past niet": a changed fact no longer matches the ledger.
- **Hulp & status** tab: the call-back form, the escalation ladder (up to the Nationale ombudsman), and a helper code.

## 2. Same case, other person (30 s)

Open http://127.0.0.1:8000/burger/GZG-LHT-2026-001/lotte_jansen?fase=fase_2_bezwaar

Lotte is the mother, and she is not the applicant. She sees the objection phase from her side, with different documents and different actions. Use the **Fase** setting in the studio to move between phases; earlier phases appear under "Eerdere berichten" below the message; future phases are not shown.

## 3. What simulated readers stumble on (45 s)

Open http://127.0.0.1:8000/burger/GZG-LHT-2026-001/ruben_pietersen?fase=fase_1_aanvraag_en_besluit

Tick **Toon simulatie** in the studio. Markers appear per section, with a persona, a quote and a suggested text. The label says "Voorspelling met gesimuleerde lezers, geen test met inwoners". The suggestion names an exact profile field (`gegevens[erkenning].wat_als.nl`). An officer accepts it into the next profile version; versions are kept side by side under `profiles/<id>/v<n>.yaml`.

Live run on a local LLM: Ria (no DigiD) hits three dead ends, because add information, correct and object have no offline route. The command:

```bash
uv run --extra llm python -m besluitstudio.sim.cli --engine basis --scenario GZG-LHT-2026-001 \
  --llm ollama:qwen3.8:27b-mlx --personas 3 --burger ruben_pietersen --fase fase_1_aanvraag_en_besluit
```

## 4. Reuse: other decisions, same view (30 s)

- Neighbour Henk (building permit): http://127.0.0.1:8000/burger/DAK-LHT-2026-001/henk_de_wit?fase=fase_1_aanvraag_en_vergunning. He can object; the applicants cannot.
- Inge (WOZ value): http://127.0.0.1:8000/burger/WOZ-MSD-2026-001/inge_verhoeven?fase=fase_1_beschikking
- Add `&taal=en`: the Dutch-only profiles show the fallback notice.
- **Wat als…?** tab on Ruben's page: three questions give a non-binding pre-check ("Dit is geen besluit").

## Fallback (no network)

Everything runs on the laptop:
- data, profiles and simulation results are files (`sim-results/` holds the example and one live run)
- LLM answers are cached in `.llm-cache/`

The only external fetch is axe-core, and only in the accessibility test, not in the demo.

## Two parties, one case (dakkapel)

Switch **Inwoner** between Joost & Sanne Bakker (applicants) and Henk de Wit (neighbour) in case DAK-LHT-2026-001. Each party gets its own message, actions and deadline. Only the neighbour can object or appeal, and only he sees those deadlines. The applicants can report a wrong fact. The "Wie heeft mijn gegevens gebruikt?" list only shows steps that concern that party; the profile sets this per phase (`kernzin_per_rol`, `rollen`, `inzage`).

