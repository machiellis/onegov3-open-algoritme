# Bronnen voor de gemeentelijke helpdesk: gezag

The sources a municipal helpdesk (a person or a chatbot) needs to answer questions about a decision in which the gezag determination of the BRP API counted. The selection follows the OneGov #3 challenge brief ("Bouwstenen" and "Resources & startmateriaal"; the brief is in the [start repository](https://github.com/govtechnl/onegov3-open-algoritme)). Each file states its own source, date and licence. All persons are fictional.

| File | Source | What the helpdesk uses it for |
|---|---|---|
| [01-algoritmeregister-gezag-61781447.md](01-algoritmeregister-gezag-61781447.md) | Algoritmeregister, LARS 61781447 (snapshot 24 Nov 2026) | Purpose, the 31 BRP data elements, legal basis, human intervention, terugmelding |
| [02-afleidingsregels-gezag.md](02-afleidingsregels-gezag.md) | RvIG `brp-api-gezag`, `features/specs` (commit `1d736060`), EUPL-1.2 | Every rule in plain Dutch with examples, plus RvIG's reading guide: *why* an outcome came out this way |
| [03-stroomschema-gezag-in-brp-api.md](03-stroomschema-gezag-in-brp-api.md) | RvIG, Stroomschema gezag in BRP API, written out as text | The steps of the determination in order, with the yes/no branches and a plain-language summary. The [original PDF](https://github.com/BRP-API/Haal-Centraal-BRP-bevragen/blob/master/docs/features/Stroomschema%20gezag%20in%20BRP%20API.pdf) is not copied here: text extracted from it loses the arrows, so do not upload it as a source. |
| [04-voorbeeldmotiveringen.md](04-voorbeeldmotiveringen.md) | Start repo, `data/rvig-gezag/examples`, EUPL-1.2 | What a case explanation looks like: which data and which rule, per case |
| [05-besluit-reisdocument-en-uitkomsten.md](05-besluit-reisdocument-en-uitkomsten.md) | Start repo, `data/besluiten` + `data/uitleg`, CC BY 4.0 | The decision (travel document for a minor), what each outcome means, correction and bezwaar routes |
| [06-wetteksten.md](06-wetteksten.md) | BWB, official texts (retrieved 9 Dec 2026) | Paspoortwet art. 34; Awb art. 1:3, 3:46, 3:47, 6:7, 7:1 |
| [07-juridische-context-en-use-case.md](07-juridische-context-en-use-case.md) | Start repo, `docs/`, CC BY 4.0 | Legal frame (Awb, AI Act, GDPR, Wet BRP), gezagsregister, correcting data, open questions for Laag 3 |
| [LICENSE-EUPL-1.2.txt](LICENSE-EUPL-1.2.txt) | | Licence for 02 and 04 |

## Not included

- **GegevensbijBesluiten.overheid.nl.** Not collected yet. The site is a JavaScript app, so there are no static pages to copy, and its API has not been tried. Add the entry for the travel-document decision by hand, or export it from the site.
- **Case data for a real resident.** A real helpdesk needs the outcome and audit trail of the actual case. In this challenge the 294 test cases in `scenarios.json` of the start repo stand in for that. That file is JSON (800 KB), so it is not copied here.
- **Java source code and the Algoritmekader.** The rules in 02 cover the same logic in readable form. The Algoritmekader is for the algorithm owner, not the helpdesk.

## Known gaps in the sources

- The registration was last changed on 21 October 2024. It does not say which decisions use the outcome, and gives no route for residents.
- The municipal procedure in 05 is fictional.
- No source settles whether a chatbot's answer counts as an answer on behalf of the municipality (see the open questions in 07).
