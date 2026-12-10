# Juridische context en use case gezag

> Bron: startrepository [govtechnl/onegov3-open-algoritme](https://github.com/govtechnl/onegov3-open-algoritme), `docs/legal-context.md` en `docs/use-case-gezag.md` (commit `7fc88e3`, 25 november 2026). CC BY 4.0, ongewijzigd overgenomen; alleen de kopniveaus zijn verlaagd en relatieve links wijzen nu naar de repository.
> Geen juridisch advies (zie de tekst zelf). Engelstalig.

## Legal context

A first map of the legal frame for this challenge, to help teams ask the right questions. It is not legal advice, and the challenge owners and mentors are the people to check it with during the hackathon.

### The motivering

- **Awb, articles 3:46 and 3:47.** A decision must rest on a sound motivering (3:46), and the motivering is stated when the decision is made known (3:47). In practice this is read as: the reasoning must carry the decision (*draagkrachtig*) and be knowable for the person concerned (*kenbaar*). [Algemene wet bestuursrecht](https://wetten.overheid.nl/BWBR0005537).
- **What this asks of an algorithm.** If an algorithm contributed to a decision, the person concerned needs to be able to follow how. Case law on this is still moving; the brief mentions two rulings of the district court of The Hague on the IND's CaseMatcher system that point in different directions.

### Objection

- **Awb, article 6:7.** The objection period is six weeks.
- **Awb, article 7:1.** Before going to court, a person first lodges an objection (*bezwaar*) with the body that took the decision.
- **The point for this challenge.** A resident can only judge whether an objection makes sense if the explanation says which facts and rules counted. The explanation has to arrive well within those six weeks, and preferably with the decision itself.

### Automated risk selection and the register

- **Motion Kathmann/Six Dijkstra (2025).** The House of Representatives unanimously asked that residents are always told when a (partly) automated risk selection led to a decision about them, with the options for objection and complaint. The cabinet is still working out how individual decisions should state this. [Motion 2025Z03194](https://www.tweedekamer.nl/kamerstukken/moties/detail?id=2025Z03194&did=2025D07227).
- **Algoritmeregister.** Publishing is voluntary. A legal obligation for high-impact algorithms has been announced, not introduced. The cabinet wants high-impact algorithms for risk selection in central government in the register by the end of 2026. The [Algoritmekader](https://algoritmes.overheid.nl/nl/algoritmekader) describes requirements and measures, also for publication.

The gezag algorithm is not a risk selection: it derives a fact (who has gezag) from registered data. The motion does not apply to it directly, but the question it asks does: does the resident know that an algorithm contributed, and how?

### AI Act and GDPR

- **AI Act, article 86.** A right to an explanation of the role of a high-risk AI system in a decision. The article applies since 2 August 2026; because of the digital omnibus (Regulation (EU) 2026/1744) the high-risk rules it refers to apply from 2 December 2027. [Article 86](https://artificialintelligenceact.eu/nl/article/86/). Whether a rule-based algorithm such as the gezag determination is an AI system under the AI Act is a question for the lawyers; the Awb applies either way.
- **GDPR, article 22.** A right not to be subject to a decision based solely on automated processing that has legal effects or similarly significant effects, with exceptions. Articles 13 to 15 add a right to meaningful information about the logic involved in such decisions. The Court of Justice held that an automatically produced score can itself fall under article 22 when a third party relies on it strongly to take its decision (Case C-634/21, *SCHUFA*, 7 December 2023). Whether that reasoning reaches an outcome like gezag, which an organisation uses but can depart from, is an open question. [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj).

### The gezag algorithm and the decision in this starter

- **Legal basis of the algorithm.** The Wet BRP does not itself allow processing data into information that can be traced to a person. Article 4.16a allows a temporary deviation by order in council, used in the Experimentbesluit dataminimalisatie (Stb. 2024, 96). Article 2.7 of that decree regulates the *terugmelding*: the user organisation reports doubts about the information it received. All according to the registration: [Wet BRP](https://wetten.overheid.nl/BWBR0033715), [Stb. 2024, 96](https://zoek.officielebekendmakingen.nl/stb-2024-96.html).
- **Paspoortwet, article 34.** A travel document for a minor requires a declaration of consent from each person with gezag (paragraph 1); a court can replace the consent of the other parent (paragraph 2). [Paspoortwet](https://wetten.overheid.nl/BWBR0005212); see the [court procedure for replacement consent](https://www.rechtspraak.nl/onderwerpen/identiteitsbewijs-kinderen/procedure).
- **Gezagsregister.** Courts record decisions on gezag and guardianship in a public register. Anyone can request an extract, free of charge, at a district court. [Uittreksel gezagsregister](https://rechtspraak.nl/zelf-regelen/uittreksel-gezagsregister).
- **Correcting data.** A resident who finds a wrong fact about themselves in the BRP asks the municipality where they are registered to correct it. The algorithm's outcome changes only when the data change.

### Questions for Laag 3

These have no ready answer. They are good questions to put to the challenge owners and mentors:

1. When must a resident get the explanation: with the decision, before it, or on request?
2. Is an explanation sent through MijnOverheid part of making the decision known, or separate information?
3. Is a chatbot's answer an answer on behalf of the municipality? Can a resident rely on it, and what happens if it is wrong?
4. Which parts of an explanation may a language model write, and who is responsible for the text a resident reads?
5. How far does a duty to explain go for algorithms where explanation is legally or practically limited, such as fraud selection?

Many government bodies aim for language level B1 in letters to residents. That is a useful yardstick for *kenbaar*, not a legal test.

## The use case: gezag in the BRP API

### What gezag is

Everyone in the Netherlands under 18 is under *gezag* (parental authority). Whoever has gezag over a minor is responsible for the child's care and upbringing, manages the child's money and belongings, and is the child's legal representative. Gezag stops automatically when the child turns 18. Usually the parents have it; sometimes one parent, a parent together with someone who is not a parent, or a guardian (*voogd*).

RvIG explains this in plain Dutch in the [README of its specifications](https://github.com/BRP-API/brp-api-gezag/blob/main/features/specs/README.md), including who counts as a legal parent. Read it before you write for residents: it is a good example of the tone you are aiming for.

### What the algorithm does

*De informatievraag Gezag in de BRP API Personen* derives from data in the Basisregistratie Personen (BRP) who has gezag over a minor. An organisation with a legal task asks the BRP API "who has gezag over this child?" and gets an answer, instead of receiving all the underlying data and working it out itself. The registration calls this data minimisation, and also names fewer errors, transparency and lower costs as goals.

The algorithm uses 31 data elements, listed in the registration: for example the parents' BSN and names, the date the family law relationship started, marriage and partnership dates, date of death, the *indicatie gezag minderjarige* (a code that records a court ruling on gezag) and the *indicatie curateleregister*.

It does not take a decision. The organisation that asks takes the decision, and can depart from the answer. If it doubts the answer, it can report that to RvIG (*terugmelding*, article 2.7 of the Experimentbesluit dataminimalisatie, as the registration says).

### The outcomes

| Outcome | Meaning | In the test cases |
|---|---|---:|
| gezamenlijk ouderlijk gezag | the two parents together | 126 |
| eenhoofdig ouderlijk gezag | one parent | 61 |
| voogdij | a guardian who is not a parent, possibly an organisation | 42 |
| gezag niet te bepalen | the data are not enough to tell; comes with a *toelichting* | 25 |
| gezamenlijk gezag | a parent together with someone who is not a parent | 22 |
| tijdelijk geen gezag | nobody can exercise gezag at the moment; comes with a *toelichting* | 12 |

Plus 15 outcomes in which an adult has no gezag over any child, and 4 in which no gezag is given at all (*geen gezaghouder*), for example because the person asked about is an adult or has died. Counts are outcomes in [data/rvig-gezag/scenarios.json](https://github.com/govtechnl/onegov3-open-algoritme/tree/main/data/rvig-gezag/).

The two outcomes with a toelichting are where the explanation matters most. *Gezag niet te bepalen* does not mean that nobody has gezag: it means the BRP cannot tell. The toelichtingen in the test cases name reasons such as a child who does not live in the Netherlands, or a birth mother who cannot be identified from the data. A resident who gets this outcome needs to know what happens next.

### The order of the rules

RvIG's [reading guide](https://github.com/BRP-API/brp-api-gezag/blob/main/features/specs/README.md#leeswijzer-afleidingsregels) applies the rules in this order, summarised:

1. If the minor has their habitual residence abroad, gezag cannot be determined ([niet-ingezetene.feature](https://github.com/BRP-API/brp-api-gezag/blob/main/features/specs/niet-ingezetene.feature)).
2. Check whether there is no gezag at all, for example because the person is an adult or has died ([geen-gezag.feature](https://github.com/BRP-API/brp-api-gezag/blob/main/features/specs/geen-gezag.feature)).
3. If there is a court ruling on gezag, it counts, unless a later adoption, (repair) marriage or denial of parenthood overrides it ([gerechtelijke-uitspraak.feature](https://github.com/BRP-API/brp-api-gezag/blob/main/features/specs/gerechtelijke-uitspraak.feature)).
4. Otherwise gezag follows from the number of parents and their relationship: two parents with a relationship, two parents without one, or one parent.

The flow chart ([Stroomschema gezag in BRP API](https://github.com/BRP-API/Haal-Centraal-BRP-bevragen/blob/master/docs/features/Stroomschema%20gezag%20in%20BRP%20API.pdf), PDF) shows the same steps in one picture.

### The decision in this starter: a travel document for a minor

The starter links the outcome to the application for a passport or identity card for a minor ([data/besluiten/reisdocument-minderjarige.yaml](https://github.com/govtechnl/onegov3-open-algoritme/tree/main/data/besluiten/reisdocument-minderjarige.yaml)):

- Article 34 of the [Paspoortwet](https://wetten.overheid.nl/BWBR0005212) requires a declaration of consent from each person who has gezag over the child (paragraph 1). A court can replace the consent of the other parent (paragraph 2). Checked against a 2026 ruling that cites the article: [ECLI:NL:RBZWB:2026:6594](https://omgevingsweb.nl/jurisprudentie/eclinlrbzwb20266594-rechtbank-zeeland-west-brabant-18-06-2026-c-02-446032-fa-rk-26-1323/), consideration 5.6.
- So the gezag outcome decides whose consent the municipality needs. With *gezag niet te bepalen* the municipality cannot tell from the BRP, and has to ask for more, for example an extract from the court's *gezagsregister*, which anyone can [request for free](https://rechtspraak.nl/zelf-regelen/uittreksel-gezagsregister).
- What the fictional municipality does per outcome is in the `gevolg` section of the decision file. That procedure is made up for the example; check with the challenge owners before presenting it as practice.

Other decisions in which gezag counts are possible. Add one as a new file in `data/besluiten/` and source its legal facts.

### What the starter does not do

- **Run the algorithm.** RvIG's Java module needs a database with BRP data. The test cases give the expected outcome for each situation, which is what an explanation needs.
- **Compute dates.** The test cases use relative dates ("7 jaar geleden geboren") and some fixed dates. They are kept as written.
- **Touch real data.** There is no connection to the BRP, MijnOverheid or any real system.
