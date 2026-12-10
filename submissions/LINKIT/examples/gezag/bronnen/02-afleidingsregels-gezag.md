# Afleidingsregels gezag (RvIG)

> Bron: [BRP-API/brp-api-gezag](https://github.com/BRP-API/brp-api-gezag), map `features/specs`, commit [`1d736060`](https://github.com/BRP-API/brp-api-gezag/tree/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs) (19 november 2026).  
> Copyright © RvIG 2022, gelicenseerd onder de EUPL-1.2 ([LICENSE-EUPL-1.2.txt](LICENSE-EUPL-1.2.txt)).  
> Wijziging: de README en de 24 feature-bestanden zijn ongewijzigd samengevoegd in één bestand. Weggelaten: `S-en-T-test/` en `S-en-T-test-omgekeerd-ouders/` (integratietests van RvIG). Alle personen zijn fictief.

## Inhoud

- [Leeswijzer (README van RvIG)](#leeswijzer-readme-van-rvig)
- [`bevoegdheid-tot-gezag.feature`](#bevoegdheid-tot-gezagfeature)
- [`een-ouder.feature`](#een-ouderfeature)
- [`geen-gezag.feature`](#geen-gezagfeature)
- [`geen-ouder.feature`](#geen-ouderfeature)
- [`gerechtelijke-uitspraak.feature`](#gerechtelijke-uitspraakfeature)
- [`gezag-meerderjarige/gegevens-bij-bevragen-meerjarige-in-onderzoek.feature`](#gezag-meerderjarigegegevens-bij-bevragen-meerjarige-in-onderzoekfeature)
- [`gezag-meerderjarige/gezag-bij-overlijden.feature`](#gezag-meerderjarigegezag-bij-overlijdenfeature)
- [`gezag-meerderjarige/gezag-kind-niet-te-bepalen.feature`](#gezag-meerderjarigegezag-kind-niet-te-bepalenfeature)
- [`gezag-meerderjarige/gezag-meerderjarige-over-kinderen.feature`](#gezag-meerderjarigegezag-meerderjarige-over-kinderenfeature)
- [`gezag-meerderjarige/gezag-over-kind-van-partner.feature`](#gezag-meerderjarigegezag-over-kind-van-partnerfeature)
- [`gezag-meerderjarige/meerderjarige-rni.feature`](#gezag-meerderjarigemeerderjarige-rnifeature)
- [`gezag-minderjarige/2a.3-erkenning.feature`](#gezag-minderjarige2a3-erkenningfeature)
- [`gezag-minderjarige/3.1-recente-gebeurtenis-adoptie.feature`](#gezag-minderjarige31-recente-gebeurtenis-adoptiefeature)
- [`gezag-minderjarige/3.1-recente-gebeurtenis-hertrouwen.feature`](#gezag-minderjarige31-recente-gebeurtenis-hertrouwenfeature)
- [`gezag-minderjarige/3.1-recente-gebeurtenis-ontkenning.feature`](#gezag-minderjarige31-recente-gebeurtenis-ontkenningfeature)
- [`gezag-minderjarige/3.2-indicatie-gezag-minderjarige.feature`](#gezag-minderjarige32-indicatie-gezag-minderjarigefeature)
- [`gezag-minderjarige/dubbele-persoonslijst.feature`](#gezag-minderjarigedubbele-persoonslijstfeature)
- [`gezag-minderjarige/geboorte-moeder.feature`](#gezag-minderjarigegeboorte-moederfeature)
- [`gezag-minderjarige/gegevens-bij-bevragen-kind-in-onderzoek.feature`](#gezag-minderjarigegegevens-bij-bevragen-kind-in-onderzoekfeature)
- [`gezag-minderjarige/gezag-uitspreken-over-meerderjarig-verklaarde-minderjarigen.feature`](#gezag-minderjarigegezag-uitspreken-over-meerderjarig-verklaarde-minderjarigenfeature)
- [`immigrant.feature`](#immigrantfeature)
- [`niet-ingezetene.feature`](#niet-ingezetenefeature)
- [`twee-ouders-geen-relatie.feature`](#twee-ouders-geen-relatiefeature)
- [`twee-ouders-met-relatie.feature`](#twee-ouders-met-relatiefeature)

## Leeswijzer (README van RvIG)

### Gezag

#### Wat is gezag?  
Iedereen in Nederland die jonger is dan 18 jaar staat onder gezag. Dit betekent dat zij sommige beslissingen niet zelfstandig mogen nemen. Iemand die gezag heeft over een minderjarige is verantwoordelijk voor de verzorging en opvoeding van de minderjarige en beheert het geld en de spullen van de minderjarige. De gezaghouder is ook de wettelijk vertegenwoordiger van de minderjarige. Minderjarigen mogen vaak niet zelf officiële handelingen doen. De wettelijk vertegenwoordiger doet dit dan voor de minderjarige, bijvoorbeeld door een handtekening te zetten.
De wettelijk vertegenwoordiger is ook vaak wettelijk aansprakelijk voor wat de minderjarige doet. Gezag gaat veel verder dan alleen een recht op omgang. De ouder met gezag mag namelijk belangrijke beslissingen nemen over het leven van het kind, zoals een schoolkeuze, medische beslissingen, een verhuizing, een vakantie naar het buitenland of het aanvragen van een reisdocument. Een ouder die alleen het gezag uitoefent, heeft bij het nemen van deze beslissingen geen toestemming nodig van de andere (juridische) ouder zonder gezag.

Iedereen die 18 jaar of ouder is en niet onder curatele staat of een geestelijke stoornis heeft kan gezag hebben over een minderjarige. Meestal hebben de ouders het gezag. Het gezag stopt automatisch als het kind 18 jaar wordt. Een minderjarige kan niet meer dan 2 ouders hebben. Over een minderjarige kan het gezag niet door meer dan 2 personen worden uitgeoefend.

##### Verschillende typen gezag  
Er zijn verschillende soorten gezag:
- Ouderlijk gezag door één ouder (éénhoofdig ouderlijk gezag) of twee ouders (gezamenlijk ouderlijk gezag);
- Gezamenlijk gezag van een ouder en een niet-ouder;
- Voogdij.

##### Wat bedoelen we met ouders?
Met **ouders** bedoelen we de juridische ouders volgens de wet. De juridische ouder is de ouder die op de geboorteakte staat. Hieronder staat hoe iemand juridisch ouder kan worden:

De **moeder** van een kind is volgens de wet:   
- de vrouw uit wie het kind geboren is;
- de vrouw die het kind heeft geadopteerd; 
- de vrouw die met de moeder is getrouwd of een geregistreerd partnerschap heeft als het kind tijdens het huwelijk of geregistreerd partnerschap geboren wordt. Om zwanger te worden is gebruik gemaakt van een onbekende zaaddonor, zoals beschreven in de Wet donorgegevens kunstmatige bevruchting; 
- de vrouw die het kind heeft erkend;
- de vrouw van wie het ouderschap gerechtelijk is vastgesteld.


De **vader** van een kind is volgens de wet:   
- de man die met de moeder is gehuwd of een geregistreerd partnerschap heeft, als het kind tijdens het huwelijk of geregistreerd partnerschap geboren wordt;
- de man die het kind heeft erkend; 
- de man die het kind heeft geadopteerd;
- de man van wie het ouderschap gerechtelijk is vastgesteld. 


Met **niet-ouder** bedoelen we:    
- de partner van één van de ouders;
- een derde met een nauwe persoonlijke relatie met tot de minderjarige (bijvoorbeeld een tante, oom of iemand anders);
- een voogd.


##### Wat is voogdij?
Voogdij is het gezag van niet-ouders. Iedereen die 18 jaar of ouder is, niet onder curatele staat en geen geestelijke stoornis heeft, kan voogd worden. Ook een jeugdzorgorganisatie (bijvoorbeeld Bureau Jeugdzorg) kan als voogd worden benoemd.

Wanneer krijgt een minderjarige een voogd?
- wanneer de ouders zijn overleden;
- wanneer de ouders geen gezag (meer) hebben.

Een minderjarige kan automatisch of via de rechter een voogd krijgen:
- een gezaghouder met gezamenlijk gezag wordt automatisch voogd als de andere gezaghebbende ouder overlijdt of onbevoegd raakt tot de uitoefening van gezag, bijvoorbeeld omdat die ouder onder curatele staat.
- vaak benoemt de rechter een voogd in een gerechtelijke uitspraak. Ook ouders kunnen in hun testament of door een aantekening in het gezagsregister één of twee personen als voogd aanwijzen. De voogdij begint pas als de ouders overleden zijn, het kind nog geen 18 jaar is en de voogd bij de griffie van de rechtbank verklaard heeft dat de voogdij wordt aanvaard. Als de gevraagde persoon toch geen voogd wil zijn, bepaalt de rechter wie de voogd wordt.

#### Leeswijzer afleidingsregels

Gezag wordt bepaald door afleidingsregels in onderstaande volgorde toe te passen:

1. Wanneer minderjarige de vaste verblijfplaats in het buitenland heeft, is het gezag niet te bepalen. Lees de afleidingsregels voor [gezag bepalen voor minderjarigen die in het buitenland verblijven](niet-ingezetene.feature)
2. Er wordt vastgesteld dat geen gezag is. Lees de afleidingsregels voor [geen gezag functionaliteit](geen-gezag.feature)
3. Er is een gerechtelijke uitspraak over gezag, die kan worden herzien door adoptie, een reparatiehuwelijk of ontkenning. Lees de afleidingsregels voor [gerechtelijke uitspraak](gerechtelijke-uitspraak-feature)
4. Gezag wordt bepaald van een minderjarige:
    - met twee ouders met een relatie met elkaar. Lees de afleidingsregels voor een [minderjarige met twee ouders met relatie](twee-ouders-met-relatie.feature)
    - met twee ouders zonder een relatie met elkaar. Lees de afleidingsregels voor een [minderjarige met twee ouders zonder relatie](twee-ouders-geen-relatie.feature)
    - met één ouder. Lees de afleidingsregels voor een [minderjarige met één ouder](één-ouder.feature)
    - zonder ouders. Lees de afleidingsregels voor een [minderjarige zonder ouder](geen-ouder.feature)
5. Minderjarige heeft de de gewone verblijfplaats in het buitenland gehad. Lees de afleidingsregels voor [minderjarige die in het buitenland heeft verbleven](immigrant.feature)
6. Gezaghouder(s) zijn niet bevoegd of overleden. Lees de afleidingsregels voor [bevoegdheid tot gezag](features/specs/gezag-minderjarige/bevoegdheid-tot-gezag.feature).

## bevoegdheid-tot-gezag.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/bevoegdheid-tot-gezag.feature

```gherkin
# language: nl
Functionaliteit: Bevoegdheid tot gezag
  Gezag bepalen voor een minderjarige wanneer een of beide ouders zijn overleden of niet bevoegd zijn tot gezag.
  
  Een persoon is onbevoegd tot gezag wanneer die:
  - onder curatele staat
  - minderjarig is

  Regel: Er is sprake van eenhoofdig ouderlijk gezag als één van de ouders met gezamenlijk ouderlijk gezag overleden of niet bevoegd is

    Voorbeeld: Minderjarige heeft twee ouders en één van de ouders staat onder curatele
      Gegeven de minderjarige persoon 'Bert' met twee gehuwde ouders 'Gerda' en 'Aart'
      En 'Gerda' staat onder curatele
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Aart'

  Regel: Er is tijdelijk geen gezag als beide ouders met gezamenlijk ouderlijk gezag overleden of niet bevoegd zijn
    #Bespreken: een ouder of beide ouders minderjarig met meerderjarigheidsverklaring - kunnnen we meerderjarigheidsverklaring herkennen of aannemen in de BRP?

    Voorbeeld: Minderjarige heeft twee ouders en beide ouders staan onder curatele
      Gegeven de minderjarige persoon 'Bert' met twee gehuwde ouders 'Gerda' en 'Aart'
      En 'Gerda' <bevoegdheid Gerda>
      En 'Aart' <bevoegdheid Aart>
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' tijdelijk geen gezag met de toelichting '<toelichting>.'

      Voorbeelden:
        | bevoegdheid Gerda    | bevoegdheid Aart     | toelichting                                                                                 |
        | is overleden         | is overleden         | Tijdelijk geen gezag omdat beide ouders overleden zijn                                      |
        | staat onder curatele | staat onder curatele | Tijdelijk geen gezag omdat beide ouders onder curatele staan                                |
        | is minderjarig       | is minderjarig       | Tijdelijk geen gezag omdat beide ouders minderjarig zijn                                    |
        | is overleden         | staat onder curatele | Tijdelijk geen gezag omdat een ouder overleden is en de andere ouder onder curatele staat   |
        | is overleden         | is minderjarig       | Tijdelijk geen gezag omdat een ouder overleden is en de andere ouder minderjarig is         |
        | staat onder curatele | is minderjarig       | Tijdelijk geen gezag omdat een ouder onder curatele staat en de andere ouder minderjarig is |

  Regel: Er is tijdelijk geen gezag als de ouder met eenhoofdig ouderlijk gezag overleden of niet bevoegd is

    Voorbeeld: Er is één ouder en die is overleden
      Gegeven de minderjarige persoon 'Bert' met één ouder 'Gerda'
      En 'Gerda' is overleden
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' tijdelijk geen gezag met de toelichting 'Tijdelijk geen gezag omdat de ouder overleden is.'

  Regel: De partner heeft voogdij als de ouder met gezamenlijk gezag overleden of niet bevoegd is

    Voorbeeld: Minderjarige heeft ouder die gehuwd is en de ouder staat onder curatele
      Gegeven de minderjarige persoon 'Bert' met één ouder 'Gerda' die gehuwd is met 'Ariana'
      En 'Gerda' staat onder curatele
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' voogdij met derde 'Ariana'

  Regel: Er is sprake van voogdij als de ouder met gezamenlijk gezag met een derde overleden of niet bevoegd is

    Voorbeeld: Het gezag is toegewezen aan een van de ouders met een derde en de ouder met gezag is overleden
      Gegeven de minderjarige persoon 'Bert' met twee gehuwde ouders 'Gerda' en 'Aart'
      En in een gerechtelijke uitspraak is het gezag toegewezen aan 'Gerda' en een derde
      En 'Gerda' is overleden
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' voogdij

  Regel: Er is sprake van eenhoofdig ouderlijk gezag als de partner met gezamenlijk gezag overleden of niet bevoegd is

    Voorbeeld: Minderjarige heeft ouder die gehuwd is en de partner staat onder curatele
      Gegeven de minderjarige persoon 'Bert' met één ouder 'Gerda' die gehuwd is met 'Ariana'
      En 'Ariana' staat onder curatele
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Regel: Er is tijdelijk geen gezag als de ouder en de partner met gezamenlijk gezag overleden of niet bevoegd zijn

    @to-do @skip-verify
    Voorbeeld: Minderjarige heeft ouder die gehuwd is en zowel de partner als de ouder staan onder curatele
      Gegeven de minderjarige persoon 'Bert' met één ouder 'Gerda' die gehuwd is met 'Ariana'
      En 'Gerda' staat onder curatele
      En 'Ariana' staat onder curatele
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' tijdelijk geen gezag met de toelichting 'Tijdelijk geen gezag omdat ouder en partner onder curatele staan.'
```


## een-ouder.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/een-ouder.feature

```gherkin
# language: nl
Functionaliteit: Eén ouder
  Gezag bepalen voor een minderjarige met één juridische ouder.
  
  Bij minderjarigen met één ouder kan er sprake zijn van gezamenlijk gezag. Gezamenlijk gezag is het gezag van een ouder en een niet ouder samen. Zij kunnen dit gezag op twee manieren krijgen: automatisch of via de rechter.

  Er is automatisch sprake van gezamenlijk gezag als:
  - Het kind is tijdens het huwelijk of geregistreerd partnerschap van de ouder geboren.
  - Een van beide vrouwelijke partners geen ouder is geworden omdat er van een onbekende donor gebruik is gemaakt en het kind is geboren voor 1 april 2014. Als het kind is geboren op of na 1 april 2014, dan was de "meemoeder" juridisch ouder geworden.

  In alle andere gevallen is gezamenlijk gezag aangevraagd bij de rechter. Als de rechter dit heeft toegekend is er sprake van gezamenlijk gezag via een gerechtelijke uitspraak. Zie 
  [feature gerechtelijke uitspraak](gerechtelijke-uitspraak.feature)

  Achtergrond:
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    En de persoon 'Ariana' met burgerservicenummer '000000036'
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000048'
    * is minderjarig
    * is ingeschreven in de BRP
    * heeft 'Gerda' als ouder

  Regel: Als de minderjarige niet tijdens een huwelijk of partnerschap van de juridische ouder geboren is, dan heeft de ouder eenhoofdig ouderlijk gezag

    Voorbeeld: De ouder is nooit gehuwd en had nooit een geregistreerd partnerschap bij geboorte
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    Voorbeeld: De ouder was gehuwd en is gescheiden voor de geboorte van minderjarige
      Gegeven 'Gerda' en 'Aart' zijn 7 jaar geleden gehuwd
      En 'Gerda' en 'Aart' zijn 5 jaar geleden gescheiden
      En 'Bert' is 2 jaar geleden geboren
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    Voorbeeld: De ouder is gehuwd na geboorte van minderjarige
      Gegeven 'Bert' is 7 jaar geleden geboren
      En 'Gerda' en 'Aart' zijn 6 jaar geleden gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Regel: Als de minderjarige tijdens het huwelijk of partnerschap van de juridische ouder geboren is, dan hebben de ouder en diens (toenmalige) partner gezamenlijk gezag

    Voorbeeld: Minderjarige heeft ouder die gehuwd is met een meemoeder
      Gegeven 'Gerda' en 'Ariana' zijn 7 jaar geleden gehuwd
      En 'Bert' is 6 jaar geleden geboren
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Ariana'

    Voorbeeld: Minderjarige heeft ouder die partnerschap heeft met een meemoeder
      Gegeven 'Gerda' en 'Ariana' zijn 7 jaar geleden een geregistreerd partnerschap aangegaan
      En 'Bert' is 6 jaar geleden geboren
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Ariana'

    Voorbeeld: Minderjarige is geboren voor 1 april 2014 en moeder heeft geregistreerd partnerschap
      Gegeven 'Gerda' en 'Aart' zijn een geregistreerd partnerschap aangegaan op 1-3-2010
      En 'Bert' is geboren op 1-1-2012
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Aart'

    Voorbeeld: Minderjarige is geboren voor 1 april 2014 en moeder had bij geboorte geregistreerd partnerschap dat daarna is ontbonden
      Gegeven 'Gerda' en 'Ariana' zijn 7 jaar geleden een geregistreerd partnerschap aangegaan
      En 'Bert' is 6 jaar geleden geboren
      En het geregistreerd partnerschap van 'Gerda' en 'Ariana' is 3 jaar geleden ontbonden
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Ariana'

  Regel: Als de minderjarige tijdens het huwelijk of partnerschap van de juridische ouder is geadopteerd, dan hebben de ouder en diens (toenmalige) partner gezamenlijk gezag
    De ouder was immers bij geboorte nog geen ouder. We moeten dus kijken naar de aanvang familierechtelijke betrekking en niet naar geboortedatum

    @to-do @skip-verify
    Voorbeeld: adoptieouder was niet gehuwd op geboortedatum van de minderjarige maar wel gehuwd ten tijde van de adoptiedatum
      Gegeven 'Gerda' en 'Aart' zijn 6 jaar geleden gehuwd en 2 jaar geleden gescheiden
      En persoon 'Bert'
      * is 7 jaar geleden als vondeling geboren
      En 'Bert' is 5 jaar geleden geadopteerd door 'Gerda'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Aart'

    @to-do @skip-verify
    Voorbeeld: adoptieouder was gehuwd op geboortedatum van de minderjarige maar niet gehuwd ten tijde van de adoptiedatum
      Gegeven 'Gerda' en 'Aart' zijn 6 jaar geleden gehuwd en 2 jaar geleden gescheiden
      En persoon 'Bert'
      * is 3 jaar geleden als vondeling geboren
      En 'Bert' is 1 jaar geleden geadopteerd door 'Gerda'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Regel: Als de minderjarige tijdens het huwelijk of partnerschap van de juridische ouder geboren is en er sprake is van ontkenning vaderschap, dan heeft de ouder eenhoofdig ouderlijk gezag

    @to-do @skip-verify
    Voorbeeld: Minderjarige heeft ouder die gehuwd is en de partner heeft het vaderschap ontkend
      Gegeven 'Gerda' en 'Aart' zijn 7 jaar geleden gehuwd
      En 'Bert' is 1 jaar geleden geboren
      En 'Aart' heeft ontkend vader te zijn van 'Bert'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Regel: De partner behoudt gezag ook na nietigverklaring van het huwelijk
    De nietigverklaring heeft terugwerkende kracht tot het tijdstip van de huwelijkssluiting of het aangaan van het geregistreerde partnerschap.
    Het huwelijk of het geregistreerde partnerschap wordt geacht niet te hebben bestaan.
    Een rechtsfeit dat heeft plaatsgevonden voor de nietigverklaring, behoudt het rechtsgevolg.

    Een nietigverklaring van een huwelijk is ongelijk aan een nietig huwelijk.
    Een nietig huwelijk of geregistreerd partnerschap heeft geen enkel rechtsgevolg.

    Voorbeeld: Het huwelijk is na geboorte van de minderjarige nietig verklaard
      Gegeven 'Gerda' en 'Ariana' zijn 7 jaar geleden gehuwd
      En 'Bert' is 6 jaar geleden geboren
      En het huwelijk van 'Gerda' en 'Ariana' is 5 jaar geleden nietig verklaard
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'
```


## geen-gezag.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/geen-gezag.feature

```gherkin
# language: nl
Functionaliteit: Geen gezag
  Over meerderjarige of overleden personen wordt geen gezag geleverd.

  Gezag over een minderjarige stopt als het kind 18 jaar wordt of is overleden. 

  Achtergrond:
    Gegeven de persoon 'Bert' met burgerservicenummer '000000036'
    * is meerderjarig
    * is in Nederland geboren
    * is ingeschreven in een Nederlandse gemeente

  Regel: Als de persoon meerderjarig is, dan is er geen sprake van gezag

    Voorbeeld: De persoon is meerderjarig
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan heeft 'Bert' geen gezaghouder

  Regel: Als de persoon overleden is, dan is er geen sprake van gezag

    Voorbeeld: De persoon is overleden
      Gegeven persoon 'Bert'
      * is overleden
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan heeft 'Bert' geen gezaghouder
```


## geen-ouder.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/geen-ouder.feature

```gherkin
# language: nl
Functionaliteit: Geen ouder
  Gezag bepalen voor een minderjarige zonder juridische ouder en nog geen voogdij toegewezen.
  
  Er kan dan een situatie ontstaan dat er geen gezag is over de minderjarige. Deze situatie is altijd tijdelijk.

  Achtergrond:
    Gegeven de persoon 'Bert' met burgerservicenummer '000000048'
    * is minderjarig
    * is ingeschreven in de BRP

  Regel: Als er geen of alleen onbekende ouders zijn, dan is er tijdelijk geen gezag

    @to-do @skip-verify
    Voorbeeld: De ouders zijn onbekend
      Gegeven persoon 'Bert'
      * is met onbekende ouders ingeschreven
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' tijdelijk geen gezag met de toelichting 'Tijdelijk geen gezag omdat beide ouders onbekend zijn'

    @to-do @skip-verify
    Voorbeeld: Er is een onbekende ouder
      Gegeven persoon 'Bert'
      * is 1 jaar geleden als vondeling geboren
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' tijdelijk geen gezag met de toelichting 'Tijdelijk geen gezag omdat beide ouders onbekend zijn'
```


## gerechtelijke-uitspraak.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gerechtelijke-uitspraak.feature

```gherkin
# language: nl
Functionaliteit: Gerechtelijke uitspraak
  Voor een minderjarige waarover gerechtelijke uitspraak over gezag is gedaan, is de uitspraak alleen bepalend voor gezag als er geen ontkenning vaderschap, adoptie of (reparatie)huwelijk na de uitspraak heeft plaatsgevonden. De meest recente gebeurtenis is bepalend voor het gezag.

  Achtergrond:
    Gegeven de persoon 'Ariana'
    * is meerderjarig
    En de persoon 'Gerard'
    * is meerderjarig

  Regel: Als er een gerechtelijke uitspraak is dat één ouder het gezag heeft, en de ouders zijn daarna (opnieuw) met elkaar gehuwd, dan is er gezamenlijk ouderlijk gezag
    Opmerking: dit is niet altijd zo. als het gezag is beëindigd door een gezagsbeëindigende maatregel van de kinderrechter, dan herstelt het reparatiehuwelijk het gezag niet

    @to-do @skip-verify
    Voorbeeld: ouders zijn opnieuw met elkaar gehuwd (reparatiehuwelijk) na de gerechtelijke uitspraak
      Gegeven de minderjarige persoon 'Bert' met twee gehuwde ouders 'Gerda' en 'Aart'
      En 'Gerda' en 'Aart' zijn 7 jaar geleden gescheiden
      En 6 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan 'Aart'
      En 'Gerda' en 'Aart' zijn 2 jaar geleden opnieuw gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    @to-do @skip-verify
    Voorbeeld: ouders zijn voor het eerst met elkaar gehuwd na de gerechtelijke uitspraak
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En 6 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan 'Aart'
      En 'Gerda' en 'Aart' zijn 2 jaar geleden gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: ouders zijn met een ander gehuwd na de gerechtelijke uitspraak
      Gegeven de minderjarige persoon 'Bert' met twee gehuwde ouders 'Gerda' en 'Aart'
      En 'Gerda' en 'Aart' zijn 7 jaar geleden gescheiden
      En 6 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan 'Aart'
      En 'Gerda' en 'Gerard' zijn 2 jaar geleden gehuwd
      En 'Aart' en 'Ariana' zijn 1 jaar geleden gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Aart'

  Regel: Als er een gerechtelijke uitspraak is, en daarna is de minderjarige geadopteerd, dan wordt het gezag bepaald van rechtswege

    @to-do @skip-verify
    Voorbeeld: na de gerechtelijke uitspraak is de minderjarige geadopteerd
      Gegeven de minderjarige persoon 'Bert' met één ouder 'Gerda'
      En 6 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan een voogdijinstelling
      En 'Bert' is 2 jaar geleden geadopteerd door 'Ariana' en 'Gerard'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Ariana' en ouder 'Gerard'

    Voorbeeld: na adoptie is er gerechtelijke uitspraak over gezag
      Gegeven de minderjarige persoon 'Bert' met één ouder 'Gerda'
      En 'Bert' is 6 jaar geleden geadopteerd door 'Ariana' en 'Gerard'
      En 2 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan een voogdijinstelling
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' voogdij

  Regel: Als er een gerechtelijke uitspraak is dat beide ouders gezag hebben, en het ouderschap is ontkend, dan heeft de overgebleven ouder eenhoofdig ouderlijk gezag

    @to-do @skip-verify
    Voorbeeld: na uitspraak over gezag aan beide ouders heeft vader ouderschap ontkend
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En 6 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan beide ouders
      En 4 jaar geleden heeft 'Aart' het ouderschap ontkend
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    @to-do @skip-verify
    Voorbeeld: na uitspraak over gezag aan vader heeft vader ouderschap ontkend
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En 6 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan 'Aart'
      En 4 jaar geleden heeft 'Aart' het ouderschap ontkend
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' tijdelijk geen gezag met de toelichting 'Tijdelijk geen gezag omdat ouderschap door de gezagshouder is ontkend.'

  Regel: Als er een gerechtelijke uitspraak is dat één ouder het gezag heeft, dan is er eenhoofdig ouderlijk gezag

    Voorbeeld: het gezag is toegewezen aan één van de twee ouders
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En in een gerechtelijke uitspraak is het gezag toegewezen aan 'Aart'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Aart'

  Regel: Als er een gerechtelijke uitspraak is dat beide ouders het gezag hebben, dan is er gezamenlijk ouderlijk gezag

    Voorbeeld: het gezag is toegewezen aan beide ouders
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En in een gerechtelijke uitspraak is het gezag toegewezen aan beide ouders
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

  Regel: Als er een gerechtelijke uitspraak is dat een voogd gezag heeft, dan is er sprake is van voogdij

    Voorbeeld: het gezag is toegewezen aan een voogdijinstelling
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En in een gerechtelijke uitspraak is een voogdijinstelling tot voogd benoemd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' voogdij

    Voorbeeld: het gezag is toegewezen aan een derde
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En in een gerechtelijke uitspraak is een derde tot voogd benoemd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' voogdij

  Regel: Als er een gerechtelijke uitspraak is dat één van de ouders gezag heeft samen met een derde, dan is er sprake van gezamenlijk gezag

    Voorbeeld: het gezag is toegewezen aan een van de ouders en een derde
      Gegeven de minderjarige persoon 'Bert' met twee ouders 'Gerda' en 'Aart' die ten tijde van de geboorte van de minderjarige niet met elkaar gehuwd waren
      En in een gerechtelijke uitspraak is het gezag toegewezen aan 'Gerda' en een derde
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en een onbekende derde
```


## gezag-meerderjarige/gegevens-bij-bevragen-meerjarige-in-onderzoek.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-meerderjarige/gegevens-bij-bevragen-meerjarige-in-onderzoek.feature

```gherkin
#language: nl

Functionaliteit: wanneer gegevens in onderzoek staan wordt een gezag uitspraak geleverd met een toelichting welke gegevens in onderzoek zijn

  Achtergrond:
    Gegeven de persoon 'Rianne' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Roel' met burgerservicenummer '000000024'
    * is meerderjarig
    En 'Rianne' en 'Roel' zijn met elkaar gehuwd
    En de persoon 'Richard' met burgerservicenummer '000000036'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Rianne' als ouder 1
    * heeft 'Roel' als ouder 2
    En de persoon 'Randy' met burgerservicenummer '000000048'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Rianne' als ouder 1
    * heeft 'Roel' als ouder 2
    En de persoon 'Rijk' met burgerservicenummer '000000061'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Rianne' als ouder 1
    * heeft 'Roel' als ouder 2

  Abstract Scenario: gezag wordt bepaald met gegeven van 1 van de kinderen: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Richard'
    * zijn de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) |
      | <aanduiding onderzoek>          |
    Als 'gezag' wordt gevraagd van 'Roel'
    Dan heeft 'Roel' de volgende gezagsrelaties
    * is het gezag over 'Richard' gezamenlijk ouderlijk gezag met ouder 'Rianne' en ouder 'Roel'
    * is het gezag in onderzoek
    * is het gezag over 'Randy' gezamenlijk ouderlijk gezag met ouder 'Rianne' en ouder 'Roel'
    * is het gezag over 'Rijk' gezamenlijk ouderlijk gezag met ouder 'Rianne' en ouder 'Roel'

    Voorbeelden:
      | aanduiding onderzoek | omschrijving        |
      | 010310               | geboortedatum       |
      | 010410               | geslachtsaanduiding |
      | 010000               | hele categorie      |

  Abstract Scenario: gezag wordt bepaald met gegeven van de ouder 2: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon '<persoon>'
    * zijn de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) |
      | <aanduiding onderzoek>          |
    Als 'gezag' wordt gevraagd van 'Roel'
    Dan heeft 'Roel' de volgende gezagsrelaties
    * is het gezag over 'Richard' gezamenlijk ouderlijk gezag met ouder 'Rianne' en ouder 'Roel'
    * is het gezag in onderzoek
    * is het gezag over 'Randy' gezamenlijk ouderlijk gezag met ouder 'Rianne' en ouder 'Roel'
    * is het gezag in onderzoek
    * is het gezag over 'Rijk' gezamenlijk ouderlijk gezag met ouder 'Rianne' en ouder 'Roel'
    * is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                       | persoon |
      | 010000               | hele categorie van deze ouder      | Roel    |
      | 010000               | hele categorie van de andere ouder | Rianne  |
```


## gezag-meerderjarige/gezag-bij-overlijden.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-meerderjarige/gezag-bij-overlijden.feature

```gherkin
#language: nl

Functionaliteit: het overlijden van een persoon heeft invloed op de gezagsuitspraak

  Voor een overleden ouder kan geen gezag worden opgevraagd.
  De gezagsmodule geeft alleen gezagsuitspraken voor levende meerderjarigen.
  Wanneer een minderjarige overlijdt, komt deze niet meer voor in de gezagsuitspraak van de ouder voor.

  Achtergrond:
    Gegeven de persoon 'Hendrik' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Laura' met burgerservicenummer '000000024'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * heeft 'Hendrik' als ouder 1
    En de persoon 'Arjan' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * heeft 'Hendrik' als ouder 1
    En de persoon 'Jan' met burgerservicenummer '000000048'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * heeft 'Hendrik' als ouder 1

  Regel: een gezagsbevraging voor een meerderjarige levert zijn gezagsrelatie met zijn niet overleden minderjarige kinderen

  Scenario: voor een meerderjarige wordt gezag over alle drie de kinderen geleverd
    Als 'gezag' wordt gevraagd van 'Hendrik'
    Dan heeft 'Hendrik' de volgende gezagsrelaties
    * is het gezag over 'Laura' eenhoofdig ouderlijk gezag met ouder 'Hendrik'
    * is het gezag over 'Arjan' eenhoofdig ouderlijk gezag met ouder 'Hendrik'
    * is het gezag over 'Jan' eenhoofdig ouderlijk gezag met ouder 'Hendrik'

  Scenario: voor een meerderjarige die is overleden wordt geen gezag geleverd
    Gegeven persoon 'Hendrik'
    * is overleden
    Als 'gezag' wordt gevraagd van 'Hendrik'
    Dan heeft 'Hendrik' de volgende gezagsrelaties
    * heeft de persoon geen gezag

  Scenario: voor een meerderjarige waarvan een minderjarige is overleden wordt gezag geleverd voor de twee niet overleden minderjarige geleverd
    Gegeven persoon 'Laura'
    * is overleden
    Als 'gezag' wordt gevraagd van 'Hendrik'
    Dan heeft 'Hendrik' de volgende gezagsrelaties
    * is het gezag over 'Arjan' eenhoofdig ouderlijk gezag met ouder 'Hendrik'
    * is het gezag over 'Jan' eenhoofdig ouderlijk gezag met ouder 'Hendrik'

  Scenario: voor een meerderjarige waarvan alle minderjarige zijn overleden wordt geen gezag geleverd
    Gegeven persoon 'Laura'
    * is overleden
    Gegeven persoon 'Arjan'
    * is overleden
    Gegeven persoon 'Jan'
    * is overleden
    Als 'gezag' wordt gevraagd van 'Hendrik'
    Dan heeft 'Hendrik' de volgende gezagsrelaties
    * heeft de persoon geen gezag
```


## gezag-meerderjarige/gezag-kind-niet-te-bepalen.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-meerderjarige/gezag-kind-niet-te-bepalen.feature

```gherkin
# language: nl
Functionaliteit: gezag van een meerderjarige over een kind wanneer gezag niet te bepalen is

  Regel: een meerderjarige krijgt voor een minderjarig kind waarvoor het gezag niet bepaald kan worden geen gezagsrelatie geleverd

  Scenario: persoon heeft een minderjarig kind waarover het gezag niet bepaald kan worden
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is geëmigreerd geweest
    * heeft 'Gerda' als ouder 1
    Als 'gezag' wordt gevraagd van 'Gerda'
    Dan heeft 'Gerda' de volgende gezagsrelaties
    * heeft de persoon geen gezag
```


## gezag-meerderjarige/gezag-meerderjarige-over-kinderen.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-meerderjarige/gezag-meerderjarige-over-kinderen.feature

```gherkin
# language: nl
Functionaliteit: gezag van een meerderjarige over een kind

  Regel: een meerderjarige die gezag heeft over een minderjarig kind krijgt de gezagsrelatie geleverd

  Abstract Scenario: persoon heeft gezamenlijk ouderlijk gezag over het minderjarige kind
    Gegeven de persoon 'Aart' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Gerda' met burgerservicenummer '000000024'
    * is ingeschreven in de BRP
    * is meerderjarig
    En 'Aart' en 'Gerda' zijn met elkaar gehuwd
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Gerda' als ouder 1
    * heeft 'Aart' als ouder 2
    Als 'gezag' wordt gevraagd van '<naam>'
    Dan heeft '<naam>' de volgende gezagsrelaties
    * is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Aart' en ouder 'Gerda'

    Voorbeelden:
      | omschrijving            | naam  |
      | vraag gezag van ouder 1 | Gerda |
      | vraag gezag van ouder 2 | Aart  |

  Scenario: persoon heeft eenhoofdig ouderlijk gezag over het minderjarige kind
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Gerda' als ouder 1
    Als 'gezag' wordt gevraagd van 'Gerda'
    Dan heeft 'Gerda' de volgende gezagsrelaties
    * is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Scenario: vader heeft geen gezag over minderjarig kind omdat gezag niet kan worden bepaald
    Gegeven de persoon 'Aart' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Gerda' met burgerservicenummer '000000024'
    * is ingeschreven in de BRP
    * is meerderjarig
    En 'Aart' en 'Gerda' zijn met elkaar gehuwd
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is geëmigreerd geweest
    * heeft 'Gerda' als ouder 1
    * heeft 'Aart' als ouder 2
    Als 'gezag' wordt gevraagd van 'Aart'
    Dan heeft 'Aart' de volgende gezagsrelaties
    * is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Aart' en ouder 'Gerda'

  Regel: een meerderjarige die geen gezag heeft over een minderjarig kind krijgt de gezagsrelatie niet geleverd

  Scenario: vader heeft geen gezag over minderjarig kind omdat deze niet gehuwd is noch partnerschap heeft met de moeder
    Gegeven de persoon 'Aart' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Gerda' met burgerservicenummer '000000024'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Gerda' als ouder 1
    * heeft 'Aart' als ouder 2
    Als 'gezag' wordt gevraagd van 'Aart'
    Dan heeft 'Aart' de volgende gezagsrelaties
    * heeft de persoon geen gezag

  Abstract Scenario: vader heeft geen gezag over minderjarig kind omdat er in een gerechtelijke uitspraak over gezag het gezag is toegewezen aan <omschrijving gezag>
    Gegeven de persoon 'Aart' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Gerda' met burgerservicenummer '000000024'
    * is ingeschreven in de BRP
    * is meerderjarig
    En 'Aart' en 'Gerda' zijn met elkaar gehuwd
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Gerda' als ouder 1
    * heeft 'Aart' als ouder 2
    En voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | <indicatie gezag>                    | gisteren - 1 jaar               |
    Als 'gezag' wordt gevraagd van 'Aart'
    Dan heeft 'Aart' de volgende gezagsrelaties
    * heeft de persoon geen gezag

    Voorbeelden:
      | indicatie gezag | omschrijving gezag           |
      | D               | een derde                    |
      | 1               | de andere ouder              |
      | 1D              | de andere ouder en een derde |
```


## gezag-meerderjarige/gezag-over-kind-van-partner.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-meerderjarige/gezag-over-kind-van-partner.feature

```gherkin
#language: nl

Functionaliteit: gezamenlijk gezag van een meerderjarige over een kind van een (ex)partner

  Gezamenlijk gezag is het gezag van een ouder en een niet-
  ouder samen. U kunt dit gezag automatisch of via de rechter krijgen.

  Het gezag krijgt u automatisch wanneer:
  • Het kind tijdens uw huwelijk of geregistreerd partnerschap is geboren.
  • U bent geen ouder geworden (omdat er van een onbekende donor gebruik is gemaakt) en er is ook geen andere ouder.

  Soms moet u aan de rechter vragen om het gezamenlijk gezag te krijgen. Dat is zo als u ouder bent van een kind, maar uw
  partner niet. U hebt een advocaat nodig om het gezamenlijk gezag aan de rechter te vragen.

  Voor erkenningen die zijn gedaan voor 1 januari 2023 geldt dat de erkenner niet automatisch het gezamenlijk gezag krijgt
  met de moeder, ook niet als het kind na 1 januari 2023 wordt geboren.

  Dit kan bijvoorbeeld voorkomen in de volgende situatie:
  • U hebt als vader of moeder alleen het gezag. Bijvoorbeeld na een scheiding of overlijden van uw partner.
  • U wilt met uw nieuwe partner het gezamenlijk gezag hebben.

  Wanneer je als partner gezamenlijk gezag hebt met de ouder van het kind is dit niet zichtbaar in uw eigen gegevens.
  De relatie is opgenomen in de gegevens van het kind en moet via deze gegevens worden bepaald.

  Bij de gezagbepaling worden daarom de gegevens van de kinderen opgehaald van u en de kinderen van uw partner.
  Vervolgens worden potentiële gezagsrelaties bepaald vanuit de gegevens van de kinderen. Hierbij is het belangrijk dat als een kind erkend is, de erkenning na 1 januari 2023 is gedaan.

  Achtergrond:
    Gegeven de persoon 'Ludo' met burgerservicenummer '000000012'
    * is meerderjarig
    * is ingeschreven in de BRP
    En de persoon 'Laura' met burgerservicenummer '000000024'
    * is meerderjarig
    En de persoon 'Linda' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * heeft 'Laura' als ouder 1

  Regel: een meerderjarige die gezamenlijk gezag heeft over een kind van de partner krijgt de gezagsrelatie geleverd

  Scenario: persoon heeft automatisch gezamenlijk gezag over het kind van diens partner er is sprake van GezamenlijkGezag
    Gegeven 'Ludo' en 'Laura' zijn met elkaar gehuwd
    Als 'gezag' wordt gevraagd van 'Ludo'
    Dan heeft 'Ludo' de volgende gezagsrelaties
    * is het gezag over 'Linda' gezamenlijk gezag met ouder 'Laura' en derde 'Ludo'

  Scenario: persoon heeft van rechtswege gezamenlijk gezag over het minderjarige kind van diens partners er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Linda'
    * is erkend door 'Ludo' als ouder 2 met gerechtelijke vaststelling ouderschap op 01-01-2023
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan heeft 'Linda' de volgende gezagsrelaties
    * is het gezag over 'Linda' gezamenlijk ouderlijk gezag met ouder 'Ludo' en ouder 'Laura'

  Regel: wanneer de ouder komt te overlijden of onder curatele komt te staan heeft de partner alleen het gezag over het kind

  Scenario: de partner van ouder onder curatele heeft gezag over een binnen het huwelijk geboren niet-erkend kind er is sprake van Voogdij
    Gegeven persoon 'Laura'
    * staat onder curatele
    En 'Laura' en 'Ludo' zijn met elkaar gehuwd
    Als 'gezag' wordt gevraagd van 'Ludo'
    Dan heeft 'Ludo' de volgende gezagsrelaties
    * is het gezag over 'Linda' voogdij met derde 'Ludo'

  Scenario: de ex-partner van ouder onder curatele heeft gezag over een binnen het huwelijk geboren niet-erkend kind er is sprake van Voogdij
    Gegeven persoon 'Laura'
    * staat onder curatele
    En 'Laura' en 'Ludo' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 19 jaar                                                 |
    En 'Laura' en 'Ludo' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 2 jaar                                            |
    Als 'gezag' wordt gevraagd van 'Ludo'
    Dan heeft 'Ludo' de volgende gezagsrelaties
    * is het gezag over 'Linda' voogdij met derde 'Ludo'

  Scenario: de (ex)partner van overleden ouder heeft gezag over een binnen het huwelijk geboren niet-erkend kind er is sprake van Voogdij
    Gegeven 'Laura' en 'Ludo' zijn met elkaar gehuwd
    Gegeven persoon 'Laura'
    * is overleden
    En de persoon 'Janine' met burgerservicenummer '000000048'
    * is meerderjarig
    En 'Ludo' en 'Janine' zijn met elkaar gehuwd
    Als 'gezag' wordt gevraagd van 'Ludo'
    Dan heeft 'Ludo' de volgende gezagsrelaties
    * is het gezag over 'Linda' voogdij met derde 'Ludo'

  Scenario: de inmiddels met een ander getrouwde (ex)partner van overleden ouder heeft gezag over een binnen het huwelijk geboren niet-erkend kind er is sprake van Voogdij
    Gegeven 'Laura' en 'Ludo' zijn met elkaar gehuwd
    Gegeven persoon 'Laura'
    * is overleden
    En de persoon 'Janine' met burgerservicenummer '000000048'
    En 'Ludo' en 'Janine' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 1 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Ludo'
    Dan heeft 'Ludo' de volgende gezagsrelaties
    * is het gezag over 'Linda' voogdij met derde 'Ludo'
```


## gezag-meerderjarige/meerderjarige-rni.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-meerderjarige/meerderjarige-rni.feature

```gherkin
#language: nl

Functionaliteit: gezag van een meerderjarige die niet in de BRP staat ingeschreven

  Achtergrond:
    Gegeven de persoon 'Mark' met burgerservicenummer '000000012'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Marlies' met burgerservicenummer '000000024'
    * is ingeschreven in de BRP
    * is meerderjarig
    En 'Mark' en 'Marlies' zijn met elkaar gehuwd

  Regel: een persoon die in RNI staat ingeschreven krijgt gezag niet te bepalen geleverd wanneer de leeftijd lager is dan 18 jaar
    # wanneer de persoon meerderjarig is, moet geen 'gezag niet te bepalen' worden geleverd
    # 'gezag niet te bepalen' wordt alleen geleverd wanneer de persoon minderjarig is

  Scenario: minderjarig persoon in RNI
    Gegeven de persoon 'Mees' met burgerservicenummer '000000036'
    * is ingeschreven in de RNI
    * is minderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Marlies' als ouder 1
    * heeft 'Mark' als ouder 2
    Als 'gezag' wordt gevraagd van 'Mees'
    Dan is het gezag over 'Mees' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat minderjarige niet in Nederland woont.'

  Scenario: een meerderjarig persoon in RNI en zonder kinderen
    Gegeven de persoon 'Mees' met burgerservicenummer '000000036'
    * is ingeschreven in de RNI
    * is meerderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Marlies' als ouder 1
    * heeft 'Mark' als ouder 2
    Als 'gezag' wordt gevraagd van 'Mees'
    Dan heeft 'Mees' de volgende gezagsrelaties
    * heeft de persoon geen gezag

  Scenario: meerderjarige persoon in RNI met gezag over kind
    Gegeven de persoon 'Michiel' met burgerservicenummer '000000048'
    * is ingeschreven in de BRP
    * is meerderjarig
    En de persoon 'Marielle' met burgerservicenummer '000000061'
    * is ingeschreven in de RNI
    * is meerderjarig
    En 'Michiel' en 'Marielle' zijn met elkaar gehuwd
    En de persoon 'Maud' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Marielle' als ouder 1
    * heeft 'Michiel' als ouder 2
    Als 'gezag' wordt gevraagd van 'Marielle'
    Dan heeft 'Marielle' de volgende gezagsrelaties
    * is het gezag over 'Maud' gezamenlijk ouderlijk gezag met ouder 'Michiel' en ouder 'Marielle'

  Regel: een persoon die in RNI staat ingeschreven met een onvolledige geboortedatum krijgt gezag niet te bepalen geleverd wanneer de persoon op de eerste dag van de onzekerheidsperiode niet ouder dan 18 jaar is
    # leeftijd wordt berekend op basis van een fixtieve geboortedatum gelijk aan de eerste dag van de onzekerheidsperiode
    # wanneer de persoon meerderjarig is, moet geen 'gezag niet te bepalen' worden geleverd
    # 'gezag niet te bepalen' wordt alleen geleverd wanneer de persoon nog minderjarig is

  Abstract Scenario: persoon in RNI <omschrijving>
    Gegeven de persoon 'Mees' met burgerservicenummer '000000036'
    * is ingeschreven in de RNI
    * heeft de volgende gegevens
      | geboortedatum (03.10) |
      | <geboortedatum>       |
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Marlies' als ouder 1
    * heeft 'Mark' als ouder 2
    Als 'gezag' wordt gevraagd van 'Mees'
    Dan is het gezag over 'Mees' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat minderjarige niet in Nederland woont.'

    Voorbeelden:
      | geboortedatum            | leeftijd      | omschrijving                                                                             |
      | deze maand - 5 jaar      | 4 of 5 jaar   | met alleen maand en jaar van geboortedatum bekend en is de hele maand jonger dan 18 jaar |
      | dit jaar - 5 jaar        | 4 of 5 jaar   | met alleen jaar van geboortedatum bekend en is het hele jaar jonger dan 18 jaar          |
      | volgende maand - 18 jaar | 17 jaar       | met alleen maand en jaar van geboortedatum bekend en wordt volgende maand 18 jaar        |
      | dit jaar - 17 jaar       | 16 of 17 jaar | met alleen jaar van geboortedatum bekend en is of wordt dit jaar 17 jaar                 |

  Abstract Scenario: persoon in RNI <omschrijving>
    Gegeven de persoon 'Mees' met burgerservicenummer '000000036'
    * is ingeschreven in de RNI
    * heeft de volgende gegevens
      | geboortedatum (03.10) |
      | <geboortedatum>       |
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Marlies' als ouder 1
    * heeft 'Mark' als ouder 2
    Als 'gezag' wordt gevraagd van 'Mees'
    Dan heeft 'Mees' de volgende gezagsrelaties
    * heeft de persoon geen gezag

    Voorbeelden:
      | geboortedatum          | leeftijd      | omschrijving                                                                            |
      | deze maand - 35 jaar   | 34 of 35 jaar | met alleen maand en jaar van geboortedatum bekend en is de hele maand ouder dan 18 jaar |
      | dit jaar - 35 jaar     | 34 of 35 jaar | met alleen jaar van geboortedatum bekend en is het hele jaar ouder dan 18 jaar          |
      | deze maand - 18 jaar   | 17 of 18 jaar | met alleen maand en jaar van geboortedatum bekend en is of wordt deze maand 18 jaar     |
      | vorige maand - 18 jaar | 18 jaar       | met alleen maand en jaar van geboortedatum bekend en werd vorige maand 18 jaar          |
      | dit jaar - 18 jaar     | 17 of 18 jaar | met alleen jaar van geboortedatum bekend en is of wordt dit jaar 18 jaar                |
      | dit jaar - 19 jaar     | 18 of 19 jaar | met alleen jaar van geboortedatum bekend en is 18 en is of wordt dit jaar 19 jaar       |


  Regel: een persoon die in RNI staat ingeschreven met een volledig onbekende geboortedatum krijgt geen gezag geleverd
    # wanneer de geboortedatum is gelijk aan 00000000, is de persoon meerderjarig

  Scenario: persoon in RNI en geboortedatum is volledig onbekend
    Gegeven de persoon 'Mees' met burgerservicenummer '000000036'
    * is ingeschreven in de RNI
    * heeft de volgende gegevens
      | geboortedatum (03.10) |
      | 00000000              |
    * is in Nederland geboren
    * is niet geëmigreerd geweest
    * heeft 'Marlies' als ouder 1
    * heeft 'Mark' als ouder 2
    Als 'gezag' wordt gevraagd van 'Mees'
    Dan heeft 'Mees' de volgende gezagsrelaties
    * heeft de persoon geen gezag
```


## gezag-minderjarige/2a.3-erkenning.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/2a.3-erkenning.feature

```gherkin
#language: nl

Functionaliteit: 2a.3 - erkenning
  Precondities voor deze vraag:
  | 1.1 Staat persoon (minderjarige) als ingezetene in de BRP?             | Ja                                                                                 |
  | 1.2 Is persoon a. minderjarig en b. niet overleden?                    | Ja                                                                                 |
  | 1.3 Is minderjarige naar het buitenland geëmigreerd geweest?           | Nee                                                                                |
  | 1.3a Is minderjarige in buitenland geboren?                            | Nee of geadopteerd met NL akte                                                     |
  | 1.4 Uitspraak gezag aanwezig?                                          | Nee of door een recente gebeurtenis het gezag toch (weer) van rechtswege verkregen |
  | 2.1 Hoeveel juridische ouders heeft de minderjarige?                   | 2                                                                                  |
  | 2a.1 Zijn beide ouders nu met elkaar gehuwd of geregistreerd partners? | Nee nooit                                                                          |
  | 2a.2 Is persoon geadopteerd met Nederlandse akte                       | Nee                                                                                |

  Hoe achterhalen of er erkenning is: Aktenummer Ouder1 of Ouder2 bevat op de 3e positie de akteaanduiding B (erkenning bij
  geboorteaangifte), C (erkenning na geboorte), J (erkenning bij notariële akte) of V (gerechtelijke vaststelling ouderschap). Deze kan in de actuele categorie voorkomen maar ook
  in een historische categorie omdat er later nog een ander rechtsfeit geregistreerd kan zijn. De datum van erkenning kan ontleend worden aan
  datum familierechtelijke betrekking van dezelfde categorie als die waarin akteaanduiding B of C geconstateerd is. Kan dus ook in de
  historie voorkomen.

  Aktenummers zoals vastgelecht in de BRP en opgenomen in de lijst erkenningscodes uit de publieke tabel 39.
  Zie: https://publicaties.rvig.nl/Landelijke_tabellen/Landelijke_tabellen_32_t_m_61_excl_tabel_35/Landelijke_Tabellen_32_t_m_61_in_csv_formaat/Tabel_39_Akteaanduiding

  Het bepalen of sprake is geweest van een erkenning ongeboren vrucht kan aan de hand van akteaanduiding A terwijl de ouders op
  moment geboorte niet met elkaar gehuwd zijn of een geregistreerd partnerschap hebben. Ook hierbij kan de akteaanduiding A in de historie
  voorkomen. Vervolgens moet dan wel uitgesloten worden dat ook niet een categorie voorkomt waarin akteaanduiding B, C of J voorkomt,
  want dat zou betekenen dat het kind later erkend is. Ook akteaanduiding Q moet uitgesloten worden want dat zou betekenen dat het kind later
  geadopteerd is. Ook hier geldt actueel en historisch voor wat betreft personen geboren voor 1-1-23 is duidelijk dat de
  erkenning ongeboren vrucht ook voor 1-1-23 geweest moet zijn, voor personen geboren na 1-1-23 is dat tot medio 10-2023 niet aan de BRP te
  herleiden.

  Wat betekend het wanneer een kind (of ongeboren vrucht) is erkend?
  - Indien het kind (of de ongeboren vrucht) is erkend voor 1-1-2023 is er sprake van 1 hoofdig gezag voor de moeder en volgt stap 4a Achterhalen bevoegdheid tot gezag (1 hoofdig gezag)
  - Indien het kind of de ongeboren vrucht is erkend na 1-1-2023 is er sprake van gezamenlijk ouderlijk gezag en volgt stap 4a Achterhalen bevoegdheid tot gezag (gezamenlijk ouderlijk gezag)

  Gebruikte velden:
  - Geboortedatum persoon -> 01.03.10
  - Aktenummer persoon -> 01.81.20
  - Aktenummer persoon historisch -> 51.81.20
  - Aktenummer ouder 1 -> 02.81.20
  - Aktenummer ouder 1 historisch -> 52.81.20
  - Aktenummer ouder 2 -> 03.81.20
  - Aktenummer ouder 2 historisch -> 53.81.20
  - Datum ingang familiebetrekking ouder 1 -> 02.62.10
  - Datum ingang familiebetrekking ouder 2 -> 03.62.10

  Achtergrond:
    Gegeven de persoon 'Lotte' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Dirk' met burgerservicenummer '000000024'
    * is meerderjarig
    En de persoon 'Filip' met burgerservicenummer '000000036'
    * is in Nederland geboren
    * is ingeschreven in de BRP

  Regel: Kind is geboren voor 01-01-2023

  Scenario: Het kind is niet erkend er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' eenhoofdig ouderlijk gezag met ouder 'Lotte'

  # Zie voor uitgebreidere voorbeelden betreft geboorte moeder bepaling feature: geboorte-moeder.feature
  Scenario: Het kind heeft twee ouders met onbekend geslacht is erkend als ongeboren vrucht maar is niet erkend achteraf er is sprake van GezagNietTeBepalen
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | O                           | gisteren - 17 jaar                                 |
    * heeft 'Dirk' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | O                           | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat niet kan worden vastgesteld welke ouder de geboortemoeder is.'

  Scenario: Eén van de ouders heeft het kind erkend met de geboorteaangifte er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij geboorteaangifte
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' eenhoofdig ouderlijk gezag met ouder 'Lotte'

  Scenario: Eén van de ouders heeft het kind erkend na de geboorteaangifte er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning na geboorteaangifte op 30-12-2022
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' eenhoofdig ouderlijk gezag met ouder 'Lotte'

  Scenario: Eén van de ouders heeft het kind erkend na de geboorteaangifte op 01-01-2023 er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning na geboorteaangifte op 01-01-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

  Scenario: Eén van de ouders heeft het kind erkend na de geboorteaangifte na 01-01-2023 er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning na geboorteaangifte op 01-02-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

  Scenario: Eén van de ouders heeft het kind met een notariële akte erkend er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij notariële akte op 30-12-2022
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' eenhoofdig ouderlijk gezag met ouder 'Lotte'

  Scenario: Eén van de ouders heeft het kind met een notariële akte erkend op 01-01-2023 er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij notariële akte op 01-01-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

  Scenario: Eén van de ouders heeft het kind met een notariële akte erkend na 01-01-2023 er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij notariële akte op 26-01-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

  Scenario: Er is een gerechtelijke vaststelling ouderschap door één van de ouders is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met gerechtelijke vaststelling ouderschap op 30-12-2022
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' eenhoofdig ouderlijk gezag met ouder 'Lotte'

  Scenario: Er is een gerechtelijke vaststelling ouderschap door één van de ouders op 01-01-2023 er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij notariële akte op 01-01-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

  Scenario: Er is een gerechtelijke vaststelling ouderschap door één van de ouders na 01-01-2023 er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op 1-12-2022
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij notariële akte op 03-03-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

  Regel: Kind is geboren op 01-01-2023 of na 01-01-2023

  Abstract Scenario: Het kind geboren op <geboorte-datum> is als ongeboren vrucht erkend maar na geboorte niet erkend er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op <geboorte-datum>
    * heeft 'Lotte' als ouder 1
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' eenhoofdig ouderlijk gezag met ouder 'Lotte'

    Voorbeelden:
      | geboorte-datum |
      | 1-1-2023       |
      | 6-4-2023       |

  Abstract Scenario: Het kind geboren op <geboorte-datum> heeft twee ouder en is niet erkend er is sprake van TweehoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op <geboorte-datum>
    * heeft 'Lotte' als ouder 1
    * heeft 'Dirk' als ouder 2
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

    Voorbeelden:
      | geboorte-datum |
      | 1-1-2023       |
      | 6-4-2023       |

  Abstract Scenario: Eén van de ouders heeft het kind geboren op <geboorte-datum> erkend met de geboorteaangifte er is sprake van TweehoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op <geboorte-datum>
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij geboorteaangifte
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

    Voorbeelden:
      | geboorte-datum |
      | 1-1-2023       |
      | 6-4-2023       |

  Abstract Scenario: Eén van de ouders heeft het kind geboren op <geboorte-datum> erkend na de geboorteaangifte er is sprake van TweehoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op <geboorte-datum>
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning na geboorteaangifte op 29-01-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

    Voorbeelden:
      | geboorte-datum |
      | 1-1-2023       |
      | 6-4-2023       |

  Abstract Scenario: Eén van de ouders heeft het kind geboren op <geboorte-datum> met een notariële akte erkend er is sprake van TweehoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op <geboorte-datum>
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met erkenning bij notariële akte op 28-01-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

    Voorbeelden:
      | geboorte-datum |
      | 1-1-2023       |
      | 6-4-2023       |

  Abstract Scenario: Er is een gerechtelijke vaststelling ouderschap door één van de ouders er is sprake van TweehoofdigOuderlijkGezag
    Gegeven persoon 'Filip'
    * is geboren op <geboorte-datum>
    * heeft 'Lotte' als ouder 1
    * is erkend door 'Dirk' als ouder 2 met gerechtelijke vaststelling ouderschap op 01-02-2023
    Als 'gezag' wordt gevraagd van 'Filip'
    Dan is het gezag over 'Filip' gezamenlijk ouderlijk gezag met ouder 'Lotte' en ouder 'Dirk'

    Voorbeelden:
      | geboorte-datum |
      | 1-1-2023       |
      | 6-4-2023       |
```


## gezag-minderjarige/3.1-recente-gebeurtenis-adoptie.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/3.1-recente-gebeurtenis-adoptie.feature

```gherkin
#language: nl

Functionaliteit: 3.1 - is er sprake van een recente gebeurtenis - adoptie
  Precondities voor deze vraag:
  | 1.1 Staat persoon (minderjarige) als ingezetene in de BRP?             | Ja                                                                                 |
  | 1.2 Is persoon a. minderjarig en b. niet overleden?                    | Ja                                                                                 |
  | 1.3 Is minderjarige naar het buitenland geëmigreerd geweest?           | Nee                                                                                |
  | 1.3a Is minderjarige in buitenland geboren?                            | Nee of geadopteerd met NL akte                                                     |
  | 1.4 Uitspraak gezag aanwezig?                                          | Ja                                                                                 |

  Het is mogelijk dat er een uitspraak is gedaan door de rechter, maar door een recentere gebeurtenis het gezag toch weer van rechtswege is verkregen of ingetrokken (ontkenning).
  Dit is (mogelijk) het geval bij de volgende gebeurtenissen: adoptie, hertrouwen of ontkenning ouderschap.

  Adoptie
  Adoptiefouders zijn vaak eerst voogd geweest van de minderjarige. Nadat de adoptie rechtskracht heeft, vervalt de voogdij (1:281 lid 1b BW).
  Informatie over voogdij staat niet vermeld in de BRP. Deze moet worden opgevraagd uit het Gezagsregister.

  Hoe te achterhalen?
  Adoptie: Als de ingangsdatum gezag kleiner is dan de datum ingang familierechtelijke betrekking en de akteaanduiding bevat de waarde Q op de 3e positie
  dan is sprake van een adoptie nadat het gezag is opgenomen. Deze kan in de actuele categorie voorkomen maar ook in een historische categorie omdat er later
  nog een ander rechtsfeit geregistreerd kan zijn.
  De akteaanduiding Q kan overschreven zijn met de waarde T als door de ouders een verzoek is ontvangen om de gegevens van de adoptie te verwijderen/overschrijven.
  In die gevallen is de adoptie niet meer te herkennen op een persoonslijst.

  Gebruikte velden:
  - Indicatie gezag -> 11.32.10
  - Ingangsdatum gezag -> 11.85.10

  Achtergrond:
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    En 'Gerda' en 'Aart' zijn met elkaar gehuwd
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is niet geëmigreerd geweest
    * is in Nederland geboren

  Regel: Als adoptie heeft plaatsgevonden na de gerechtelijke uitspraak over gezag, wordt het gezag van rechtswege bepaald

  Abstract Scenario: Een kind is geadopteerd door beide ouders na een gerechtelijke uitspraak er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | <indicatie gezag>                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aktenummer (81.20) |
      | morgen - 4 jaar                                    | 1AQ0101            |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aktenummer (81.20) |
      | morgen - 4 jaar                                    | 1AQ0101            |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeelden:
      | indicatie gezag |
      | 1               |
      | 2               |
      | 12              |
      | 1D              |
      | 2D              |
      | D               |

  Abstract Scenario: Een kind is geadopteerd door <adoptie ouder> na de gerechtelijke uitspraak er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En heeft '<andere ouder>' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | gisteren - 17 jaar                                 |
    En 'Bert' is geadopteerd door '<adoptie ouder>' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aktenummer (81.20) |
      | morgen - 4 jaar                                    | 1AQ0102            |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeelden:
      | adoptie ouder | andere ouder | andere ouder bsn |
      | Gerda         | Aart         | 000000024        |
      | Aart          | Gerda        | 000000012        |

  Scenario: Een kind is geadopteerd vóór de gerechtelijke uitspraak er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 6 jaar                                    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 6 jaar                                    |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij

  Abstract Scenario: Een kind is geadopteerd vóór de gerechtelijke uitspraak en de gegevens van het kind zijn na de uitspraak gewijzigd <omschrijving> er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 6 jaar                                    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 6 jaar                                    |
    En zijn de volgende gegevens gewijzigd
      | aktenummer (81.20) | ingangsdatum geldigheid (85.10) |
      | <aktenummer>       | morgen - 4 jaar                 |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij

    Voorbeelden:
      | aktenummer | omschrijving                           |
      | 1AQ0100    | onder zelfde adoptie aktenummer        |
      | 1AW0200    | ander soort wijziging (naamswijziging) |

  Regel: Als adoptie gegevens gecorrigeerd zijn worden de vorige adoptiegegevens genegeerd

  Scenario: Voor een kind is de gerechtelijke uitspraak voor adoptie gecorrigeerd er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 4 jaar                                    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 4 jaar                                    |
    En de adoptie van 'Bert' is herroepen voor 'Gerda' als ouder 1
    En de adoptie van 'Bert' is herroepen voor 'Aart' als ouder 2
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij

  Regel: Als de datum van de gerechtelijke uitspraak over gezag onbekend is kan er geen gezag uitspraak worden gedaan

  Scenario: Een kind is geadopteerd en datum ingang de gerechtelijke uitspraak is volledig onbekend er is sprake van GezagNietTeBepalen
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | 00000000                        |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 4 jaar                                    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | morgen - 4 jaar                                    |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat relevante gegevens ontbreken. Het gaat om de volgende gegevens: ingangsdatum geldigheid van gezagsverhouding'

  Regel: Als de datum van de gerechtelijke uitspraak over gezag gedeeltelijk onbekend is, wordt de eerste dag van de maand van de onzekerheidsperiode aangenomen

  Abstract Scenario: gezag wordt van rechtswege bepaald voor minderjarige die is geadopteerd en <omschrijving> er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | <datum uitspraak gezag>         |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | 20210617                                           |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | 20210617                                           |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeelden:
      | datum uitspraak gezag | omschrijving                                                                     |
      | 20190000              | alleen jaar is bekend van datum uitspraak en ligt zeker voor datum adoptie       |
      | 20210000              | alleen jaar is bekend van datum uitspraak en is zelfde jaar als datum adoptie    |
      | 20210500              | jaar en maand is bekend van datum uitspraak en ligt zeker voor datum adoptie     |
      | 20210600              | jaar en maand is bekend van datum uitspraak en is zelfde maand als datum adoptie |

  Abstract Scenario: gezag wordt bepaald uit gerechtelijke uitspraak voor minderjarige die is geadopteerd en <omschrijving> er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | <datum uitspraak gezag>         |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | 20210617                                           |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | 20210617                                           |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij

    Voorbeelden:
      | datum uitspraak gezag | omschrijving                                                               |
      | 20230000              | alleen jaar is bekend van datum uitspraak en ligt zeker na datum adoptie   |
      | 20210700              | jaar en maand is bekend van datum uitspraak en ligt zeker na datum adoptie |

  Regel: Als de datum adoptie volledig onbekend is, wordt gezag bepaald volgens de gerechtelijke uitspraak over gezag

  Abstract Scenario: gezag wordt bepaald uit gerechtelijke uitspraak voor minderjarige die is geadopteerd en datum adoptie is volledig onbekend er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | 20210617                        |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | <datum adoptie door Gerda>                         |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | <datum adoptie door Aart>                          |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij

    Voorbeelden:
      | datum adoptie door Gerda | datum adoptie door Aart |
      | 00000000                 | morgen - 17 jaar        |
      | morgen - 17 jaar         | 00000000                |
      | 00000000                 | 00000000                |

  Regel: Als de datum adoptie gedeeltelijk onbekend is, wordt de eerste dag van de maand van de onzekerheidsperiode aangenomen

  Abstract Scenario: gezag wordt van rechtswege bepaald voor minderjarige die is geadopteerd en <omschrijving> er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | 20210617                        |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | <datum adoptie>                                    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | <datum adoptie>                                    |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeelden:
      | datum adoptie | omschrijving                                                                     |
      | 20230000      | alleen jaar is bekend van datum adoptie en ligt zeker na datum uitspraak gezag   |
      | 20210700      | jaar en maand is bekend van datum adoptie en ligt zeker na datum uitspraak gezag |
      | 20230000      | alleen jaar is bekend van datum adoptie en ligt zeker na datum uitspraak gezag   |
      | 20210700      | jaar en maand is bekend van datum adoptie en ligt zeker na datum uitspraak gezag |

  Abstract Scenario: gezag wordt bepaald uit gerechtelijke uitspraak voor minderjarige die is geadopteerd en <omschrijving> er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | <datum uitspraak gezag>         |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | <datum adoptie>                                    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) |
      | <datum adoptie>                                    |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij

    Voorbeelden:
      | datum adoptie | datum uitspraak gezag | omschrijving                                                                             |
      | 20190000      | 20210617              | alleen jaar is bekend van datum adoptie en ligt zeker voor datum uitspraak gezag         |
      | 20210000      | 20210617              | alleen jaar is bekend van datum adoptie en is zelfde jaar als uitspraak gezag            |
      | 20210000      | 20210101              | alleen jaar is bekend van datum adoptie en uitspraak gezag is eerste dag van dat jaar    |
      | 20210500      | 20210617              | jaar en maand is bekend van datum adoptie en ligt zeker voor datum uitspraak gezag       |
      | 20210600      | 20210617              | jaar en maand is bekend van datum adoptie en is zelfde maand als uitspraak gezag         |
      | 20210600      | 20210601              | jaar en maand is bekend van datum adoptie en uitspraak gezag is eerste dag van die maand |

  Regel: Als datum familierechtelijke betrekking in onderzoek staat is het gezag niet te bepalen

  Abstract Scenario: gezag wordt bepaald wanneer <omschrijving> in onderzoek staat er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) |
      | gisteren - 4 jaar                                  | <aanduiding onderzoek Gerda>    |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) |
      | gisteren - 4 jaar                                  | <aanduiding onderzoek Aart>     |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek Gerda | aanduiding onderzoek Aart | omschrijving                                           |
      | 020000                     |                           | hele categorie ouder 1                                 |
      | 026200                     |                           | hele groep familierechtelijke betrekking van ouder 1   |
      | 026210                     |                           | datum ingang familierechtelijke betrekking van ouder 1 |
      |                            | 030000                    | hele categorie ouder 2                                 |
      |                            | 036200                    | hele groep familierechtelijke betrekking van ouder 2   |
      |                            | 036210                    | datum ingang familierechtelijke betrekking van ouder 2 |

  Scenario: gezag wordt bepaald als het onderzoek op de familierechtelijke betrekking is beëindigd er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) | datum einde onderzoek (83.30) |
      | gisteren - 4 jaar                                  | 026210                          | gisteren                      |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) | datum einde onderzoek (83.30) |
      | gisteren - 4 jaar                                  | 036210                          | gisteren                      |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

  Abstract Scenario: gezag kan worden bepaald wanneer het onderzoek op de familierechtelijke betrekking is beëindigd voor een ouder en niet beëindigd voor de andere ouder er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Bert' is geadopteerd door 'Gerda' als ouder 1 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) | datum einde onderzoek (83.30) |
      | gisteren - 4 jaar                                  | 026210                          | <einde onderzoek Gerda>       |
    En 'Bert' is geadopteerd door 'Aart' als ouder 2 met de volgende gegevens
      | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) | datum einde onderzoek (83.30) |
      | gisteren - 4 jaar                                  | 036210                          | <einde onderzoek Aart>        |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'
    En is het gezag in onderzoek

    Voorbeelden:
      | einde onderzoek Gerda | einde onderzoek Aart |
      | gisteren              |                      |
      |                       | gisteren             |

  Regel: Als indicatie gezag of ingangsdatum gezagsverhouding in onderzoek staan, is het gezag niet te bepalen

  Abstract Scenario: gezag kan worden bepaald wanneer <omschrijving> in onderzoek staat er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) | aanduiding in onderzoek (83.10) |
      | D                                    | gisteren - 5 jaar               | <aanduiding onderzoek>          |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                    |
      | 110000               | hele categorie gezagsverhouding |
      | 113200               | hele groep gezag minderjarige   |
      | 113210               | indicatie gezag minderjarige    |
      | 118500               | hele groep geldigheid           |
      | 118510               | datum ingang geldigheid         |

  Scenario: gezag kan wel worden bepaald als het onderzoek op de gezagsverhouding is beëindigd er is sprake van Voogdij
    Gegeven voor 'Bert' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) | aanduiding in onderzoek (83.10) | datum einde onderzoek (83.30) |
      | D                                    | gisteren - 5 jaar               | 110000                          | gisteren                      |
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan is het gezag over 'Bert' voogdij
```


## gezag-minderjarige/3.1-recente-gebeurtenis-hertrouwen.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/3.1-recente-gebeurtenis-hertrouwen.feature

```gherkin
#language: nl

Functionaliteit: 3.1 - is er sprake van een recente gebeurtenis - hertrouwen
  Precondities voor deze vraag:
  | 1.1 Staat persoon (minderjarige) als ingezetene in de BRP?             | Ja                                                                                 |
  | 1.2 Is persoon a. minderjarig en b. niet overleden?                    | Ja                                                                                 |
  | 1.3 Is minderjarige naar het buitenland geëmigreerd geweest?           | Nee                                                                                |
  | 1.3a Is minderjarige in buitenland geboren?                            | Nee of geadopteerd met NL akte                                                     |
  | 1.4 Uitspraak gezag aanwezig?                                          | Ja                                                                                 |

  Het is mogelijk dat er een uitspraak is gedaan door de rechter, maar door een recentere gebeurtenis het gezag toch weer van rechtswege is verkregen of ingetrokken (ontkenning).
  Dit is (mogelijk) het geval bij de volgende gebeurtenissen: adoptie, hertrouwen of ontkenning ouderschap.

  Hertrouwen
  Indien gewezen echtgenoten met elkaar hertrouwen dan wel een geregistreerd partnerschap aangaan, herleeft van rechtswege het gezamenlijk
  gezag (1:253 lid 1 BW). Dit geldt als het gezag na de scheiding bij één van de ouders lag door beëindiging van het gezag op grond van 1:251a of 1:253n.
  Hierbij moet rekening gehouden worden met de uitzonderingen, de ‘tenzij’ in dit artikel. De uitzonderingen zijn:
  • Het gezag is beëindigd op grond van artikel 1:266 BW -> Let op: Dit is nu niet of lastig te achterhalen!
  • Het gezag wordt inmiddels gezamenlijk uitgeoefend met een ander dan de ouder (1:253t BW)

  Hoe te achterhalen?
  Reparatiehuwelijk: Indicatie gezag gelijk aan ‘1’ of ‘2’ en laatste huwelijksdatum van de ouders is groter dan ingangsdatum van de indicatie gezag.
  Bij een reparatiehuwelijk (twee huwelijk/ geregistreerd partnerschap tussen dezelfde personen) is dit alleen van toepassing als het gezag eerder
  toegewezen was aan één der ouders.

  Opmerkingen
  - openstaande vraag is waarom is het sluiten van een huwelijk geen reden om de indicatie gezag te herzien en een reparatiehuwelijk wel?

  Aanbevelingen
  Een actieve registratie van categorie 11 op basis van de meest voorkomende gebeurtenissen zou een betere oplossing zijn dan het afleiden aan de hand van
  uitzonderingsssituaties zoals nu in vraag 3.1.

  Gebruikte velden:
  - Indicatie gezag -> 11.32.10
  - Ingangsdatum gezag -> 11.85.10
  - Datum ingang familierechtelijke betrekking -> 02.62.10 en 03.62.10
  - Laatste huwelijksdatum -> 05.06.10

  Achtergrond:
    Gegeven de persoon 'Laura' met burgerservicenummer '000000012'
    * is meerderjarig, niet overleden en staat niet onder curatele
    En de persoon 'Lido' met burgerservicenummer '000000024'
    * is meerderjarig, niet overleden en staat niet onder curatele
    En de persoon 'Rik' met burgerservicenummer '000000048'
    * is meerderjarig
    En de persoon 'Janine' met burgerservicenummer '000000061'
    * is meerderjarig
    En de persoon 'Linda' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is niet geëmigreerd geweest
    * is in Nederland geboren
    * heeft 'Laura' als ouder 1
    * heeft 'Lido' als ouder 2

  Regel: Als de ouders met elkaar zijn hertrouwd of opnieuw partnerschap zijn aangegaan na gerechtelijke uitspraak tot gezag voor één van beide ouders, wordt het gezag van rechtswege bepaald

  Abstract Scenario: gezag wordt van rechtswege bepaald voor minderjarige waarbij na gerechtelijke uitspraak tot gezag ouder<indicatie gezag> de ouders zijn hertrouwd er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | <indicatie gezag>                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' gezamenlijk ouderlijk gezag met ouder 'Laura' en ouder 'Lido'

    Voorbeelden:
      | indicatie gezag |
      | 1               |
      | 2               |

  Abstract Scenario: gezag wordt van rechtswege bepaald voor minderjarige waarbij <omschrijving> er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | <datum aangaan 1e huwelijk>                                        |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | <datum ontbinding 1e huwelijk>                               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' gezamenlijk ouderlijk gezag met ouder 'Laura' en ouder 'Lido'

    Voorbeelden:
      | datum aangaan 1e huwelijk | datum ontbinding 1e huwelijk | omschrijving                                                                             |
      | gisteren - 20 jaar        | gisteren - 6 jaar            | ouders zijn getrouwd en gescheiden voor de uitspraak en na de uitspraak hertrouwd        |
      | gisteren - 20 jaar        | gisteren - 4 jaar            | ouders zijn getrouwd voor de uitspraak en gescheiden na de uitspraak en daarna hertrouwd |
      | gisteren - 4 jaar         | gisteren - 3 jaar            | ouders zijn getrouwd en gescheiden na de uitspraak en daarna hertrouwd                   |

  Scenario: geen 'recente gebeurtenis' omdat de ouders na de uitspraak voor het eerst met elkaar zijn getrouwd er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 3 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' eenhoofdig ouderlijk gezag met ouder 'Laura'

  Scenario: geen 'recente gebeurtenis' omdat de ouders na het 'herstelhuwelijk' weer zijn gescheiden er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 2 jaar                                                  | gisteren - 1 jaar                                            |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' gezamenlijk ouderlijk gezag met ouder 'Laura' en ouder 'Lido'

  Scenario: geen 'recente gebeurtenis' omdat de ouders getrouwd zijn met een andere derde persoon (niet de ander ouder) er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Rik' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 4 jaar                                                  |
    En 'Lido' en 'Janine' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 4 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' eenhoofdig ouderlijk gezag met ouder 'Laura'

  Scenario: geen 'recente gebeurtenis' omdat de ouders al voor de uitspraak met elkaar hertrouwd zijn er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 12 jaar                                           |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 6 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' eenhoofdig ouderlijk gezag met ouder 'Laura'

  Scenario: geen 'recente gebeurtenis' omdat de gerechtelijke uitspraak tot gezag een derde is er is sprake van Voogdij
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' voogdij

  Abstract Scenario: : geen 'recente gebeurtenis' omdat de gerechtelijke uitspraak tot gezag <omschrijving uitspraak> is er is sprake van GezamenlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | <indicatie gezag>                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' gezamenlijk gezag met ouder '<ouder>' en een onbekende derde

    Voorbeelden:
      | indicatie gezag | omschrijving uitspraak | ouder |
      | 1D              | ouder 1 en een derde   | Laura |
      | 2D              | ouder 2 en een derde   | Lido  |

  Regel: Onjuist opgenomen (gecorrigeerde) huwelijks- of partnerschapsgegevens worden genegeerd

  Scenario: geen 'recente gebeurtenis' omdat het herstelhuwelijk met een correctie volledig is verwijderd er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    En is het huwelijk van 'Laura' en 'Lido' gecorrigeerd met de volgende gegevens
      | naam                                                                | waarde |
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10)  |        |
      | plaats huwelijkssluiting/aangaan geregistreerd partnerschap (06.20) |        |
      | land huwelijkssluiting/aangaan geregistreerd partnerschap (06.30)   |        |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' eenhoofdig ouderlijk gezag met ouder 'Laura'

  Scenario: geen 'recente gebeurtenis' wanneer het eerste huwelijk met een correctie volledig is verwijderd er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En is het huwelijk van 'Laura' en 'Lido' gecorrigeerd met de volgende gegevens
      | naam                                                                | waarde |
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10)  |        |
      | plaats huwelijkssluiting/aangaan geregistreerd partnerschap (06.20) |        |
      | land huwelijkssluiting/aangaan geregistreerd partnerschap (06.30)   |        |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' eenhoofdig ouderlijk gezag met ouder 'Laura'

  Scenario: geen 'recente gebeurtenis' wanneer de datum huwelijkssluiting van het eerste en enige huwelijk is gecorrigeerd er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 2 jaar                                                  |
    En is het huwelijk van 'Laura' en 'Lido' gecorrigeerd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | vandaag - 2 jaar                                                   |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' eenhoofdig ouderlijk gezag met ouder 'Laura'

  Regel: Als het huwelijk of partnerschap in staat onderzoek, is het gezag wel te bepalen

  Abstract Scenario: Gezag wordt van rechtswege bepaald na reparatiehuwelijk en <omschrijving> staat in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) | aanduiding in onderzoek (83.10) |
      | gisteren - 2 jaar                                                  | <aanduiding onderzoek>          |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' gezamenlijk ouderlijk gezag met ouder 'Laura' en ouder 'Lido'

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                            |
      | 050200               | hele groep naam van partner             |
      | 050240               | geslachtsnaam van partner               |
      | 050300               | hele groep geboorte van partner         |
      | 050620               | plaats aangaan huwelijk of partnerschap |
      | 050670               | land aangaan huwelijk of partnerschap   |

  Abstract Scenario: Gezag wordt van rechtswege bepaald na reparatiehuwelijk en <omschrijving> staat in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Linda' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | gisteren - 5 jaar               |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | gisteren - 20 jaar                                                 |
    En 'Laura' en 'Lido' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | gisteren - 6 jaar                                            |
    En 'Laura' en 'Lido' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) | aanduiding in onderzoek (83.10) |
      | gisteren - 2 jaar                                                  | <aanduiding onderzoek>          |
    Als 'gezag' wordt gevraagd van 'Linda'
    Dan is het gezag over 'Linda' gezamenlijk ouderlijk gezag met ouder 'Laura' en ouder 'Lido'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                                |
      | 050120               | burgerservicenummer partner                 |
      | 050000               | hele categorie partnerschap                 |
      | 050600               | hele groep aangaan huwelijk of partnerschap |
      | 050610               | datum aangaan huwelijk of partnerschap      |
```


## gezag-minderjarige/3.1-recente-gebeurtenis-ontkenning.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/3.1-recente-gebeurtenis-ontkenning.feature

```gherkin
#language: nl

Functionaliteit: 3.1 - is er sprake van een recente gebeurtenis - ontkenning
  Precondities voor deze vraag:
  | 1.1 Staat persoon (minderjarige) als ingezetene in de BRP?             | Ja                                                                                 |
  | 1.2 Is persoon a. minderjarig en b. niet overleden?                    | Ja                                                                                 |
  | 1.3 Is minderjarige naar het buitenland geëmigreerd geweest?           | Nee                                                                                |
  | 1.3a Is minderjarige in buitenland geboren?                            | Nee of geadopteerd met NL akte                                                     |
  | 1.4 Uitspraak gezag aanwezig?                                          | Ja                                                                                 |

  Het is mogelijk dat er een uitspraak is gedaan door de rechter, maar door een recentere gebeurtenis het gezag toch weer van rechtswege is verkregen of ingetrokken (ontkenning).
  Dit is (mogelijk) het geval bij de volgende gebeurtenissen: adoptie, hertrouwen of ontkenning ouderschap.

  Ontkenning ouderschap
  Omvat: ontkenning vaderschap (art. 1:200 en 1:201 BW) of moederschap (art. 1:202a en 1:202b BW) of nietige erkenning (art. 1:204) of vernietiging erkenning (art.
  1:205 en 1:205a BW).
  Het door het huwelijk of geregistreerd partnerschap ontstane ouderschap wordt geacht nimmer gevolg te hebben gehad (art. (1:202b in
  verbinding met) art. 1:202 lid 1 BW). Door de nietigheid/vernietiging van de erkenning wordt de erkenning geacht nimmer gevolg te hebben gehad
  (art. 1:206 lid 1 BW). Na ontekenning is de ouder niet meer juridisch ouder van het kind, terwijl de ouder volgens een eerdere uitspraak wel het gezag had.

  Hoe te achterhalen?
  Ontkenning ouderschap/vernietiging erkenning:
  Indicatie gezag bevat de waarde ‘1’ of ‘12’ en de geslachtsnaam van die ouder komt niet voor of bevat de waarde ‘.’. of de indicatie gezag bevat de waarde ‘2’ of ‘12’
  en de geslachtsnaam van die ouder komt niet voor of bevat de waarde ‘.’.
  Een ontkenning ouderschap en/of een vernietiging van een erkenning hebben altijd terugwerkende kracht en er ontstaat een ‘lege’ oudercategorie,
  herkenbaar aan het ontbreken van de geslachtsnaam. Als de geslachtsnaam wel voorkomt maar de waarde ‘.’ bevat dan is (nog) niet bekend wie die ouder is.

  Gebruikte velden:
  - Ouder -> 02.02.40
  - Geslachtsnaam van de ouder -> 03.02.40
  - Indicatie gezag -> 11.32.10
  - Ingangsdatum gezag -> 11.85.10
  - Datum ingang familierechtelijke betrekking -> 02.62.10 en 03.62.10

  Achtergrond:
    Gegeven de persoon 'Nelly' met burgerservicenummer '000000012'
    * is meerderjarig, niet overleden en staat niet onder curatele
    En de persoon 'Johnnie' met burgerservicenummer '000000024'
    * is meerderjarig, niet overleden en staat niet onder curatele
    En 'Nelly' en 'Johnnie' zijn met elkaar gehuwd
    En de persoon 'Kees' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * is minderjarig
    * is niet geëmigreerd geweest
    * is in Nederland geboren
    * heeft 'Nelly' als ouder 1
    * heeft 'Johnnie' als ouder 2

  Regel: Als vaderschap is ontkend of de erkenning is vernietigd en er was een uitspraak gezag voor die ouder, wordt het gezag van rechtswege bepaald

  @skip-verify
  Abstract Scenario: er is uitspraak gezag voor ouder 1 en ouder 2 en erkenning door ouder <ouder> is ontkend of vernietigd er is sprake van EenhoofdigOuderlijkGezag
    Gegeven voor 'Kees' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 12                                   | morgen - 10 jaar                |
    En zijn van ouder <ouder> de volgende gegevens <soort wijziging>
      | naam                                               | waarde       |
      | burgerservicenummer (01.20)                        |              |
      | geslachtsnaam (02.40)                              | <naam ouder> |
      | geboortedatum (03.10)                              |              |
      | datum ingang familierechtelijke betrekking (62.10) |              |
      | aktenummer (81.20)                                 | 1AF0100      |
    Als 'gezag' wordt gevraagd van 'Kees'
    Dan is het gezag over 'Kees' eenhoofdig ouderlijk gezag met ouder '<ouder naam>'

    Voorbeelden:
      | ouder | naam ouder | soort wijziging | ouder naam |
      | 1     |            | gewijzigd       | Johnnie    |
      | 1     | .          | gewijzigd       | Johnnie    |
      | 1     |            | gecorrigeerd    | Johnnie    |
      | 1     | .          | gecorrigeerd    | Johnnie    |
      | 2     |            | gewijzigd       | Nelly      |
      | 2     | .          | gewijzigd       | Nelly      |
      | 2     |            | gecorrigeerd    | Nelly      |
      | 2     | .          | gecorrigeerd    | Nelly      |

  Abstract Scenario: er is uitspraak gezag voogdij en erkenning door ouder 2 is ontkend of vernietigd er is sprake van Voogdij
    Gegeven voor 'Kees' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | morgen - 10 jaar                |
    En zijn van ouder <ouder> de volgende gegevens <soort wijziging>
      | naam                                               | waarde       |
      | burgerservicenummer (01.20)                        |              |
      | geslachtsnaam (02.40)                              | <naam ouder> |
      | geboortedatum (03.10)                              |              |
      | datum ingang familierechtelijke betrekking (62.10) |              |
      | aktenummer (81.20)                                 | 1AF0100      |
    Als 'gezag' wordt gevraagd van 'Kees'
    Dan is het gezag over 'Kees' voogdij

    Voorbeelden:
      | ouder | naam ouder | soort wijziging |
      | 1     |            | gewijzigd       |
      | 1     | .          | gewijzigd       |
      | 1     |            | gecorrigeerd    |
      | 1     | .          | gecorrigeerd    |
      | 2     |            | gewijzigd       |
      | 2     | .          | gewijzigd       |
      | 2     |            | gecorrigeerd    |
      | 2     | .          | gecorrigeerd    |
```


## gezag-minderjarige/3.2-indicatie-gezag-minderjarige.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/3.2-indicatie-gezag-minderjarige.feature

```gherkin
#language: nl

Functionaliteit: 3.2 - Achterhalen gezag na uitspraak
  Precondities voor deze vraag:
  | 1.1 Staat persoon (minderjarige) als ingezetene in de BRP?             | Ja                                                                                 |
  | 1.2 Is persoon a. minderjarig en b. niet overleden?                    | Ja                                                                                 |
  | 1.3 Is minderjarige naar het buitenland geëmigreerd geweest?           | Nee                                                                                |
  | 1.3a Is minderjarige in buitenland geboren?                            | Nee of geadopteerd met NL akte                                                     |
  | 1.4 Uitspraak gezag aanwezig?                                          | Ja                                                                                 |
  | 3.1 Is er sprake van een recente gebeurtenis?                          | Nee                                                                                 |

  Uitspraak moet hier breed worden gezien. Het betreft alle rechtsfeiten die invloed hebben op het gezag en van de rechtbank (Gezagsregister)
  afkomstig zijn.

  Wat is de indicatie gezag minderjarig?
  Indicatie gezag minderjarige geeft aan of er sprake is van ouderlijk gezag (éénhoofdig of gezamenlijk ouderlijk gezag), gezamenlijk gezag
  van een ouder en een niet ouder of van voogdij (één of twee niet-ouders).
  Indicatie gezag minderjarige wordt alleen gevuld op basis van een verkregen uittreksel uit het Gezagsregister van de rechtbank en is dus altijd
  tot stand gekomen vanuit een reschtsfeit.

  Hoe achterhalen:
  Ouderlijk gezag tweehoofdig: indicatie gezag van de gezagsverhouding bevat de waarde ‘12’.
  Ouderlijk gezag eenhoofdig: indicatie gezag van de gezagsverhouding bevat de waarde ‘1’ of ’2’.
  Gezamenlijk gezag: indicatie gezag van de gezagsverhouding bevat de waarde ‘1D’ of ’2D’.
  Voogdij (één of twee): indicatie gezag van de gezagsverhouding bevat de waarde ‘D’.

  Opmerkingen
  • Er wordt niet (altijd) gecontroleerd of een opgenomen gezagsverhouding is gecorrigeerd, gewijzigd, is ingegaan of is beëindigd.
  -> hiervoor is issue https://github.com/BRP-API/brp-api-gezag/issues/171 aangemaakt

  Aanbevelingen
  • Toevoegen van informatie over voogden in geval er sprake is van voogdij, dit zou worden kunnen opgehaald het Gezagsregister

  Gebruikte velden:
  - Indicatie gezag van de gezagsverhouding -> 11.32.10

  Achtergrond:
    Gegeven de persoon 'Klaartje' met burgerservicenummer '000000012'
    * is meerderjarig, niet overleden en staat niet onder curatele
    En de persoon 'Arjan' met burgerservicenummer '000000024'
    * is meerderjarig, niet overleden en staat niet onder curatele
    En de persoon 'Nathan' met burgerservicenummer '000000036'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Klaartje' als ouder 1
    * heeft 'Arjan' als ouder 2

  Regel: Uitspraak gezag met indicatie dat beide ouders gezag hebben is opgenomen vanuit het Gezagsregister

  Scenario: Beide ouders hebben gezag vanuit indicatie gezag
    Gegeven voor 'Nathan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 12                                   | 20230101                        |
    Als 'gezag' wordt gevraagd van 'Nathan'
    Dan is het gezag over 'Nathan' gezamenlijk ouderlijk gezag met ouder 'Klaartje' en ouder 'Arjan'

  Regel: Uitspraak gezag met indicatie dat één ouder gezag heeft is opgenomen vanuit het Gezagsregister

  Scenario: Alleen de moeder heeft gezag over het kind
    Gegeven voor 'Nathan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | 20230101                        |
    Als 'gezag' wordt gevraagd van 'Nathan'
    Dan is het gezag over 'Nathan' eenhoofdig ouderlijk gezag met ouder 'Klaartje'

  Scenario: Alleen de vader heeft gezag over het kind
    Gegeven voor 'Nathan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 2                                    | 20230101                        |
    Als 'gezag' wordt gevraagd van 'Nathan'
    Dan is het gezag over 'Nathan' eenhoofdig ouderlijk gezag met ouder 'Arjan'

  Regel: Uitspraak gezag met indicatie dat er sprake is van gezamelijk gezag is opgenomen vanuit het Gezagsregister

  Scenario: De moeder heeft samen met een onbekende derde gezamenlijk gezag over het kind resulteert in GezamenlijkGezag
    Gegeven voor 'Nathan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1D                                   | 20230101                        |
    Als 'gezag' wordt gevraagd van 'Nathan'
    Dan is het gezag over 'Nathan' gezamenlijk gezag met ouder 'Klaartje' en een onbekende derde

  Scenario: De moeder heeft samen met een onbekende derde gezamenlijk gezag over het kind resulteert in GezamenlijkGezag
    Gegeven de persoon 'Iefke' met burgerservicenummer '000000061'
    * is meerderjarig
    Gegeven de persoon 'Paul' met burgerservicenummer '000000085'
    * is meerderjarig
    Gegeven 'Iefke' en 'Paul' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | 20230101                                                           |
    Gegeven 'Iefke' en 'Paul' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | 20231230                                                     |
    En de persoon 'Bea' met burgerservicenummer '000000091'
    * is geboren op 4-4-2023
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Iefke' als ouder 1
    Gegeven voor 'Bea' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1D                                   | 20230404                        |
    Als 'gezag' wordt gevraagd van 'Bea'
    Dan is het gezag over 'Bea' gezamenlijk gezag met ouder 'Iefke' en een onbekende derde

  Scenario: De vader heeft samen met een onbekende derde gezamenlijk gezag over het kind resulteert in GezamenlijkGezag
    Gegeven voor 'Nathan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 2D                                   | 20230101                        |
    Als 'gezag' wordt gevraagd van 'Nathan'
    Dan is het gezag over 'Nathan' gezamenlijk gezag met ouder 'Arjan' en een onbekende derde

  Scenario: De vader als niet ouder heeft gezag over het kind resulteerd in Voogdij
    Gegeven de persoon 'Iefke' met burgerservicenummer '000000061'
    * is meerderjarig
    Gegeven de persoon 'Paul' met burgerservicenummer '000000085'
    * is meerderjarig
    Gegeven 'Iefke' en 'Paul' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) |
      | 20230101                                                           |
    Gegeven 'Iefke' en 'Paul' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) |
      | 20231230                                                     |
    En de persoon 'Bea' met burgerservicenummer '000000091'
    * is geboren op 4-4-2023
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Paul' als ouder 2
    Gegeven voor 'Bea' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 2D                                   | 20230404                        |
    Als 'gezag' wordt gevraagd van 'Bea'
    Dan is het gezag over 'Bea' gezamenlijk gezag met ouder 'Paul' en een onbekende derde

  Regel: Uitspraak gezag met indicatie dat er sprake is van voogdij opgenomen vanuit het Gezagsregister

  Scenario: Voor het kind is een voogd benoemd resulteerd in Voogdij
    Gegeven voor 'Nathan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | D                                    | 20230101                        |
    Als 'gezag' wordt gevraagd van 'Nathan'
    Dan is het gezag over 'Nathan' voogdij
```


## gezag-minderjarige/dubbele-persoonslijst.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/dubbele-persoonslijst.feature

```gherkin
# language: nl
Functionaliteit: Leveren gezag wanneer er een persoonslijst wordt gevonden met opschorting reden F (Fout) of W (Wissen)

  Regel: Wanneer de gevraagde persoonslijst opschorting F (Fout) of W (Wissen) heeft, wordt geen gezag geleverd

  Abstract Scenario: Er is een persoonslijst met opschorting <opschorting reden>
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    En 'Gerda' en 'Aart' zijn met elkaar gehuwd
    En de persoon 'Hakim' met burgerservicenummer '000000036'
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000048'
    * is minderjarig
    * is ingeschreven in de BRP
    * is in Nederland geboren
    * heeft 'Hakim' als ouder 1
    En de persoonslijst van 'Bert' is opgeschort met reden '<opschorting reden>'
    Als 'gezag' wordt gevraagd van 'Bert'
    Dan heeft 'Bert' geen gezaghouder

    Voorbeelden:
      | opschorting reden | omschrijving |
      | F                 | Fout         |
      | W                 | Wissen       |

  Regel: Een persoonslijst met opschorting F (Fout) of W (Wissen) wordt genegeerd wanneer er ook een andere persoonslijst is met hetzelfde burgerservicenummer

  Abstract Scenario: Er is een persoonslijst met opschorting <opschorting reden> en een andere persoonslijst met zelfde bsn en zonder opschorting bijhouding
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    En 'Gerda' en 'Aart' zijn met elkaar gehuwd
    En de persoon 'Hakim' met burgerservicenummer '000000036'
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000048'
    * is minderjarig
    * is ingeschreven in de BRP
    * is in Nederland geboren
    * heeft 'Hakim' als ouder 1
    En de persoonslijst van 'Bert' is opgeschort met reden '<opschorting reden>'
    En de persoon 'Ernie' met burgerservicenummer '000000048'
    * is minderjarig
    * is ingeschreven in de BRP
    * is in Nederland geboren
    * heeft 'Gerda' als ouder 1
    * heeft 'Aart' als ouder 2
    Als 'gezag' wordt gevraagd van 'Ernie'
    Dan is het gezag over 'Ernie' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeelden:
      | opschorting reden | omschrijving |
      | F                 | Fout         |
      | W                 | Wissen       |
```


## gezag-minderjarige/geboorte-moeder.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/geboorte-moeder.feature

```gherkin
#language: nl

Functionaliteit: Wie is de geboortemoeder van het kind?

  Er zijn situaties waar voor het kind twee personen als ouder geregistreerd zijn, maar het onbekend is wie de moeder van het kind is.
  Bij gezag bepaling is het belangrijk om te weten wie de moeder is, gezien deze normaal gezien automatisch het gezag over het kind krijgt bij de geboorte.
  Er zijn situaties waarbij dit niet zo, zie daarvoor bijvoorbeeld: 4a.3 ouder overleden of onbevoegd tot gezag.

  Wanneer een kind bij geboorte erkend is (erkenning ongeboren vrucht) is op te merken dat we daar niet kunnen vaststellen wie de erkenning heeft gedaan.
  Bij erkenning na 1-1-2023 geen probleem want dan hebben beide ouders gezag. Bij erkenning voor 1-1-2023 is dit wel een probleem want dan heeft alleen de geboortemoeder automatisch gezag.
  Daarnaast komt de situatie waarbij een kind twee moeders heeft, een geboortemoeder en een meemoeder.

  Om vast te stellen wie de geboortemoeder wordt de geslachtsaanduiding gecontrolleerd.
  Met geslachtsaanduiding is onderscheid te maken tussen man en vrouw.
  Wat betekend in de situaties waarbij de ouders man en vrouw zijn, duidelijk is wie de geboortemoeder is.

  Voor de situatie met een mee-moeder, waarbij dus beide ouders vrouw zijn kan gekeken worden naar de geslachtsnaam van het kind.
  Wanneer de geslachtsnaam van het kind overeenkomt met één van de vrouwen (ouders) is dat de geboortemoeder.

  Bij de situatie dat beide ouders man zijn, is de geboortemoeder niet te achterhalen.

  Aanbeveling
  Er wordt gewerkt aan een vastlegging middels een indicatie wie de geboortemoeder is.

  Achtergrond:
    Gegeven de persoon 'Noah' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Marijn' met burgerservicenummer '000000024'
    * is meerderjarig
    En de persoon 'Vanessa' met burgerservicenummer '000000036'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP

  Regel: een kind geboren voor 01-01-2023

  Scenario: Voor een kind waarvan beide ouders geen geslachtsaanduiding hebben, kan niet worden bepaald wie gezag heeft er is sprake van GezagNietTeBepalen
    Gegeven persoon 'Vanessa'
    * heeft 'Noah' als ouder 1
    * heeft 'Marijn' als ouder 2
    Als 'gezag' wordt gevraagd van 'Vanessa'
    Dan is het gezag over 'Vanessa' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat niet kan worden vastgesteld welke ouder de geboortemoeder is.'

  Scenario: Voor een kind waarvan beide ouders een onbekende geslachtsaanduiding hebben, kan niet worden bepaald wie gezag heeft er is sprake van GezagNietTeBepalen
    Gegeven persoon 'Vanessa'
    * heeft 'Noah' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | O                           | gisteren - 17 jaar                                 |
    * heeft 'Marijn' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | O                           | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Vanessa'
    Dan is het gezag over 'Vanessa' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat niet kan worden vastgesteld welke ouder de geboortemoeder is.'

  Scenario: Voor een kind waarvan een ouder de geslachtsaanduiding vrouw heeft, kan worden bepaald wie gezag heeft er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Noah'
    * is een vrouw
    Gegeven persoon 'Vanessa'
    * heeft 'Noah' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | V                           | gisteren - 17 jaar                                 |
    * heeft 'Marijn' als ouder 2
    Als 'gezag' wordt gevraagd van 'Vanessa'
    Dan is het gezag over 'Vanessa' eenhoofdig ouderlijk gezag met ouder 'Noah'

  Scenario: Voor een kind waarvan de tweede ouder de geslachtsaanduiding vrouw heeft, kan worden bepaald wie gezag heeft er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Marijn'
    * is een vrouw
    Gegeven persoon 'Vanessa'
    * heeft 'Noah' als ouder 1
    * heeft 'Marijn' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | V                           | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Vanessa'
    Dan is het gezag over 'Vanessa' eenhoofdig ouderlijk gezag met ouder 'Marijn'

  Scenario: Voor een kind waarvan een ouder de geslachtsaanduiding vrouw heeft en de andere man, kan worden bepaald wie gezag heeft er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Noah'
    * is een vrouw
    Gegeven persoon 'Marijn'
    * is een vrouw
    Gegeven persoon 'Vanessa'
    * heeft 'Noah' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | V                           | gisteren - 17 jaar                                 |
    * heeft 'Marijn' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | M                           | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Vanessa'
    Dan is het gezag over 'Vanessa' eenhoofdig ouderlijk gezag met ouder 'Noah'

  Scenario: Voor een kind waarvan beide ouders de geslachtsaanduiding vrouw hebben, kan niet worden bepaald wie gezag heeft er is sprake van GezagNietTeBepalen
    Gegeven persoon 'Noah'
    * is een vrouw
    Gegeven persoon 'Marijn'
    * is een vrouw
    Gegeven persoon 'Vanessa'
    * heeft 'Noah' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | V                           | gisteren - 17 jaar                                 |
    * heeft 'Marijn' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | V                           | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Vanessa'
    Dan is het gezag over 'Vanessa' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat niet kan worden vastgesteld welke ouder de geboortemoeder is.'
```


## gezag-minderjarige/gegevens-bij-bevragen-kind-in-onderzoek.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/gegevens-bij-bevragen-kind-in-onderzoek.feature

```gherkin
#language: nl

Functionaliteit: wanneer gegevens van het kind in onderzoek staan wordt een gezag uitspraak geleverd met een toelichting welke gegevens in onderzoek zijn

  Achtergrond:
    Gegeven de persoon 'Jorine' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Bastiaan' met burgerservicenummer '000000024'
    * is meerderjarig
    En de persoon 'Nandy' met burgerservicenummer '000000036'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP

  Abstract Scenario: gezag wordt bepaald met gegeven van persoon: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Nandy'
    * zijn de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) |
      | <aanduiding onderzoek>          |
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2
    En 'Jorine' en 'Bastiaan' zijn met elkaar gehuwd
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving        |
      | 010310               | geboortedatum       |
      | 010410               | geslachtsaanduiding |
      | 010000               | hele categorie      |

  Scenario: gezag wordt bepaald met aktenummer van persoon in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Nandy'
    * zijn de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) |
      | 018120                          |
    * heeft 'Jorine' als ouder 1
    * is geadopteerd door 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

  Scenario: gezag wordt bepaald met historisch aktenummer van persoon in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven persoon 'Nandy'
    * zijn de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) |
      | 518120                          |
    * zijn de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) |
      |                                 |
    * heeft 'Jorine' als ouder 1
    * is geadopteerd door 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

  Abstract Scenario: gezag wordt bepaald met gegeven van huwelijk: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven 'Jorine' en 'Bastiaan' zijn met elkaar gehuwd met de volgende gegevens
      | datum huwelijkssluiting/aangaan geregistreerd partnerschap (06.10) | aanduiding in onderzoek (83.10) |
      | gisteren - 2 jaar                                                  | <aanduiding onderzoek>          |
    Gegeven persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                                |
      | 050120               | burgerservicenummer partner                 |
      | 050000               | hele categorie partnerschap                 |
      | 050600               | hele groep aangaan huwelijk of partnerschap |
      | 050610               | datum aangaan huwelijk of partnerschap      |
      | 050710               | datum ontbinding huwelijk of partnerschap   |

  Abstract Scenario: gezag wordt bepaald met gegeven van huwelijk bij scheiding: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven 'Jorine' en 'Bastiaan' zijn met elkaar gehuwd
    En 'Jorine' en 'Bastiaan' zijn gescheiden met de volgende gegevens
      | datum ontbinding huwelijk/geregistreerd partnerschap (07.10) | aanduiding in onderzoek (83.10) |
      | gisteren - 1 jaar                                            | <aanduiding onderzoek>          |
    Gegeven persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                              |
      | 050740               | reden ontbinding huwelijk of partnerschap |

  Abstract Scenario: gezag wordt bepaald met gegeven van gerechtelijke uitspraak: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    Gegeven voor 'Nandy' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | naam                                 | waarde                 |
      | indicatie gezag minderjarige (32.10) | 12                     |
      | ingangsdatum geldigheid (85.10)      | gisteren - 2 jaar      |
      | aanduiding in onderzoek (83.10)      | <aanduiding onderzoek> |
    En persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                  |
      | 113210               | indicatie gezag minderjarig   |
      | 118510               | ingangsdatum geldigheid gezag |
      | 110000               | hele groep                    |

  Abstract Scenario: gezag wordt bepaald met gegeven van gerechtelijke uitspraak voor de ouder 1: <omschrijving> in onderzoek er is sprake van EenhoofdigOuderlijkGezag
    En persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2
    Gegeven voor 'Jorine' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | naam                               | waarde                 |
      | indicatie curateleregister (33.10) | 1                      |
      | ingangsdatum geldigheid (85.10)    | gisteren - 2 jaar      |
      | aanduiding in onderzoek (83.10)    | <aanduiding onderzoek> |
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' eenhoofdig ouderlijk gezag met ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                |
      | 110000               | hele groep                  |
      | 113310               | indicatie curatele register |

  Abstract Scenario: gezag wordt bepaald met gegeven van gerechtelijke uitspraak voor de ouder 2: <omschrijving> in onderzoek er is sprake van EenhoofdigOuderlijkGezag
    En persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2
    Gegeven voor 'Bastiaan' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | naam                               | waarde                 |
      | indicatie curateleregister (33.10) | 1                      |
      | ingangsdatum geldigheid (85.10)    | gisteren - 2 jaar      |
      | aanduiding in onderzoek (83.10)    | <aanduiding onderzoek> |
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' eenhoofdig ouderlijk gezag met ouder 'Jorine'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                |
      | 110000               | hele groep                  |
      | 113310               | indicatie curatele register |

  Abstract Scenario: gezag wordt bepaald met gegeven van ouder 1: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    En persoon 'Nandy'
    * heeft 'Jorine' als ouder 1 met de volgende gegevens
      | aanduiding in onderzoek (83.10) | datum ingang familierechtelijke betrekking (62.10) |
      | <aanduiding onderzoek>          | gisteren - 2 jaar                                  |
    * heeft 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                               |
      | 020120               | burgerservicenummer                        |
      | 020240               | geslachtsnaam                              |
      | 026210               | datum ingang familierechtelijke betrekking |
      | 020000               | hele groep                                 |

  Abstract Scenario: gezag wordt bepaald met gegeven van ouder 2: <omschrijving> in onderzoek er is sprake van GezamenlijkOuderlijkGezag
    En persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * heeft 'Bastiaan' als ouder 2 met de volgende gegevens
      | aanduiding in onderzoek (83.10) | datum ingang familierechtelijke betrekking (62.10) |
      | <aanduiding onderzoek>          | gisteren - 2 jaar                                  |
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' gezamenlijk ouderlijk gezag met ouder 'Jorine' en ouder 'Bastiaan'
    En is het gezag in onderzoek

    Voorbeelden:
      | aanduiding onderzoek | omschrijving                               |
      | 030120               | burgerservicenummer                        |
      | 030240               | geslachtsnaam                              |
      | 036210               | datum ingang familierechtelijke betrekking |
      | 030000               | hele groep                                 |

  Scenario: gezag wordt bepaald met gegeven geslachtsnaam van ouder 1 in onderzoek, er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Jorine'
    * is een vrouw
    Gegeven persoon 'Bastiaan'
    * is een man
    Gegeven persoon 'Nandy'
    * heeft 'Jorine' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) |
      | V                           | gisteren - 17 jaar                                 | 020410                          |
    * heeft 'Bastiaan' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | M                           | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' eenhoofdig ouderlijk gezag met ouder 'Jorine'
    En is het gezag in onderzoek

  Scenario: gezag wordt bepaald met gegeven geslachtsnaam van ouder 2 in onderzoek, er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Jorine'
    * is een vrouw
    Gegeven persoon 'Bastiaan'
    * is een man
    Gegeven persoon 'Nandy'
    * heeft 'Jorine' als ouder 1 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) |
      | V                           | gisteren - 17 jaar                                 |
    * heeft 'Bastiaan' als ouder 2 met de volgende gegevens
      | geslachtsaanduiding (04.10) | datum ingang familierechtelijke betrekking (62.10) | aanduiding in onderzoek (83.10) |
      | M                           | gisteren - 17 jaar                                 | 030410                          |
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' eenhoofdig ouderlijk gezag met ouder 'Jorine'
    En is het gezag in onderzoek

  Scenario: gezag wordt bepaald met historich aktenummer van ouder 1 in onderzoek er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Nandy'
    * is erkend door 'Jorine' als ouder 1 met erkenning bij geboorteaangifte
    * zijn van ouder 1 de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) | datum ingang familierechtelijke betrekking (62.10) |
      | 528120                          | gisteren - 17 jaar                                 |
    * zijn van ouder 1 de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) | datum ingang familierechtelijke betrekking (62.10) |
      |                                 | gisteren - 17 jaar                                 |
    * heeft 'Bastiaan' als ouder 2
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' eenhoofdig ouderlijk gezag met ouder 'Bastiaan'
    En is het gezag in onderzoek

  Scenario: gezag wordt bepaald met historich aktenummer van ouder 2 in onderzoek er is sprake van EenhoofdigOuderlijkGezag
    Gegeven persoon 'Nandy'
    * heeft 'Jorine' als ouder 1
    * is erkend door 'Bastiaan' als ouder 2 met erkenning bij geboorteaangifte
    * zijn van ouder 2 de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) | datum ingang familierechtelijke betrekking (62.10) |
      | 538120                          | gisteren - 17 jaar                                 |
    * zijn van ouder 2 de volgende gegevens gewijzigd
      | aanduiding in onderzoek (83.10) | datum ingang familierechtelijke betrekking (62.10) |
      |                                 | gisteren - 17 jaar                                 |
    Als 'gezag' wordt gevraagd van 'Nandy'
    Dan is het gezag over 'Nandy' eenhoofdig ouderlijk gezag met ouder 'Jorine'
    En is het gezag in onderzoek
```


## gezag-minderjarige/gezag-uitspreken-over-meerderjarig-verklaarde-minderjarigen.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/gezag-minderjarige/gezag-uitspreken-over-meerderjarig-verklaarde-minderjarigen.feature

```gherkin
#language: nl

Functionaliteit: Gezag uitspreken over meerderjarig verklaarde minderjarigen

  Scenario: De moeder is minderjarig en meerderjarig verklaard door middel van een gerechtelijke uitspraak.
    Gegeven de persoon 'Lieke' met burgerservicenummer '000000012'
    * is minderjarig
    En de persoon 'Ronald' met burgerservicenummer '000000024'
    * is minderjarig
    * is in Nederland geboren
    * is ingeschreven in de BRP
    * heeft 'Lieke' als ouder 1
    En voor 'Ronald' is een gerechtelijke uitspraak over het gezag gedaan met de volgende gegevens
      | indicatie gezag minderjarige (32.10) | ingangsdatum geldigheid (85.10) |
      | 1                                    | 20250101                        |
    Als 'gezag' wordt gevraagd van 'Ronald'
    Dan is het gezag over 'Ronald' tijdelijk geen gezag met de toelichting 'Tijdelijk geen gezag omdat de ouder minderjarig is.'
```


## immigrant.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/immigrant.feature

```gherkin
# language: nl
Functionaliteit: Gezag bepalen voor personen die in het buitenland verbleven hebben
  Wanneer een minderjarige een tijd een gewone verblijfplaats in het buitenland heeft gehad, kan het gezag onder de toepassing van buitenlands recht wijzigen.
  In sommige situaties is het daardoor niet te bepalen wat het gezag is.

  We hanteren hierbij de volgende principes:
  - de gewone verblijfplaats van de minderjarige bepaalt met welk toepasselijk recht het gezag bepaald wordt. Het land waar de ouders verblijven is niet relevant
  - eens gegeven, altijd gegeven: iemand kan niet van rechtswege het gezag verliezen door vestiging van de minderjarige in een ander land (HKV96)
     - gezag verkregen in Nederland kan je niet verliezen door te emigreren naar een ander land
     - gezag verkregen in een ander land kan je niet verliezen door te immigreren naar Nederland
  - een gerechtelijke uitspraak over gezag blijft geldig na vestiging in een ander land
  - een adoptie blijft geldig na vestiging in een ander land

  Bij het bepalen van gezag wordt gekeken naar waar de persoon de "gewone" verblijfplaats heeft. Bij tijdelijk verblijf in het buitenland, bijvoorbeeld voor vakantie of een stage is de gewone verblijfplaats nog in Nederland.
  In de API beschouwen we de gemeente van inschrijving van een persoon bepalend voor de gewone verblijfplaats. Is de persoon ingeschreven in een Nederlandse gemeente, dan heeft de persoon een Nederlands adres als gewone verblijfplaats.
  

  Nog niet uitgewerkt in deze versie:
  - Verkrijgen van Gezamenlijk ouderlijk gezag bij ongehuwde ouders na verblijf van minderjarige in specifieke landen (België, Spanje, Polen, ...)
  - Bepalen dat er sprake is van buitenlandse adoptie wanneer deze niet in Nederland is erkend (wanneer de buitenlandse akte nog niet is omgezet naar een Nederlandse akte bij Landelijke taken)

  Achtergrond:
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    * is een vrouw
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    * is een man
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is minderjarig
    En de persoon 'Zoe' met burgerservicenummer '000000048'
    * is meerderjarig
    En de persoon 'Giovanni' zonder burgerservicenummer
    * is meerderjarig
    * is een man

  @to-do @skip-verify
  Regel: Het gezag kan (nog) niet worden bepaald voor een minderjarige die een gewone verblijfplaats in het buitenland heeft gehad, met twee ouders en waarbij volgens de gegevens in de BRP van rechtswege eenhoofdig ouderlijk gezag zou worden bepaald
    Het gezag is niet te bepalen omdat:
    - We weten (nog) niet of beide ouders in het buitenland gezamenlijk ouderlijk gezag hebben gekregen. In sommige landen (België, Spanje, ...) krijgt de vader ook gezag wanneer ouders niet gehuwd zijn. De lijst met landen waar dit het geval is, is nog niet bekend.
    - We weten niet of er sprake is van buitenlandse adoptie waardoor beide (adoptie) ouders gezag krijgen. De regels hiervoor zijn nog niet uitgewerkt.

    Voorbeeld: minderjarige is geboren in het buitenland en in het buitenland geadopteerd door ongehuwde ouders en de buitenlandse adoptieakte is (nog) niet omgezet naar een Nederlandse akte
      # Wordt nog niet door de API herkend als adoptie, later oppakken als dit grote groep blijkt te zijn
      Gegeven persoon 'Bert'
      * is geboren op 14-10-2019
      * is geboren in Duitsland
      En 'Bert' is in het buitenland geadopteerd door 'Gerda' en 'Aart' op 28-11-2019 met document 'ad akte 6029'
      En is op 29-11-2019 geïmmigreerd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige in het buitenland heeft verbleven en onbekend is of de andere ouder dan de geboortemoeder daar gezag heeft gekregen.'

    Voorbeeld: ouders van minderjarige waren nooit met elkaar gehuwd en minderjarige is erkend voor 1-1-2023 en geïmmigreerd na 1-1-2023
      Gegeven persoon 'Bert'
      * is geboren op 14-10-2019
      * heeft 'Gerda' als ouder
      En 'Bert' is erkend door 'Aart' op 30-11-2019
      * is geboren in Duitsland
      * is op 6-1-2023 geïmmigreerd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige in het buitenland heeft verbleven en onbekend is of de andere ouder dan de geboortemoeder daar gezag heeft gekregen.'

    Voorbeeld: ouders van minderjarige waren nooit met elkaar gehuwd en minderjarige is erkend voor 1-1-2023 en is na 1-1-2023 geremigreerd naar Nederland
      Gegeven persoon 'Bert'
      * is geboren op 14-10-2019
      * heeft 'Gerda' als ouder
      En 'Bert' is erkend door 'Aart' op 30-11-2019
      En 'Bert' is 5 jaar geleden geëmigreerd naar <land>
      En is op 6-11-2024 geïmmigreerd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige in het buitenland heeft verbleven en onbekend is of de andere ouder dan de geboortemoeder daar gezag heeft gekregen.'

      Voorbeelden:
        | land      | omschrijving land                                                                          |
        | Duitsland | een land waar volgens het recht van dat land geen gezamenlijk gezag ontstaat bij erkenning |
        | Spanje    | een waar door erkenning wel gezamenlijk gezag ontstaat                                     |

  @to-do @skip-verify
  Regel: Een gerechtelijke uitspraak over het gezag voor een minderjarige blijft geldig wanneer de minderjarige een gewone verblijfplaats in het buitenland heeft gehad

    Voorbeeld: minderjarige is geïmmigreerd en daarna is er in een gerechtelijke uitspraak gezag toegewezen
      Gegeven persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      * is geboren in Duitsland
      En is op 29-11-2022 geïmmigreerd
      En op 27-03-2024 is in een gerechtelijke uitspraak het gezag toegewezen aan <toegewezen aan>
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' <gezag uitspraak>

      Voorbeelden:
        | toegewezen aan             | gezag uitspraak                                               |
        | 'Aart'                     | eenhoofdig ouderlijk gezag met ouder 'Aart'                   |
        | 'Gerda'                    | eenhoofdig ouderlijk gezag met ouder 'Gerda'                  |
        | beide ouders               | gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart' |
        | een voogdijinstelling      | voogdij                                                       |
        | ouder 'Aart' en een derde  | gezamenlijk gezag met ouder 'Aart' en een onbekende derde     |
        | ouder 'Gerda' en een derde | gezamenlijk gezag met ouder 'Gerda' en een onbekende derde    |

    Voorbeeld: Er is een gerechtelijke uitspraak gezag toegewezen, daarna is de minderjarige geëmigreerd en vervolgens weer geïmmigreerd
      Gegeven persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      En 2 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan <toegewezen aan>
      En 'Bert' is 1 jaar geleden geëmigreerd naar België
      En 'Bert' is vorige maand geïmmigreerd naar Nederland
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' <gezag uitspraak>

      Voorbeelden:
        | toegewezen aan             | gezag uitspraak                                               |
        | 'Aart'                     | eenhoofdig ouderlijk gezag met ouder 'Aart'                   |
        | 'Gerda'                    | eenhoofdig ouderlijk gezag met ouder 'Gerda'                  |
        | beide ouders               | gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart' |
        | een voogdijinstelling      | voogdij                                                       |
        | ouder 'Aart' en een derde  | gezamenlijk gezag met ouder 'Aart' en een onbekende derde     |
        | ouder 'Gerda' en een derde | gezamenlijk gezag met ouder 'Gerda' en een onbekende derde    |

  Regel: Het gezag kan worden bepaald voor een minderjarige die een gewone verblijfplaats in het buitenland heeft gehad en gezamenlijk ouderlijk gezag heeft
    @nieuw
    Voorbeeld: minderjarige is in het buitenland geboren en heeft twee ouders die met elkaar gehuwd zijn
      Gegeven 'Gerda' en 'Aart' zijn met elkaar gehuwd
      En persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      * is geboren in Duitsland
      * is op 30-11-2022 geïmmigreerd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    @to-do @skip-verify
    Voorbeeld: minderjarige is geboren in het buitenland en in Nederland geadopteerd
      Gegeven persoon 'Bert'
      * is geboren op 14-10-2019
      * is geboren in Duitsland
      En is op 29-11-2019 geïmmigreerd
      En 'Bert' is op 30-11-2019 geadopteerd door 'Gerda' en 'Aart'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    @nieuw
    Voorbeeld: minderjarige heeft zijn gewone verblijfplaats in het buitenland gehad en heeft twee ouders die met elkaar gehuwd zijn
      Gegeven 'Gerda' en 'Aart' zijn met elkaar gehuwd
      En persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      * is geboren in Nederland
      En 'Bert' is 10 jaar geleden geëmigreerd naar Duitsland
      En is op 30-11-2022 geïmmigreerd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

  @to-do @skip-verify
  Regel: Het gezag kan worden bepaald voor een minderjarige die een gewone verblijfplaats in het buitenland heeft gehad en gezamenlijk gezag heeft
    Nederland erkent ook huwelijk van homoparen in het buitenland. Een buitenlands huwelijk heeft dus voor het bepalen van gezag dezelfde status als een huwelijk in Nederland (1:253sa BW).

    Voorbeeld: minderjarige is in het buitenland geboren en heeft één ouder die ten tijde van de geboorte van minderjarige gehuwd was
      Gegeven 'Gerda' en 'Zoe' zijn 6 jaar geleden gehuwd
      En persoon 'Bert'
      * heeft 'Gerda' als ouder
      * is geboren in Duitsland
      * is 5 jaar geleden geboren
      * is 3 jaar geleden geïmmigreerd naar Nederland
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Zoe'

  @to-do @skip-verify
  Regel: Het gezag kan worden bepaald voor een minderjarige die een gewone verblijfplaats in het buitenland heeft gehad en één ouder heeft

    Voorbeeld: minderjarige is in het buitenland geboren en heeft één ouder waarbij geen huwelijk bekend is
      Gegeven persoon 'Bert'
      * is geboren in Duitsland
      * heeft 'Gerda' als ouder
      En 'Bert' is 10 jaar geleden geïmmigreerd naar Nederland
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Regel: het gezag kan worden bepaald voor een minderjarige waarvan een of beide gezaghebbenden niet staan ingeschreven in de BRP
    In dat geval weten we niet met zekerheid of er iets is veranderd in de situatie van deze ouder(s). Bijvoorbeeld of een ouder uit de ouderlijke macht is ontzet of de ouder is overleden.
    Het gezag wordt in dat geval bepaald op basis van de gegevens van de ouders zoals die bekend zijn. Daarbij wordt dan een toelichting geleverd waarin wordt aangegeven dat de persoon gewijzigd gezag kan laten opnemen in het gezagsregister.
    De situatie dat beide ouders niet in de BRP staan heeft altijd tot gevolg dat er voogdij wordt uitgesproken.

    Voorbeeld: minderjarige is in Nederland geboren en een van de ouders is niet ingeschreven in de BRP
      Gegeven persoon 'Bert'
      * is 1 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' en 'Giovanni' als ouders
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Giovanni'

    @to-do @skip-verify
    Voorbeeld: minderjarige is in Nederland geboren en een van de ouders is niet ingeschreven in de BRP
      Gegeven persoon 'Bert'
      * is 1 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' en 'Giovanni' als ouders
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Giovanni' met de toelichting 'gezag is bepaald op basis van onvolledige gegevens van Giovanni. Feiten die bepalend zijn voor het gezag van Giovanni kunnen betrokkenen in het gezagsregister dan wel bij je woongemeente laten inschrijven, zodat zij worden meegenomen in de gezagsbepaling van minderjarige.'

    Voorbeeld: minderjarige is in Nederland geboren en een van de ouders is niet ingeschreven in de BRP
      Gegeven persoon 'Bert'
      * is 10 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' en 'Giovanni' als ouders
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    Voorbeeld: minderjarige is in Nederland geboren en een van de ouders is niet ingeschreven in de BRP en de ouders zijn met elkaar gehuwd
      Gegeven persoon 'Bert'
      * is 10 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' en 'Giovanni' als ouders
      En 'Gerda' en 'Giovanni' zijn met elkaar gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Giovanni'

    @to-do @skip-verify
    Voorbeeld: minderjarige is in Nederland geboren en een van de ouders is niet ingeschreven in de BRP en de ouders zijn met elkaar gehuwd
      Gegeven persoon 'Bert'
      * is 10 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' en 'Giovanni' als ouders
      En 'Gerda' en 'Giovanni' zijn met elkaar gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Giovanni' met de toelichting 'gezag is bepaald op basis van onvolledige gegevens van Giovanni. Feiten die bepalend zijn voor het gezag van Giovanni kunnen betrokkenen in het gezagsregister dan wel bij je woongemeente laten inschrijven, zodat zij worden meegenomen in de gezagsbepaling van minderjarige.'

    Voorbeeld: minderjarige is in Nederland geboren en de ouder was op het moment van geboorte gehuwd en partner is niet ingeschreven in de BRP
      Gegeven de persoon 'Ariana' zonder burgerservicenummer
      * is meerderjarig
      * is een vrouw
      En 'Gerda' en 'Ariana' zijn 12 jaar geleden gehuwd
      En persoon 'Bert'
      * is 10 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' als ouder
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Ariana'

    @to-do @skip-verify
    Voorbeeld: minderjarige is in Nederland geboren en de ouder was op het moment van geboorte gehuwd en partner is niet ingeschreven in de BRP
      Gegeven de persoon 'Ariana' zonder burgerservicenummer
      * is meerderjarig
      * is een vrouw
      En 'Gerda' en 'Ariana' zijn 12 jaar geleden gehuwd
      En persoon 'Bert'
      * is 10 jaar geleden geboren
      * is ingeschreven in een Nederlandse gemeente
      * heeft 'Gerda' als ouder
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Ariana' met de toelichting 'gezag is bepaald op basis van onvolledige gegevens van Ariana Schmidt. Feiten die bepalend zijn voor het gezag van Ariana Schmidt kunnen in het gezagsregister worden opgenomen, zodat zij worden meegenomen in de gezagsbepaling van minderjarige.'
```


## niet-ingezetene.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/niet-ingezetene.feature

```gherkin
# language: nl
Functionaliteit: Gezag bepalen voor personen die in het buitenland verblijven

  @to-do @skip-verify
  Regel: Het gezag kan niet worden bepaald voor een minderjarige die een gewone verblijfplaats in het buitenland heeft
    Dit geldt voor:
    - een minderjarige die nooit een gewone verblijfplaats in Nederland heeft gehad
    - een minderjarige die geëmigreerd is, omdat we niet weten wat er in het buitenland gebeurd is
    
    Voor niet-ingezeten personen worden gegevens over gerelateerden (ouders) en over gezagsuitspraken niet bijgehouden. 
    Buitenlandse uitspraken over ouders en het gezag die in Nederland in het gezagsregister worden ingeschreven, worden niet in de Registratie Niet Ingezetenen (RNI) geregistreerd. 
    Het is daarmee niet mogelijk om over alle informatie te beschikken die nodig is om het gezag te bepalen. 

    Bij het bepalen van gezag wordt gekeken naar waar de persoon de "gewone" verblijfplaats heeft. Een persoon die als niet-ingezetene staat ingeschreven, maar een tijdelijke verblijfplaats in Nederland heeft, heeft op dat moment nog steeds de gewone verblijfplaats in het buitenland.
    In de API beschouwen we de gemeente van inschrijving van een persoon bepalend voor de gewone verblijfplaats. Is de persoon ingeschreven in een Nederlandse gemeente, dan heeft de persoon een Nederlands adres als gewone verblijfplaats.

    Achtergrond:
      Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
      * is meerderjarig
      En de persoon 'Aart' met burgerservicenummer '000000024'
      * is meerderjarig
      En de persoon 'Bert' met burgerservicenummer '000000036'
      * is minderjarig
      En de persoon 'Zoe' met burgerservicenummer '000000048'
      * is meerderjarig

    Voorbeeld: minderjarige staat ingeschreven als niet-ingezetene en heeft nooit een gewone verblijfplaats in Nederland gehad
      Gegeven persoon 'Bert'
      * is ingeschreven als niet-ingezetene met een verblijfplaats in België
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige niet Nederland als gewone verblijfplaats heeft.'

    Voorbeeld: minderjarige is nooit ingezetene van Nederland geweest en heeft een tijdelijke verblijfplaats in Nederland
      Gegeven persoon 'Bert'
      * is ingeschreven als niet-ingezetene met een verblijfplaats in België
      * is ingeschreven met een tijdelijke verblijfplaats in Nederland
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige niet Nederland als gewone verblijfplaats heeft.'

    Voorbeeld: minderjarige is geëmigreerd naar het buitenland en heeft twee ouders die op het moment van emigratie met elkaar gehuwd waren
      Gegeven 'Gerda' en 'Aart' zijn met elkaar gehuwd
      En persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      * is geboren in Nederland
      En 'Bert' is 1 jaar geleden geëmigreerd naar Duitsland
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige niet Nederland als gewone verblijfplaats heeft.'

    Voorbeeld: Er is in een gerechtelijke uitspraak gezag toegewezen en daarna is de minderjarige geëmigreerd
      Gegeven persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      En 2 jaar geleden is in een gerechtelijke uitspraak het gezag toegewezen aan <toegewezen aan>
      En 'Bert' is 1 jaar geleden geëmigreerd naar België
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige niet Nederland als gewone verblijfplaats heeft.'

      Voorbeelden:
        | toegewezen aan             | gezag uitspraak in Nederland                                  |
        | 'Gerda'                    | eenhoofdig ouderlijk gezag met ouder 'Gerda'                  |
        | 'Aart'                     | eenhoofdig ouderlijk gezag met ouder 'Aart'                   |
        | beide ouders               | gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart' |
        | een voogdijinstelling      | voogdij                                                       |
        | ouder 'Gerda' en een derde | gezamenlijk gezag met ouder 'Gerda' en een onbekende derde    |
        | ouder 'Aart' en een derde  | gezamenlijk gezag met ouder 'Aart' en een onbekende derde     |

  @to-do @skip-verify
  Regel: Gezag als er sprake is van opschorting bijhouding ministerieel besluit

    Voorbeeld: Bijhouding is opgeschort voor minderjarig kind van NAVO militair
      Gegeven 'Gerda' en 'Aart' zijn met elkaar gehuwd
      En persoon 'Bert'
      * heeft 'Aart' en 'Gerda' als ouders
      * is geboren in Nederland
      En 'Bert' is 1 jaar geleden geëmigreerd met onbekende bestemming
      En 1 jaar geleden is geconstateerd dat 'Aart' behoort tot de categorie NAVO-militair
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'gezag is niet te bepalen omdat minderjarige niet Nederland als gewone verblijfplaats heeft.'
```


## twee-ouders-geen-relatie.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/twee-ouders-geen-relatie.feature

```gherkin
# language: nl
Functionaliteit: Twee ouders geen relatie
  Gezag bepalen voor een minderjarige met twee juridische ouders die na de geboorte van het kind niet gehuwd zijn of waren en geen partnerschap hebben of hadden.

  Achtergrond:
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    * is een vrouw
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    * is een man
    En de persoon 'Ariana' met burgerservicenummer '000000048'
    * is meerderjarig
    * is een vrouw
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is minderjarig
    * is ingeschreven in de BRP

  Regel: Als de minderjarige is geadopteerd door één of beide ouders dan hebben de ouders samen gezamenlijk ouderlijk gezag

    Voorbeeld: Minderjarige is geadopteerd door beide ouders
      Gegeven 'Bert' is geadopteerd door 'Gerda' en 'Aart'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Minderjarige is geadopteerd door de stiefouder
      Gegeven persoon 'Bert'
      * heeft 'Gerda' als ouder
      En 'Bert' is geadopteerd door 'Aart'
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

  Regel: Als de minderjarige is erkend na 1 januari 2023 dan hebben de ouders samen gezamenlijk ouderlijk gezag

    Voorbeeld: Minderjarige is als ongeboren vrucht erkend na 1 januari 2023
      Gegeven 'Bert' is gisteren geboren
      * heeft 'Aart' en 'Gerda' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Minderjarige is erkend na 1 januari 2023
      Gegeven 'Bert' is geboren op 29-12-2022
      * heeft 'Gerda' als ouder vanaf de geboortedatum
      En 'Bert' is erkend door 'Aart' op 3-1-2023
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

  Regel: Als de ouders na de geboorte van minderjarige niet met elkaar gehuwd zijn (geweest) en geen partnerschap hebben (gehad) en de minderjarige is erkend voor 1 januari 2023 dan heeft de geboortemoeder eenhoofdig ouderlijk gezag

    Voorbeeld: Ouders zijn nooit met elkaar gehuwd geweest en minderjarige is erkend voor 1 januari 2023
      Gegeven 'Bert' is geboren op 29-11-2022
      * heeft 'Gerda' als ouder vanaf de geboortedatum
      En 'Bert' is erkend door 'Aart' op 30-12-2022
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    Voorbeeld: Minderjarige is als ongeboren vrucht erkend voor 1 januari 2023
      Gegeven 'Bert' is geboren op 30-11-2022
      * heeft 'Aart' en 'Gerda' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    @to-do @skip-verify
    Voorbeeld: Ouders waren met elkaar gehuwd en zijn voor geboorte van de minderjarige gescheiden
      Gegeven 'Gerda' en 'Aart' zijn gehuwd op 1-6-2015
      En 'Gerda' en 'Aart' zijn op 1-7-2020 gescheiden
      En persoon 'Bert'
      * is geboren op 30-11-2022
      * heeft 'Aart' en 'Gerda' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

    Voorbeeld: Minderjarige is geboren voor 1 januari 2023 en is als ongeboren vrucht erkend door andere ouder
      Gegeven 'Bert' is geboren op 30-11-2022
      * heeft 'Ariana' en 'Gerda' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' niet te bepalen met de toelichting 'Gezag kan niet worden bepaald omdat niet kan worden vastgesteld welke ouder de geboortemoeder is.'

    Voorbeeld: Minderjarige is geboren voor 1 januari 2023 in een huwelijk van twee vrouwen en is als ongeboren vrucht erkend door de bekende donor
      Gegeven 'Gerda' en 'Ariana' zijn gehuwd op 1-6-2019
      En 'Bert' is geboren op 30-11-2022
      * heeft 'Aart' en 'Gerda' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' eenhoofdig ouderlijk gezag met ouder 'Gerda'

  Regel: Als minderjarige vóór de geboorte is erkend na 1 januari 2023, dan hebben de moeder en de erkenner gezamenlijk ouderlijk gezag
    ⁠Als de bekende donor vóór de geboorte erkent, dan heeft de bekende donor met de geboortemoeder gezamenlijk het gezag. De echtgenote (de meemoeder) heeft dan niks: is geen ouder en heeft geen gezag. (de tenzij van 1:253sa BW)

    Voorbeeld: Minderjarige is na 1 januari 2023 vóór de geboorte erkend door bekende donor en moeder is gehuwd met een vrouw
      Gegeven 'Gerda' en 'Ariana' zijn 2 jaar geleden gehuwd
      En 'Bert' is 1 jaar geleden geboren
      * heeft 'Gerda' en 'Aart' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Minderjarige is na 1 januari 2023 vóór de geboorte erkend door de vrouwlijke partner van de moeder (meemoeder)
      Gegeven 'Gerda' en 'Ariana' zijn 2 jaar geleden gehuwd
      En 'Bert' is 1 jaar geleden geboren
      * heeft 'Gerda' en 'Ariana' als ouders vanaf de geboortedatum
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Ariana'

  @to-do @skip-verify
  Regel: Als minderjarige na de geboorte is erkend en na 1 januari 2023 door een bekende donor, dan hebben de moeder en de partner van de moeder gezamenlijk gezag
    Vindt er vóór de geboorte géén erkenning plaats, dan heeft het kind vanaf de geboorte alleen een geboortemoeder en hebben beide moeders (geboortemoeder en haar partner) gezamenlijk het gezag (1:253sa BW). 
    De partner of de bekende donor kan daarna erkennen. Het gezag blijft bij de meemoeder en de moeder.

    De dag van erkenning maakt hier niet uit, kan ook de geboortedag zijn.

    Voorbeeld: Minderjarige is na 1 januari 2023 en bij geboorteaangifte erkend door de bekende donor en moeder is gehuwd met een vrouw
      Gegeven 'Gerda' en 'Ariana' zijn 2 jaar geleden gehuwd
      En 'Bert' is 1 jaar geleden geboren
      * heeft 'Gerda' als ouder vanaf de geboortedatum
      En 'Bert' is erkend door 'Aart' bij geboorteaangifte
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en ouder 'Ariana'

    Voorbeeld: Minderjarige is na 1 januari 2023 en na geboorte erkend door bekende donor en moeder is gehuwd met een vrouw
      Gegeven 'Gerda' en 'Ariana' zijn gehuwd op 28-9-2022
      En persoon 'Bert'
      * is geboren op 4-1-2023
      * heeft 'Gerda' als ouder vanaf de geboortedatum
      En 'Bert' is erkend door 'Aart' na geboorteaangifte op 3-2-2023
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk gezag met ouder 'Gerda' en derde 'Ariana'

  Regel: Als minderjarige na de geboorte en na 1 januari 2023 is erkend door de partner van de moeder, dan hebben de moeder en de partner van de moeder gezamenlijk ouderlijk gezag

    Voorbeeld: Minderjarige is na 1 januari 2023 en na de geboorte erkend door de vrouwelijke partner van de moeder (meemoeder)
      Gegeven 'Gerda' en 'Ariana' zijn gehuwd op 28-9-2022
      En persoon 'Bert'
      * is geboren op 4-1-2023
      * heeft 'Gerda' als ouder vanaf de geboortedatum
      En 'Bert' is erkend door 'Ariana' na geboorteaangifte op 3-2-2023
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Ariana'
```


## twee-ouders-met-relatie.feature

Bron: https://github.com/BRP-API/brp-api-gezag/blob/1d736060ff14bb912c5e970ef6de4f07db2c1597/features/specs/twee-ouders-met-relatie.feature

```gherkin
# language: nl
Functionaliteit: Twee ouders met relatie
  Gezag bepalen voor een minderjarige met twee juridische ouders die na de geboorte van het kind gehuwd zijn of waren of partnerschap hebben of hadden

  Voor de situatie dat de ouders na de geboorte van minderjarige niet met elkaar gehuwd zijn (geweest) 
  en geen partnerschap hebben (gehad), wordt het gezag bepaald volgens de [Twee ouders geen relatie functionaliteit](twee-ouders-geen-relatie.feature).

  Achtergrond:
    Gegeven de persoon 'Gerda' met burgerservicenummer '000000012'
    * is meerderjarig
    En de persoon 'Aart' met burgerservicenummer '000000024'
    * is meerderjarig
    En de persoon 'Bert' met burgerservicenummer '000000036'
    * is ingeschreven in de BRP
    * heeft 'Aart' en 'Gerda' als ouders

  Regel: Als de ouders na de geboorte van minderjarige een periode met elkaar gehuwd zijn (geweest) of partnerschap hebben (gehad), dan hebben de ouders gezamenlijk ouderlijk gezag

    Voorbeeld: Beide ouders zijn gehuwd voor geboorte van het kind en zijn dat nog steeds
      Gegeven 'Bert' is 7 jaar geleden geboren
      En 'Gerda' en 'Aart' zijn 8 jaar geleden gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Beide ouders zijn gehuwd na geboorte van het kind en zijn dat nog steeds
      Gegeven 'Bert' is 7 jaar geleden geboren
      En 'Gerda' en 'Aart' zijn 5 jaar geleden gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Beide ouders waren gehuwd voor geboorte van het kind en zijn na geboorte gescheiden
      Gegeven 'Bert' is 7 jaar geleden geboren
      En 'Gerda' en 'Aart' zijn 8 jaar geleden gehuwd
      En 'Gerda' en 'Aart' zijn 2 jaar geleden gescheiden
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Beide ouders waren gehuwd en zijn gescheiden voor geboorte van het kind en zijn na geboorte opnieuw gehuwd
      Gegeven 'Bert' is 5 jaar geleden geboren
      En 'Gerda' en 'Aart' zijn 8 jaar geleden gehuwd
      En 'Gerda' en 'Aart' zijn 6 jaar geleden gescheiden
      En 'Gerda' en 'Aart' zijn 2 jaar geleden gehuwd
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'

    Voorbeeld: Beide ouders waren gehuwd na geboorte van het kind en zijn na geboorte gescheiden
      Gegeven 'Bert' is 7 jaar geleden geboren
      En 'Gerda' en 'Aart' zijn 5 jaar geleden gehuwd
      En 'Gerda' en 'Aart' zijn 2 jaar geleden gescheiden
      Als 'gezag' wordt gevraagd van 'Bert'
      Dan is het gezag over 'Bert' gezamenlijk ouderlijk gezag met ouder 'Gerda' en ouder 'Aart'
```
