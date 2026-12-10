# Algoritmeregister: De informatievraag Gezag in de BRP API Personen (LARS 61781447)

> Bron: <https://algoritmes.overheid.nl/nl/algoritme/oorg10103/61781447/de-informatievraag-gezag-in-de-brp-api-personen>, via de API (`GET https://algoritmes.overheid.nl/api/algoritme/NLD/61781447`), opgehaald 24 november 2026 door de startrepository `onegov3-open-algoritme` (`data/algoritmeregister/gezag-61781447.json`).  
> Laatst gewijzigd in het register: 21 oktober 2024. Lege velden zijn weggelaten. Hergebruik volgens de [copyrightpagina](https://algoritmes.overheid.nl/nl/footer/copyright) van het register; dit document is niet door de Rijksoverheid of RvIG onderschreven.

> **Let op voor de helpdesk:** de registratie noemt niet welke besluiten de uitkomst gebruiken, en geeft geen route voor inwoners om een uitkomst aan te vechten of gegevens te laten verbeteren (zie `docs/registration-check.md` in de startrepository).

## name
De informatievraag Gezag in de BRP API Personen

## organization
Rijksdienst voor Identiteitsgegevens

## description_short
Dit algoritme wordt binnen de BRP API Personen gebruikt om het ouderlijk gezag over een minderjarige te leveren.

## Thema (category)
Organisatie en bedrijfsvoering

## Link naar publiekspagina (website)
https://www.rvig.nl/brp-api

## Status (status)
In gebruik

## Doel en impact (goal)
Het doel van het algoritme is om gerichte informatie te verstrekken aan organisaties die gebruikmaken van de BRP (gebruikers), in plaats van losse gegevens die de gebruikers zelf moeten verwerken tot informatie. Het algoritme zet de losse gegevens om in informatie, op basis van regels. Die informatie wordt vanuit de centrale BRP verstrekt aan gebruikers, in plaats van de gehele set gegevens die nodig is om tot die informatie te komen. Hierdoor worden er minder gegevens verstrekt aan de BRP-gebruikers; hiermee wordt dataminimalisatie bereikt.

Naast dataminimalisatie kent de inzet van algoritmes in de BRP API's de volgende doelstellingen.

- Het voorkomen van fouten bij het gebruik van BRP-gegevens, zoals een foutieve afleiding van de aanschrijfnaam op basis van losse naamgegevens, zodat de rechten van burgers zo goed mogelijk worden beschermd.
- Meer transparantie voor de burger; de burger kan ook zien hoe de gegevens zijn gebruikt doordat de afleidingsregels openbaar zijn (de afleidingsregels die gebruikers van de BRP zelf toepassen zijn veelal niet bekend en verschillen bovendien per gebruiker).
- Kostenbesparingen op de lange termijn:
- doordat de gebruikers van de BRP geen kopiebestanden meer hoeven te beheren;
- lagere aansluitkosten op de BRP voor gebruikers;
- centralisatie van regels bij de verstrekker van BRP-gegevens, in plaats van implementatie bij vele gebruikers;
- Het sneller en goedkoper doorvoeren van wijzigingen in de BRP vanwege maatschappelijke ontwikkelingen. Organisaties gebruiken nu zelf -ieder voor zich- regels om informatie af te leiden uit BRP-gegevens. Met de BRP API's gebeurt het afleiden van informatie uit BRP-gegevens centraal. Door de centralisatie van deze regels is de impact van een wijziging op aangesloten overheidssystemen veel kleiner dan nu.

## Afwegingen (proportionality)
De inzet van het algoritme levert voordelen op omdat de centrale bewerking ervoor zorgt dat er minder (gevoelige) gegevens worden verstrekt aan de gebruikers. Dit zijn overheidsorganisaties, gemeenten en andere organisaties die een wettelijke taak uitvoeren. Door de inzet van het algoritme is er minder risico op onrechtmatige verwerking van persoonsgegevens. En de negatieve gevolgen die kunnen ontstaan door datalekken worden beperkt. De informatievraag Leeftijd wordt gebruikt door organisaties die voor de uitvoering van hun processen alleen de leeftijd van de persoon nodig hebben, en niet de geboortedatum.
Het enige alternatief voor het centraal bewerken van de persoonsgegevens door RvIG, is dat gebruikers de gegevens zelf – indien gewenst – bewerken tot informatie. Dat is de huidige praktijk. Dit betekent dat de gegevens uit de BRP eerst moeten worden verstrekt aan de gebruiker, waarna de gebruiker de gegevens zelf bewerkt tot informatie. Dit betekent een grote inbreuk op de persoonlijke levenssfeer van de burger ten opzichte van de inzet van het algoritme, omdat er meer persoonsgegevens worden verstrekt dan met het algoritme zou gebeuren. Ook brengt dit met zich mee dat iedere gebruiker zelf ‘rekenregels’ moet ontwikkelen om de gegevens – indien wenselijk – om te zetten in informatie. Dezelfde gegevens kunnen daardoor bij verschillende organisaties verschillende informatie opleveren. Bijvoorbeeld het wel of niet gebruik van een hoofdletter van het voorvoegsel bij de achternaam.

## Wettelijke basis (lawful_basis)
De Wet Basisregistratie Personen (BRP) biedt de grondslag/kaders voor de opname (en bijhouding) en verstrekking van persoonsgegevens (Hoofdstuk 2 en 3 van de Wet BRP). De Wet BRP biedt zelf geen grondslag om gegevens te bewerken tot informatie die tot een persoon herleidbaar is. Wel biedt de Wet BRP in artikel 4.16a de mogelijkheid om bij algemene maatregel van bestuur (AMvB) tijdelijk van bepalingen in de Wet BRP af te wijken met het oog op dataminimalisatie-. Van deze mogelijkheid wordt gebruikgemaakt met het Besluit experiment dataminimalisatie BRP: deze AMvB biedt in samenhang met de Wet BRP de grondslag voor bewerking en verstrekking van informatie. Het convenant is een voorwaarde om ofwel als college van B&W de API te mogen raadplegen om informatie binnengemeentelijk te verstrekken ofwel als gebruiker van de BRP (overheidsorgaan of derde) informatie verstrekt te krijgen.

## standard_version
1.0

## Contactgegevens (contact_email)
Info@rvig.nl

## Link naar broncode (publiccode)
https://github.com/BRP-API/brp-api-gezag

## Gegevens (source_data)
Burgerservicenummer persoon
Voornamen persoon
Geslachtsnaam persoon
Geboortedatum persoon
Geboorteland persoon
Documentgegevens persoon
Burgerservicenummer ouders
Voornamen ouders
Geslachtsnamen ouders
Geslacht ouders
Datum ingang familierechtelijke betrekking ouders
Burgerservicenummer (huwelijks)partner
Datum huwelijkssluiting/aangaan geregistreerd partnerschap
Plaats huwelijkssluiting/aangaan geregistreerd partnerschap
Land huwelijkssluiting/aangaan geregistreerd partnerschap
Datum ontbinding huwelijk/geregistreerd partnerschap
Plaats ontbinding huwelijk/geregistreerd partnerschap
Land ontbinding huwelijk/geregistreerd partnerschap
Reden ontbinding huwelijk/geregistreerd partnerschap
Datum overlijden
Indicatie geheim
Gemeente van inschrijving
Land vanwaar ingeschreven
Datum vestiging in Nederland
Burgerservicenummer kind
Voornamen kind
Geslachtsnaam kind
Geboortedatum kind
Indicatie gezag minderjarige
Indicatie curateleregister
Datum geldigheid Gezagsverhouding

## Technische werking (methods_and_models)
De API kan gebruikt worden via verschillende ingangen:

- via de minderjarige bevragen wie de gezaghouders zijn;
- via de meerderjarige bevragen over wie de persoon het ouderlijk gezag heeft;
- via een adres(seerbaar object) bevragen welke gezagsrelaties de ingeschreven personen hebben.
De gezagsrelaties worden afgeleid op basis van afleidingsregels. Zie voor de details: https://github.com/BRP-API/Haal-Centraal-BRP-bevragen/blob/master/docs/features/Stroomschema%20gezag%20in%20BRP%20API.pdf

## Menselijke tussenkomst (human_intervention)
De algoritmes van de BRP API's beperken zich tot informatievragen en -antwoorden die meer feitelijk van aard zijn en op een gelijke wijze bruikbaar zijn voor alle gebruikers van de BRP. Het is aan de gebruiker om, afhankelijk van de situatie waarin de informatie gebruikt wordt, aanvullende informatie op te vragen. Artikel 2.7 van het experimentbesluit dataminimalisatie bevat een regeling over het doen van een terugmelding wanneer de gebruiker twijfelt aan de juistheid van de ontvangen informatie.

## Risicobeheer (risks)
Het risico op fouten in de bewerking, waardoor onjuiste informatie wordt verstrekt aan de afnemer op grond waarvan verkeerde beslissingen worden genomen, wordt afgedekt door:

- De mogelijkheid om af te wijken van de verstrekte informatie;
- Een procedure bij de verwerker, de Rijksdienst voor Identiteitsgegevens (RvIG), voor het melden van mogelijk foutieve informatie;
- Vooraf uitvoerig en gestructureerd testen.
Het risico dat controle en correctie door betrokkene moeilijker wordt omdat de verstrekte informatie per transactie worden gegenereerd, wordt afgedekt door:

- De mogelijkheid voor de afnemer om af te wijken van de verstrekte informatie;
- Een procedure bij RvIG voor het melden van mogelijk foutieve informatie.
Het risico op herhaling van fouten in de bewerking doordat BZK niet bevoegd is om de basisgegevens op persoonslijst te corrigeren, wordt afgedekt door:

- De mogelijkheid voor de afnemer om af te wijken van de verstrekte informatie;
- Een procedure bij RvIG voor het melden van mogelijk foutieve informatie.
Het risico op wijziging van de rekenregels zonder dat de noodzakelijke procedures zijn gevolgd, wordt afgedekt door:

- Het hanteren van standaardprocedures bij het toevoegen, wijzigen of verwijderen van rekenregels;
- Het volgen van het regelgevingstraject.
Het risico op gefragmenteerde beoordeling van effecten van informatieverstrekking per afnemer wordt afgedekt door het maken van afspraken in het convenant.
Het risico op geautomatiseerde besluitvorming zonder menselijke tussenkomst wordt afgedekt door het maken van afspraken in het convenant.

Het restrisico wordt voor alle hierboven genoemde risico's ingeschat als LAAG.

## Leverancier (provider)
Intern ontwikkeld in samenwerking met Logius

## Link naar verwerkingsregister (process_index_url)
https://www.avgregisterrijksoverheid.nl/verwerkingen/uitvoering-wet-basisregistratie-personen

## Begindatum (begin_date)
2024-04

## Publicatiecategorie (publication_category)
Impactvolle algoritmes

## Links naar wettelijke basis (lawful_basis_grouping)
Experimentbesluit dataminimalisatie: https://zoek.officielebekendmakingen.nl/stb-2024-96.html
Wet Basisregistratie Personen: https://wetten.overheid.nl/BWBR0033715

## Impacttoetsen (impacttoetsen_grouping)
Data Protection Impact Assessment (DPIA): Opvraagbaar via info@rvig.nl

## Links naar gegevensbronnen (source_data_grouping)
Logisch Ontwerp BRP: https://www.rvig.nl/lo-brp

## lars
61781447

## create_dt
2024-10-21T13:59:13.618613Z

## language
NLD

## code
rijksdienst-voor-identiteitsgegevens

## org_id
oorg10103

