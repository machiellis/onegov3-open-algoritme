import json
from datetime import date
PEIL = date(2025,1,1)
def nl(x): return f'{int(round(x)):,}'.replace(',', '.')
def eur(x): return f'{x:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
def months(d): return (d - PEIL).days / 30.4375
def index_factor(d):
    m = months(d)  # SIM marktindex appartementen Maasdelta: 2024 +0,6%/mnd, 2025 +0,5%/mnd
    return round(1.006**(-m), 4) if m < 0 else round(1/(1.005**m), 4)

# ---------- Model (SIM) ----------
B = 5548
def model(m2, buiten=0, berging=False, park=False):
    size = (m2/60)**-0.20
    woning = m2*B*size
    tot = woning + buiten*600 + (3500 if berging else 0) + (15000 if park else 0)
    return dict(oppervlakte_m2=m2, groottecorrectie=round(size,4), waarde_woning=round(woning),
                buitenruimte=buiten*600, berging=3500 if berging else 0, parkeerplaats=15000 if park else 0,
                totaal=round(tot), afgerond=int(round(tot,-3)))
m_subject = model(58)

subject = dict(adres="Vaartkade 21B", postcode="3033 XX", woonplaats="Maasdelta",
    bag_id="0599010000999021 (fictief)", woz_objectnummer="900021 (fictief)",
    woningtype="Portiekflat", buurt="Provenierswijk (16)", bouwjaar=1981, gebruiksoppervlakte_m2=58,
    onderdelen=[{"onderdeel":"Woning","bouwjaar":1981,"oppervlakte_m2":58}],
    buitenruimte=None, berging=None, parkeerplaats=None,
    kadastraal_perceel={"gemeente":"MSD06","sectie":"S","perceel":"04696","appartementsindex":"A 0015 (fictief)"},
    kwaliteitsniveau_SIM="3 (gemiddeld)", onderhoudsniveau_SIM="3 (gemiddeld)",
    vorige_woz={"waardepeildatum":"2024-01-01","waarde":310000})

S = lambda **k: k
sales = [
 S(id="V1", adres="Vaartkade 15C", bron="ECHT (taxatieverslag, adres gepseudonimiseerd)", datum=date(2024,12,19), prijs=310001, woningtype="Portiekflat", bouwjaar=1981, m2=53, buitenruimte={"type":"dakterras","m2":20}, berging_m2=3, parkeerplaats="onbeschut", woz2025=302000, woz2024=272000, in_taxatieverslag=True),
 S(id="V2", adres="Vaartkade 27A", bron="ECHT (taxatieverslag, adres gepseudonimiseerd)", datum=date(2024,2,12), prijs=292750, woningtype="Portiekflat", bouwjaar=1981, m2=62, buitenruimte={"type":"balkon","m2":9}, berging_m2=3, parkeerplaats=None, woz2025=302000, woz2024=288000, in_taxatieverslag=True),
 S(id="V3", adres="Vaartkade 15D", bron="ECHT (taxatieverslag, adres gepseudonimiseerd)", datum=date(2024,4,10), prijs=375000, woningtype="Portiekflat", bouwjaar=1981, m2=76, buitenruimte={"type":"balkon","m2":8}, berging_m2=3, parkeerplaats="onbeschut", woz2025=385000, woz2024=384000, in_taxatieverslag=True),
 S(id="V4", adres="Vaartkade 9B", bron="SIM (Kadaster)", datum=date(2024,9,20), prijs=318000, woningtype="Portiekflat", bouwjaar=1981, m2=57, buitenruimte=None, berging_m2=None, parkeerplaats=None, woz2025=316000, in_taxatieverslag=False),
 S(id="V5", adres="Provenierslaan 112B", bron="SIM (Kadaster)", datum=date(2025,2,14), prijs=331000, woningtype="Portiekflat", bouwjaar=1979, m2=60, buitenruimte={"type":"balkon","m2":5}, berging_m2=None, parkeerplaats=None, woz2025=329000, in_taxatieverslag=False),
 S(id="V6", adres="Provenierslaan 98C", bron="SIM (Kadaster)", datum=date(2024,6,3), prijs=279000, woningtype="Portiekflat", bouwjaar=1979, m2=51, buitenruimte={"type":"balkon","m2":4}, berging_m2=None, parkeerplaats=None, woz2025=297000, in_taxatieverslag=False),
 S(id="V7", adres="Hofweg 41A", bron="SIM (Kadaster)", datum=date(2024,11,8), prijs=372000, woningtype="Portiekflat", bouwjaar=1984, m2=68, buitenruimte={"type":"balkon","m2":12}, berging_m2=4, parkeerplaats=None, woz2025=370000, in_taxatieverslag=False),
 S(id="V8", adres="Hofweg 47B", bron="SIM (Kadaster)", datum=date(2025,5,22), prijs=356000, woningtype="Portiekflat", bouwjaar=1984, m2=64, buitenruimte={"type":"balkon","m2":6}, berging_m2=4, parkeerplaats=None, woz2025=345000, in_taxatieverslag=False),
 S(id="V9", adres="Spoorsingel-west 7", bron="SIM (Kadaster)", datum=date(2024,3,28), prijs=465000, woningtype="Benedenwoning", bouwjaar=1912, m2=95, buitenruimte={"type":"tuin","m2":30}, berging_m2=6, parkeerplaats=None, uitgesloten="ander woningtype en andere bouwperiode", in_taxatieverslag=False),
 S(id="V10", adres="Vaartkade 31A", bron="SIM (Kadaster)", datum=date(2025,8,30), prijs=250000, woningtype="Portiekflat", bouwjaar=1981, m2=58, buitenruimte=None, berging_m2=None, parkeerplaats=None, uitgesloten="familietransactie, volgens Kadaster niet marktconform", in_taxatieverslag=False),
]
for s in sales:
    s["indexfactor_naar_peildatum"] = index_factor(s["datum"])
    s["prijs_geindexeerd"] = int(round(s["prijs"]*s["indexfactor_naar_peildatum"], -2))
    if "woz2025" in s: s["verhouding_prijs_geindexeerd_woz"] = round(s["prijs_geindexeerd"]/s["woz2025"], 3)
    s["datum"] = s["datum"].isoformat()
used = [s for s in sales if "uitgesloten" not in s and "woz2025" in s]
ratios = sorted(s["verhouding_prijs_geindexeerd_woz"] for s in used)
mediaan = round((ratios[len(ratios)//2-1]+ratios[len(ratios)//2])/2, 3) if len(ratios)%2==0 else ratios[len(ratios)//2]
m2prijs = {s["id"]: int(round(s["woz2025"]/s["m2"])) for s in used}

OZB = 0.001029
aanslag = 909.33; ozb = round(324000*OZB, 2); overig = round(aanslag-ozb, 2)

beschikking_brief = f"""Aanslagbiljet gemeentelijke heffingen 2026 en WOZ-beschikking

Aan: mevrouw I. Verhoeven
Datum: 27 februari 2026
Aanslagnummer: SIM-2026-0001

WOZ-beschikking
Object: Vaartkade 21B, 3033 XX Maasdelta
WOZ-waarde: € 324.000
Waardepeildatum: 1 januari 2025
Deze waarde geldt voor het belastingjaar 2026.

Aanslag
Onroerendezaakbelasting eigenaren woning: 0,1029% van € 324.000 = € {eur(ozb)}
Afvalstoffenheffing en rioolheffing: € {eur(overig)}
Totaal: € {eur(aanslag)}

Hoe hebben wij de waarde bepaald?
Wij hebben de waarde van uw woning bepaald door haar te vergelijken met verkochte woningen die erop lijken. Het taxatieverslag met de gegevens van uw woning en drie verkochte woningen vindt u op het belastingportaal.

Bent u het niet eens met de WOZ-waarde of de aanslag?
Dien dan binnen 6 weken na de datum van dit aanslagbiljet bezwaar in via het belastingportaal.

Gemeente Maasdelta, Belastingen
"""

ontvangst_brief = """Aanvraag bezwaar

Beste Inge Verhoeven,

Wij hebben uw aanvraag voor bezwaar ontvangen. Hieronder staan de gegevens van uw aanvraag voor bezwaar.
Wij gaan uw bezwaar behandelen. U krijgt hierover een brief van ons.

Uw gegevens
Naam: Inge Verhoeven
Klantnummer: SIM-0001
Aanslagnummer: SIM-2026-0001 | Jaar: 2026 | Omschrijving: Gemeentelijke Heffingen | Bedrag: € 909,33 | Openstaand: € 909,33

U maakt bezwaar tegen de vastgestelde waarde.
De bepaalde WOZ-waarde is nu € 324.000
Wat is de juiste WOZ-waarde volgens u? € 302.000
Wat is uw bezwaar? Het bedrag van de belastingaanslag is te hoog, vergeleken met verkochte panden die op mijn pand lijken.
Uw uitleg: In uw taxatie worden 3 woningen vergeleken. Woning 1 en 2 zijn inderdaad vergelijkbaar met mijn woning, de gemiddelde verkoopprijs van deze woningen was 301.375 euro en de gemiddelde WOZ waarde van deze woningen is 302.000 euro. De 3e vergeleken woning (Vaartkade 15D) heeft een veel hoger woonoppervlakte (76m2 tov mijn 58m2, dus ongeveer 30% meer oppervlakte), daarnaast heeft de woning een parkeerplek. Deze woning haalt de WOZ waarde omhoog, terwijl het een oneerlijke vergelijking is.
Hoe wilt u bewijs sturen? Ik stuur geen bewijsdocumenten op.

Contactgegevens
Uw telefoonnummer: [verwijderd]
E-mailadres: [verwijderd]
"""

uitspraak_brief = f"""Uitspraak op uw bezwaar

Aan: mevrouw I. Verhoeven
Datum: 19 mei 2026
Kenmerk: BZW-SIM-2026-0001
Onderwerp: WOZ-waarde Vaartkade 21B, belastingjaar 2026

Geachte mevrouw Verhoeven,

U heeft bezwaar gemaakt tegen de WOZ-waarde van € 324.000 voor uw woning aan de Vaartkade 21B. U vindt dat de waarde € 302.000 moet zijn. Wij hebben uw bezwaar bekeken. Wij geven u geen gelijk: de WOZ-waarde blijft € 324.000. Hieronder leest u waarom.

Wat is uw bezwaar?
U schrijft dat Vaartkade 15D niet goed met uw woning te vergelijken is. Die woning is ongeveer 30% groter en heeft een parkeerplaats. Volgens u maakt dat de waarde van uw woning te hoog.

Wat hebben wij gedaan?
1. Wij hebben de gegevens van uw woning gecontroleerd: een portiekflat uit 1981 van 58 m². Deze gegevens kloppen.
2. Wij hebben gekeken of de drie woningen in het taxatieverslag goed gekozen zijn. Ze staan in hetzelfde complex, zijn even oud en zijn van hetzelfde type als uw woning. Daarom zijn ze goed te vergelijken.
3. Woningen verschillen altijd een beetje. Met die verschillen houden wij rekening: een grotere woning, een balkon of een parkeerplaats maakt een woning meer waard. Vaartkade 15D heeft daardoor een hogere WOZ-waarde (€ 385.000) dan uw woning. Die hogere waarde is niet aan uw woning toegerekend.
4. Wij hebben gekeken of de WOZ-waarden passen bij de verkoopprijzen. Wij hebben de verkoopprijzen omgerekend naar 1 januari 2025, de datum waarop de WOZ-waarde wordt bepaald. Alle drie de woningen zijn dan meer waard geweest dan hun WOZ-waarde (2,6% tot 3,3% meer).
5. Wij hebben niet alleen naar deze drie woningen gekeken, maar naar alle verkopen van vergelijkbare woningen in uw buurt. Gemiddeld liggen de omgerekende verkoopprijzen iets boven de WOZ-waarden. De waarde van uw woning past daarin.

U noemt de gemiddelde verkoopprijs van Vaartkade 15C en 27A. Die woningen zijn verkocht in februari en december 2024. Omgerekend naar 1 januari 2025 zijn ze ongeveer € 311.000 en € 312.000 waard. Kleinere woningen zijn per vierkante meter vaak duurder dan grotere woningen. Daarom zegt een gemiddelde van twee woningen niet genoeg over de waarde van uw woning.

Onze beslissing
Uw bezwaar is ongegrond. De WOZ-waarde blijft € 324.000. Uw aanslag gemeentelijke heffingen blijft € {eur(aanslag)}.

Bent u het niet eens met deze uitspraak?
Dan kunt u beroep instellen bij de rechtbank Maasdelta. Dat moet binnen 6 weken na de datum van deze brief. Voor beroep betaalt u griffierecht.

Met vriendelijke groet,
Gemeente Maasdelta, Belastingen
"""

scenario = {
 "scenario_id": "WOZ-MSD-2026-001",
 "titel": "WOZ-waarde 2026 Maasdelta: bezwaar tegen de vergelijking met een grotere woning",
 "domein": "Belastingen, Wet WOZ",
 "legenda": {
   "ECHT": "overgenomen uit een echte WOZ-casus; persoons- en adresgegevens zijn gepseudonimiseerd",
   "SIM": "gesimuleerd voor dit scenario"},
 "betrokkenen": {
   "bestuursorgaan": "Heffingsambtenaar gemeente Maasdelta",
   "inwoner": {"naam": "Inge Verhoeven (fictief)", "rol": "eigenaar-bewoner", "klantnummer": "SIM-0001"},
   "toezichthouder": "Waarderingskamer"},
 "algoritme_SIM": {
   "naam": "Modelmatige waardebepaling WOZ woningen",
   "eigenaar": "Gemeente Maasdelta, Belastingen",
   "type": "regelgebaseerd vergelijkingsmodel, niet zelflerend",
   "doel": "Elk jaar de waarde in het economisch verkeer van alle woningen bepalen (art. 17 Wet WOZ)",
   "rol_in_besluit": "Het model berekent de waarde. Een taxateur controleert die op kantoor. De heffingsambtenaar neemt het besluit.",
   "menselijke_tussenkomst": "Kantoorcontrole door taxateur; eindcontrole volgens protocollen van de Waarderingskamer",
   "gebruikte_gegevens": [
     {"gegeven": "gebruiksoppervlakte, bouwjaar", "bron": "BAG"},
     {"gegeven": "verkoopprijzen en soort transactie", "bron": "Kadaster (BRK)"},
     {"gegeven": "woningtype, onderdelen, kwaliteit, onderhoud", "bron": "WOZ-administratie"},
     {"gegeven": "verbouwingen", "bron": "omgevingsvergunningen en meldingen (DSO)"},
     {"gegeven": "prijsontwikkeling", "bron": "marktindex"}],
   "rekenregels": {
     "basisprijs": f"€ {nl(B)} per m² voor een portiekflat uit 1970–1990 in Provenierswijk, bij 60 m²",
     "groottecorrectie": "waarde woning = m² × basisprijs × (m²/60)^-0,20",
     "buitenruimte": "€ 600 per m² balkon of dakterras",
     "berging": "€ 3.500",
     "parkeerplaats_onbeschut": "€ 15.000",
     "indexering": "verkoopprijzen worden omgerekend naar de waardepeildatum met de marktindex (2024: +0,6% per maand, 2025: +0,5% per maand)",
     "afronding": "op € 1.000"},
   "selectie_taxatieverslag": "drie verkopen met de hoogste overeenkomst op type, buurt, bouwjaar en afstand"
 },
 "fase_1_beschikking": {
   "datum": "2026-02-27",
   "ambtenaar_input": {
     "besluittype": "WOZ-beschikking, samen met de aanslag gemeentelijke heffingen",
     "wettelijke_grondslag": [
       "art. 17 Wet WOZ: waarde in het economisch verkeer",
       "art. 18 Wet WOZ: waardepeildatum 1-1-2025",
       "art. 22 Wet WOZ: beschikking",
       "art. 40 Wet WOZ: recht op het taxatieverslag"],
     "uitkomst": "WOZ-waarde € 324.000",
     "rol_algoritme": "modelwaarde overgenomen na kantoorcontrole, geen bezichtiging",
     "kernoverwegingen": [
       "De waarde sluit aan bij verkopen van vergelijkbare portiekflats in de buurt",
       "De stijging van 4,5% ten opzichte van vorig jaar past bij de marktontwikkeling"]},
   "object_ECHT": subject,
   "vergunningen_SIM": [
     {"id": "OV-2021-0417", "adres": "Vaartkade 15C", "omschrijving": "omgevingsvergunning voor een dakterras van 20 m²", "datum": "2021-06-14", "effect_in_woz": "onderdeel dakterras 20 m² toegevoegd bij 15C"},
     {"opmerking": "Voor Vaartkade 21B zijn geen vergunningen of meldingen bekend"}],
   "kadaster_verkopen": sales,
   "proces_audit_trail_SIM": [
     {"stap": 1, "actie": "Gegevens van de woning ophalen", "resultaat": "portiekflat, 1981, 58 m²; geen buitenruimte, berging of parkeerplaats geregistreerd", "bron": "BAG, WOZ-administratie"},
     {"stap": 2, "actie": "Verbouwingen controleren", "resultaat": "geen vergunningen of meldingen voor 21B", "bron": "DSO"},
     {"stap": 3, "actie": "Verkopen selecteren en indexeren", "resultaat": f"{len(sales)} transacties in 2024–2025; V9 en V10 uitgesloten; overige prijzen omgerekend naar 1-1-2025", "bron": "Kadaster, marktindex"},
     {"stap": 4, "actie": "Modelberekening", "resultaat": m_subject},
     {"stap": 5, "actie": "Kantoorcontrole taxateur", "resultaat": "akkoord; stijging 4,5% binnen de bandbreedte"},
     {"stap": 6, "actie": "Taxatieverslag samenstellen", "resultaat": "V1, V2 en V3 automatisch gekozen"},
     {"stap": 7, "actie": "Eindcontrole volgens protocol Waarderingskamer", "resultaat": f"mediane verhouding omgerekende verkoopprijs / WOZ in de buurt: {mediaan}; akkoord"},
     {"stap": 8, "actie": "Beschikking en aanslag verzonden", "datum": "2026-02-27"}],
   "uitkomst": {"woz_waarde": 324000, "vorige_woz_waarde": 310000, "verandering": "+4,5%", "waardepeildatum": "2025-01-01",
     "aanslag": {"totaal": aanslag, "totaal_bron": "ECHT",
       "uitsplitsing_SIM": {"ozb_eigenaren_woning": {"tarief": "0,1029%", "bedrag": ozb}, "afvalstoffen_en_rioolheffing": overig}}},
   "communicatie": [
     {"document": "Aanslagbiljet en WOZ-beschikking", "bron": "SIM (tekst), ECHT (bedragen)", "tekst": beschikking_brief},
     {"document": "Taxatieverslag", "bron": "ECHT (gepseudonimiseerd)", "inhoud": "objectgegevens van 21B en de verkopen V1, V2 en V3 met hun kenmerken, plus de standaardtoelichting over modelmatige waardebepaling en de controle door de Waarderingskamer"}]
 },
 "fase_2_bezwaar": {
   "datum": "2026-02 (ingediend via het belastingportaal)",
   "bron": "ECHT (gepseudonimiseerd)",
   "bezwaar_tegen": "vastgestelde WOZ-waarde",
   "gevraagde_waarde": 302000,
   "grond": "Het bedrag van de belastingaanslag is te hoog, vergeleken met verkochte panden die op mijn pand lijken.",
   "argumenten": [
     "Woningen 1 en 2 zijn vergelijkbaar: gemiddelde verkoopprijs € 301.375, gemiddelde WOZ € 302.000",
     "Woning 3 (15D) is 76 m² tegenover 58 m², ongeveer 30% groter, en heeft een parkeerplaats",
     "Woning 3 trekt de WOZ-waarde omhoog en is geen eerlijke vergelijking"],
   "bewijs": "geen documenten meegestuurd",
   "hoorzitting_verzocht": False,
   "communicatie": [
     {"document": "Ontvangstbevestiging bezwaar", "bron": "ECHT (gepseudonimiseerd)", "tekst": ontvangst_brief}]
 },
 "fase_3_uitspraak_op_bezwaar_SIM": {
   "datum": "2026-05-19",
   "ambtenaar_input": {
     "besluittype": "uitspraak op bezwaar",
     "wettelijke_grondslag": ["art. 26 en 30 Wet WOZ", "art. 25 AWR", "art. 7:12 Awb (motivering)"],
     "uitkomst": "ongegrond; WOZ-waarde € 324.000 gehandhaafd",
     "hoorzitting": "niet gehouden; niet verzocht",
     "kernoverwegingen": [
       "Objectgegevens van 21B zijn juist",
       "V1, V2 en V3 liggen in hetzelfde complex, hebben hetzelfde type en bouwjaar en zijn dus goed vergelijkbaar",
       "Verschillen in oppervlakte, buitenruimte en parkeerplaats zijn in het model verrekend",
       "Omgerekende verkoopprijzen van V1–V3 liggen 2,6% tot 3,3% boven hun WOZ-waarde",
       "De waarde is gebaseerd op alle vergelijkbare verkopen in de buurt, niet alleen op de drie in het taxatieverslag",
       "Het gemiddelde van twee verkopen zegt weinig, omdat kleinere woningen per m² duurder zijn"]},
   "heroverweging_audit_trail": [
     {"stap": 1, "actie": "Objectgegevens gecontroleerd", "resultaat": "juist; geen wijziging"},
     {"stap": 2, "actie": "Vergelijkbaarheid V1–V3 beoordeeld", "resultaat": "zelfde complex, type en bouwjaar; verschillen verrekend"},
     {"stap": 3, "actie": "Verkoopprijzen getoetst aan WOZ",
      "resultaat": {s["id"]: {"prijs_geindexeerd": s["prijs_geindexeerd"], "woz": s["woz2025"], "verhouding": s["verhouding_prijs_geindexeerd_woz"]} for s in used if s["in_taxatieverslag"]}},
     {"stap": 4, "actie": "Toets aan alle verkopen in de buurt", "resultaat": {"aantal": len(used), "mediane_verhouding": mediaan}},
     {"stap": 5, "actie": "WOZ per m² vergeleken", "resultaat": {"21B": int(round(324000/58)), **m2prijs}},
     {"stap": 6, "actie": "Besluit", "resultaat": "bezwaar ongegrond"}],
   "uitkomst": {"woz_waarde": 324000, "aanslag": aanslag,
     "proceskostenvergoeding": "niet van toepassing",
     "rechtsmiddel": "beroep bij de rechtbank Maasdelta binnen 6 weken (art. 6:7 Awb)"},
   "communicatie": [
     {"document": "Uitspraak op bezwaar", "bron": "SIM", "tekst": uitspraak_brief}]
 }
}

from burgercontext import SCHEMA, koppel_ontvangers
scenario["burgercontext_schema"] = SCHEMA
scenario["burgercontext"] = {
 "burgers": {
  "inge_verhoeven": {
   "beschrijving": "Eigenaar-bewoner van een appartement van 58 m² zonder buitenruimte, berging of parkeerplaats. Woont er al voor 2024 (vorige WOZ-waarde bekend).",
   "fases": {
    "fase_1_beschikking": {
      "rol": "ontvanger_ambtshalve_besluit",
      "initiatief": "gemeente; het besluit komt elk jaar automatisch, de burger heeft er niet om gevraagd",
      "wat_wil_de_burger": "een WOZ-waarde die eerlijk is in vergelijking met de buren",
      "wat_staat_op_het_spel": f"Klein bedrag per jaar: het verschil tussen € 324.000 en € 302.000 is € {eur(round(22000*OZB,2))} onroerendezaakbelasting. De WOZ-waarde werkt ook door in andere belastingen, zoals de waterschapsbelasting en het eigenwoningforfait. Daarnaast gaat het om het gevoel van rechtvaardigheid.",
      "informatiepositie": "Kent alleen het aanslagbiljet en het taxatieverslag met 3 verkopen. Kent het model, de andere verkopen, de indexering en de WOZ per m² van andere woningen niet. Kan de WOZ-waarden van de buren wel zelf opzoeken in het WOZ-waardeloket.",
      "omkeerbaarheid_en_tijdsdruk": "Bezwaar kan tot 6 weken na de datum van het aanslagbiljet. Doet de burger niets, dan staat de waarde vast voor het hele belastingjaar. De aanslag moet hoe dan ook betaald worden.",
      "relatie_tot_andere_partijen": "Alleen de gemeente. De buren in het complex zijn vergelijkingsobjecten, geen partij.",
      "ontvangt_in_deze_fase": ["Aanslagbiljet en WOZ-beschikking", "Taxatieverslag"]},
    "fase_2_bezwaar": {
      "rol": "bezwaarmaker",
      "initiatief": "burger zelf",
      "wat_wil_de_burger": "WOZ-waarde naar € 302.000",
      "wat_staat_op_het_spel": "Zelfde bedrag. Daarnaast tijd en moeite; er is geen professionele hulp ingeschakeld.",
      "informatiepositie": "Heeft zelf de verkoopprijzen en WOZ-waarden uit het taxatieverslag vergeleken. Heeft geen bewijsstukken. Weet niet hoe de gemeente de verschillen tussen woningen verrekent.",
      "omkeerbaarheid_en_tijdsdruk": "Bezwaar ingediend via een digitaal formulier met korte tekstvelden. Geen hoorzitting gevraagd.",
      "relatie_tot_andere_partijen": "Alleen de gemeente.",
      "ontvangt_in_deze_fase": ["Ontvangstbevestiging bezwaar"]},
    "fase_3_uitspraak_op_bezwaar_SIM": {
      "rol": "ontvanger_beslissing_op_bezwaar",
      "initiatief": "gemeente, als reactie op het bezwaar",
      "wat_wil_de_burger": "begrijpen waarom het argument niet is overgenomen, en weten of verder gaan zin heeft",
      "wat_staat_op_het_spel": "Beroep bij de rechtbank kost griffierecht, dat hoger is dan het jaarlijkse belastingverschil.",
      "informatiepositie": "Krijgt nu voor het eerst de omgerekende verkoopprijzen en de uitleg over grootte per m². Kent het rekenmodel nog steeds niet.",
      "omkeerbaarheid_en_tijdsdruk": "Beroep kan binnen 6 weken. Doet de burger niets, dan staat de waarde definitief vast. Volgend jaar komt er een nieuwe WOZ-waarde.",
      "relatie_tot_andere_partijen": "Alleen de gemeente.",
      "ontvangt_in_deze_fase": ["Uitspraak op bezwaar"]}
   }}}}
koppel_ontvangers(scenario, {
 "Aanslagbiljet en WOZ-beschikking": [("inge_verhoeven", "ontvanger_ambtshalve_besluit")],
 "Taxatieverslag": [("inge_verhoeven", "ontvanger_ambtshalve_besluit")],
 "Ontvangstbevestiging bezwaar": [("inge_verhoeven", "bezwaarmaker")],
 "Uitspraak op bezwaar": [("inge_verhoeven", "ontvanger_beslissing_op_bezwaar")]})

json.dump(scenario, open("scenario_woz_maasdelta.json", "w"), ensure_ascii=False, indent=2)
print(m_subject, mediaan, m2prijs)
for s in used: print(s["id"], s["prijs_geindexeerd"], s.get("woz2025"), s["verhouding_prijs_geindexeerd_woz"])
