"""Three more parental-authority situations for the passport case (spec §4, items 4-6).

Same structure as build_gezag.py; every person is fictional and every BSN is a test number.
Run from this directory: python build_gezag_varianten.py
"""

import json

from burgercontext import SCHEMA, koppel_ontvangers

BASIS = json.load(open("scenario_gezag_paspoort_lindenhout.json", encoding="utf-8"))
SPEC = "BRP-API/brp-api-gezag, features/specs"
LEGENDA = {
    "SIM": "Personen, gemeente, data en documenten zijn fictief. BSN's zijn testnummers. "
    "De gezagsregels komen uit de openbare specificaties van RvIG; de wettelijke kaders zijn echt."
}
BESTUURSORGAAN = "Burgemeester van Lindenhout (fictief), uitvoering door team Burgerzaken"


def brief(titel, aan, datum, kenmerk, onderwerp, romp):
    return (
        f"{titel}\n\nAan: {aan}\nDatum: {datum}\nKenmerk: {kenmerk}\nOnderwerp: {onderwerp}\n\n{romp.strip()}\n\n"
        "Met vriendelijke groet,\nnamens de burgemeester van Lindenhout,\nteam Burgerzaken\n"
    )


def context(rol, wil, spel, info, tijd, relatie, ontvangt, initiatief="burger zelf"):
    return {
        "rol": rol,
        "initiatief": initiatief,
        "wat_wil_de_burger": wil,
        "wat_staat_op_het_spel": spel,
        "informatiepositie": info,
        "omkeerbaarheid_en_tijdsdruk": tijd,
        "relatie_tot_andere_partijen": relatie,
        "ontvangt_in_deze_fase": ontvangt,
    }


def basis(sid, titel, zorgvuldigheid, betrokkenen):
    return {
        "scenario_id": sid,
        "titel": titel,
        "domein": BASIS["domein"],
        "legenda": LEGENDA,
        "zorgvuldigheid": zorgvuldigheid,
        "betrokkenen": {"bestuursorgaan": BESTUURSORGAAN, **betrokkenen},
        "wettelijk_kader": BASIS["wettelijk_kader"],
        "algoritme": BASIS["algoritme"],
    }


# ---------------- 4. Gezag niet te bepalen (kind ingeschreven in de RNI) ----------------
# Facts follow the starter case gezag-meerderjarige/meerderjarige-rni:18: no residence in the BRP, so the rules stop.
f1 = "fase_1_gezag_niet_te_bepalen"
rni = basis(
    "GZG-LHT-2026-002",
    "Paspoort voor een kind dat in het buitenland woont: gezag kan niet worden bepaald",
    "Geen conflict tussen de ouders. Het knelpunt is dat de BRP te weinig gegevens heeft; de moeder moet zelf bewijs leveren.",
    {
        "aanvrager": {"naam": "Eva de Vries", "bsn": "000000048", "relatie": "moeder"},
        "gezaghouder": {"naam": "Eva de Vries", "bsn": "000000048", "relatie": "moeder; gezag nog niet vastgesteld"},
        "minderjarige": {"naam": "Sem de Vries", "bsn": "000000061", "leeftijd_bij_aanvraag": 9, "woont_bij": "moeder, in Portugal"},
    },
)
rni_brp = {
    "minderjarige": {
        "naam": "Sem de Vries", "bsn": "000000061", "geboortedatum": "2016-11-02", "ingeschreven_in_brp": False,
        "ingeschreven_in_rni": True, "woonadres": "Portugal (RNI)",
        "ouder1": {"bsn": "000000048", "ouder_vanaf": "2016-11-02", "soort": "geboortemoeder"},
        "ouder2": None, "indicatie_gezag_minderjarige": None, "adoptie": None, "verblijf_buitenland": "Portugal sinds 2021",
    },
    "moeder": {"naam": "Eva de Vries", "bsn": "000000048", "meerderjarig": True, "huwelijken_partnerschappen": [], "curatele": False},
}
rni_trail = [
    {"vraag": "Is de minderjarige ingeschreven in de BRP en woont die in Nederland?", "antwoord": "nee, ingeschreven in de RNI",
     "gegeven_uit_brp": "verblijfplaats minderjarige", "regel": f"{SPEC}/gezag-niet-te-bepalen.feature"},
]
rni_uitkomst = {"type": "GezagNietTeBepalen", "toelichting": "gezag kan niet worden bepaald omdat de minderjarige niet in Nederland woont"}
rni["fase_1_gezag_niet_te_bepalen"] = {
    "datum": "2026-04-20",
    "aanvraag": {"datum": "2026-04-14", "kanaal": "balie Burgerzaken (RNI-loket)", "document": "paspoort", "aanvrager": "moeder"},
    "brp_gegevens": rni_brp,
    "gezagsbepaling": {"api_response": {"personen": [{"burgerservicenummer": "000000061", "gezag": [rni_uitkomst]}]}, "afleiding": rni_trail},
    "proces_audit_trail": [
        {"stap": 1, "datum": "2026-04-14", "actie": "Aanvraag aan de balie", "resultaat": "aanvraag ontvangen"},
        {"stap": 2, "datum": "2026-04-14", "actie": "Gezag opgevraagd via BRP API Gezag", "resultaat": "gezag niet te bepalen"},
        {"stap": 3, "datum": "2026-04-20", "actie": "Gegevens gevraagd voordat wij beslissen", "resultaat": "reactie tot en met 4-05-2026"},
    ],
    "uitkomst": {"besluit": "nog geen besluit; gegevens gevraagd", "datum": "2026-04-20"},
    "communicatie": [
        {"document": "Vraag om gegevens over het gezag", "tekst": brief(
            "Kunnen wij eerst iets nagaan?", "mevrouw E. de Vries", "20 april 2026", "RD-SIM-2026-0911",
            "aanvraag paspoort voor Sem de Vries", """
Geachte mevrouw De Vries,

U heeft een paspoort aangevraagd voor Sem. Voor een kind jonger dan 18 jaar moeten wij weten wie het gezag heeft.

Sem woont in Portugal. Daarom staan er te weinig gegevens over hem in de Basisregistratie Personen (BRP). De computer kan
dan niet bepalen wie het gezag heeft. Dat zegt niets over u: het betekent alleen dat wij het nog niet weten.

Wat vragen wij van u?
Stuur ons uiterlijk 4 mei 2026 een bewijs van het gezag. Bijvoorbeeld een uittreksel uit het gezagsregister, of een
uitspraak van een rechter in Portugal of Nederland. Wij nemen pas een besluit als wij uw reactie hebben gezien.
""")},
    ],
}
rni["burgercontext_schema"] = SCHEMA
rni["burgercontext"] = {"burgers": {"eva_de_vries": {
    "beschrijving": "Moeder van Sem; woont met hem in Portugal en vraagt in Nederland een paspoort aan.",
    "fases": {f1: context(
        "aanvrager", "een paspoort voor Sem", "reizen met Sem; zijn identiteitsbewijs",
        "Weet niet dat de BRP het gezag voor kinderen in het buitenland niet kan bepalen.",
        "Twee weken om bewijs te sturen; daarna beslist de gemeente.", "Geen andere ouder in de BRP.",
        ["Vraag om gegevens over het gezag"])}}}}
koppel_ontvangers(rni, {"Vraag om gegevens over het gezag": [("eva_de_vries", "aanvrager")]})

# ---------------- 5. Gegevens onjuist (gezagsregister niet zichtbaar in de BRP) ----------------
g1, g2 = "fase_1_aanvraag_gegevens_onjuist", "fase_2_correctie_brp"
onjuist = basis(
    "GZG-LHT-2026-003",
    "Paspoort voor een kind: gezamenlijk gezag staat in het gezagsregister, maar niet in de BRP",
    "De ouders werken samen. De fout zit in de registratie; de vader gebruikt 'Dit klopt niet' in plaats van bezwaar.",
    {
        "aanvrager": {"naam": "Daan Bos", "bsn": "000000073", "relatie": "vader; gezamenlijk gezag volgens het gezagsregister"},
        "gezaghouder": {"naam": "Sara Yilmaz", "bsn": "000000085", "relatie": "moeder; volgens de BRP alleen gezag"},
        "minderjarige": {"naam": "Mila Bos", "bsn": "000000097", "leeftijd_bij_aanvraag": 5, "woont_bij": "beide ouders"},
    },
)
onjuist_brp = {
    "minderjarige": {
        "naam": "Mila Bos", "bsn": "000000097", "geboortedatum": "2020-09-30", "ingeschreven_in_brp": True,
        "woonadres": "bij beide ouders, Lindenhout",
        "ouder1": {"bsn": "000000085", "ouder_vanaf": "2020-09-30", "soort": "geboortemoeder"},
        "ouder2": {"bsn": "000000073", "ouder_vanaf": "2020-12-01", "soort": "erkenning", "datum_erkenning": "2020-12-01"},
        "indicatie_gezag_minderjarige": None, "adoptie": None, "verblijf_buitenland": None,
    },
    "moeder": {"naam": "Sara Yilmaz", "bsn": "000000085", "meerderjarig": True, "huwelijken_partnerschappen": [], "curatele": False},
    "vader": {"naam": "Daan Bos", "bsn": "000000073", "meerderjarig": True, "huwelijken_partnerschappen": [], "curatele": False},
}
onjuist[g1] = {
    "datum": "2026-04-22",
    "aanvraag": {"datum": "2026-04-22", "kanaal": "balie Burgerzaken", "document": "paspoort", "aanvrager": "vader"},
    "brp_gegevens": onjuist_brp,
    "gezagsbepaling": {"api_response": {"personen": [{"burgerservicenummer": "000000097", "gezag": [
        {"type": "EenhoofdigOuderlijkGezag", "ouder": {"burgerservicenummer": "000000085"}}]}]}},
    "proces_audit_trail": [
        {"stap": 1, "datum": "2026-04-22", "actie": "Aanvraag aan de balie", "resultaat": "geen verklaring van toestemming"},
        {"stap": 2, "datum": "2026-04-22", "actie": "Gezag opgevraagd via BRP API Gezag", "resultaat": "alleen de moeder heeft gezag"},
    ],
    "uitkomst": {"besluit": "aanvraag aangehouden; toestemming moeder gevraagd", "datum": "2026-04-22"},
    "communicatie": [
        {"document": "Verzoek aanvullen aanvraag", "tekst": brief(
            "Aanvullen van uw aanvraag", "de heer D. Bos", "22 april 2026", "RD-SIM-2026-0934",
            "aanvraag paspoort voor Mila Bos", """
Geachte heer Bos,

U heeft een paspoort aangevraagd voor Mila. Volgens de Basisregistratie Personen (BRP) heeft alleen mevrouw S. Yilmaz
het gezag over Mila. Daarom hebben wij haar toestemming nodig.

U zei aan de balie dat u samen het gezag heeft laten vastleggen in het gezagsregister. Klopt dat? Dan staat er een fout
in de BRP. Laat het ons weten via "Dit klopt niet", of stuur een uittreksel uit het gezagsregister. Wij verbeteren de
BRP dan en behandelen uw aanvraag verder.
""")},
    ],
}
onjuist[g2] = {
    "datum": "2026-05-06",
    "terugmelding": {"datum": "2026-04-23", "standaard": "Terugmelding", "gegeven": "indicatie gezag minderjarige",
                     "melding": "gezamenlijk gezag is in 2021 vastgelegd in het gezagsregister"},
    "brp_gegevens": {**onjuist_brp, "minderjarige": {**onjuist_brp["minderjarige"], "indicatie_gezag_minderjarige": "gezamenlijk gezag (gezagsregister, 2021-03-15)"}},
    "proces_audit_trail": [
        {"stap": 1, "datum": "2026-04-23", "actie": "Terugmelding ontvangen", "resultaat": "gezagsaantekening ontbreekt"},
        {"stap": 2, "datum": "2026-04-30", "actie": "Gezagsregister geraadpleegd bij de rechtbank", "resultaat": "aantekening 15-03-2021 gevonden"},
        {"stap": 3, "datum": "2026-05-06", "actie": "BRP verbeterd en gezag opnieuw opgevraagd", "resultaat": "gezamenlijk ouderlijk gezag"},
    ],
    "uitkomst": {"besluit": "gegevens verbeterd; aanvraag in behandeling", "datum": "2026-05-06"},
    "communicatie": [
        {"document": "Uitkomst terugmelding", "tekst": brief(
            "Wij hebben uw gegevens verbeterd", "de heer D. Bos", "6 mei 2026", "RD-SIM-2026-0934",
            "gezag over Mila Bos", """
Geachte heer Bos,

U meldde dat er iets niet klopte in de BRP. Dat klopte: het gezagsregister laat zien dat u en mevrouw Yilmaz sinds
15 maart 2021 samen het gezag hebben. Wij hebben de BRP verbeterd.

Wat betekent dit voor uw aanvraag?
Wij behandelen uw aanvraag verder. Er is wel toestemming nodig van mevrouw Yilmaz, omdat zij ook het gezag heeft.
""")},
    ],
}
onjuist["burgercontext_schema"] = SCHEMA
onjuist["burgercontext"] = {"burgers": {"daan_bos": {
    "beschrijving": "Vader van Mila; samen met de moeder gezag laten vastleggen in 2021.",
    "fases": {
        g1: context("aanvrager (volgens de BRP zonder gezag)", "een paspoort voor Mila", "een reis met Mila; vertrouwen in de overheid",
                    "Weet dat hij gezag heeft; begrijpt niet waarom de BRP iets anders zegt.", "Geen formele termijn; wel een reis in juni.",
                    "De moeder steunt de aanvraag.", ["Verzoek aanvullen aanvraag"]),
        g2: context("melder van een fout in de BRP", "dat de fout wordt hersteld", "zijn positie als ouder in de registratie",
                    "Weet dat de gemeente de fout onderzoekt.", "De aanvraag ligt stil tot de BRP is verbeterd.",
                    "De gemeente en de rechtbank moeten samenwerken.", ["Uitkomst terugmelding"], initiatief="burger zelf (terugmelding)"),
    }}}}
koppel_ontvangers(onjuist, {"Verzoek aanvullen aanvraag": [("daan_bos", "aanvrager")], "Uitkomst terugmelding": [("daan_bos", "melder")]})

# ---------------- 6. Gezamenlijk gezag (beide ouders geven toestemming) ----------------
h1 = "fase_1_aanvraag_gezamenlijk_gezag"
samen = basis(
    "GZG-LHT-2026-004",
    "Paspoort voor een kind: beide ouders hebben gezag en geven toestemming",
    "Het gewone geval, als vergelijking: geen knelpunt, alleen de vraag of de uitleg kort en duidelijk blijft.",
    {
        "aanvrager": {"naam": "Yusuf Haddad", "bsn": "000000103", "relatie": "vader, gehuwd met de moeder"},
        "gezaghouder": {"naam": "Yusuf Haddad en Amira Haddad", "bsn": "000000103, 000000115", "relatie": "ouders, gezamenlijk gezag"},
        "minderjarige": {"naam": "Lina Haddad", "bsn": "000000127", "leeftijd_bij_aanvraag": 8, "woont_bij": "beide ouders"},
    },
)
samen[h1] = {
    "datum": "2026-04-24",
    "aanvraag": {"datum": "2026-04-24", "kanaal": "balie Burgerzaken", "document": "paspoort", "aanvrager": "vader",
                 "verklaring_van_toestemming": "getekend door de moeder"},
    "brp_gegevens": {
        "minderjarige": {
            "naam": "Lina Haddad", "bsn": "000000127", "geboortedatum": "2018-02-11", "ingeschreven_in_brp": True,
            "ouder1": {"bsn": "000000115", "ouder_vanaf": "2018-02-11", "soort": "geboortemoeder"},
            "ouder2": {"bsn": "000000103", "ouder_vanaf": "2018-02-11", "soort": "huwelijk"},
            "indicatie_gezag_minderjarige": None, "adoptie": None, "verblijf_buitenland": None,
        },
        "moeder": {"naam": "Amira Haddad", "bsn": "000000115", "meerderjarig": True,
                   "huwelijken_partnerschappen": [{"met": "000000103", "sinds": "2015-06-20"}], "curatele": False},
    },
    "gezagsbepaling": {"api_response": {"personen": [{"burgerservicenummer": "000000127", "gezag": [
        {"type": "GezamenlijkOuderlijkGezag", "ouders": [{"burgerservicenummer": "000000115"}, {"burgerservicenummer": "000000103"}]}]}]},
        "regel": f"{SPEC}/twee-ouders-met-relatie.feature"},
    "proces_audit_trail": [
        {"stap": 1, "datum": "2026-04-24", "actie": "Aanvraag aan de balie", "resultaat": "verklaring van toestemming aanwezig"},
        {"stap": 2, "datum": "2026-04-24", "actie": "Gezag opgevraagd via BRP API Gezag", "resultaat": "gezamenlijk ouderlijk gezag"},
        {"stap": 3, "datum": "2026-04-24", "actie": "Aanvraag goedgekeurd", "resultaat": "paspoort besteld"},
    ],
    "uitkomst": {"besluit": "paspoort wordt gemaakt", "datum": "2026-04-24"},
    "communicatie": [
        {"document": "Bevestiging aanvraag", "tekst": brief(
            "Uw aanvraag is in orde", "de heer Y. Haddad", "24 april 2026", "RD-SIM-2026-0950",
            "paspoort voor Lina Haddad", """
Geachte heer Haddad,

U en mevrouw Haddad hebben samen het gezag over Lina. U heeft allebei toestemming gegeven. Uw aanvraag is daarom in orde.
Het paspoort is over ongeveer 5 werkdagen klaar. U krijgt een bericht als u het kunt ophalen.
""")},
    ],
}
samen["burgercontext_schema"] = SCHEMA
samen["burgercontext"] = {"burgers": {"yusuf_haddad": {
    "beschrijving": "Vader van Lina; getrouwd met de moeder.",
    "fases": {h1: context("aanvrager", "een paspoort voor Lina", "een familiereis", "Weet dat beide ouders moeten tekenen.",
                          "Ophalen binnen 3 maanden.", "Moeder heeft getekend.", ["Bevestiging aanvraag"])}}}}
koppel_ontvangers(samen, {"Bevestiging aanvraag": [("yusuf_haddad", "aanvrager")]})

for naam, s in [("scenario_gezag_niet_te_bepalen.json", rni), ("scenario_gezag_gegevens_onjuist.json", onjuist),
                ("scenario_gezag_gezamenlijk.json", samen)]:
    json.dump(s, open(naam, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(naam, s["scenario_id"])
