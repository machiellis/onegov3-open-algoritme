# Stroomschema gezag in de BRP API (tekstversie)

> Bron: RvIG, *Stroomschema gezag in BRP API* ([PDF in de repository Haal-Centraal-BRP-bevragen](https://github.com/BRP-API/Haal-Centraal-BRP-bevragen/blob/master/docs/features/Stroomschema%20gezag%20in%20BRP%20API.pdf)), vijf pagina's.
> Wijziging: het schema is in tekst uitgeschreven, zodat de volgorde van de stappen en de ja/nee-keuzes ook zonder de tekening te volgen zijn. Elke stap volgt een pijl of een vak uit het schema. De uitleg "in gewone woorden" en de betekenis van de gezagscodes zijn toegevoegd; ze staan niet in het schema zelf.

## Waar dit schema over gaat

Als een organisatie bij de BRP API vraagt wie gezag heeft, bepaalt de API het antwoord in vier deelstappen. Het schema laat zien in welke volgorde dat gebeurt en wanneer een gezagsrelatie wel of niet in het antwoord komt ("lever gezag" of "negeer gezag").

De **gezagsmodule** is het onderdeel dat voor één persoon de gezagsrelaties bepaalt volgens de afleidingsregels (zie [02-afleidingsregels-gezag.md](02-afleidingsregels-gezag.md)). Een **gezagsrelatie** koppelt een minderjarige aan de meerderjarige(n) die gezag over die minderjarige hebben.

### Soorten gezag in het schema

| Code | Soort gezag | Uitleg |
|---|---|---|
| OG1 | Eenhoofdig ouderlijk gezag | Eén ouder heeft het gezag alleen. |
| OG2 | Tweehoofdig ouderlijk gezag | Beide ouders hebben samen het gezag. |
| GG | Gezamenlijk gezag | Een ouder en een niet-ouder (bijvoorbeeld de partner van de ouder) hebben samen het gezag. |
| V | Voogdij | Gezag van iemand die geen ouder is, zoals een voogd of een jeugdzorgorganisatie. |
| N | Gezag niet te bepalen | Het systeem kan niet vaststellen wie gezag heeft. |

## Hoofdproces

1. **Wordt er om gezag gevraagd?** Alleen als de vraag aan de API het gegeven gezag bevat, gaat het proces verder.
2. **Raadpleeg de gezagsmodule voor de persoon** over wie de vraag gaat.
3. **Voor elke gezagsrelatie die de gezagsmodule teruggeeft:** is de persoon in die relatie de minderjarige of de meerderjarige?
   - De persoon is de **minderjarige** (het burgerservicenummer van de minderjarige in de relatie is dat van de persoon): ga naar deelstap 1, *Bepaal gezag minderjarige*.
   - De persoon is de **meerderjarige** (het burgerservicenummer van de meerderjarige in de relatie is dat van de persoon): ga naar deelstap 2, *Bepaal gezag meerderjarige*.
4. **Zoek de kinderen van (ex-)partners van de persoon.** Zoek de burgerservicenummers van alle huidige en vroegere partners, en zoek voor elke partner de kinderen die een burgerservicenummer hebben.
5. **Voor elk kind van een partner:** ga naar deelstap 3, *Bepaal gezag kind van partner*.
6. **Voor elk gezag dat uit deelstap 1, 2 of 3 is geleverd:** ga naar deelstap 4, *Bepaal soort meerderjarige*.

## Deelstap 1: Bepaal gezag minderjarige

De persoon is zelf minderjarig. Welk gezag wordt er over deze persoon geleverd?

1. **Welke soort gezag is het?**
   - Elke soort behalve "gezag niet te bepalen" (N): **lever het gezag.**
   - Gezag niet te bepalen (N): ga verder met de vraag hieronder.
2. **Staat de persoon ingeschreven in de BRP of in de RNI?** De RNI is de registratie voor mensen die niet in Nederland wonen. Is de gemeente van inschrijving 1999, dan is het de RNI; anders de BRP.
   - BRP: **lever het gezag** ("niet te bepalen").
   - RNI: ga verder met de vraag hieronder.
3. **Is de persoon jonger dan 18?**
   - Jonger dan 18: **lever het gezag** ("niet te bepalen").
   - 18 of ouder: **negeer het gezag**; het komt niet in het antwoord.

Hoe de leeftijd wordt vastgesteld:

| Situatie | Geldt als |
|---|---|
| Leeftijd bekend en lager dan 18 | jonger dan 18 |
| Leeftijd bekend en 18 of hoger | 18 of ouder |
| Leeftijd niet vast te stellen, geboortejaar minder dan 19 jaar geleden | jonger dan 18 |
| Leeftijd niet vast te stellen, geboortejaar 19 jaar of langer geleden | 18 of ouder |
| Leeftijd en geboortejaar volledig onbekend | jonger dan 18 |

## Deelstap 2: Bepaal gezag meerderjarige

De persoon is meerderjarig en heeft gezag over een minderjarige. Welke gezagsrelaties worden geleverd?

1. **Welke soort gezag is het?**
   - Eenhoofdig ouderlijk gezag (OG1): **lever het gezag**: de gezagsrelatie die de gezagsmodule voor de persoon gaf.
   - Tweehoofdig ouderlijk gezag (OG2) of gezamenlijk gezag (GG): **raadpleeg de gezagsmodule voor de minderjarige** en **lever het gezag**: beide gezagsrelaties van de minderjarige, dus ook die van de andere gezaghouder.

## Deelstap 3: Bepaal gezag kind van partner

Voor elk kind van een huidige of vroegere partner van de persoon:

1. **Is het gezag over dit kind al bekend?** Dat is zo als het burgerservicenummer van het kind al voorkomt in het antwoord van de gezagsmodule voor de persoon (als minderjarige in een van de gezagsrelaties).
   - Ja: **negeer het kind**; het staat al in het antwoord.
   - Nee: ga verder.
2. **Raadpleeg de gezagsmodule voor het kind.**
3. **Heeft de persoon gezag over dit kind?** Dat is zo als de persoon in een van de gezagsrelaties van het kind de meerderjarige is.
   - Nee: **negeer het kind.**
   - Ja: **lever het gezag**: alle (één of twee) gezagsrelaties van het kind.

## Deelstap 4: Bepaal soort meerderjarige

Voor elk gezag dat uit deelstap 1, 2 of 3 is geleverd:

1. **Is er een meerderjarige** in de gezagsrelatie? Zo ja, ga verder. (Het schema tekent geen pijl voor "nee".)
2. **Welke soort gezag is het?**
   - Eenhoofdig (OG1) of tweehoofdig (OG2) ouderlijk gezag: de meerderjarige is **ouder**.
   - Voogdij (V): de meerderjarige is **derde**.
   - Gezamenlijk gezag (GG): **zoek de ouders van de minderjarige** en kijk of de meerderjarige een van hen is.
     - Ja: de meerderjarige is **ouder**.
     - Nee: de meerderjarige is **derde**.

## In gewone woorden

- Het systeem kijkt eerst naar de persoon zelf: is die minderjarig, dan zoekt het wie gezag over die persoon heeft. Is die meerderjarig, dan zoekt het over welke kinderen die persoon gezag heeft.
- Daarna kijkt het naar de kinderen van huidige en vroegere partners. Heeft de persoon gezag over zo'n kind, bijvoorbeeld samen met de partner, dan komt dat kind ook in het antwoord.
- Heeft een ouder samen met iemand anders gezag, dan levert het systeem beide gezaghouders, niet alleen de persoon naar wie gevraagd werd.
- Bij elke gezaghouder staat of die een ouder van het kind is of een derde, zoals een voogd of de partner van een ouder.
- "Gezag niet te bepalen" betekent dat het systeem uit de registratie niet kan afleiden wie gezag heeft. Voor een minderjarige wordt dat altijd gemeld. Alleen bij iemand die 18 of ouder is en in de RNI staat (niet in Nederland woont) wordt het weggelaten.
- Is de precieze leeftijd niet bekend, dan rekent het systeem iemand tot minderjarig zolang het geboortejaar minder dan 19 jaar geleden is, of als ook het geboortejaar onbekend is.
