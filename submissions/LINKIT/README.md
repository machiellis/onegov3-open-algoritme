# LINKIT: OneGov #3, challenge 4 (Open Algoritme)

The challenge asks how a decision to which an algorithm contributed can be
explained so that a resident understands how it came about and can judge
whether to object (art. 3:46 and 3:47 Awb). Team LINKIT built two products that
work on that question from different sides:

| | [Besluitstudio](besluitstudio/) | [BurgerSim](burgersim/) |
| --- | --- | --- |
| **Question** | How do we explain *this* decision to *this* resident, and give them a way to act on it? | Does the explanation work for the people who read it, and how do we make it better? |
| **Input** | A decision profile (YAML) and a case | A letter, its purpose, the sources behind it, and a panel of simulated citizens |
| **Output** | A plain-language letter, a short message and an interactive page, *Mijn besluit* | Reading-test results per citizen, and an improved letter that keeps every fact |
| **For whom** | Government bodies that send algorithm-supported decisions, and the residents who receive them | The people who write and approve those letters |
| **Built on** | FastAPI, NL GOV API Design Rules, NL Design System tokens | [TinyTroupe](https://github.com/microsoft/TinyTroupe) |

## Besluitstudio: explain the decision and give a way out

Algorithm registers explain the algorithm to experts. Residents need the
explanation of *their* decision, in their language, with a way out.

A *decision profile* describes one type of decision: the data it uses and where
that data comes from, the decisive facts, what a resident can do about each
fact, the deadlines, and whom to contact. From one profile and a case,
Besluitstudio produces a letter, a short message and the *Mijn besluit* page.
On that page a resident can understand the decision, check that the facts were
not changed afterwards, correct a fact or object, and get help.

The same view and API serve a passport refusal (gezag), a building permit
(dakkapel) and a property valuation (WOZ). No domain logic sits in the code. The
decision, facts and deadlines are deterministic; an LLM only drafts missing
translations and plays simulated readers.

```bash
cd besluitstudio
uv sync
make run          # http://127.0.0.1:8000
```

See [besluitstudio/README.md](besluitstudio/README.md) for the demo URLs, tests,
LLM providers and what is real and what is simulated.

## BurgerSim: test the letter on its readers before it is sent

A motivering can contain every fact and rule and still explain nothing to the
person who reads it. BurgerSim lets a panel of simulated Dutch citizens, each
with their own reading level, needs and attitude towards the government, read
the letter and answer a reading test. Each citizen can call a simulated
helpdesk employee who answers only from the sources. Every question a citizen
still had to ask points at something the letter leaves out.

A hill climb then rewrites the letter with different focuses and rejects any
rewrite that drops a fact or invents one. A rewrite replaces the letter only
when the panel scores it significantly better on at least one measure and worse
on none, and a separate hold-out panel confirms the result.

```bash
cd burgersim
mise exec -- uv run burgersim
```

See [burgersim/README.md](burgersim/README.md) for the panel factory, the hill
climb and its cost.

## How they fit together

Besluitstudio writes the explanation from the decision record; BurgerSim tests
it on readers and improves the wording. Besluitstudio's simulator interface is
pluggable (`SimInput` / `SimResult` JSON, see `besluitstudio/sim.schema.json`),
and a TinyTroupe adapter is one of the engines that plugs into it.

Both products share one principle: **they explain a decision, they never make
one.** Neither changes the outcome of the algorithm. Simulated citizens are a
hypothesis about real readers, not a replacement for them: test the final
letter with real residents before using it.

## Fictional data

All persons, addresses and government bodies in the examples are fictional, and
every BSN is a test number. The laws and the RvIG gezag rules are real.

## Licences

Each product states its own licence:

- **Besluitstudio:** code Apache-2.0; decision profiles and scenario data CC BY 4.0.
- **BurgerSim:** code EUPL-1.2; texts, example letters, panels and documentation CC BY 4.0.

Source files and starter data keep the licence of their source.
