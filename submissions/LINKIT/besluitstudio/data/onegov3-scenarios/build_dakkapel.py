import json, math

# ---------------- Object en aanvraag (SIM) ----------------
woning = dict(adres="Lindenlaan 14", postcode="1234 AB (fictief)", gemeente="Lindenhout (fictief)",
    type="tussenwoning (rij van 6)", bouwjaar=1934, dakvorm="zadeldak", dakhelling_graden=45,
    dakvlak={"ligging":"voordakvlak, naar de openbare weg gekeerd", "breedte_m":5.60, "lengte_dakvoet_tot_nok_langs_dakvlak_m":4.20},
    monument=False, rijksbeschermd_stads_of_dorpsgezicht=False,
    bestaande_dakkapels_in_rij={"voorzijde":0, "achterzijde":4},
    omgevingsplan_gebied={"naam":"Lindenhout-Noord (SIM)", "functie":"Wonen", "uiterlijk_gebiedstype":"regulier"})

aanvraag = dict(dakkapel_breedte_m=2.80, dakkapel_hoogte_m=1.50, dak="plat",
    onderzijde_boven_dakvoet_m=0.70, afstand_zijkant_links_m=0.80, afstand_zijkant_rechts_m=2.00,
    kozijnkleur="antraciet (RAL 7016)", boeidelen="wit", gevelbekleding_zijkanten="zink, grijs",
    beglazing="helder, draaikiepramen", toelichting="extra slaapkamer voor tweede kind")
links_is_kant_van = "Lindenlaan 16"

# afgeleide maat: ruimte tussen bovenzijde dakkapel en nok, langs het dakvlak
helling = math.radians(woning["dakhelling_graden"])
lengte_dakkapel_langs_dak = aanvraag["dakkapel_hoogte_m"]/math.sin(helling)
afstand_tot_nok = round(woning["dakvlak"]["lengte_dakvoet_tot_nok_langs_dakvlak_m"] - aanvraag["onderzijde_boven_dakvoet_m"] - lengte_dakkapel_langs_dak, 2)

# ---------------- Regels ----------------
def regel(id, bron, tekst, waarde, eis, ok):
    return dict(regel=id, bron=bron, tekst=tekst, waarde_aanvraag=waarde, eis=eis, voldoet=ok)

bbl_229b = [  # landelijke vergunningvrije regels, alleen achterdakvlak / niet naar openbaar gebied gekeerd zijdakvlak
 regel("BBL-2.29b-0","Bbl art. 2.29 onder b","Dakkapel in achterdakvlak of zijdakvlak dat niet naar openbaar toegankelijk gebied is gekeerd", woning["dakvlak"]["ligging"], "achterdakvlak of niet-openbaar zijdakvlak", False),
]
technisch = regel("BBL-2.27","Bbl art. 2.27 lid 2 onder a","Technische bouwactiviteit dakkapel is vergunningvrij; bouwwerk moet wel voldoen aan de technische regels van het Bbl","dakkapel","geen vergunning nodig voor technisch deel",True)

w = aanvraag
op_regels = [
 regel("OP-3.4.1-a","Omgevingsplan Lindenhout-Noord (SIM) art. 3.4.1 a","Dakkapel heeft een plat dak", w["dak"], "plat", w["dak"]=="plat"),
 regel("OP-3.4.1-b","idem, art. 3.4.1 b","Hoogte dakkapel, gemeten vanaf de voet", w["dakkapel_hoogte_m"], "max. 1,50 m (voordakvlak)", w["dakkapel_hoogte_m"]<=1.50),
 regel("OP-3.4.1-c","idem, art. 3.4.1 c","Onderzijde boven de dakvoet", w["onderzijde_boven_dakvoet_m"], "meer dan 0,50 m en minder dan 1,00 m", 0.5<w["onderzijde_boven_dakvoet_m"]<1.0),
 regel("OP-3.4.1-d","idem, art. 3.4.1 d","Bovenzijde onder de nok (langs het dakvlak)", afstand_tot_nok, "meer dan 0,50 m", afstand_tot_nok>0.5),
 regel("OP-3.4.1-e","idem, art. 3.4.1 e","Afstand zijkanten tot zijkanten dakvlak", [w["afstand_zijkant_links_m"], w["afstand_zijkant_rechts_m"]], "min. 0,75 m aan beide kanten", min(w["afstand_zijkant_links_m"], w["afstand_zijkant_rechts_m"])>=0.75),
 regel("OP-3.4.1-f","idem, art. 3.4.1 f","Breedte dakkapel als deel van de breedte van het dakvlak", round(w["dakkapel_breedte_m"]/woning["dakvlak"]["breedte_m"],2), "max. 50% (voordakvlak)", w["dakkapel_breedte_m"]/woning["dakvlak"]["breedte_m"]<=0.50),
]
uiterlijk = [
 regel("UIT-2.1","Omgevingsplan (SIM), regels uiterlijk bouwwerken, gebiedstype regulier, criterium 2.1","Dakkapel ondergeschikt aan het dakvlak; dakvlak blijft herkenbaar", "breedte 50%, 1,38 m dakvlak boven dakkapel", "ondergeschikt", True),
 regel("UIT-2.2","idem, criterium 2.2","Kleur en materiaal afgestemd op hoofdgebouw", f"aanvraag: kozijnen {w['kozijnkleur']}; hoofdgebouw: witte kozijnen", "afgestemd op kozijnen hoofdgebouw", False),
 regel("UIT-2.3","idem, criterium 2.3","Bij eerste dakkapel in een rij: richtinggevend ontwerp voor latere dakkapels", "eerste dakkapel aan voorzijde in de rij", "maatvoering logisch herhaalbaar in de rij", True),
]
na_aanpassing = dict(kozijnkleur="wit (RAL 9010)", gevelbekleding_zijkanten="zink, grijs")
uiterlijk_na = [dict(r) for r in uiterlijk]
uiterlijk_na[1].update(waarde_aanvraag="na aanpassing: kozijnen wit (RAL 9010)", voldoet=True)

# ---------------- Algoritme ----------------
algoritme = {
 "naam":"Vergunningcheck en toetsing dakkapel (toepasbare regels)",
 "eigenaar_SIM":"Gemeente Lindenhout (eigen omgevingsplanregels) en Rijk (Bbl-regels), samen in het Omgevingsloket",
 "type":"regelgebaseerd; vragenboom en beslisregels (toepasbare regels in het Digitaal Stelsel Omgevingswet), niet zelflerend",
 "doel":"Bepalen of voor een dakkapel een vergunning nodig is, en toetsen of een aanvraag voldoet aan de maatregels van Bbl en omgevingsplan",
 "rol_in_besluit":"De vergunningcheck geeft de aanvrager vooraf een indicatie, die juridisch niet bindend is. Bij de aanvraag toetst een vergunningverlener de maatregels met dezelfde regels. De toets op uiterlijk doet de commissie omgevingskwaliteit. Het college van B&W neemt het besluit.",
 "menselijke_tussenkomst":"Vergunningverlener controleert maten op tekening; commissie omgevingskwaliteit beoordeelt uiterlijk; teamleider tekent namens college",
 "gebruikte_gegevens":[
   {"gegeven":"ligging dakvlak, maten dakkapel","bron":"aanvraag en bouwtekeningen van de aanvrager"},
   {"gegeven":"bouwjaar, gebruiksdoel woning","bron":"BAG"},
   {"gegeven":"perceel en eigenaar","bron":"Kadaster (BRK)"},
   {"gegeven":"monumentstatus, beschermd gezicht","bron":"Omgevingsplan en Rijksmonumentenregister"},
   {"gegeven":"regels voor dakkapellen en uiterlijk","bron":"Omgevingsplan Lindenhout-Noord (SIM), via Regels op de kaart"}],
 "regels":{"landelijk_vergunningvrij":bbl_229b, "technisch":technisch, "omgevingsplan_maatvoering":[{k:v for k,v in r.items() if k not in("waarde_aanvraag","voldoet")} for r in op_regels], "uiterlijk":[{k:v for k,v in r.items() if k not in("waarde_aanvraag","voldoet")} for r in uiterlijk]},
 "ontbrekend_in_registratie_SIM":[
   "Niet vermeld dat de uitkomst van de vergunningcheck niet juridisch bindend is",
   "Niet vermeld welke versie van het omgevingsplan gebruikt is",
   "De toets op uiterlijk is niet als regel uitgewerkt; de registratie zegt niet waar het algoritme stopt en de commissie begint"]
}

# ---------------- Communicatie ----------------
vergunningcheck_uitkomst = """Uitkomst Vergunningcheck (Omgevingsloket)
Locatie: Lindenlaan 14, Lindenhout
Werkzaamheid: dakkapel plaatsen

Technische bouwactiviteit: u hoeft geen vergunning aan te vragen. Uw dakkapel moet wel voldoen aan de technische regels van het Besluit bouwwerken leefomgeving.
Omgevingsplanactiviteit (bouwwerken): u moet een vergunning aanvragen. Uw dakkapel komt in het dakvlak aan de voorkant, aan de straatkant.

Let op: deze uitkomst is een indicatie en geen besluit. U kunt er geen rechten aan ontlenen.
"""

ontvangst_aanvraag = """Ontvangstbevestiging aanvraag

Geachte heer en mevrouw Bakker,

Wij hebben uw aanvraag ontvangen voor een omgevingsvergunning voor het plaatsen van een dakkapel aan de voorkant van Lindenlaan 14.
Zaaknummer: OV-SIM-2026-0312
Datum ontvangst: 2 maart 2026
Procedure: regulier. Wij beslissen binnen 8 weken. Die termijn kunnen wij één keer met maximaal 6 weken verlengen.
Leges: wij sturen u een aparte nota.

Wij toetsen uw aanvraag aan het omgevingsplan. Daarnaast vragen wij de commissie omgevingskwaliteit om advies over het uiterlijk van de dakkapel.

Met vriendelijke groet,
Gemeente Lindenhout, team Vergunningen
"""

advies_cok = """Advies commissie omgevingskwaliteit (24 maart 2026)
Plan: dakkapel voordakvlak Lindenlaan 14
Advies: akkoord, onder voorwaarde

De dakkapel is ondergeschikt aan het dakvlak, en de maten kunnen bij latere dakkapels in de rij herhaald worden.
De antraciet kozijnen passen niet bij de witte kozijnen van de woning en van de rest van de rij. Voorwaarde: kozijnen en boeidelen in wit (RAL 9010) uitvoeren.
"""

aanvulling = """E-mail van de aanvrager (27 maart 2026)
Wij passen de kleur van de kozijnen aan naar wit (RAL 9010). Een nieuwe tekening is via het Omgevingsloket ingediend.
"""

vergunning_brief = """Besluit op uw aanvraag omgevingsvergunning

Aan: de heer J. en mevrouw S. Bakker
Datum: 14 april 2026
Zaaknummer: OV-SIM-2026-0312
Onderwerp: dakkapel aan de voorkant, Lindenlaan 14

Geachte heer en mevrouw Bakker,

U vroeg om een vergunning voor een dakkapel aan de voorkant van uw woning. U krijgt de vergunning.

Waarom moest u een vergunning aanvragen?
Een dakkapel aan de achterkant mag vaak zonder vergunning. Uw dakkapel komt aan de voorkant, aan de straatkant. Dan heeft u een vergunning nodig voor een omgevingsplanactiviteit. Voor het technische deel heeft u geen vergunning nodig. De dakkapel moet wel voldoen aan de bouwregels uit het Besluit bouwwerken leefomgeving.

Hoe hebben wij uw aanvraag beoordeeld?
1. Wij hebben de maten van uw dakkapel vergeleken met de regels in het omgevingsplan. Uw dakkapel voldoet aan alle zes de regels: een plat dak, niet hoger dan 1,50 m, op de goede afstand van de dakvoet, de nok en de zijkanten van het dak, en niet breder dan de helft van het dak.
2. De commissie omgevingskwaliteit heeft gekeken naar het uiterlijk. De commissie vond de antraciet kozijnen niet passen bij de witte kozijnen in de straat. U heeft de kleur aangepast naar wit. Daarmee voldoet de dakkapel ook aan de regels voor het uiterlijk.

Uw dakkapel is de eerste aan de voorkant in deze rij. Buren die later een dakkapel willen, kunnen dezelfde maten gebruiken.

Waar moet u op letten?
- U mag pas beginnen met bouwen als de vergunning in werking is getreden. Dat is één dag nadat wij het besluit hebben bekendgemaakt.
- Ook als u de vergunning heeft, kunnen anderen, zoals buren, binnen 6 weken bezwaar maken. Een bezwaar houdt de vergunning niet tegen. Maar als het bezwaar slaagt, kan de vergunning vervallen. Begint u eerder met bouwen, dan is dat op eigen risico.
- Ramen binnen 2 meter van de erfgrens met de buren kunnen onder het burenrecht vallen (Burgerlijk Wetboek). Dat staat los van deze vergunning.

Bent u het niet eens met dit besluit?
Dan kunt u binnen 6 weken na de datum van deze brief bezwaar maken bij het college van burgemeester en wethouders.

Met vriendelijke groet,
namens het college van burgemeester en wethouders van Lindenhout,
team Vergunningen
"""

publicatie = """Gemeenteblad Lindenhout, 15 april 2026
Verleende omgevingsvergunning
Lindenlaan 14: plaatsen dakkapel voordakvlak (OV-SIM-2026-0312), verzonden 14 april 2026.
Belanghebbenden kunnen binnen 6 weken na de dag van deze bekendmaking bezwaar maken bij het college van burgemeester en wethouders.
"""

bezwaarschrift = """Bezwaarschrift
Van: H. de Wit, Lindenlaan 16, Lindenhout
Aan: college van burgemeester en wethouders van Lindenhout
Datum: 20 mei 2026
Betreft: vergunning dakkapel Lindenlaan 14 (OV-SIM-2026-0312)

Geacht college,

Ik maak bezwaar tegen de vergunning voor de dakkapel bij mijn buren op nummer 14. Ik woon al 38 jaar op nummer 16.

1. Onze straat heeft aan de voorkant geen enkele dakkapel. Dat is juist het mooie van deze rij uit 1934. Deze dakkapel verandert het aanzicht van de hele rij. Als deze er komt, volgen er meer.
2. De dakkapel komt op 80 centimeter van de rand van het dak aan mijn kant. Vanuit de nieuwe ramen kan men schuin in mijn dakraam kijken. Daar is mijn slaapkamer.
3. Ik verwacht dat mijn huis minder waard wordt.
4. Niemand heeft mij iets gevraagd. Ik las het toevallig in het gemeenteblad.

Ik vraag u de vergunning in te trekken.

Met vriendelijke groet,
H. de Wit
"""

ontvangst_bezwaar = """Ontvangstbevestiging bezwaar

Geachte heer De Wit,

Wij hebben uw bezwaarschrift van 20 mei 2026 ontvangen. Het gaat over de vergunning voor een dakkapel op Lindenlaan 14.
Kenmerk: BZW-SIM-2026-0144

Wat gebeurt er nu?
De onafhankelijke commissie bezwaarschriften behandelt uw bezwaar. U wordt uitgenodigd voor een hoorzitting. Daar kunt u uw bezwaar toelichten. De aanvragers worden ook uitgenodigd.
Wij beslissen binnen 12 weken na het einde van de bezwaartermijn.

Let op: uw bezwaar houdt de vergunning niet tegen. Wilt u dat de bouw stopt tot er is beslist? Dan kunt u de rechtbank vragen om een voorlopige voorziening.

Met vriendelijke groet,
Gemeente Lindenhout, team Juridische Zaken
"""

verslag_hoorzitting = """Verslag hoorzitting commissie bezwaarschriften (23 juni 2026)
Aanwezig: H. de Wit (bezwaarmaker); J. Bakker (vergunninghouder); mevrouw R. Yilmaz (vergunningverlener); commissie: voorzitter en twee leden.

De heer De Wit: herhaalt zijn bezwaren. Het gaat hem vooral om het straatbeeld en om inkijk in zijn slaapkamer. Hij vindt het niet netjes dat de buren hem niets hebben verteld.
De heer Bakker: ze hebben een extra slaapkamer nodig. Achter kan niet, want daar staat al een dakkapel van 4 meter. Hij biedt aan om in het zijpaneel aan de kant van nummer 16 geen raam te maken; dat stond ook niet op de tekening. De ramen zitten alleen aan de voorkant.
Mevrouw Yilmaz: de dakkapel voldoet aan alle maatregels van het omgevingsplan. De commissie omgevingskwaliteit heeft positief geadviseerd na aanpassing van de kleur. Over waardedaling: wie schade lijdt door de regels van het omgevingsplan, kan apart om nadeelcompensatie vragen. Dat is geen reden om een vergunning te weigeren.
Vragen van de commissie: uit de tekening blijkt dat de ramen in de voorkant zitten en naar de straat gericht zijn. Het dakraam van nummer 16 ligt in hetzelfde voordakvlak, ongeveer 1,8 m van de erfgrens.
"""

advies_cbz = """Advies commissie bezwaarschriften (7 juli 2026)
Advies: bezwaar ontvankelijk, ongegrond verklaren; motivering van het besluit aanvullen.

1. Straatbeeld: het omgevingsplan staat een dakkapel aan de voorkant toe binnen vaste maten. Het college mocht uitgaan van het positieve advies van de commissie omgevingskwaliteit. Het college moet in de motivering wel uitleggen waarom de eerste dakkapel in een rij is toegestaan (criterium 2.3).
2. Inkijk: de ramen zitten aan de voorkant en zijn naar de straat gericht. Vanaf daar is er geen direct zicht in het dakraam van nummer 16, dat in hetzelfde dakvlak ligt. Het zijpaneel heeft geen raam. Privacy is in het omgevingsplan geen toetsingsgrond voor dakkapellen. Over ramen dicht bij de erfgrens gaat het burenrecht.
3. Waardedaling: dit is geen grond om de vergunning te weigeren. Een verzoek om nadeelcompensatie is een aparte procedure.
4. Niet geïnformeerd: voor een reguliere procedure is het niet verplicht om buren vooraf te informeren. De bekendmaking in het gemeenteblad is volgens de regels gedaan. De commissie raadt het college aan om bij de eerste dakkapel aan de voorkant in een rij de buren voortaan vooraf te informeren.
"""

uitspraak_brief = """Beslissing op uw bezwaar

Aan: de heer H. de Wit
Datum: 21 juli 2026
Kenmerk: BZW-SIM-2026-0144
Onderwerp: vergunning dakkapel Lindenlaan 14

Geachte heer De Wit,

U heeft bezwaar gemaakt tegen de vergunning voor een dakkapel aan de voorkant van Lindenlaan 14. U vroeg ons de vergunning in te trekken. Dat doen wij niet: de vergunning blijft staan. In deze brief leggen wij uit waarom.

Hoe hebben wij uw bezwaar behandeld?
De onafhankelijke commissie bezwaarschriften heeft u op 23 juni 2026 gehoord en ons daarna advies gegeven. Wij nemen dat advies over. U vindt het advies bij deze brief.

Uw punten

1. Het aanzicht van de straat
U vindt dat de dakkapel het aanzicht van de rij verandert. Dat begrijpen wij: het is de eerste dakkapel aan de voorkant. Het omgevingsplan staat dakkapellen aan de voorkant wel toe, als ze aan vaste maten voldoen. Deze dakkapel voldoet aan al die maten. Ook gelden er regels voor het uiterlijk: een dakkapel moet klein blijven ten opzichte van het dak en passen bij de woning. Omdat dit de eerste dakkapel aan de voorkant is, hebben wij ook gekeken of andere woningen in de rij later dezelfde dakkapel kunnen krijgen zonder dat de rij rommelig wordt. Dat kan. De commissie omgevingskwaliteit gaf positief advies, nadat de kozijnen wit werden gemaakt, net als de rest van de straat.

2. Inkijk in uw slaapkamer
De ramen zitten aan de voorkant van de dakkapel en kijken uit op de straat. De zijkant aan uw kant krijgt geen raam. Uw dakraam ligt in hetzelfde dak. Vanuit de dakkapel kijkt men daar dus niet recht in. Daarnaast is privacy in het omgevingsplan geen reden om een dakkapel te weigeren. Gaat het om ramen dicht bij de erfgrens, dan geldt het burenrecht uit het Burgerlijk Wetboek. Daarover beslist niet de gemeente.

3. De waarde van uw huis
Een mogelijke daling van de waarde is geen reden om een vergunning te weigeren. Denkt u dat u schade lijdt door de regels in het omgevingsplan? Dan kunt u bij ons een verzoek om nadeelcompensatie indienen. Dat is een aparte procedure.

4. U bent niet geïnformeerd
Voor deze vergunning is het niet verplicht om buren vooraf te informeren. Wij hebben het besluit gepubliceerd in het gemeenteblad, zoals de wet voorschrijft. Wel begrijpen wij dat u zich overvallen voelde. Bij de eerste dakkapel aan de voorkant in een rij zullen wij de buren voortaan vooraf een brief sturen.

Onze beslissing
Uw bezwaar is ongegrond. De vergunning blijft staan. Bij punt 1 hebben wij de uitleg aangevuld.

Bent u het niet eens met deze beslissing?
Dan kunt u binnen 6 weken na de datum van deze brief beroep instellen bij de rechtbank. Voor beroep betaalt u griffierecht.

Met vriendelijke groet,
het college van burgemeester en wethouders van Lindenhout

Een kopie van deze brief gaat naar de vergunninghouders, de heer en mevrouw Bakker.
"""

scenario = {
 "scenario_id":"DAK-LHT-2026-001",
 "titel":"Omgevingsvergunning voor een dakkapel aan de voorkant: buurman maakt bezwaar",
 "domein":"Omgevingswet: omgevingsplanactiviteit bouwwerken",
 "legenda":{"SIM":"alles in dit scenario is gesimuleerd: personen, gemeente, omgevingsplan en documenten. De wettelijke kaders (Omgevingswet, Bbl, Awb) zijn echt."},
 "betrokkenen":{
   "bestuursorgaan":"College van B&W gemeente Lindenhout (fictief)",
   "aanvragers":{"namen":"Joost en Sanne Bakker (fictief)","adres":"Lindenlaan 14","situatie":"gezin, tweede kind op komst, extra slaapkamer nodig"},
   "bezwaarmaker":{"naam":"Henk de Wit (fictief)","adres":"Lindenlaan 16","situatie":"woont er 38 jaar, slaapkamer op zolder met dakraam aan de voorkant"},
   "adviseurs":["commissie omgevingskwaliteit","onafhankelijke commissie bezwaarschriften"]},
 "wettelijk_kader":[
   "Omgevingswet art. 5.1 (vergunningplicht omgevingsplanactiviteit)",
   "Bbl art. 2.27 lid 2 onder a (technisch deel dakkapel vergunningvrij)",
   "Bbl art. 2.29 onder b (vergunningvrij ruimtelijk deel, alleen achterdakvlak of niet-openbaar zijdakvlak)",
   "Omgevingswet art. 16.64 (reguliere procedure: beslistermijn 8 weken, verlenging max. 6 weken)",
   "Awb art. 3:46, 3:47, 7:12 (motivering), 6:7 (bezwaartermijn 6 weken), 6:16 (bezwaar schorst niet), 7:2 (horen), 7:10 (beslistermijn bezwaar)",
   "Burgerlijk Wetboek art. 5:50 (burenrecht: vensters binnen 2 m van de erfgrens)"],
 "algoritme":algoritme,
 "object":woning,
 "fase_0_vergunningcheck":{
   "datum":"2026-02-21",
   "invoer_aanvrager":{"locatie":"Lindenlaan 14","werkzaamheid":"dakkapel","dakvlak":"voorkant, naar de straat","monument":"nee"},
   "toetsing":{"landelijk_vergunningvrij":bbl_229b, "technisch":technisch},
   "uitkomst":{"technische_bouwactiviteit":"vergunningvrij","omgevingsplanactiviteit":"vergunningplichtig"},
   "communicatie":[{"document":"Uitkomst vergunningcheck","tekst":vergunningcheck_uitkomst}]},
 "fase_1_aanvraag_en_vergunning":{
   "aanvraag":{"datum":"2026-03-02","zaaknummer":"OV-SIM-2026-0312","kanaal":"Omgevingsloket","gegevens":aanvraag,"zijde_links_grenst_aan":links_is_kant_van,"leges_SIM":"€ 480"},
   "ambtenaar_input":{
     "besluittype":"omgevingsvergunning voor een omgevingsplanactiviteit (bouwwerken)",
     "procedure":"regulier",
     "wettelijke_grondslag":["Omgevingswet art. 5.1","Omgevingsplan Lindenhout-Noord (SIM) art. 3.4.1 en regels uiterlijk bouwwerken"],
     "uitkomst":"vergunning verleend",
     "rol_algoritme":"maatregels getoetst met de toepasbare regels; uitkomst gecontroleerd op tekening door de vergunningverlener",
     "kernoverwegingen":[
       "Dakkapel in voordakvlak, dus niet vergunningvrij volgens Bbl art. 2.29",
       "Voldoet aan alle 6 maatregels van het omgevingsplan",
       "Commissie omgevingskwaliteit: akkoord na aanpassing kozijnkleur naar wit",
       "Eerste dakkapel aan de voorkant in de rij; maatvoering is richtinggevend voor latere dakkapels"]},
   "proces_audit_trail":[
     {"stap":1,"datum":"2026-03-02","actie":"Aanvraag ontvangen en volledigheid gecontroleerd","resultaat":"volledig; tekeningen en foto's aanwezig"},
     {"stap":2,"datum":"2026-03-03","actie":"Gegevens ophalen","resultaat":"BAG: woning 1934; geen monument; geen rijksbeschermd gezicht; gebied Wonen, uiterlijk regulier","bron":"BAG, omgevingsplan, monumentenregister"},
     {"stap":3,"datum":"2026-03-03","actie":"Toets vergunningvrij (Bbl)","resultaat":bbl_229b+[technisch]},
     {"stap":4,"datum":"2026-03-05","actie":"Toets maatregels omgevingsplan","resultaat":op_regels,"afgeleid":{"afstand_bovenzijde_tot_nok_m":afstand_tot_nok,"berekening":"4,20 − 0,70 − (1,50 / sin 45°)"}},
     {"stap":5,"datum":"2026-03-24","actie":"Advies commissie omgevingskwaliteit","resultaat":uiterlijk},
     {"stap":6,"datum":"2026-03-27","actie":"Aanvraag aangepast door aanvrager","resultaat":na_aanpassing},
     {"stap":7,"datum":"2026-04-08","actie":"Hertoets uiterlijk","resultaat":uiterlijk_na},
     {"stap":8,"datum":"2026-04-14","actie":"Besluit genomen en verzonden","resultaat":"vergunning verleend, binnen de termijn van 8 weken"},
     {"stap":9,"datum":"2026-04-15","actie":"Bekendmaking in het gemeenteblad"}],
   "uitkomst":{"besluit":"vergunning verleend","datum":"2026-04-14","in_werking":"2026-04-15"},
   "communicatie":[
     {"document":"Ontvangstbevestiging aanvraag","tekst":ontvangst_aanvraag},
     {"document":"Advies commissie omgevingskwaliteit","tekst":advies_cok},
     {"document":"Aanpassing door aanvrager","tekst":aanvulling},
     {"document":"Vergunningsbesluit","tekst":vergunning_brief},
     {"document":"Publicatie gemeenteblad","tekst":publicatie}]},
 "fase_2_bezwaar":{
   "datum":"2026-05-20","indiener":"H. de Wit, Lindenlaan 16","belanghebbende":"ja, directe buurman",
   "termijn":"tijdig (bekendmaking 15-04-2026, termijn tot en met 27-05-2026)",
   "gevraagd":"vergunning intrekken",
   "gronden":[
     {"nr":1,"grond":"aantasting straatbeeld; eerste dakkapel aan de voorkant, precedent"},
     {"nr":2,"grond":"inkijk in slaapkamer via dakraam; dakkapel op 0,80 m van de rand aan zijn kant"},
     {"nr":3,"grond":"waardedaling van zijn woning"},
     {"nr":4,"grond":"niet vooraf geïnformeerd"}],
   "voorlopige_voorziening_gevraagd":False,
   "bouw_gestart":"2026-06-08 (op eigen risico)",
   "communicatie":[
     {"document":"Bezwaarschrift","tekst":bezwaarschrift},
     {"document":"Ontvangstbevestiging bezwaar","tekst":ontvangst_bezwaar}]},
 "fase_3_beslissing_op_bezwaar":{
   "ambtenaar_input":{
     "besluittype":"beslissing op bezwaar (na advies commissie bezwaarschriften)",
     "wettelijke_grondslag":["Awb art. 7:11, 7:12, 7:13"],
     "uitkomst":"ontvankelijk, ongegrond; vergunning blijft in stand, motivering aangevuld op grond 1",
     "hoorzitting":"gehouden op 2026-06-23",
     "kernoverwegingen":[
       "Grond 1: dakkapel aan de voorkant toegestaan binnen maatregels; uiterlijk positief beoordeeld; motivering aangevuld over eerste dakkapel in de rij (criterium 2.3)",
       "Grond 2: ramen alleen in voorkant, naar de straat; geen raam in zijpaneel; privacy geen toetsingsgrond; burenrecht is privaatrecht",
       "Grond 3: waardedaling geen weigeringsgrond; nadeelcompensatie is een aparte procedure",
       "Grond 4: geen plicht om vooraf te informeren; bekendmaking correct; voortaan buren informeren bij eerste dakkapel aan de voorkant"],
     "signaal_naar_algoritme_eigenaar":[
       "Vergunningcheck noemt de afstand tot de zijkant van het dak, maar niet hoe dicht de dakkapel bij een buur komt en of er ramen in de zijkant zitten",
       "Toets op uiterlijk (criterium 2.3, eerste dakkapel in de rij) staat niet in de toepasbare regels"]},
   "proces_audit_trail":[
     {"stap":1,"datum":"2026-05-21","actie":"Ontvankelijkheid","resultaat":"tijdig, belanghebbende, gronden vermeld"},
     {"stap":2,"datum":"2026-05-22","actie":"Doorgestuurd naar commissie bezwaarschriften; vergunninghouder geïnformeerd"},
     {"stap":3,"datum":"2026-06-23","actie":"Hoorzitting","resultaat":"zie verslag"},
     {"stap":4,"datum":"2026-07-07","actie":"Advies commissie","resultaat":"ongegrond; motivering aanvullen"},
     {"stap":5,"datum":"2026-07-21","actie":"Beslissing college","resultaat":"advies overgenomen; binnen termijn van 12 weken"}],
   "uitkomst":{"besluit":"bezwaar ongegrond","vergunning":"blijft in stand","datum":"2026-07-21","rechtsmiddel":"beroep bij de rechtbank binnen 6 weken (art. 6:7 Awb)"},
   "communicatie":[
     {"document":"Verslag hoorzitting","tekst":verslag_hoorzitting},
     {"document":"Advies commissie bezwaarschriften","tekst":advies_cbz},
     {"document":"Beslissing op bezwaar","tekst":uitspraak_brief}]}
}

from burgercontext import SCHEMA, koppel_ontvangers
scenario["burgercontext_schema"] = SCHEMA
scenario["burgercontext"] = {"burgers": {
 "joost_en_sanne_bakker": {
  "beschrijving": "Gezin op Lindenlaan 14. Het tweede kind is op komst en ze hebben een extra slaapkamer nodig. Aan de achterkant staat al een dakkapel van 4 m, dus daar kan het niet.",
  "fases": {
   "fase_0_vergunningcheck": {
     "rol": "aanvrager (oriënterend)",
     "initiatief": "burger zelf",
     "wat_wil_de_burger": "weten of het mag en of het zonder vergunning kan",
     "wat_staat_op_het_spel": "planning van de verbouwing en een extra slaapkamer voor de geboorte",
     "informatiepositie": "Kent de uitkomst van de vergunningcheck, maar niet de maatregels in het omgevingsplan en niet de toets op uiterlijk.",
     "omkeerbaarheid_en_tijdsdruk": "Er is nog niets vastgelegd. De tijdsdruk komt van de gezinssituatie.",
     "relatie_tot_andere_partijen": "Hebben de buren niet geïnformeerd.",
     "ontvangt_in_deze_fase": ["Uitkomst vergunningcheck"]},
   "fase_1_aanvraag_en_vergunning": {
     "rol": "aanvrager, daarna vergunninghouder",
     "initiatief": "burger zelf",
     "wat_wil_de_burger": "zo snel mogelijk een vergunning",
     "wat_staat_op_het_spel": "leges (€ 480), aannemer, planning, extra slaapkamer",
     "informatiepositie": "Krijgt het advies van de commissie omgevingskwaliteit en moet de kozijnkleur aanpassen. Kent de criteria voor het uiterlijk alleen via dat advies.",
     "omkeerbaarheid_en_tijdsdruk": "De beslistermijn is 8 weken. Een aanpassing van de aanvraag kost extra tijd. Na de vergunning kunnen anderen nog 6 weken bezwaar maken.",
     "relatie_tot_andere_partijen": "Afhankelijk van de gemeente. Buurman De Wit weet nog van niets.",
     "ontvangt_in_deze_fase": ["Ontvangstbevestiging aanvraag", "Advies commissie omgevingskwaliteit", "Vergunningsbesluit"]},
   "fase_2_bezwaar": {
     "rol": "belanghebbende_bij_bezwaar_van_ander",
     "initiatief": "de buurman, niet de burger zelf",
     "wat_wil_de_burger": "dat de vergunning blijft staan",
     "wat_staat_op_het_spel": "De bouw is op 8 juni 2026 op eigen risico gestart. Als het bezwaar slaagt, moet de dakkapel misschien weer weg. Ook de verhouding met de buurman staat onder druk.",
     "informatiepositie": "Kent het bezwaarschrift via de gemeente.",
     "omkeerbaarheid_en_tijdsdruk": "Er is al gebouwd. Hoe langer het duurt, hoe groter het financiële risico.",
     "relatie_tot_andere_partijen": "Directe buren, die tegenover elkaar staan in de procedure.",
     "ontvangt_in_deze_fase": ["Uitnodiging hoorzitting (niet uitgeschreven)"]},
   "fase_3_beslissing_op_bezwaar": {
     "rol": "vergunninghouder, ontvangt een kopie van de beslissing",
     "initiatief": "gemeente",
     "wat_wil_de_burger": "zekerheid dat de dakkapel mag blijven",
     "wat_staat_op_het_spel": "De dakkapel staat er al. De verhouding met de buurman blijft.",
     "informatiepositie": "Kent de beslissing en het advies van de commissie.",
     "omkeerbaarheid_en_tijdsdruk": "De buurman kan nog 6 weken in beroep. Pas daarna is de vergunning onherroepelijk.",
     "relatie_tot_andere_partijen": "De buurman heeft verloren. Ze blijven naast elkaar wonen.",
     "ontvangt_in_deze_fase": ["Beslissing op bezwaar (kopie)"]}}},
 "henk_de_wit": {
  "beschrijving": "Woont al 38 jaar op Lindenlaan 16. Zijn slaapkamer zit op zolder, met een dakraam in het voordak.",
  "fases": {
   "fase_1_aanvraag_en_vergunning": {
     "rol": "derde_belanghebbende (nog onwetend)",
     "initiatief": "niet van hem; de aanvraag is van de buren",
     "wat_wil_de_burger": "nog niets; hij weet niet dat er een aanvraag ligt",
     "wat_staat_op_het_spel": "straatbeeld, privacy, beleving van zijn woning",
     "informatiepositie": "Weet niets. Er is geen plicht om hem vooraf te informeren.",
     "omkeerbaarheid_en_tijdsdruk": "De bezwaartermijn begint met de publicatie in het gemeenteblad, ook als hij die niet ziet.",
     "relatie_tot_andere_partijen": "Buurman van de aanvragers; hij is niet door hen geïnformeerd.",
     "ontvangt_in_deze_fase": ["Publicatie gemeenteblad (leest die toevallig)"]},
   "fase_2_bezwaar": {
     "rol": "bezwaarmaker (derde_belanghebbende)",
     "initiatief": "burger zelf, als reactie op een besluit over iemand anders",
     "wat_wil_de_burger": "dat de vergunning wordt ingetrokken",
     "wat_staat_op_het_spel": "aanzicht van de straat, inkijk in zijn slaapkamer, waarde van zijn woning, het gevoel dat hij gepasseerd is",
     "informatiepositie": "Kent de publicatie en ziet de bouw. Kent de toetsingsregels niet en weet niet welke argumenten juridisch meetellen. Weet niet dat waardedaling een aparte route heeft (nadeelcompensatie).",
     "omkeerbaarheid_en_tijdsdruk": "Zijn bezwaar houdt de bouw niet tegen. Daarvoor is een voorlopige voorziening bij de rechter nodig, en die heeft hij niet gevraagd. Ondertussen wordt er gebouwd.",
     "relatie_tot_andere_partijen": "Staat tegenover zijn directe buren. De gemeente ziet hij als de partij die hem heeft gepasseerd.",
     "ontvangt_in_deze_fase": ["Ontvangstbevestiging bezwaar"]},
   "fase_3_beslissing_op_bezwaar": {
     "rol": "ontvanger_beslissing_op_bezwaar",
     "initiatief": "gemeente, als reactie op zijn bezwaar",
     "wat_wil_de_burger": "erkenning, en weten wat hij nog kan doen",
     "wat_staat_op_het_spel": "De dakkapel staat er. Verder gaan kost griffierecht en zet de relatie met de buren verder onder druk.",
     "informatiepositie": "Kent de beslissing, het verslag van de hoorzitting en het advies. Hoort nu over nadeelcompensatie en het burenrecht.",
     "omkeerbaarheid_en_tijdsdruk": "Beroep kan binnen 6 weken.",
     "relatie_tot_andere_partijen": "Woont naast de vergunninghouders. De gemeente zegt toe buren voortaan vooraf te informeren.",
     "ontvangt_in_deze_fase": ["Verslag hoorzitting", "Advies commissie bezwaarschriften", "Beslissing op bezwaar"]}}}}}
koppel_ontvangers(scenario, {
 "Uitkomst vergunningcheck": [("joost_en_sanne_bakker", "aanvrager (oriënterend)")],
 "Ontvangstbevestiging aanvraag": [("joost_en_sanne_bakker", "aanvrager")],
 "Advies commissie omgevingskwaliteit": [("joost_en_sanne_bakker", "aanvrager")],
 "Aanpassing door aanvrager": [],
 "Vergunningsbesluit": [("joost_en_sanne_bakker", "aanvrager")],
 "Publicatie gemeenteblad": [("henk_de_wit", "derde_belanghebbende"), ("joost_en_sanne_bakker", "vergunninghouder")],
 "Bezwaarschrift": [("joost_en_sanne_bakker", "belanghebbende_bij_bezwaar_van_ander")],
 "Ontvangstbevestiging bezwaar": [("henk_de_wit", "bezwaarmaker")],
 "Verslag hoorzitting": [("henk_de_wit", "bezwaarmaker"), ("joost_en_sanne_bakker", "belanghebbende_bij_bezwaar_van_ander")],
 "Advies commissie bezwaarschriften": [("henk_de_wit", "bezwaarmaker"), ("joost_en_sanne_bakker", "belanghebbende_bij_bezwaar_van_ander")],
 "Beslissing op bezwaar": [("henk_de_wit", "ontvanger_beslissing_op_bezwaar"), ("joost_en_sanne_bakker", "vergunninghouder (kopie)")]})

json.dump(scenario, open("scenario_dakkapel_lindenhout.json","w"), ensure_ascii=False, indent=2)
print("afstand tot nok:", afstand_tot_nok)
for r in op_regels: print(r["regel"], r["waarde_aanvraag"], r["voldoet"])
