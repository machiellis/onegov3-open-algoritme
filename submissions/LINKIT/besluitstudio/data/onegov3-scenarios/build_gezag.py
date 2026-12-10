import json
from datetime import date
from burgercontext import SCHEMA, koppel_ontvangers

# ---------------- BRP-gegevens (fictief, testnummers) ----------------
brp = {
 "minderjarige": {"naam":"Noor Jansen","bsn":"000000036","geboortedatum":"2019-08-14","ingeschreven_in_brp":True,"woonadres":"bij moeder, Lindenhout",
   "ouder1":{"bsn":"000000012","ouder_vanaf":"2019-08-14","soort":"geboortemoeder"},
   "ouder2":{"bsn":"000000024","ouder_vanaf":"2019-08-14","soort":"erkenning als ongeboren vrucht","datum_erkenning":"2019-03-11"},
   "indicatie_gezag_minderjarige":None, "adoptie":None, "verblijf_buitenland":None},
 "moeder": {"naam":"Lotte Jansen","bsn":"000000012","meerderjarig":True,"huwelijken_partnerschappen":[], "curatele":False},
 "vader":  {"naam":"Ruben Pietersen","bsn":"000000024","meerderjarig":True,"huwelijken_partnerschappen":[], "curatele":False},
}

# ---------------- Regels uit brp-api-gezag (vereenvoudigd, alleen het pad van deze casus) ----------------
SPEC = "BRP-API/brp-api-gezag, features/specs"
def bepaal_gezag(b):
    m = b["minderjarige"]; trail = []
    def stap(vraag, antwoord, bron, regel=None):
        trail.append({"vraag":vraag,"antwoord":antwoord,"gegeven_uit_brp":bron, **({"regel":regel} if regel else {})})
    stap("Is de minderjarige ingeschreven in de BRP en woont die in Nederland?", "ja", "verblijfplaats minderjarige")
    stap("Heeft de minderjarige twee juridische ouders?", "ja", "categorie ouder1 en ouder2")
    stap("Staat er een gezagsaantekening (gerechtelijke uitspraak of gezagsregister) bij de minderjarige?", "nee" if not m["indicatie_gezag_minderjarige"] else "ja", "indicatie gezag minderjarige", f"{SPEC}/gerechtelijke-uitspraak.feature")
    stap("Is de minderjarige geadopteerd?", "nee", "gegevens ouders (adoptie)", f"{SPEC}/twee-ouders-geen-relatie.feature")
    gehuwd = b["moeder"]["huwelijken_partnerschappen"] or b["vader"]["huwelijken_partnerschappen"]
    stap("Zijn of waren de ouders met elkaar gehuwd of hadden ze een geregistreerd partnerschap?", "nee", "huwelijk/partnerschap van beide ouders", f"{SPEC}/twee-ouders-met-relatie.feature (niet van toepassing)")
    erk = date.fromisoformat(m["ouder2"]["datum_erkenning"])
    voor = erk < date(2023,1,1)
    stap("Is de minderjarige erkend vóór 1 januari 2023?", f"ja, erkend op {erk.strftime('%d-%m-%Y')} (als ongeboren vrucht)", "ouder2: datum ingang familierechtelijke betrekking en soort (erkenning)",
         "Regel: Als de ouders na de geboorte van minderjarige niet met elkaar gehuwd zijn (geweest) en geen partnerschap hebben (gehad) en de minderjarige is erkend voor 1 januari 2023 dan heeft de geboortemoeder eenhoofdig ouderlijk gezag")
    assert voor and not gehuwd and not m["indicatie_gezag_minderjarige"]
    uitkomst = {"type":"EenhoofdigOuderlijkGezag","minderjarige":{"burgerservicenummer":m["bsn"]},"ouder":{"burgerservicenummer":b["moeder"]["bsn"]}}
    return uitkomst, trail
uitkomst, trail = bepaal_gezag(brp)

api_request = {"type":"RaadpleegMetBurgerservicenummer","burgerservicenummer":["000000036"],"gemeenteVanInschrijving":"(SIM)"}
api_response = {"personen":[{"burgerservicenummer":"000000036","gezag":[uitkomst]}]}

# ---------------- Communicatie ----------------
balie_notitie = """Notitie baliemedewerker Burgerzaken (7 april 2026, 10:42)
Aanvraag paspoort voor Noor Jansen (6 jaar), aangevraagd door vader Ruben Pietersen. Noor is aanwezig.
Gezag opgevraagd via BRP API Gezag: eenhoofdig ouderlijk gezag bij moeder Lotte Jansen.
De vader heeft geen verklaring van toestemming van de moeder bij zich. Hij gaf aan zelf gezag te hebben, omdat hij Noor heeft erkend.
Uitgelegd dat voor de aanvraag een verklaring van toestemming van de gezaghouder nodig is. Formulier meegegeven. De aanvraag is aangehouden; de vader kan de verklaring binnen 2 weken nasturen.
"""

hersteltermijn_brief = """Aanvullen van uw aanvraag

Aan: de heer R. Pietersen
Datum: 7 april 2026
Kenmerk: RD-SIM-2026-0877
Onderwerp: aanvraag paspoort voor Noor Jansen

Geachte heer Pietersen,

U heeft vandaag een paspoort aangevraagd voor Noor. Voor een kind jonger dan 18 jaar is toestemming nodig van iedereen die het gezag over het kind heeft.

Wij hebben in de Basisregistratie Personen (BRP) gekeken wie het gezag over Noor heeft. Daaruit blijkt dat alleen mevrouw L. Jansen het gezag heeft.

Wat vragen wij van u?
Stuur ons uiterlijk 21 april 2026 een ingevulde verklaring van toestemming van mevrouw Jansen, met een kopie van haar identiteitsbewijs. Het formulier heeft u meegekregen.

Wat gebeurt er als wij de verklaring niet ontvangen?
Dan kunnen wij uw aanvraag niet behandelen.

Met vriendelijke groet,
namens de burgemeester van Lindenhout,
team Burgerzaken
"""

reactie_moeder = """E-mail van mevrouw L. Jansen aan team Burgerzaken (15 april 2026)
Ruben vroeg mij het toestemmingsformulier te tekenen. Dat doe ik op dit moment niet. Ik wil eerst met hem afspreken waar ze naartoe gaan, hoe lang en wanneer Noor terug is. Daar zijn we nog niet uit.
"""

besluit_brief = """Besluit op uw aanvraag voor een paspoort

Aan: de heer R. Pietersen
Datum: 28 april 2026
Kenmerk: RD-SIM-2026-0877
Onderwerp: aanvraag paspoort voor Noor Jansen

Geachte heer Pietersen,

Op 7 april 2026 heeft u een paspoort aangevraagd voor Noor. Wij behandelen uw aanvraag niet verder. Hieronder leest u waarom.

Wat is er nodig om een paspoort voor een kind aan te vragen?
Voor een kind jonger dan 18 jaar is toestemming nodig van iedereen die het gezag over het kind heeft. Dat staat in artikel 34 van de Paspoortwet.

Wie heeft het gezag over Noor?
Wij hebben dat opgevraagd in de BRP. De BRP leidt het gezag af uit de gegevens die zijn vastgelegd. Voor Noor zijn dat deze gegevens:
- Noor is geboren op 14 augustus 2019.
- U heeft Noor erkend op 11 maart 2019, voor haar geboorte.
- U en mevrouw Jansen zijn niet met elkaar getrouwd geweest en hebben geen geregistreerd partnerschap gehad.
- Er staat geen aantekening van gezamenlijk gezag in het gezagsregister en er is geen uitspraak van de rechter over het gezag.

Daarvoor geldt deze regel: als een kind voor 1 januari 2023 is erkend en de ouders niet getrouwd waren of geen geregistreerd partnerschap hadden, heeft alleen de moeder het gezag. Daarom heeft alleen mevrouw Jansen het gezag over Noor. Haar toestemming is nodig.

Wat is er gebeurd?
Op 7 april hebben wij u gevraagd om binnen 2 weken een verklaring van toestemming van mevrouw Jansen te sturen. Die hebben wij niet ontvangen. Mevrouw Jansen heeft ons laten weten dat zij op dit moment geen toestemming geeft.

Onze beslissing
Uw aanvraag is niet compleet. Daarom behandelen wij haar niet verder (artikel 4:5 Algemene wet bestuursrecht).

Wat kunt u doen?
- Wilt u met mevrouw Jansen samen het gezag over Noor hebben? Als jullie het daarover eens zijn, kunnen jullie dat samen laten vastleggen in het gezagsregister. Dat regelt u bij de rechtbank.
- Is mevrouw Jansen het daar niet mee eens? Dan kunt u de rechter vragen om u samen het gezag te geven.
- Geeft mevrouw Jansen later wel toestemming? Dan kunt u een nieuwe aanvraag doen.
- Denkt u dat een gegeven over u of Noor in de BRP niet klopt? Dan kunt u bij ons vragen om dat gegeven te verbeteren.

Bent u het niet eens met dit besluit?
Dan kunt u binnen 6 weken na de datum van deze brief bezwaar maken bij de burgemeester.

Met vriendelijke groet,
namens de burgemeester van Lindenhout,
team Burgerzaken
"""

bezwaarschrift = """Bezwaarschrift
Van: R. Pietersen
Aan: de burgemeester van Lindenhout
Datum: 12 mei 2026
Betreft: besluit van 28 april 2026, kenmerk RD-SIM-2026-0877

Geachte burgemeester,

Ik maak bezwaar tegen uw besluit om mijn aanvraag voor een paspoort voor mijn dochter Noor niet te behandelen.

1. Ik heb Noor al voor haar geboorte erkend. Ik ben haar vader en sta zo ook in de BRP. Dan heb ik toch ook gezag?
2. Noor is elk tweede weekend en de helft van de vakanties bij mij. Ik betaal alimentatie. Ik zorg net zo goed voor haar als haar moeder.
3. Volgens mij klopt er iets niet in de BRP. Lotte en ik dachten altijd dat we samen het gezag hadden.
4. Ik heb voor juli een vakantie naar Spanje geboekt met Noor. Zonder paspoort gaat die niet door. Dat is niet eerlijk tegenover Noor.

Ik vraag u alsnog een paspoort te verstrekken.

Met vriendelijke groet,
Ruben Pietersen
"""

ontvangst_bezwaar = """Ontvangstbevestiging bezwaar

Geachte heer Pietersen,

Wij hebben uw bezwaarschrift van 12 mei 2026 ontvangen.
Kenmerk: BZW-SIM-2026-0201

Wat gebeurt er nu?
U wordt uitgenodigd voor een gesprek (hoorzitting). Daar kunt u uw bezwaar toelichten. Omdat het gaat over het gezag over Noor, nodigen wij ook mevrouw Jansen uit. Zij heeft het gezag over Noor en heeft daarom belang bij deze zaak.
Wij beslissen binnen 6 weken na het einde van de bezwaartermijn. Die termijn kunnen wij met 6 weken verlengen.

Met vriendelijke groet,
Gemeente Lindenhout, team Juridische Zaken
"""

reactie_moeder_bezwaar = """Schriftelijke reactie van mevrouw L. Jansen (3 juni 2026)
Ik kom niet naar de hoorzitting. Ik wil niet dat dit tussen Ruben en mij in staat. Ik wist zelf ook niet dat Ruben geen gezag had. Ik weiger de toestemming niet voor altijd, maar ik wil eerst duidelijke afspraken over de reis. Ik sta ervoor open om samen het gezag te laten vastleggen.
"""

verslag_hoorzitting = """Verslag hoorzitting (9 juni 2026)
Aanwezig: de heer R. Pietersen; namens de burgemeester: mevrouw D. Smit (juridisch medewerker) en de heer K. Bos (team Burgerzaken). Mevrouw Jansen heeft schriftelijk gereageerd.

De heer Pietersen: hij was ervan overtuigd dat hij gezag had, omdat hij Noor heeft erkend en in de BRP als vader staat. Hij vindt het onbegrijpelijk dat een computer bepaalt of hij voor zijn kind mag zorgen. De vakantie begint op 18 juli.
De heer Bos: de BRP API Gezag leidt het gezag af uit de vastgelegde gegevens. Wij hebben die gegevens nagelopen: erkenning op 11-03-2019, geen huwelijk of partnerschap, geen gezagsaantekening. Voor kinderen die vóór 1 januari 2023 zijn erkend, krijgt de vader niet vanzelf gezag. Dat is pas zo sinds een wetswijziging per 1 januari 2023.
Mevrouw Smit: de burgemeester heeft geen ruimte om zonder toestemming van de gezaghouder een paspoort te verstrekken. Een vader zonder gezag kan ook niet zelf de rechter om vervangende toestemming vragen.
De heer Pietersen vraagt hoe hij het gezag kan regelen. Uitgelegd: samen met mevrouw Jansen een aantekening laten maken in het gezagsregister; mevrouw Jansen heeft laten weten daarvoor open te staan.
"""

beslissing_brief = """Beslissing op uw bezwaar

Aan: de heer R. Pietersen
Datum: 23 juni 2026
Kenmerk: BZW-SIM-2026-0201
Onderwerp: paspoort voor Noor Jansen

Geachte heer Pietersen,

U heeft bezwaar gemaakt tegen ons besluit om uw aanvraag voor een paspoort voor Noor niet te behandelen. U vroeg ons alsnog een paspoort te verstrekken. Dat kunnen wij niet doen. Uw bezwaar is ongegrond. Hieronder leggen wij uit waarom, en wat u wel kunt doen.

Uw punten

1. U heeft Noor erkend, dus u denkt dat u gezag heeft
Door de erkenning bent u de juridische vader van Noor. Maar vader zijn en gezag hebben zijn twee verschillende dingen. Gezag betekent dat u beslissingen over Noor mag nemen, zoals over een paspoort.
Sinds 1 januari 2023 krijgen ongetrouwde ouders bij een erkenning automatisch samen het gezag. Noor is erkend in 2019. Voor kinderen die toen erkend zijn, geldt de oude regel: alleen de moeder heeft dan het gezag, tenzij de ouders het gezamenlijk gezag hebben laten vastleggen.

2. U zorgt net zo goed voor Noor
Dat nemen wij van u aan. De zorg voor Noor, de omgangsregeling en de alimentatie zijn belangrijk, maar zij bepalen niet wie het gezag heeft. Dat hangt alleen af van de wet en van wat is vastgelegd.

3. U denkt dat er iets niet klopt in de BRP
Wij hebben de gegevens gecontroleerd. In de BRP staat:
- uw erkenning van Noor op 11 maart 2019;
- dat u en mevrouw Jansen niet getrouwd zijn geweest en geen geregistreerd partnerschap hebben gehad;
- geen aantekening van gezamenlijk gezag in het gezagsregister.
Deze gegevens kloppen met wat u en mevrouw Jansen ons hebben verteld. Ook mevrouw Jansen wist niet dat u geen gezag had. Dat komt vaker voor. De uitkomst is dus juist volgens de regels.

4. De vakantie in juli
Wij begrijpen dat dit vervelend is voor u en voor Noor. De burgemeester mag alleen een paspoort voor een kind verstrekken als iedereen met gezag toestemming geeft. Wij hebben daarin geen ruimte om anders te beslissen.

Wat kunt u nu doen?
- Mevrouw Jansen heeft laten weten dat zij openstaat voor samen gezag. U kunt samen bij de rechtbank vragen om gezamenlijk gezag te laten vastleggen in het gezagsregister. Daarna is ook uw toestemming nodig voor beslissingen zoals een paspoort.
- Geeft mevrouw Jansen toestemming voor het paspoort, bijvoorbeeld als jullie afspraken over de reis hebben gemaakt? Dan kunt u meteen een nieuwe aanvraag doen.
- Komen jullie er samen niet uit? Dan kunt u de rechter vragen om u samen het gezag te geven.

Onze beslissing
Uw bezwaar is ongegrond. Ons besluit van 28 april 2026 blijft staan.

Bent u het niet eens met deze beslissing?
Dan kunt u binnen 6 weken na de datum van deze brief beroep instellen bij de rechtbank.

Met vriendelijke groet,
de burgemeester van Lindenhout

Een kopie van deze brief gaat naar mevrouw L. Jansen.
"""

scenario = {
 "scenario_id":"GZG-LHT-2026-001",
 "titel":"Paspoort voor een kind: vader blijkt geen gezag te hebben",
 "domein":"Reisdocumenten (Paspoortwet), met de gezagsbepaling uit de BRP API Gezag",
 "legenda":{"SIM":"Personen, gemeente, data en documenten zijn fictief. BSN's zijn testnummers. De gezagsregel komt uit de openbare specificaties van RvIG; de wettelijke kaders zijn echt."},
 "zorgvuldigheid":"Gezag raakt aan gevoelige gezinssituaties. Deze casus is bewust gekozen zonder conflict over de zorg voor het kind: de ouders zijn uit elkaar, maar werken samen; het verschil zit in kennis van de regels.",
 "betrokkenen":{
   "bestuursorgaan":"Burgemeester van Lindenhout (fictief), uitvoering door team Burgerzaken",
   "aanvrager":{"naam":"Ruben Pietersen","bsn":"000000024","relatie":"vader door erkenning, geen gezag"},
   "gezaghouder":{"naam":"Lotte Jansen","bsn":"000000012","relatie":"moeder, eenhoofdig ouderlijk gezag"},
   "minderjarige":{"naam":"Noor Jansen","bsn":"000000036","leeftijd_bij_aanvraag":6,"woont_bij":"moeder; omgang bij vader elk tweede weekend en de helft van de vakanties"}},
 "wettelijk_kader":[
   "Paspoortwet art. 34 lid 1 (verklaring van toestemming van iedere gezaghouder)",
   "Paspoortwet art. 34 lid 2 (vervangende toestemming rechter bij weigering door een van de gezaghouders); art. 34 lid 3 (minderjarige vanaf 12 jaar kan dit zelf vragen)",
   "BW boek 1: gezag bij erkenning vóór en na 1-1-2023; aantekening gezamenlijk gezag in het gezagsregister; verzoek aan de rechter om gezamenlijk gezag",
   "Awb art. 4:5 (aanvraag buiten behandeling), 3:46, 3:47, 7:12 (motivering), 7:2 (horen), 7:10 (beslistermijn bezwaar), 6:7 (termijnen)"],
 "algoritme":{
   "naam":"De informatievraag Gezag in de BRP API Personen",
   "eigenaar":"Rijksdienst voor Identiteitsgegevens (RvIG)",
   "registratie":"Algoritmeregister, LARS 61781447 (laatst gewijzigd 21 oktober 2024)",
   "broncode_en_regels":"github.com/BRP-API/brp-api-gezag (EUPL 1.2); regels als Gherkin in features/specs",
   "type":"regelgebaseerd, niet zelflerend",
   "rol_in_besluit":"Het algoritme neemt geen besluit. Het levert de informatie wie het gezag heeft. De burgemeester gebruikt die om te bepalen wiens toestemming nodig is voor het paspoort.",
   "menselijke_tussenkomst":"Baliemedewerker ziet de uitkomst; in bezwaar zijn de onderliggende BRP-gegevens nagelopen",
   "gebruikte_gegevens":["geboortedatum minderjarige","ouders en datum ingang familierechtelijke betrekking","soort ouderschap (geboorte, erkenning, adoptie)","huwelijk en geregistreerd partnerschap van de ouders","indicatie gezag minderjarige (gezagsregister, rechterlijke uitspraak)","curatele, overlijden, verblijf in het buitenland"],
   "toegepaste_regel":{"bestand":"features/specs/twee-ouders-geen-relatie.feature",
      "regel":"Als de ouders na de geboorte van minderjarige niet met elkaar gehuwd zijn (geweest) en geen partnerschap hebben (gehad) en de minderjarige is erkend voor 1 januari 2023 dan heeft de geboortemoeder eenhoofdig ouderlijk gezag",
      "voorbeeld_in_spec":"Minderjarige is als ongeboren vrucht erkend voor 1 januari 2023"},
   "ontbrekend_in_registratie":[
     "Registratie is sinds oktober 2024 niet bijgewerkt (volgens de challenge brief)",
     "Registratie noemt niet welke besluiten de uitkomst gebruiken, zoals de aanvraag van een reisdocument",
     "Geen standaardtekst voor de burger die uitlegt dat ouderschap en gezag verschillen, en welke route er is om gezag te regelen"]},
 "fase_1_aanvraag_en_besluit":{
   "aanvraag":{"datum":"2026-04-07","kanaal":"balie Burgerzaken","document":"paspoort","aanvrager":"vader","minderjarige_aanwezig":True,"verklaring_van_toestemming":"niet bijgevoegd","reden_aanvraag":"vakantie naar Spanje in juli"},
   "brp_gegevens":brp,
   "gezagsbepaling":{"api_request":api_request,"api_response":api_response,"afleiding":trail},
   "ambtenaar_input":{
     "besluittype":"aanvraag reisdocument minderjarige buiten behandeling gesteld",
     "wettelijke_grondslag":["Paspoortwet art. 34 lid 1","Awb art. 4:5"],
     "uitkomst":"aanvraag niet in behandeling genomen",
     "rol_algoritme":"BRP API Gezag geeft eenhoofdig ouderlijk gezag bij de moeder; daaruit volgt wiens toestemming nodig is",
     "kernoverwegingen":[
       "Toestemming van iedere gezaghouder is nodig",
       "Alleen de moeder heeft gezag: erkenning vóór 1-1-2023, ouders niet gehuwd, geen gezagsaantekening",
       "Hersteltermijn van 2 weken geboden; geen verklaring ontvangen; moeder geeft op dit moment geen toestemming",
       "Wijs de vader op de routes om gezag te regelen"]},
   "proces_audit_trail":[
     {"stap":1,"datum":"2026-04-07","actie":"Aanvraag aan de balie","resultaat":"geen verklaring van toestemming"},
     {"stap":2,"datum":"2026-04-07","actie":"Gezag opgevraagd via BRP API Gezag","resultaat":api_response},
     {"stap":3,"datum":"2026-04-07","actie":"Hersteltermijn geboden","resultaat":"verklaring nasturen tot en met 21-04-2026"},
     {"stap":4,"datum":"2026-04-15","actie":"Reactie moeder ontvangen","resultaat":"op dit moment geen toestemming"},
     {"stap":5,"datum":"2026-04-28","actie":"Besluit","resultaat":"aanvraag buiten behandeling"}],
   "uitkomst":{"besluit":"aanvraag buiten behandeling","datum":"2026-04-28"},
   "communicatie":[
     {"document":"Notitie baliemedewerker","tekst":balie_notitie,"intern":True},
     {"document":"Verzoek aanvullen aanvraag","tekst":hersteltermijn_brief},
     {"document":"E-mail moeder over toestemming","tekst":reactie_moeder},
     {"document":"Besluit op aanvraag","tekst":besluit_brief}]},
 "fase_2_bezwaar":{
   "datum":"2026-05-12","indiener":"R. Pietersen","gevraagd":"alsnog een paspoort verstrekken",
   "gronden":[
     {"nr":1,"grond":"erkenning vóór de geboorte, dus gezag"},
     {"nr":2,"grond":"zorgt mee (omgang, alimentatie)"},
     {"nr":3,"grond":"BRP-gegevens kloppen volgens hem niet"},
     {"nr":4,"grond":"geboekte vakantie in juli"}],
   "communicatie":[
     {"document":"Bezwaarschrift","tekst":bezwaarschrift},
     {"document":"Ontvangstbevestiging bezwaar","tekst":ontvangst_bezwaar},
     {"document":"Schriftelijke reactie moeder","tekst":reactie_moeder_bezwaar}]},
 "fase_3_beslissing_op_bezwaar":{
   "ambtenaar_input":{
     "besluittype":"beslissing op bezwaar",
     "wettelijke_grondslag":["Awb art. 7:11 en 7:12","Paspoortwet art. 34"],
     "uitkomst":"ongegrond; besluit blijft staan",
     "hoorzitting":"gehouden op 2026-06-09; moeder schriftelijk gereageerd",
     "kernoverwegingen":[
       "Grond 1: ouderschap is niet hetzelfde als gezag; erkenning in 2019 gaf geen gezag",
       "Grond 2: zorg, omgang en alimentatie bepalen het gezag niet",
       "Grond 3: BRP-gegevens nagelopen en juist; geen gezagsaantekening",
       "Grond 4: geen ruimte om zonder toestemming van de gezaghouder te verstrekken",
       "Wijs op de routes: gezagsregister (moeder staat ervoor open), nieuwe aanvraag met toestemming, of verzoek aan de rechter"],
     "signaal_naar_algoritme_eigenaar":[
       "Uitkomst 'EenhoofdigOuderlijkGezag' bevat geen toelichting waarom de andere ouder geen gezag heeft; voeg die toe als regel 'erkend vóór 1-1-2023' van toepassing is",
       "Registratie: noem reisdocumenten als besluit dat de uitkomst gebruikt"]},
   "proces_audit_trail":[
     {"stap":1,"datum":"2026-05-13","actie":"Ontvankelijkheid","resultaat":"tijdig, belanghebbende"},
     {"stap":2,"datum":"2026-05-13","actie":"Moeder geïnformeerd en uitgenodigd als belanghebbende"},
     {"stap":3,"datum":"2026-05-20","actie":"BRP-gegevens nagelopen","resultaat":"erkenning 11-03-2019; geen huwelijk of partnerschap; geen gezagsaantekening; uitkomst juist"},
     {"stap":4,"datum":"2026-06-09","actie":"Hoorzitting","resultaat":"zie verslag"},
     {"stap":5,"datum":"2026-06-23","actie":"Beslissing","resultaat":"ongegrond"}],
   "uitkomst":{"besluit":"bezwaar ongegrond","datum":"2026-06-23","rechtsmiddel":"beroep bij de rechtbank binnen 6 weken"},
   "communicatie":[
     {"document":"Verslag hoorzitting","tekst":verslag_hoorzitting},
     {"document":"Beslissing op bezwaar","tekst":beslissing_brief}]}
}

scenario["burgercontext_schema"] = SCHEMA
scenario["burgercontext"] = {"burgers":{
 "ruben_pietersen":{
  "beschrijving":"Vader van Noor door erkenning in 2019. Nooit getrouwd met de moeder; ze zijn uit elkaar. Noor is elk tweede weekend en de helft van de vakanties bij hem. Hij betaalt alimentatie.",
  "fases":{
   "fase_1_aanvraag_en_besluit":{
     "rol":"aanvrager (zonder gezag)",
     "initiatief":"burger zelf",
     "wat_wil_de_burger":"een paspoort voor Noor, voor de vakantie in juli",
     "wat_staat_op_het_spel":"een geboekte vakantie met zijn dochter; zijn beeld van zichzelf als gelijkwaardige ouder",
     "informatiepositie":"Denkt gezag te hebben door de erkenning. Weet niet dat de regel per 1-1-2023 is veranderd en niet dat er een gezagsregister bestaat. Hoort aan de balie voor het eerst dat hij geen gezag heeft.",
     "omkeerbaarheid_en_tijdsdruk":"Vakantie op 18 juli. Hersteltermijn van 2 weken. Zonder toestemming van de moeder komt er geen paspoort.",
     "relatie_tot_andere_partijen":"Afhankelijk van de toestemming van de moeder; de gemeente is de boodschapper van een uitkomst uit de BRP.",
     "ontvangt_in_deze_fase":["Verzoek aanvullen aanvraag","Besluit op aanvraag"]},
   "fase_2_bezwaar":{
     "rol":"bezwaarmaker",
     "initiatief":"burger zelf",
     "wat_wil_de_burger":"alsnog een paspoort; en erkenning dat hij net zo goed ouder is",
     "wat_staat_op_het_spel":"de vakantie; zijn positie als ouder; de verhouding met de moeder",
     "informatiepositie":"Kent nu de regel uit het besluit, maar gelooft dat de BRP niet klopt. Weet niet dat hij zelf geen vervangende toestemming kan vragen.",
     "omkeerbaarheid_en_tijdsdruk":"Bezwaar duurt weken; de vakantie komt dichterbij.",
     "relatie_tot_andere_partijen":"De moeder wordt als belanghebbende bij zijn bezwaar betrokken.",
     "ontvangt_in_deze_fase":["Ontvangstbevestiging bezwaar"]},
   "fase_3_beslissing_op_bezwaar":{
     "rol":"ontvanger_beslissing_op_bezwaar",
     "initiatief":"gemeente",
     "wat_wil_de_burger":"weten hoe hij het gezag alsnog regelt, en of de vakantie nog door kan gaan",
     "wat_staat_op_het_spel":"de vakantie (over 3,5 week); gezag voor de toekomst",
     "informatiepositie":"Kent de routes: gezagsregister, nieuwe aanvraag met toestemming, rechter. Weet dat de moeder openstaat voor gezamenlijk gezag.",
     "omkeerbaarheid_en_tijdsdruk":"Beroep kan binnen 6 weken, maar verandert de regel niet. De snelste route loopt via de moeder.",
     "relatie_tot_andere_partijen":"De oplossing ligt bij afspraken met de moeder, niet bij de gemeente.",
     "ontvangt_in_deze_fase":["Verslag hoorzitting","Beslissing op bezwaar"]}}},
 "lotte_jansen":{
  "beschrijving":"Moeder van Noor; heeft volgens de BRP alleen het gezag. Noor woont bij haar.",
  "fases":{
   "fase_1_aanvraag_en_besluit":{
     "rol":"gezaghouder wiens toestemming nodig is (geen aanvrager)",
     "initiatief":"niet van haar; de vader vraagt aan",
     "wat_wil_de_burger":"eerst afspraken over de reis: waarheen, hoe lang, wanneer Noor terug is",
     "wat_staat_op_het_spel":"zicht op waar haar dochter is; de verhouding met de vader",
     "informatiepositie":"Wist zelf niet dat zij alleen het gezag heeft. Hoort het via de vader.",
     "omkeerbaarheid_en_tijdsdruk":"Haar toestemming kan later alsnog; ze voelt de druk van de geboekte vakantie.",
     "relatie_tot_andere_partijen":"Haar beslissing blokkeert de aanvraag van de vader. Ze krijgt zelf geen besluit van de gemeente.",
     "ontvangt_in_deze_fase":["Toestemmingsformulier (via de vader)"]},
   "fase_2_bezwaar":{
     "rol":"belanghebbende_bij_bezwaar_van_ander",
     "initiatief":"de vader",
     "wat_wil_de_burger":"dat het niet tussen haar en de vader komt; openheid over gezamenlijk gezag",
     "wat_staat_op_het_spel":"de samenwerking als ouders",
     "informatiepositie":"Kent het bezwaarschrift. Wordt uitgenodigd voor de hoorzitting.",
     "omkeerbaarheid_en_tijdsdruk":"Ze kan op elk moment alsnog toestemming geven.",
     "relatie_tot_andere_partijen":"Formeel aan de andere kant van het bezwaar, inhoudelijk niet tegen de vader.",
     "ontvangt_in_deze_fase":["Ontvangstbevestiging bezwaar (uitnodiging als belanghebbende)"]},
   "fase_3_beslissing_op_bezwaar":{
     "rol":"gezaghouder, ontvangt een kopie van de beslissing",
     "initiatief":"gemeente",
     "wat_wil_de_burger":"duidelijkheid over hoe ze samen het gezag kunnen regelen",
     "wat_staat_op_het_spel":"de verhouding met de vader en wie straks mee beslist over Noor",
     "informatiepositie":"Leest in de beslissing dat haar openheid voor gezamenlijk gezag is genoemd.",
     "omkeerbaarheid_en_tijdsdruk":"Gezamenlijk gezag laten vastleggen kan zonder rechter als ze het samen eens zijn.",
     "relatie_tot_andere_partijen":"Haar toestemming of medewerking is de snelste weg voor de vader.",
     "ontvangt_in_deze_fase":["Beslissing op bezwaar (kopie)"]}}},
 "noor_jansen":{
  "beschrijving":"Dochter, 6 jaar bij de aanvraag. Secundair betrokken: over haar wordt beslist, zij is geen partij.",
  "fases":{
   "alle_fases":{
     "rol":"minderjarige over wie het besluit gaat",
     "initiatief":"geen",
     "wat_wil_de_burger":"op vakantie met haar vader",
     "wat_staat_op_het_spel":"de vakantie; rust tussen haar ouders",
     "informatiepositie":"Was bij de aanvraag aan de balie. Kent de procedure niet.",
     "omkeerbaarheid_en_tijdsdruk":"Onder de 12 jaar kan zij niet zelf om vervangende toestemming vragen.",
     "relatie_tot_andere_partijen":"Woont bij moeder, is regelmatig bij vader.",
     "ontvangt_in_deze_fase":[]}}}}}
koppel_ontvangers(scenario,{
 "Notitie baliemedewerker":[],
 "Verzoek aanvullen aanvraag":[("ruben_pietersen","aanvrager (zonder gezag)")],
 "E-mail moeder over toestemming":[],
 "Besluit op aanvraag":[("ruben_pietersen","aanvrager (zonder gezag)")],
 "Bezwaarschrift":[("lotte_jansen","belanghebbende_bij_bezwaar_van_ander")],
 "Ontvangstbevestiging bezwaar":[("ruben_pietersen","bezwaarmaker"),("lotte_jansen","belanghebbende_bij_bezwaar_van_ander")],
 "Schriftelijke reactie moeder":[("ruben_pietersen","bezwaarmaker")],
 "Verslag hoorzitting":[("ruben_pietersen","bezwaarmaker"),("lotte_jansen","belanghebbende_bij_bezwaar_van_ander")],
 "Beslissing op bezwaar":[("ruben_pietersen","ontvanger_beslissing_op_bezwaar"),("lotte_jansen","gezaghouder (kopie)")]})
json.dump(scenario, open("scenario_gezag_paspoort_lindenhout.json","w"), ensure_ascii=False, indent=2)
print(json.dumps(api_response)); print(len(trail),"afleidingsstappen")
