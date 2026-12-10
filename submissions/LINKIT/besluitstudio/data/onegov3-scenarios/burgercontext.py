# Gedeeld schema voor de situatie van de burger, herbruikbaar voor elk scenario
SCHEMA = {
 "doel": "Beschrijft de positie van elke burger per fase, zodat een burger-persona-agent kan reageren vanuit die rol. Bevat alleen feiten uit de casus; persoonlijkheid en houding komen uit de persona.",
 "velden": {
   "rol": "ontvanger_ambtshalve_besluit | aanvrager | vergunninghouder | derde_belanghebbende | bezwaarmaker | belanghebbende_bij_bezwaar_van_ander | ontvanger_beslissing_op_bezwaar",
   "initiatief": "wie zette het proces in gang: burger zelf, gemeente, of een ander",
   "wat_wil_de_burger": "gewenste uitkomst in deze fase",
   "wat_staat_op_het_spel": "concreet belang (geld, woning, tijd, gezin, relatie)",
   "informatiepositie": "wat de burger op dit moment weet en wat niet",
   "omkeerbaarheid_en_tijdsdruk": "termijnen, wat al in gang is gezet, wat er gebeurt als de burger niets doet",
   "relatie_tot_andere_partijen": "verhouding tot gemeente en andere burgers in de casus",
   "ontvangt_in_deze_fase": "documenten die de burger in deze fase krijgt"}
}

def koppel_ontvangers(scenario, ontvangers):
    """ontvangers: {documentnaam: [(burger_id, rol), ...]}"""
    for k, v in scenario.items():
        if k.startswith("fase") and isinstance(v, dict):
            for c in v.get("communicatie", []):
                if c["document"] in ontvangers:
                    c["ontvangers"] = [{"burger": b, "rol_bij_ontvangst": r} for b, r in ontvangers[c["document"]]]
