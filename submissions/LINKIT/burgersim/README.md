# BurgerSim

Test a government letter on a panel of simulated citizens, built on
[TinyTroupe](https://github.com/microsoft/TinyTroupe).

## Setup

Needs [mise](https://mise.jdx.dev/) (installs Python 3.14) and
[uv](https://docs.astral.sh/uv/). Then `uv sync`.

BurgerSim runs on one of three OpenAI-compatible providers, chosen in the app or
with `--provider`. Each needs a chat model and an embedding model (the helpdesk
employee searches the sources with embeddings).

| `--provider` | Models | What you need |
| --- | --- | --- |
| `greenpt` | `glm-5.3`, `green-embedding` | `GREENPT_API_KEY` |
| `mistral` | `mistral-large-4-0`, `mistral-embed-2312` (EU endpoint) | `MISTRAL_API_KEY` |
| `azure_foundry` | deployments named `gpt-6.2-astra` and `text-embedding-3-small` | `AZURE_FOUNDRY_BASE_URL` and an `az login`; no key |

Put the keys in `mise.local.toml` in this folder. It is gitignored; never commit
it.

```toml
[env]
GREENPT_API_KEY = "..."
MISTRAL_API_KEY = "..."
```

For Azure AI Foundry, `AZURE_FOUNDRY_BASE_URL` is the resource's v1 endpoint,
`https://<resource>.services.ai.azure.com/openai/v1/`. It is set in `mise.toml`
for the team's own resource; override it in `mise.local.toml` for yours.
BurgerSim signs in with your Azure login (Entra ID) rather than a key, so run
`az login` first; your account needs the *Cognitive Services OpenAI User* role
on the resource.

Run every command through `mise exec --` so these variables are set. Models
and endpoints are defined in `src/burgersim/providers.py`.

## Example run

[`examples/climb-5c86ce3a/`](examples/climb-5c86ce3a/) is a small climb on the
gezag letter (2 citizens, 1 round, 1 rewrite) as it landed in `climbs/`. It
shows the fact check at work: the only rewrite added two statements that are
in neither the letter nor a source ("De gemeente wijst de aanvraag met deze
brief niet af"), so it was rejected and the original letter stayed. The panel
is too small to show an improvement; see `summary.md`.

## Approach for OneGov #3, challenge 4: Open Algoritme

The challenge asks how a decision to which an algorithm contributed can be
explained so that a resident understands how it came about and can judge
whether to object (art. 3:46 and 3:47 Awb). A motivering can contain every fact
and rule and still explain nothing to the person who reads it. BurgerSim tests
the explanation on its readers before it is sent, and improves it without
touching the facts.

**From case to explanation.** The worked example is a decision on a passport or
identity card for a minor, which needs consent from everyone with gezag
(art. 34 Paspoortwet). The [start repository](https://github.com/govtechnl/onegov3-open-algoritme)
derives the outcome with RvIG's public gezag rules and writes the first
explanation:
`python -m openalgoritme.explain --scenario gezag-meerderjarige/meerderjarige-rni:18`,
the hard case in which gezag cannot be determined. That letter, with the data
and the rule that led to the outcome, is
[`examples/gezag/besluit-realistisch.md`](examples/gezag/besluit-realistisch.md).
All persons in it are fictional.

**Testing it on residents.** A panel of simulated Dutch citizens
([TinyTroupe](https://github.com/microsoft/TinyTroupe) agents, each with their
own reading level, needs and attitude towards the government) reads the letter
and answers the questions of a reading test: what goes through your mind, what
must you do and by when, which words or sentences you did not understand, what
information you miss, how you feel. One reader in the example panel wants to
object and looks for grounds to do so. Each citizen can then call a simulated
municipal helpdesk employee who answers only from the sources in
[`examples/gezag/bronnen/`](examples/gezag/bronnen/) (the registration in the
Algoritmeregister, RvIG's rules and flow chart, the statutory texts, the
decision and its routes) and says so when the answer is not there. Every
question a citizen still had to ask points at something the letter leaves out.

**Improving it without changing the facts.** The hill climb first lists the
facts in the letter, then rewrites it several times, each with a different focus
(action and deadline, unclear passages, tone, missing information). A rewrite
that drops a fact, or adds one that is in neither the letter nor a source, is
rejected. The panel reads the remaining rewrites; one replaces the letter only
when it scores significantly better on at least one measure and worse on none.
A separate hold-out panel then reads the original and the best letter, so the
result is not picked and confirmed on the same readers. Facts taken from a
source are listed for a person to check.

**Traceability.** Every run keeps what led to its outcome: each version of the
letter, the model and the panel used, the scores per measure, rejected rewrites
with the fact that caused the rejection, and the facts added from sources. A
climb writes this to `climbs/<run id>/`; a panel reading produces a PDF report
in `reports/`.

**Reuse.** Nothing in the code is specific to gezag. The letter, its purpose,
the source files, a git repository with the algorithm's code and the panel are
all inputs, so another algorithm in the Algoritmeregister plugs in with its own
letter and sources. Panels are JSON files in [`panels/`](panels/).

**What it does not do.** Simulated citizens are a hypothesis about real
readers, not a replacement for them: test the final letter with real residents
before using it. The helpdesk employee is a test instrument, not a chatbot that
answers on behalf of the municipality. BurgerSim decides nothing and does not
change the outcome of the algorithm; it changes only how the outcome is
explained.

## The app

```bash
mise exec -- uv run burgersim
```

**Activeer troupe** lets the panel read the letter and shows what each citizen ran
into. **Verbeter brief** runs a hill climb (see below) and shows the result on the
tab "Verbeteren".

## A larger panel

Six citizens are too few to show that one letter reads better than another. The
panel factory grows a panel file with TinyTroupe's `TinyPersonFactory`: every
reader type in it gets several Dutch citizens of its own.

```bash
mise exec -- uv run burgersim-panel --provider azure_foundry
```

This writes a selection panel (6 citizens per reader type) and a hold-out panel
(4 per reader type) next to the source panel, plus a record of the sampling plan.

## Improving a letter (hill climb)

```bash
mise exec -- uv run burgersim-climb --provider azure_foundry \
    --letter examples/gezag/besluit-realistisch.md \
    --purpose "burger begrijpt of bezwaar maken zinvol is" \
    --sources path/to/sources
```

A climb:

1. lets the selection panel read the original (the baseline);
2. per round rewrites the best letter with `TinyStyler`, once by default
   (`--candidates`), each time with the next focus (action and deadline, unclear
   passages, tone, and, only with `--sources`, missing information);
3. lets the panel read the rewrite and keeps it only when a Mann-Whitney test
   (`StatisticalTester`, Bonferroni-corrected) says it scores significantly
   better on at least one measure and worse on none;
4. ends with the hold-out panel reading the original and the best letter. Only
   that comparison shows whether the improvement is real: the best letter was
   picked on the selection panel, so its scores there flatter it.

Everything lands in `climbs/<run id>/`: every letter, `scores.json` (rewritten
after each reading, so a failed climb keeps what it had) and `summary.md`.

**The fact check is off by default.** A climb then shows whether rewriting on
panel findings makes a letter read better, and nothing guards what a rewrite
says: it can lose a fact or add one, and the citizens cannot tell. Check the
best letter before using it. With `--fact-check` (in the app: "Feiten
controleren") a climb first lists the facts of the letter and drops a rewrite
that lost one, or added one that is in neither the letter nor a source passage,
before the panel reads it; facts taken from a source are then listed for a
person to check.

A climb reads the letter many times. With the default 4 rounds of 1 rewrite and
a panel of 36, that is up to 36 + 4 × 36 + 2 × 24 = 228 reading tests of about
6 model calls each. `--rounds`, `--candidates` and `--patience` (rounds
without a better letter before stopping) bound it.

## Licence

Code: [EUPL-1.2](LICENSE). Texts, example letters, panels and documentation:
[CC BY 4.0](LICENSE-DOCS). The source files in `examples/gezag/bronnen/` keep the
licence of their source, stated at the top of each file.
