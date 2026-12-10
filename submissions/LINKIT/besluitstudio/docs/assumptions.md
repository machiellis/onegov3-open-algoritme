# Assumptions and verified facts

## Scope

- **Six fictional cases:**
  - gezag (passport for a minor): the starter case plus three more situations (niet te bepalen, gegevens onjuist, gezamenlijk gezag)
  - building permit (dakkapel)
  - WOZ value
- **Three decision profiles:** `reisdocument-minderjarige` (v1 to v3, approved, nl and en), plus `omgevingsvergunning-dakkapel` and `woz-beschikking` (both concept, nl only; English shows a fallback notice).
- **Coverage:** 6 scenarios, 8 recipients, 20 recipient × phase views, 40 with both languages. Every one of them builds and seals in `test_all_recipients_all_phases_build` and `test_new_situations_render`.
- **Tests:** `make test-all` reports `147 passed, 2 deselected` (the 2 deselected are live LLM tests). `make lint` reports `All checks passed!` Both ran on 9 Dec 2026.

## Mocks and demo settings

- **Actions** (correction, information, objection, call-back) return a receipt with `mock: true`. Nothing is sent or stored, except simulation results posted to `/v1/simulatieresultaten`.
- **The access log** ("inzage") is derived from the case audit trail and marked `mock`.
- **The check-code ledger** is an in-memory Merkle tree, rebuilt at start-up. Its hashes have domain separation: leaf `0x00`, node `0x01`.
- **Demo date:** `BESLUITSTUDIO_VANDAAG=YYYY-MM-DD` fixes "today" for the deadline countdown. Without it, the real date is used.
- **TLS** is out of scope locally; the ADR linter's `servers-use-https` warning is expected. In production, put it behind a TLS-terminating proxy.
- **The simulation results endpoint** is open unless `BESLUITSTUDIO_SIM_TOKEN` is set. Set the token for any shared deployment.

## Data

- **Excluded starter scenarios:** RvIG tags 54 starter scenarios `skip-verify` and 46 `to-do` (`data/rvig-gezag/`). We only modelled situations described by untagged cases. The RNI situation is modelled from the description of `meerderjarige-rni:18`.
- **Personas:** `data/resident_personas.csv` holds 5 of the 9 personas on the board, because the board API returns a 5-row preview. Rows 6 to 9 need a manual CSV export.

## Simulation

- A simulation is a **prediction with simulated readers, not a test with residents**. Flagged issues should be confirmed with a small panel of real residents.
- Scores are computed deterministically against the decision record; the LLM never grades itself.

## LLM providers

- **Default provider is local Ollama.** It needs no key and no data leaves the machine. GreenPT stays a placeholder in
  `llm.toml` until its base URL and model are confirmed from docs.greenpt.ai.
- **Smoke test, 9 Dec 2026:** `make llm-smoke PROVIDER=ollama:qwen3.8:27b-mlx` passed. The model returned a valid
  `DraftLabels` with nl and en labels in 16.6 s (first call, uncached).
- Text drafting only fills missing languages. Curated text is never overwritten. Drafts must keep the same
  `{placeholders}` and pass the B1 checks: at most 25 words per sentence and no word from `generate/jargon.txt`.
  Otherwise the draft is dropped.

## Team Ollama server

- Provider `ollama-team` reads its URL from `OLLAMA_TEAM_URL` in `.env`, so the internal address stays out of the public repo.
- **Smoke test, 9 Dec 2026:** `make llm-smoke PROVIDER=ollama-team` passed with `qwen4:35b-a3b` in 8.5 s.
- **Simulator, 3 personas × Ruben phase 1:**
  - `qwen4:35b-a3b` took 44 s; `qwen3.8:27b-mlx` on a laptop took 4 min 20 s.
  - Same rule-check findings on both, including 3 dead ends for Ria.
  - With Qwen4, all three personas understood the decision (begrijpen 1.0), including Ahmed at A2. Trust stayed low (2/5) and the deadline was missed (handelen 0.5).

- **House styles.** All government bodies and their emblems are fictional. We do not use real municipal styles. The fictional Rijksdienst voor Burgerzaken borrows the Rijks layout (a centred blue band at the top of the page) and its colour, but not the protected Rijkslogo with the coat of arms or the RijksoverheidSans font. The neutral theme takes its colour and focus values from the NL Design System example tokens (EUPL-1.2).
