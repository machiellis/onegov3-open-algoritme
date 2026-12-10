# Besluit: reisdocument voor een minderjarige, en wat elke gezagsuitkomst betekent

> Bron: startrepository [govtechnl/onegov3-open-algoritme](https://github.com/govtechnl/onegov3-open-algoritme) (commit `7fc88e3`, 25 november 2026): `data/besluiten/reisdocument-minderjarige.yaml` en `data/uitleg/gezag.yaml`. CC BY 4.0. Omgezet van YAML naar Markdown; teksten ongewijzigd. Placeholders: `{kind}`, `{houders}`, `{persoon}`, `{toelichting}`.
>
> **Let op:** de gemeente en haar werkwijze (de teksten onder "Gevolg per uitkomst") zijn fictief, geen beleid van een echte gemeente. De wettelijke feiten zijn wel onderbouwd (zie [06-wetteksten.md](06-wetteksten.md)).

## Het besluit

| | |
|---|---|
| Id | `reisdocument-minderjarige` |
| Besluit | Aanvraag van een paspoort of identiteitskaart voor een minderjarige |
| Bestuursorgaan | de gemeente |
| Grondslag | Paspoortwet, artikel 34 (<https://wetten.overheid.nl/BWBR0005212>) |

- **Aanleiding:** U heeft een paspoort of identiteitskaart aangevraagd voor {kind}.
- **Waarom gezag meetelt:** Voor een paspoort of identiteitskaart voor een kind onder de 18 jaar is toestemming nodig van iedereen die het gezag over het kind heeft. Dit staat in artikel 34 van de Paspoortwet.

### Gevolg per uitkomst (fictieve gemeente)

| Uitkomst | Gevolg voor de aanvraag |
|---|---|
| gezamenlijk ouderlijk gezag | Wij hebben daarom toestemming nodig van {houders}. |
| eenhoofdig ouderlijk gezag | Wij hebben daarom alleen toestemming nodig van {houders}. |
| gezamenlijk gezag | Wij hebben daarom toestemming nodig van {houders}. |
| voogdij | Wij hebben daarom toestemming nodig van {houders}. |
| tijdelijk geen gezag | Er is op dit moment niemand die toestemming kan geven. Wij nemen contact met u op om te bespreken wat er nodig is. |
| gezag niet te bepalen | Wij kunnen daarom niet vaststellen wie toestemming moet geven. Wij vragen u om een uittreksel uit het gezagsregister. Dat kunt u gratis opvragen bij de rechtbank. |
| geen gezaghouder | Volgens de gegevens is er niemand van wie wij toestemming nodig hebben. Wij controleren dit en nemen contact met u op als er iets nodig is. |

### Vervolg, correctie en bezwaar

- **Geen toestemming van een ouder:** Wil een ouder met gezag geen toestemming geven? Dan kunt u de rechter vragen om vervangende toestemming.
- **Gegeven klopt niet:** Klopt een gegeven over u of uw kind niet? Vraag dan de gemeente waar u staat ingeschreven om het gegeven in de BRP te verbeteren.
- **Bezwaar:** Bent u het niet eens met het besluit op uw aanvraag? Dan kunt u binnen zes weken bezwaar maken bij de gemeente.

### Bronnen bij het besluit

- Vervangende toestemming voor een identiteitsbewijs voor een kind (Rechtspraak): <https://www.rechtspraak.nl/onderwerpen/identiteitsbewijs-kinderen/procedure>
- Uittreksel gezagsregister opvragen (Rechtspraak): <https://rechtspraak.nl/zelf-regelen/uittreksel-gezagsregister>
- Algemene wet bestuursrecht, artikel 6:7 (bezwaartermijn van zes weken): <https://wetten.overheid.nl/BWBR0005537>

## Het algoritme in gewone taal

- **Rol:** Wie het gezag heeft, bepaalt het algoritme 'De informatievraag Gezag in de BRP API Personen' van de overheid (Rijksdienst voor Identiteitsgegevens). Dat gebeurt met vaste, openbare regels en met gegevens uit de Basisregistratie Personen (BRP). Het algoritme neemt zelf geen besluit.
- **Terugmelding** (uit het registerveld *Menselijke tussenkomst*): Twijfelt de gemeente aan de uitkomst? Dan kan de gemeente dat melden bij de Rijksdienst voor Identiteitsgegevens. Zo'n terugmelding is geregeld in artikel 2.7 van het Experimentbesluit dataminimalisatie.
- **Toelichting:** bij *gezag niet te bepalen* en *tijdelijk geen gezag* geeft de gezagsbepaling een toelichting: "De gezagsbepaling geeft hierbij deze toelichting: {toelichting}".
- **In onderzoek:** Let op: een gegeven dat nodig is om het gezag te bepalen, wordt op dit moment onderzocht. De uitkomst kan daardoor nog veranderen.

## De uitkomsten en wat ze betekenen

Deze teksten zijn volgens de startrepository "een startpunt, geen geteste tekst".

| Uitkomst | Uitleg | Betekenis |
|---|---|---|
| gezamenlijk ouderlijk gezag | {houders} hebben samen het gezag over {kind}. | Dit heet gezamenlijk ouderlijk gezag: de twee ouders hebben samen het gezag. |
| eenhoofdig ouderlijk gezag | {houders} heeft als enige het gezag over {kind}. | Dit heet eenhoofdig ouderlijk gezag: één ouder heeft het gezag. |
| gezamenlijk gezag | {houders} hebben samen het gezag over {kind}. | Dit heet gezamenlijk gezag: een ouder heeft het gezag samen met iemand die geen ouder is van het kind, bijvoorbeeld een partner. |
| voogdij | Het gezag over {kind} ligt bij {houders}. | Dit heet voogdij: iemand die geen ouder is heeft het gezag. Dat kan ook een organisatie voor jeugdzorg zijn. |
| tijdelijk geen gezag | Op dit moment heeft niemand het gezag over {kind}. | Dit heet tijdelijk geen gezag: er is nu niemand die het gezag kan uitoefenen, bijvoorbeeld omdat de ouder met gezag is overleden. |
| gezag niet te bepalen | Uit de gegevens in de BRP is niet af te leiden wie het gezag over {kind} heeft. | Dat betekent niet dat niemand het gezag heeft. Er zijn alleen niet genoeg gegevens om het met zekerheid te zeggen. |
| geen gezag | {persoon} heeft volgens de gegevens geen gezag over een minderjarig kind. | Iemand kan ouder zijn van een kind zonder het gezag te hebben. |
| geen gezaghouder | Volgens de gegevens is er niemand die het gezag over {kind} heeft. | Er wordt dan geen gezag gegeven, bijvoorbeeld omdat {kind} meerderjarig of overleden is. |
