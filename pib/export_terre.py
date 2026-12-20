#!/usr/bin/env python3
"""
export_terre.py
---------------
Export compact pour le site pédagogique « Earth » (https://github.com/fbastin/Earth), dont la
vue « Population » colorie les pays sur un globe et trace leur trajectoire.

Un seul fichier, `export/terre.json`, **versionné** : le site en embarque une copie et, à chaque
chargement, demande à GitHub celui de la branche principale ; il prend le plus récent des deux,
d'après `version`. C'est la seule sortie du dépôt qui soit versionnée, parce qu'elle est lue à
distance.

Contenu, par pays (code ISO3) :

- `pop` : population au 1ᵉʳ juillet, en milliers, de `population.debut` à `population.fin`. C'est la
  variante médiane de l'ONU (World Population Prospects), d'un seul tenant de 1950 à 2050, et non
  la population du pipeline (Banque Mondiale puis FMI), qui ne commence qu'en 2000 ;
- `pop_bas`, `pop_haut` : bornes à 80 % **calibrées** (`pib.population`), à partir de
  `population.fourchette_des`. Elles portent sur la croissance depuis 2024, non sur les
  révisions de la population de départ, qui déplaceraient aussi le passé ;
- `pib` : PIB par habitant en volume, en dollars internationaux constants (parité de pouvoir
  d'achat), de `pib.debut` à `pib.fin` : observé, puis trajectoire du FMI, puis long terme
  (scénario `central_fmi` de `pib.scenarios`). Les scénarios sont en dollars constants au taux de
  change ; ils sont convertis par le rapport des deux volumes à la dernière année observée, qui est
  le même à toute date puisque les deux séries ont la même croissance ;
- `pib_bas`, `pib_haut` : scénarios `bas_elargi` et `haut_elargi`, à partir de `pib.fourchette_des`.
  Ce sont `bas` et `haut`, sauf pour les pays à revenu élevé après l'horizon du FMI : leur
  largeur a un plancher et, au-delà du dernier horizon où la loi de long terme est ajustée,
  ils n'extrapolent plus l'optimisme passé du FMI, qui venait des éditions traversées par la
  crise de 2008 (`pib.scenarios`). Sans cela, la trajectoire centrale du Panama passait
  au-dessus de sa borne haute en 2047.

Une valeur absente vaut `null`. Les pays sans scénario gardent leur seul PIB observé ; ceux que
la Banque Mondiale ne suit pas, leur seule population. `monde.pop` est le total de l'ONU.

`version` est la date d'extraction du rapport, non celle de l'export : relancer l'export sur les
mêmes données réécrit le même fichier, octet pour octet. Elle ne peut toutefois pas précéder
`METHODE`, la date du dernier changement de méthode qui modifie l'export sans nouvelle
extraction : le site garde sa copie tant que celle du dépôt n'est pas strictement plus récente.

    python -m pib.export_terre --data-dir data
"""

import os
import json
import logging
import argparse
from datetime import datetime

import pandas as pd

from pib.gdp_pipeline import unified_csv_path
from pib.scenarios import CACHE, FICHIER_WPP, FICHIER_BORNES_POPULATION

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

FORMAT = 1
SORTIE = os.path.join("export", "terre.json")
DEBUT_POPULATION = 1950
REVISION_WPP = "World Population Prospects 2024"
DERNIERE_ESTIMATION_WPP = 2023        # au-delà, la variante médiane est une projection
MONDE_WPP = "World"
COLONNE_PPA = "GDP_Real_PPP_Per_Capita_Intl_2021"
COLONNE_VOLUME = "GDP_Real_Per_Capita_USD_2015"
SCENARIOS = {"pib": "central_fmi", "pib_bas": "bas_elargi", "pib_haut": "haut_elargi"}
# Dernier changement de méthode qui modifie l'export sans nouvelle extraction (bornes de population
# calibrées sur la croissance, variantes élargies du PIB) ; à avancer au prochain changement de ce genre
METHODE = "2026-12-20T12:00:00-05:00"


def lire_population_onu(chemin: str, debut: int, fin: int) -> tuple:
    """Variante médiane de l'ONU, en milliers : (table pays × année, série du monde)."""
    t = pd.read_csv(chemin, usecols=["ISO3_code", "Location", "Variant", "Time", "PopTotal"], low_memory=False)
    t = t[(t["Variant"] == "Medium") & t["Time"].between(debut, fin)]
    pays = t[t["ISO3_code"].notna()].pivot(index="ISO3_code", columns="Time", values="PopTotal")
    monde = t[t["Location"] == MONDE_WPP].set_index("Time")["PopTotal"].sort_index()
    return pays, monde


def version_export(date_extraction: str, methode: str = METHODE) -> str:
    """La plus récente des deux dates (ISO 8601), telle qu'écrite."""
    return max(date_extraction, methode, key=datetime.fromisoformat)


def lire_version(chemin_meta: str) -> str:
    """Version de l'export : date d'extraction du rapport (`extraction_metadata.json`), jamais avant `METHODE`."""
    with open(chemin_meta, encoding="utf-8") as f:
        return version_export(json.load(f)["date_extraction"])


def liste(valeurs, decimales: int = 0) -> list:
    """Série en liste JSON : arrondie, `None` pour une valeur absente, sans zéros superflus après la fin."""
    sortie = [None if pd.isna(v) else (int(round(v)) if decimales == 0 else round(float(v), decimales))
              for v in valeurs]
    while sortie and sortie[-1] is None:
        sortie.pop()
    return sortie


def construire(unifie: pd.DataFrame, scenarios, population: pd.DataFrame, monde: pd.Series, bornes,
               version: str, edition_weo: str = None) -> dict:
    """
    Le contenu de `terre.json`.

    `scenarios` (table de `pib.scenarios`) et `bornes` (ratios calibrés de `pib.population`) peuvent
    manquer : l'export garde alors l'observé et les trajectoires centrales, sans fourchette.
    """
    annees_pop = list(population.columns)
    debut_pop, fin_pop = int(annees_pop[0]), int(annees_pop[-1])
    pays_reels = unifie[~unifie["is_aggregate"].astype(bool)]
    observe = pays_reels[~pays_reels["is_forecast"].astype(bool)]
    derniere_observee = int(observe["year"].max())
    debut_pib = int(observe["year"].min())
    horizon_fmi = int(pays_reels["year"].max())
    fin_pib = int(scenarios["year"].max()) if scenarios is not None else derniere_observee
    annees_pib = range(debut_pib, fin_pib + 1)
    annees_fourchette_pib = range(derniere_observee + 1, fin_pib + 1)
    debut_bornes = int(bornes["year"].min()) if bornes is not None else None
    annees_bornes = range(debut_bornes, fin_pop + 1) if bornes is not None else []

    ppa = observe.pivot(index="country_code", columns="year", values=COLONNE_PPA)
    noms = pays_reels.drop_duplicates("country_code").set_index("country_code")["country_name"]
    # Rapport PPA / volume au taux de change, à la dernière année où les deux sont connus
    rapports = {}
    for code, g in observe.dropna(subset=[COLONNE_PPA, COLONNE_VOLUME]).groupby("country_code"):
        ligne = g.loc[g["year"].idxmax()]
        if ligne[COLONNE_VOLUME] > 0:
            rapports[code] = ligne[COLONNE_PPA] / ligne[COLONNE_VOLUME]
    trajectoires = {}
    if scenarios is not None:
        s = scenarios[scenarios["scenario"].isin(SCENARIOS.values())]
        for cle, nom in SCENARIOS.items():
            trajectoires[cle] = s[s["scenario"] == nom].pivot(index="country_code", columns="year",
                                                               values="pib_reel_par_habitant_usd_2015")
    ratios = {}
    if bornes is not None:
        for cle, colonne in (("pop_bas", "calibree_basse"), ("pop_haut", "calibree_haute")):
            ratios[cle] = bornes.pivot(index="country_code", columns="year", values=colonne)

    pays = {}
    for code in sorted(set(population.index) | set(ppa.index)):
        fiche = {}
        if code in noms.index:
            fiche["nom"] = noms[code]
        if code in population.index:
            pop = population.loc[code]
            fiche["pop"] = liste(pop.reindex(annees_pop))
            for cle, table in ratios.items():
                if code in table.index:
                    fiche[cle] = liste(pop.reindex(annees_bornes) * table.loc[code].reindex(annees_bornes))
        if code in ppa.index and ppa.loc[code].notna().any():
            serie = ppa.loc[code].reindex(annees_pib)
            if code in rapports and "pib" in trajectoires and code in trajectoires["pib"].index:
                k = rapports[code]
                projete = trajectoires["pib"].loc[code].reindex(annees_pib) * k
                serie = serie.where(serie.notna() | (serie.index <= derniere_observee), projete)
                for cle in ("pib_bas", "pib_haut"):
                    if code in trajectoires[cle].index:
                        fiche[cle] = liste(trajectoires[cle].loc[code].reindex(annees_fourchette_pib) * k)
            fiche["pib"] = liste(serie)
        if "pop" in fiche or "pib" in fiche:
            pays[code] = fiche

    sources = {
        "population": f"Nations unies, {REVISION_WPP}, variante médiane",
        "population_fourchette": "bornes à 80 % de l'ONU, élargies pour contenir 80 % des erreurs passées de ses "
                                 "révisions sur la croissance depuis leur première année (pib-mondial)",
        "pib": "Banque Mondiale (indicateurs du développement dans le monde), puis FMI (Perspectives de l'économie "
               "mondiale" + (f", édition {edition_weo}" if edition_weo else "") + "), puis OCDE (scénario de long terme)",
        "pib_fourchette": "fourchette à 80 % tirée des erreurs passées des prévisions du FMI (pib-mondial)",
        "depot": "https://github.com/fbastin/pib-mondial",
    }
    return {
        "format": FORMAT,
        "version": version,
        "sources": sources,
        "population": {"debut": debut_pop, "fin": fin_pop, "observe_jusqua": DERNIERE_ESTIMATION_WPP,
                       "fourchette_des": debut_bornes, "unite": "milliers d'habitants"},
        "pib": {"debut": debut_pib, "fin": fin_pib, "observe_jusqua": derniere_observee, "horizon_fmi": horizon_fmi,
                "fourchette_des": derniere_observee + 1 if scenarios is not None else None,
                "unite": "dollars internationaux constants de 2021 par habitant (parité de pouvoir d'achat)"},
        "monde": {"pop": liste(monde.reindex(annees_pop))},
        "pays": pays,
    }


def ecrire(contenu: dict, chemin: str) -> bool:
    """Écrit le fichier s'il a changé ; renvoie vrai dans ce cas. Une ligne par pays, pour des diff lisibles."""
    pays = contenu["pays"]
    entete = json.dumps({k: v for k, v in contenu.items() if k != "pays"}, ensure_ascii=False,
                        separators=(",", ":"))
    lignes = ",\n".join(f"{json.dumps(code)}:{json.dumps(fiche, ensure_ascii=False, separators=(',', ':'))}"
                        for code, fiche in pays.items())
    texte = entete[:-1] + ',\n"pays":{\n' + lignes + "\n}}\n"
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            if f.read() == texte:
                return False
    os.makedirs(os.path.dirname(chemin) or ".", exist_ok=True)
    with open(chemin + ".partiel", "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    os.replace(chemin + ".partiel", chemin)
    return True


def derniere_edition_weo(data_dir: str):
    """Dernière édition du WEO archivée, en clair (« octobre 2026 »), ou `None`."""
    index = os.path.join(data_dir, "raw", "weo_archive", "index.csv")
    if not os.path.exists(index):
        return None
    editions = pd.read_csv(index)["edition"].astype(str)
    editions = editions[editions.str.fullmatch(r"[SF]\d{4}")]
    if editions.empty:
        return None
    code = max(editions, key=lambda e: (int(e[1:]), e[0] == "F"))
    return f"{'avril' if code[0] == 'S' else 'octobre'} {code[1:]}"


def main():
    parser = argparse.ArgumentParser(description="Export compact pour le site Earth (export/terre.json).")
    parser.add_argument("--data-dir", type=str, default="data")
    parser.add_argument("--annee-fin", type=int, default=None,
                        help="Dernière année de population (par défaut : celle des scénarios)")
    parser.add_argument("--cache", type=str, default=CACHE)
    parser.add_argument("--sortie", type=str, default=SORTIE)
    args = parser.parse_args()

    processed = os.path.join(args.data_dir, "processed")
    chemin_wpp = os.path.join(args.cache, FICHIER_WPP)
    chemin_meta = os.path.join(args.data_dir, "extraction_metadata.json")
    if not os.path.exists(chemin_wpp):
        logging.warning(f"{chemin_wpp} absent : lancer d'abord pib.scenarios. Export pour le site Earth omis.")
        return
    if not os.path.exists(chemin_meta):
        logging.warning(f"{chemin_meta} absent : export pour le site Earth omis.")
        return
    version = lire_version(chemin_meta)

    unifie = pd.read_csv(unified_csv_path(args.data_dir))
    chemin_scenarios = os.path.join(processed, "scenarios_pib_population.csv")
    scenarios = pd.read_csv(chemin_scenarios) if os.path.exists(chemin_scenarios) else None
    if scenarios is None:
        logging.warning(f"{chemin_scenarios} absent : PIB par habitant limité à l'observé, sans fourchette.")
    chemin_bornes = os.path.join(processed, FICHIER_BORNES_POPULATION)
    bornes = pd.read_csv(chemin_bornes) if os.path.exists(chemin_bornes) else None
    if bornes is None:
        logging.warning(f"{chemin_bornes} absent : population sans fourchette.")
    fin = args.annee_fin or (int(scenarios["year"].max()) if scenarios is not None else 2050)
    population, monde = lire_population_onu(chemin_wpp, DEBUT_POPULATION, fin)

    contenu = construire(unifie, scenarios, population, monde, bornes, version,
                         edition_weo=derniere_edition_weo(args.data_dir))
    change = ecrire(contenu, args.sortie)
    logging.info(f"{args.sortie} : {len(contenu['pays'])} pays, version {version}, "
                 f"{os.path.getsize(args.sortie) / 1e3:.0f} ko" + ("" if change else " (inchangé)") + ".")


if __name__ == "__main__":
    main()
