# Historique du Projet PIB mondial

Journal des défauts corrigés et des choix de méthode, du plus récent au plus ancien.
L'usage courant est décrit dans le `README.md`, la méthode dans `documentation_gdp.pdf`.

---

## 🏷️ Les Scénarios Nomment l'Édition du FMI (27 Décembre 2026)

La note trafic dit que `scenarios_pib_population.csv` suit l'édition en cours du WEO et change à chaque relance. Mais rien, dans les fichiers livrés, ne disait laquelle : `scenarios_pib_population_sources.json` ne citait que l'OCDE et l'ONU. Après la relance d'avril 2027, le projet trafic n'aurait pu dire si ses résultats venaient de l'édition d'octobre 2026 ou d'avril 2027.

- **Nouvelle clé `fmi`** dans `scenarios_pib_population_sources.json`. Elle donne l'édition (« octobre 2026 »), la dernière archivée par `pib.update_weo_editions`, la même que dans `export/terre.json`. Elle donne aussi la date d'extraction, car l'API DataMapper n'expose pas l'édition. Le rapport des données les plus récentes lit l'archive du dossier parent.
- `derniere_edition_weo` passe de `pib.export_terre` à `pib.scenarios`, que les deux exports partagent.
- Régénérés sur les données du dépôt, les CSV des scénarios des deux rapports sont identiques à l'octet ; seul le JSON gagne la clé.
- La note trafic et `Pour_Chama_PIB_projet_trafic.txt` disent où lire l'édition.

272 tests ; trois mutations (archive du dossier parent ignorée, date non lue, clé absente du fichier écrit), rattrapées.

---

## 🐼 pandas 2 : le Minimum Déclaré Vérifié (27 Décembre 2026)

`requirements.txt` déclarait pandas 2.0 et numpy 1.24, mais seul pandas 3 avait été essayé. Le minimum déclaré est désormais pandas 2.2.1 avec numpy 1.26.0. Un second job de la CI installe ces versions exactes, à côté des dernières.

- **Pourquoi pas plus bas.** Sous Python 3.12, la version de la CI, pandas 2.0 et 2.1.0 n'ont pas de roue, ni numpy avant 1.26. pandas 2.1.1 passe les tests et donne les mêmes valeurs, mais deux fichiers sortent avec leurs lignes dans un autre ordre : `weo_edition_revisions.csv` et `population_projection_positions.csv`. pandas 2.2 a corrigé l'ordre des fusions (`merge`), que le code suppose. pandas 2.2.0 avertit à chaque import (pyarrow).
- **Vérifié sur les données.** Les étapes hors réseau de la chaîne, de `evaluate_forecasts` à `export_terre`, ont été relancées sur deux copies des données, l'une sous pandas 2.2.1 et numpy 1.26.0, l'autre sous pandas 3.0.5 et numpy 2.5.2, avec les mêmes bibliothèques graphiques. 44 fichiers produits sont identiques à l'octet, graphiques et page de résultats compris. Deux autres ne diffèrent que dans les derniers chiffres (écart relatif de 1e-15 : `gdp_long_horizon_bands.csv`, `gdp_long_horizon_law.csv`). Le tableau de bord interactif ne diffère que par l'identifiant aléatoire que plotly tire à chaque génération.
- **Un test échouait sous pandas 2** (`test_multiplicateurs_portent_la_couverture_a_80`) : 80 cas sur 101 dans les bornes au lieu de 81. Les deux cas extrêmes tombent exactement sur les bornes ajustées. Ils y entrent ou non selon le dernier bit du multiplicateur, 1,5 sous pandas 3 et 1,4999999999999998 sous pandas 2. Le code n'est pas en cause : le test accepte maintenant 80 % à un cas près.
- **Deux avertissements de pandas 2.** `pd.concat` avec une table vide (`update_weo_editions`) : les tables vides sont désormais écartées avant, ce qui donne les mêmes types sous pandas 2 et 3. `fillna` qui convertissait le drapeau d'agrégat en booléens (`gdp_pipeline`) : `where` le laisse tel quel, comme pandas 3 ; tous ses usages passent par `astype(bool)`.

270 tests, sans avertissement, sous pandas 2.2.1, 2.2.3 et 3.0.5, et dans la CI sous la dernière version.

---

## 📝 Note Trafic : Chiffres Précisés (27 Décembre 2026)

L'entrée du 30 septembre disait que le passage du projet trafic au fichier stable ne changeait aucun chiffre. C'était vrai alors, mais plus depuis la relance du 16 octobre, et le journal ne l'avait pas consigné. Le passage change les projections de 2025 à 2030, qui suivent l'édition en cours. `docs/scenarios_trafic.md` le dit depuis le 21 décembre ; ses chiffres sont maintenant précisés.

- **L'écart médian de 2,4 %** est pris en valeur absolue. En tenant compte du signe, il vaut +0,6 %.
- **Le dénominateur** est 183 pays et non 184 : sur 2026-2030, le Sri Lanka n'a pas de projection dans l'ancien fichier. Les « 64 pays » dépassent 5 % au moins une année ; 43 en moyenne sur la période.
- **Trois exceptions sont nommées.** Le Sri Lanka gagne ses projections. Le Pakistan passe de 2025 à 2025-2026. La Bolivie s'arrête en 2026 dans les deux fichiers. Ni le Pakistan ni la Bolivie n'ont 2031.
- **La date est explicite.** La comparaison date du 21 décembre 2026 et ne suit pas les relances.
- **`build_macro_series.jl`** accepte n'importe quel pays, et pas seulement le Canada : un pays hors panel y lèverait une erreur après le passage.
- Dans le tableau « En bref », l'ancien fichier allait jusqu'en 2030, pas 2031.

---

## 🩹 Évaluation lancée seule (27 Décembre 2026)

Lancée sans série unifiée (avant tout run du pipeline, ou sur un autre `--data-dir`), `pib.evaluate_forecasts` s'arrêtait dans `erreurs_de_niveau`. La référence Banque Mondiale et les poids, absents, étaient des tables vides sans types : jointes à l'évaluation, elles y laissaient des colonnes d'objets, sur lesquelles `np.log1p` échoue. Elles sont maintenant typées (`_table_vide`). L'évaluation va à son terme sur la ré-estimation du FMI ; sur les données du dépôt, ses sorties ne changent pas, pour la croissance, l'inflation et la balance courante.

270 tests.

---

## 🧹 Avertissements de pandas 3.1 et de GitHub Actions (27 Décembre 2026)

La CI installe la dernière version de pandas, la 3.1.2, qui déprécie deux usages du dépôt. Elle signalait 364 avertissements.

- **`inplace=True`** (PDEP-8) dans `gdp_pipeline`, `fetch_historical_gdp`, `fetch_forecast_gdp`, `visualize_gdp` et le notebook Python (par `create_notebook.py`) : le résultat est réaffecté à la place.
- **`float_precision="round_trip"`** (`pib.classeur`) : depuis pandas 3.1, la lecture par défaut des flottants est exacte. Elle ne l'est pas avant : en 3.0.5, elle arrondit environ une valeur sur trois. L'option n'est donc plus passée qu'avant pandas 3.1. Retirée sous pandas 3.0.5, la reconstruction du classeur échoue à ses tests.
- Une fixture de test décorée dans le mauvais ordre, et des fichiers de la documentation lus par `pib.chiffres_cles` sans être refermés (avertissement masqué par défaut).
- Actions de la CI passées à `actions/checkout@v7` et `actions/setup-python@v7`, sur Node.js 24 : Node.js 20 est déprécié.

269 tests, sans aucun avertissement sous pandas 3.0.5 comme 3.1.2, même avec `-W error`.

---

## 🔧 Correctifs du 27 Décembre 2026

Une revue de tout le dépôt a relevé sept défauts. Aucun ne se manifeste sur les données actuelles : chacun attendait une panne réseau, une interruption, une option ou une relance mal tombée.

1. **Des étapes qui échouaient en silence.** Si l'OCDE, l'ONU ou l'API des régions étaient injoignables, `pib.scenarios` et `pib.population` journalisaient l'erreur et sortaient avec le code 0. La chaîne continuait alors sur les scénarios et les bornes du run précédent, jusqu'à un `terre.json` portant la version de la nouvelle extraction. C'est ce que le README dit impossible. Ces étapes sortent désormais en erreur, comme `pib.scenarios` sans fourchettes. Là où la chaîne continue sans une sortie, celle du run précédent est retirée : fourchettes que `evaluate_forecasts` ne peut recalculer, croissance mondiale injoignable, biais mondial d'un onglet sans agrégat World.
2. **Avril et octobre d'une même année confondus.** L'édition du flux courant se déduit de la dernière archive de l'API, puis se vérifie par l'horizon. Après un automne, le printemps et l'automne suivants s'étendent pourtant jusqu'à la même année. Si l'API servait octobre 2027 avant d'archiver avril 2027 sous son nom, octobre aurait été enregistré comme avril, sans jamais être réécrit. Le printemps n'est plus retenu qu'avant septembre, ou si le flux sert encore, valeur pour valeur, le printemps déjà archivé. Sinon le script s'arrête. Vérifié le 27 décembre 2026 : les archives d'avril et d'octobre 2026 sont identiques à leur flux, et les deux éditions diffèrent pour 206 pays sur 208.
3. **Révisions de l'ONU et classement des revenus manquants.** Une révision passée de l'ONU indisponible était sautée, et les bornes de population se calaient sur les autres : elles changeaient d'un run à l'autre selon le réseau. Sans le classement historique des revenus, les fourchettes reprenaient les groupes actuels, c'est-à-dire le biais de sélection que ce classement doit écarter. Dans les deux cas, l'étape s'arrête désormais (`groupes_revenu.charger_ou_arreter`).
4. **Archives tronquées.** Les éditions du WEO et des WDI, leurs métadonnées et le classement des revenus étaient écrits directement sous leur nom. Interrompu (Ctrl-C, disque plein), un fichier passait pour archivé : il n'était plus jamais retéléchargé, arrêtait chaque run suivant, ou finissait dans git. Ces fichiers sont maintenant écrits à côté (`.partiel`, ignoré par git) puis renommés, comme les téléchargements de `pib.scenarios`.
5. **pandas 2.2 requis sans le dire.** Le biais pondéré du graphique d'exactitude passait par `groupby.apply(include_groups=False)`, une option de pandas 2.2, alors que `requirements.txt` accepte pandas 2.0. Il se calcule désormais par sommes (`visualize_gdp.biais_pondere_par_horizon`).
6. **Onglet sans agrégat World.** Avec `--indicateur bca_gdp_bp6`, ou si le code du monde changeait, `evaluer_monde` rendait un tableau sans colonnes, sur lequel `synthese_par_horizon` levait KeyError. Le biais mondial est désormais omis dans ce cas.
7. **Division par zéro dans le bootstrap.** Avec `--start-year 2010`, les années visées avant 2010 n'ont pas de poids. Environ un tirage sur 43 du sous-échantillon « éditions 2000-2007 » ne contenait que de telles années, et `np.average` arrêtait la calibration. Une moyenne pondérée sans poids est désormais vide.

269 tests ; les treize nouveaux échouent sur le code d'avant. Les trois qui n'y tournaient pas, faute d'un nom nouveau, sont rattrapés par mutation du nouveau code (confirmation du printemps retirée, fourchettes gardées, poids nuls conservés).

---

## 🔍 Population : Contrôle Hors Échantillon sans Années Communes (20 Décembre 2026)

Suite de l'entrée précédente, qui laissait à faire une échelle propre à chaque pays. Essayée hors échantillon, elle n'apporte rien ; l'essai a montré que le contrôle lui-même mélangeait calage et test.

- **Une coupure en 2010** (`COUPURE_HORS_ECHANTILLON`). Toutes les erreurs se mesurent sur les estimations de la révision 2024 : calées sur les révisions 1998-2008 à tous leurs horizons, les bornes avaient déjà vu les croissances réalisées de 2010 à 2024 sur lesquelles on jugeait ensuite les révisions 2010-2022. Le calage ne retient plus que les années jusqu'en 2010. La couverture ne baisse pas : 86 à 89 % selon l'horizon (87,3 % en tout), contre 85 à 88 % ; 73 à 77 % pour l'ONU. Le calage n'atteint plus que 6 ans d'horizon dans au moins 4 révisions : au-delà, le contrôle juge aussi le prolongement des multiplicateurs, qui tient (89 % de 11 à 15 ans). Les bornes publiées ne changent pas.
- **Échelle propre à chaque pays : non retenue.** Tirée des erreurs connues en 2010 (80e centile de ses écarts rapportés à ceux de sa cellule, rapprochée de 1 par un poids de 0,25 à 1), elle semblait réduire le score d'intervalle des révisions 2010-2022 (largeur, plus dix fois la distance des erreurs qui sortent de la fourchette) de 3 à 4 %. Mais elle resserrait surtout les fourchettes, trop larges hors échantillon. À couverture égale, en resserrant d'autant la calibration commune, le gain tombe à 0,8 % au poids 0,25 et devient une perte au-delà (+1,3 % au poids 0,5, +6 % au poids 0,75). Même conclusion en coupant en 2008 ou en 2012. La médiane des écarts au lieu du 80e centile fait pire.
- **Des bornes un peu prudentes.** Les révisions de l'ONU se trompent de moins en moins : à 1 ou 2 ans, l'écart médian passe de 0,56 demi-largeur (révision 1998) à 0,37 (2022). Les bornes calées sur toutes les révisions contiennent 78 % des erreurs de 1998-2006, 84 % de celles de 2008-2022. Un facteur de récence (80e centile des écarts des deux ou trois dernières révisions, rapporté à celui de toutes, aux horizons courts) n'est pas retenu : calé en 2008 ou en 2010, il valait 1 et n'aurait pas prévu la baisse ; calé en 2012 ou 2015, il aidait (81 à 86 % de couverture au lieu de 86 à 87 %). Aujourd'hui, il reposerait sur les années 2018 à 2024, que les prochains recensements peuvent encore réviser.

256 tests ; quatre mutations de la coupure (calage sur toutes les révisions, sur toutes les années des révisions antérieures, test sur toutes les révisions, sur les années postérieures à la coupure), rattrapées, comme les onze précédentes.

---

## 👥 Bornes de Population Calibrées sur la Croissance (20 Décembre 2026)

Revue après la mise en ligne de la vue « Population » d'Earth : dès 2025, un an après la dernière estimation, la borne haute calibrée dépassait +10 % pour 91 pays sur 237. Allemagne +14 %, Singapour +59 %, Macao −51 à +86 %. Les scénarios du projet trafic recevaient les mêmes bornes : le Canada passait de 41,3 millions observés en 2024 à 40,4 – 44,0 millions en 2025.

- **Cause :** les bornes étaient calibrées sur l'erreur de niveau, dominée aux premiers horizons par les révisions de la population de départ (±8 % à 1 an pour les 10e et 90e centiles). Ces révisions n'ont rien à voir avec la largeur des bornes de l'ONU, qui à 1 an traduit surtout la migration. Multiplier cette largeur (× 3,3 à 14 à 1 an) reportait le risque sur les pays à forte migration, quel que soit leur passé : Macao, dont les erreurs passées tenaient toutes dans les bornes de l'ONU, recevait les plus larges.
- **Calibration sur la croissance** depuis la première année de chaque révision (`erreur_croissance_pct`, ±1 % à 1 an). Les séries qui reçoivent les bornes partent de la dernière population connue, et une révision de la population de départ déplacerait aussi leur passé. Les multiplicateurs tombent entre 1 et 2,6. Allemagne 2025 : −0,7 à +0,9 % ; Macao : −11 à +12 %, à peine plus que l'ONU (±9 %). Plus que 3 pays au-delà de +10 % en 2025 (Koweït, Macao, Singapour), dont les bornes de l'ONU sont déjà larges.
- **Un tiers de largeur par pays,** d'après le rang moyen de la largeur de ses bornes de 1 à 25 ans. Recalculé à chaque horizon, il faisait changer un pays de cellule en cours de route : Allemagne +12,9 % en 2028, +8,2 % en 2029.
- **Des bornes qui ne se resserrent pas** d'une année à la suivante. Elles se resserraient par moments pour 132 pays (Singapour : +59 % en 2025, +31 % en 2030, +62 % en 2050). Celles de l'ONU le font pour 7 pays ; la borne calibrée garde alors son écart le plus grand.
- **Contrôle hors échantillon dans la chaîne** (`population_bounds_out_of_sample.csv`), jusqu'ici calculé à part. Calées sur 1998-2008, les bornes contiennent 85 à 88 % des erreurs de 2010-2022 selon l'horizon (80 % visés), contre 73 à 77 % pour l'ONU. Avec la croissance, les tiers comptent moins qu'avec le niveau : un multiplicateur commun à chaque classe de taille couvrirait autant, avec des dépassements un peu plus inégaux (1,5 à 17 % par cellule, contre 0 à 14 %).
- **Export pour Earth :** la fourchette de PIB vient des variantes élargies (`bas_elargi`, `haut_elargi`). Avec `bas` et `haut`, la trajectoire centrale du Panama passait au-dessus de sa borne haute en 2047, en prolongeant l'optimisme du FMI hérité de 2008. Et `version` ne précède plus `METHODE`, la date du dernier changement de méthode : à version égale, le site garde sa copie, et l'export recalculé sur les données d'octobre ne lui serait jamais parvenu.
- **Ce qui ne change pas :** le PIB, la population centrale, les tirages du PIB total. Canada 2050 : 41,9 à 55,0 millions au lieu de 56,8 ; quatre marchés en 2050 (tirages) : 97,2 à 109,3 % de la population centrale au lieu de 100,3 à 110,0.
- **Reste à faire :** une échelle propre à chaque pays. Ses erreurs se répètent d'une révision à l'autre (corrélation de rang de 0,31), et la cellule commune laisse un tiers des pays sans aucun dépassement passé à 5 ans.

255 tests ; treize mutations (croissance confondue avec le niveau, écarts mesurés sur le niveau, tiers recalculé à chaque horizon, horizons des tiers ignorés, borne haute puis basse qui se resserre, calage puis contrôle sur toutes les révisions, part de l'ONU prise sur le niveau, export sur `bas` et `haut`, version sans la méthode, à la lecture et dans la commande), rattrapées.

## 🌍 Export pour le Site Earth (14 Novembre 2026)

Le site pédagogique [Earth](https://github.com/fbastin/Earth) reçoit une vue « Population » : pays coloriés sur le globe, trajectoire de chaque pays avec sa fourchette. Ses données viennent d'ici.

- **Nouveau module `pib.export_terre`**, dernière étape de données de la chaîne : il écrit `export/terre.json`, par pays, la population de 1950 à 2050 (ONU, variante médiane, bornes calibrées de `pib.population`) et le PIB par habitant en volume de 2000 à 2050, en parité de pouvoir d'achat (observé, FMI, long terme ; scénarios `bas` et `haut`).
- **Premier fichier produit qui soit versionné.** Le site, statique, en embarque une copie et demande à chaque chargement celui de la branche principale ; il prend le plus récent d'après `version`. Pousser le fichier met donc le site à jour, sans y toucher.
- **`version` est la date d'extraction du rapport**, non celle de l'export : sinon chaque relance aurait modifié le fichier, et le site aurait cru à des données nouvelles.
- **Population de l'ONU plutôt que celle du pipeline :** celle-ci ne commence qu'en 2000 et change de source à l'horizon du FMI ; la série de l'ONU est d'un seul tenant depuis 1950. Les bornes calibrées sont des ratios à la variante médiane, ils s'y appliquent tels quels.

## 📓 Le Notebook Julia Exporté par la Chaîne (17 Octobre 2026)

Après la relance d'octobre, `outputs/gdp_analysis_notebook_julia.html` montrait encore l'édition d'avril : `produire_rapports.py` ne l'exportait pas, et rien ne le signalait. Régénéré à la main le 17 octobre (France 2031 : 4 047 Md$ au lieu de 4 116), il fait désormais partie de la chaîne.

- **Nouvelle étape :** après les graphiques et pages des rapports, avant les chiffres clés, `produire_rapports.py` exécute le notebook Julia et l'exporte en HTML dans `outputs/`, pour le rapport de référence, qui est celui que lit le notebook. Le noyau Jupyter `julia-1.12` démarre Julia par son chemin complet : Julia n'a pas à être sur le PATH.
- **Quand l'export n'est pas possible**, le précédent reste en place, mais le journal l'écrit : noyau absent, ou `--data-dir` autre que `data/` à la racine, la seule que le notebook lit. `--sans-notebook-julia` écarte l'étape ; une exécution en échec arrête la chaîne, comme toute étape.

238 tests ; sept mutations (noyau ignoré, données ignorées, mauvais dossier de sortie, noyau non transmis, option ignorée, export après les chiffres clés, export pour chaque rapport), rattrapées.

## 🗂️ Reconstruire le Classeur Excel depuis les CSV (16 Octobre 2026)

Peut-on restaurer les sorties d'une sauvegarde qui n'a gardé que les données ? La relance d'octobre a remplacé sur le Drive les sorties d'avril avant qu'elles soient copiées ; seuls `data/processed/` et `data/plus_recent/` l'avaient été. Graphiques, tableaux de bord et pages de résultats se régénèrent depuis ces CSV par `pib.visualize_gdp` et `pib.build_results_page` : avec le code de `bb750f9`, les graphiques d'avril restés en place sont reproduits octet pour octet. Le classeur Excel, lui, n'était écrit que par le pipeline, depuis les données en mémoire.

- **Nouveau module `pib.classeur` :** le pipeline et l'évaluation écrivent le classeur par les mêmes fonctions (`ecrire`, `ajouter_fourchettes`) que la reconstruction (`python -m pib.classeur --data-dir … --output-dir …`). Chaque onglet reprend un CSV du rapport : le classeur reconstruit est celui du pipeline, cellule par cellule, vérifié sur les deux rapports d'octobre.
- **Défaut évité :** relus par défaut, les flottants d'un CSV perdent leur dernier chiffre pour environ un nombre sur cinq (6 cellules de l'extraction de la Banque Mondiale, écart relatif de 10⁻¹⁴). Ils sont relus avec `float_precision="round_trip"`.
- **Ne se reconstruit pas :** `data/raw/gdp_imf_weo_raw.json`, réponse brute de l'API DataMapper, qui ne sert que l'édition en cours.

233 tests ; cinq mutations (lecture par défaut des flottants, onglet des fourchettes daté de la dernière année observée, fourchettes oubliées, extractions interverties, onglet vide sans fourchettes), rattrapées.

## 🔄 Édition d'Octobre 2026 du WEO : Première Relance (16 Octobre 2026)

L'API SDMX du FMI sert l'édition d'octobre 2026 (flux `WEO`, horizon 2031), celle d'avril 2026 passant en archive (`WEO_2026_APR_VINTAGE`). Celle d'octobre 2025 reste servie, contrairement à ce qu'on attendait. `pib.update_weo_editions` a ajouté `F2026` au complément du classeur et l'a archivée en entier, métadonnées comprises (210 entités), sans téléchargement. La Banque Mondiale a mis à jour ses indicateurs le 8 octobre, toujours sans le PIB 2025 des Émirats, des Bahamas et d'Aruba : la référence reste 2024, et `plus_recent/` reste en place.

- **Ce que change l'édition dans l'évaluation :** la ré-estimation de 2025 rend évaluables les projections qui la visaient. 71 425 projections au lieu de 69 345 ; biais moyen à un an +0,96 point au lieu de +1,00. Les fourchettes en temps réel vont jusqu'à l'édition d'octobre 2020 (7 050 projections, couverture 78,9 %). Celle d'avril 2020 ne projetait pas au-delà de 2021 : elle n'entre ni dans la calibration ni dans les tirages (61 au lieu de 60). La loi de long terme est ajustée jusqu'à 17 ans au lieu de 16.
- **Dans les projections :** Inde, croissance projetée de 2025 à 2031 de 49,3 % au lieu de 46,0 % ; Canada 2050, de 60 à 102 % du central au lieu de 59 à 101 %.
- **Révisions d'avril à octobre 2026** (`weo_edition_revisions.csv`) : la croissance cumulée 2024-2031 change de plus de 2 % en volume pour 43 pays sur 188, de plus de 5 % en dollars pour 48. 9 pays ont changé d'année de base, 2 de norme (Centrafrique, Panama). Le critère du déflateur n'en retrouve que 3 : le Royaume-Uni, l'Irlande et la Suède avancent leur base d'un an, ce qui déplace à peine le déflateur. La Guinée, passée au SCN 2008 en avril sans que ses données suivent, révise cette fois son PIB en dollars de 2024 de +58 %.
- **Défaut corrigé :** le sous-échantillon « éditions 2008-2019 » de `pib.calibration` retenait toutes les éditions depuis 2008. Avec octobre 2020, son nom ne disait plus ce qu'il contenait : il devient « éditions depuis 2008 ». Les autres périodes publiées sont calculées sur les données (`editions_testees`, `editions_de_test`).
- **Documentation :** les 14 chiffres suivis que signalait `pib.chiffres_cles`, et ceux des sections touchées, sont recalculés sur les sorties. Les contrefactuels cités (dérive négative incluse, groupe de revenu actuel, bornes des scénarios extrêmes de l'OCDE) sont relancés sur une copie : Inde 2050, 47 à 120 % au lieu de 49 à 186 %. Restent en l'état les cas de crise, hors chaîne et datés de l'édition d'avril 2026, et les constats ponctuels d'analyses passées, qui gardent leur période (score de Brier sur 2008-2019, première version des fourchettes). Le README annonçait 222 tests : il y en a 231.

231 tests, inchangés.

## 📐 Normes des Comptes Nationaux et Années de Base : les Métadonnées du FMI (2 Octobre 2026)

La définition du PIB a-t-elle changé pendant la période d'analyse ? Le FMI attache à chaque pays sa norme des comptes nationaux (SCN 1993, SCN 2008, SEC 2010…), son année de base, le chaînage de ses volumes et des notes. L'API ne les sert que dans son format CSV, et pour les deux dernières éditions seulement. `pib.update_weo_editions` les archive désormais à chaque édition (`data/raw/weo_archive/WEO_<édition>_metadonnees.csv`), avant que l'édition d'octobre 2026 ne fasse disparaître celle d'octobre 2025.

- **État en avril 2026** (calcul ponctuel, PIB de 2024) **:** 153 pays sur 197, 97 % du PIB mondial, suivent le SCN 2008 ou le SEC 2010 ; 37 le SCN 1993 (2 %). L'hétérogénéité est surtout dans le chaînage : 80 pays chaînent leurs volumes (67 % du PIB), les autres, dont la Chine, l'Inde et le Brésil, les mesurent aux prix d'une année de base.
- **Défaut corrigé :** `pib.revisions_weo` déduisait les changements d'année de base d'une révision de plus de 5 % du déflateur de l'historique. Entre octobre 2025 et avril 2026, les métadonnées en comptent 16 ; le critère n'en retrouvait que 12. Là où l'inflation est faible, changer d'année de base déplace à peine le déflateur : Japon −1,1 %, Suisse +1,7 %, Australie −2,5 %. Il signalait en revanche 4 pays sans changement annoncé (Liban, Nauru, Togo, Tonga).
- **Désormais :** les changements de norme et d'année de base viennent des métadonnées (`changement_de_norme`, `changement_annee_de_base`, indéterminés quand elles manquent). Le critère du déflateur reste publié sous le nom `forte_revision_deflateur`. 3 pays ont changé de norme (Azerbaïdjan, Bahamas, Guinée, du SCN 1993 au SCN 2008).
- **Autre défaut corrigé :** `weo_edition_revisions.csv` écartait les pays sans projection jusqu'à l'année cible, même quand leur historique était révisé. La Bolivie, passée de la base 1990 à 2017, n'y figurait pas ; elle y est, avec le Liban.
- **Les fiches du FMI ne sont pas exemptes d'erreurs :** le début du chaînage de cinq pays européens change sans raison apparente d'une édition à l'autre.

231 tests ; six mutations (indéterminé compté comme changement, « Not applicable » pris pour une norme, pays sans projection écartés, une ligne par observation, indéterminés signalés sur la page, métadonnées réécrites), rattrapées.

## 🇺🇸 Crise de 2008 : les États-Unis, Rebond Sous-Estimé, Reprise Surestimée (2 Octobre 2026)

Les prévisions du FMI ont-elles sous-estimé la reprise américaine après 2008 ? Le cas d'étude ne suivait la croissance que pour 2009 et 2010 : `pib.cas_de_crise` la suit désormais jusqu'à quatre ans après le choc (2013 pour 2009, 2024 pour 2020), et les niveaux gagnent l'année du rebond. Nouvelle section 4 de `docs/cas_crise_2008.md`.

- **Le rebond de 2010 a été sous-estimé :** 0,0 % prévu en avril 2009, +1,5 % en octobre 2009, pour +3,0 % réalisés. Le PIB retrouve son niveau de 2007 dès 2010, un an plus tôt que prévu.
- **La reprise suivante a été surestimée :** de 2010 à 2013, chaque édition de 2008 à 2010 projetait de +7,6 à +10,8 % de croissance cumulée, pour +7,0 % ré-estimé un an après et +6,1 % aujourd'hui. En 2013, le niveau est 0,9 à 2,4 % sous chaque projection d'après-choc.
- **La reprise sous-estimée de 2008 est allemande et émergente,** pas américaine. Les États-Unis, épicentre de la crise, n'en sont pas non plus l'économie la plus touchée (−2,6 % en 2009, contre −3,2 % pour les économies avancées).

223 tests ; deux mutations (croissance limitée à deux ans, niveau du rebond retiré), rattrapées.

## 🔁 Préparer les Relances : Chiffres Clés Suivis (1er Octobre 2026)

La documentation cite en clair des dizaines de chiffres tirés des sorties ; chaque édition du WEO les change, et deux séries de corrections à la main le même jour en ont laissé passer. Nouveau module `pib.chiffres_cles` : 19 chiffres suivis (fourchettes et population du Canada, Inde, tirages conjoints, calibration en temps réel, couverture des bornes de l'ONU), mis en forme comme dans le texte. Après une relance, il liste ceux qui ont changé, avec les fichiers et lignes où l'ancienne valeur apparaît encore ; `--enregistrer` publie les nouvelles valeurs (`docs/chiffres_cles.json`). Dernière étape de `produire_rapports.py`. Procédure de relance dans le README.

- **Dès son premier passage,** il a trouvé deux chiffres périmés : les tirages du G7 et des quatre marchés de Montréal en 2050 (59,5 et 57,5 % du central, et non 59,6 et 57,4).
- **`test_documentation_a_jour`** (données) échoue tant qu'un chiffre suivi manque à la documentation.
- **« En bref »** en tête de `docs/scenarios_trafic.md` : quoi utiliser pour quel besoin.

222 tests ; trois mutations (LaTeX non normalisé, chiffres inchangés signalés, milliers mal formés), rattrapées.

## 📏 Population : un Multiplicateur par Tiers de Largeur des Bornes de l'ONU (1er Octobre 2026)

Le multiplicateur des bornes de l'ONU, commun à une classe de taille, élargissait trop les pays dont ces bornes sont déjà larges (Hong Kong 2050 : −33 à +207 %) et pas assez les autres : à 10 ans, pour les grands pays, il fallait 2,5 côté haut aux bornes étroites, 1,6 aux larges. Deux corrections essayées :

- **Une incertitude ajoutée de largeur fixe** (demi-largeur √(ONU² + s²)) : écartée, elle faisait l'inverse (bornes étroites couvrant 86 à 96 % des erreurs passées, larges 70 à 77 %, au lieu de 80 %).
- **Un multiplicateur par tiers de largeur des bornes de l'ONU** (parmi les pays, à chaque horizon), retenu : chaque tiers garde environ 10 % de dépassements de chaque côté dans l'échantillon, 7 à 13 % hors échantillon (estimé sur 1998-2008, éprouvé sur 2010-2022), contre 2 à 17 % avant. Couverture d'ensemble hors échantillon : 81 à 86 %.

Effet en 2050 : Hong Kong, −33 à +119 % (au lieu de +207) ; Émirats, −34 à +113 % (au lieu de +194) ; Canada, 42,1 à 57,0 millions (au lieu de 57,2). Les bornes de l'ONU de Hong Kong, nulles en bas pour une année, sont écartées du calcul des tiers.

219 tests ; trois mutations (tiers ignoré dans l'estimation, rang non centré, tiers ignoré à l'application), rattrapées après avoir rendu deux tests discriminants.

## ➗ Tirages : le PIB par Habitant Suit la Population Tirée (1er Octobre 2026)

Avec la population tirée, le PIB par habitant des tirages restait celui d'une population centrale. Or les erreurs du FMI portent sur le PIB total, indépendant de la population : le PIB par habitant d'un tirage vaut désormais son PIB total divisé par sa population (`tirages.par_habitant`), et le fichier gagne le PIB total (`pib_reel_milliards_usd_2015`).

- **Agrégats de PIB inchangés,** la population s'annulant dans le total.
- **Par pays, le PIB par habitant tiré est plus dispersé** que `bas`–`haut`, qui ignorent l'incertitude de la population : en 2050, 16 % des tirages sous `bas` et 14 % au-dessus de `haut` en moyenne.
- **Défaut mis au jour, non corrigé :** les bornes de population calibrées sont démesurées pour une vingtaine de petits territoires et États du Golfe (Hong Kong 2050 : −33 à +207 %). Le multiplicateur des bornes de l'ONU, commun à une classe de taille, devrait être plus petit pour les pays dont ces bornes sont déjà larges (à 10 ans, côté haut des grands pays : 2,5 pour les bornes étroites, 1,6 pour les larges).

216 tests ; une mutation (multiplier au lieu de diviser), rattrapée.

## 👪 La Population dans les Trajectoires Conjointes (1er Octobre 2026)

Les 60 tirages ne faisaient varier que le PIB par habitant. Or, dans la loi de Kenza, le trafic est proportionnel à la population, et pour le Canada le haut de la population calibrée (+23 % en 2050) pèse plus que celui du PIB.

- **Indépendante du PIB, et c'est mesuré :** entre une révision de l'ONU et l'édition du FMI de la même année, la corrélation de rang des erreurs aux mêmes horizons vaut 0,00 à 0,04, entre pays comme dans le temps (−0,05 pour les grands pays riches). L'intuition qu'une immigration surprise accroît aussi le PIB total ne se vérifie pas.
- **Tirée comme le PIB :** positions à 5 ans dans les révisions de 1998 à 2017 (`population_projection_positions.csv`), rang parmi tous les cas passés de la classe de taille, puis rang de la révision dans l'histoire du pays, et position constante dans la fourchette calibrée. Chaque révision sert 6 tirages consécutifs. Chaque pays garde exactement sa fourchette calibrée.
- **Canada 2050 :** 40,9 à 60,6 millions sur les 60 tirages, médiane 46,9. Quatre marchés de Montréal : 99,7 à 107,2 % de la population centrale en 2050, contre 92,8 à 115,2 % en sommant les bornes.
- **Une erreur rattrapée par les tests :** une première version rangeait chaque pays parmi ceux de la même révision, ce qui effaçait le choc commun.

215 tests ; quatre mutations (rang dans la seule révision, côté bas ignoré, niveaux non rangés, révisions distribuées en alternance), rattrapées.

## 🧭 Fourchettes de Long Terme : sans les Trajectoires qui Prolongent un Effondrement (1er Octobre 2026)

Pour vérifier si les fourchettes de long terme des pays non riches étaient trop larges (Inde 2050 : 49 à 193 % du central), on a comparé la loi prolongée au-delà de 16 ans aux quelques observations disponibles, puis découpé la queue haute par période d'édition. La loi n'était pas trop large par elle-même. En revanche, sa queue haute venait des premières éditions, et surtout de trajectoires qui prolongeaient un effondrement : la Géorgie, le Turkménistan, le Kazakhstan et l'Ukraine, projetés en 1999-2003 par une croissance passée négative, ont réalisé jusqu'à 16 fois la trajectoire prolongée.

- **Correction :** les fourchettes écartent les trajectoires dont la dérive est négative (450 sur 8 930, `long_terme.cas_pour_les_fourchettes`). Les scénarios suivent après 2031 la croissance de l'OCDE, qui ne prolonge aucun effondrement : ces erreurs ne représentent pas leur incertitude. La synthèse des prolongements les garde.
- **Effet en 2050, en % du central :** Inde, 47 à 122 au lieu de 49 à 193 ; Nigeria, 52 à 125 au lieu de 55 à 197 ; Éthiopie, 64 à 173 au lieu de 66 à 253 ; Chine, 53 à 136 au lieu de 54 à 144. Canada, 59 à 101 au lieu de 59 à 103 (variante élargie : 60 à 117 au lieu de 61 à 118). Le haut baisse de 8 points en médiane, le bas de 3 points au plus.
- **Tirages conjoints, tous pays, 2050 :** 70 à 106 % du central, au lieu de 73 à 113 %.
- **Reste un effet de période :** à 10 ans, le haut du revenu intermédiaire inférieur passe de 140 % du prévu (éditions 1999-2004) à 106 % (2010-2014).

213 tests ; une mutation (filtre retiré), rattrapée.

## ↕️ Variante Élargie des Fourchettes de Long Terme des Pays Riches (1er Octobre 2026)

Pour le Canada, la fourchette de 2050 allait de 59 à 103 % de la trajectoire centrale : un haut presque collé au central. Elle est pourtant à peu près symétrique autour de son milieu, en logarithme (78 % du central en 2050) : c'est le décalage, l'optimisme passé du FMI prolongé, qui écrase le haut. Le biais est solide (chacune des 31 éditions de 1999 à 2014 a surestimé le Canada à 10 ans), mais son extrapolation jusqu'en 2050 repose sur les éditions 1999-2009, toutes traversées par 2008 ; celles de 2010-2014 montrent un biais plus faible (+9 % à 10 ans pour les pays riches, contre +12 à +15 %). Et face à Müller, Stock et Watson (2022), la fourchette est un peu étroite.

- **Variante publiée à côté** (`bas_elargi`, `haut_elargi`, `scenarios.elargir`), pour les pays à revenu élevé, au-delà de 2031 : milieu figé au-delà du dernier horizon ajusté de la loi (16 ans), demi-largeur d'au moins 1,28 × 0,011 × h en logarithme (écart-type tiré de leur intervalle pour les États-Unis).
- **Canada 2050 :** de 61 à 118 % du central, au lieu de 59 à 103 %. Le haut gagne 15 points, le bas bouge à peine.
- Les bornes retenues ne changent pas ; les autres groupes de revenu non plus.

210 tests ; quatre mutations (milieu non figé, plancher retiré, variante appliquée à tous les groupes, horizon mal compté), rattrapées.

## 👥 Population : les Bornes de l'ONU Calibrées sur ses Erreurs Passées (30 Septembre 2026)

Les scénarios prolongeaient la population par la variante médiane de l'ONU, avec ses bornes à 80 %. Nouveau module `pib.population` : les révisions de 1998 à 2022, relues dans les archives de l'ONU (fichier de la population totale seulement, par lecture partielle des archives), confrontées aux estimations de la révision 2024.

- **Les bornes de l'ONU sont trop étroites.** Appliquées aux erreurs passées des mêmes pays au même horizon, celles de 2024 n'en contiennent que 19 % à 1 an, 39 % à 5 ans, 54 % à 20 ans. Elles ignorent notamment les révisions de la population de départ (Bhoutan divisé par trois en 2005, Érythrée, Qatar).
- **Pour les pays de plus de 5 millions d'habitants, la population a dépassé les projections :** erreur médiane de −4,6 % à 20 ans. Royaume-Uni −8 à −10 %, Canada −3 à −8 %.
- **Bornes calibrées** (`population_millions_basse_calibree`, `…_haute_calibree`) : multiplicateurs des bornes de l'ONU par côté, horizon et classe de taille, lissés, jamais inférieurs à 1. Estimées sur 1998-2008, elles contiennent 82 à 87 % des erreurs de 2010-2022. Canada 2050 : 42,1 à 57,2 millions, au lieu de 42,1 à 51,5.

207 tests ; cinq mutations (signe du réalisé, plancher retiré, multiplicateur haut appliqué au bas, taille prise après la révision, bornes appliquées au passé observé), rattrapées.

## 🔌 Le Projet Trafic Garde l'Ancien Fichier, le Temps de Migrer (30 Septembre 2026)

La chaîne du projet trafic (`build_macro_series.jl`) lit `gdp_unified_2000_2030.csv`, que le passage à l'horizon 2031 a remplacé. L'ancien fichier, figé au 29 septembre 2026, est remis sur le Drive à son chemin d'origine, le temps que le projet trafic passe au fichier stable `scenarios_pib_population.csv`. Rien ne change dans les chiffres à cette date : `GDP_Per_Capita_USD` y est identique sur toutes les années communes (plus vrai depuis la relance du 16 octobre : voir l'entrée du 27 décembre 2026). La procédure, une adaptation de cinq lignes vérifiée sur une copie du script, est dans `docs/scenarios_trafic.md`.

## 🎲 Trajectoires Conjointes pour Agréger des Marchés (30 Septembre 2026)

Les scénarios `bas` et `haut` sont calculés pays par pays. Une prévision de trafic qui additionne des marchés ne peut pas prendre la borne basse de chacun et l'appeler « scénario bas à 80 % ». Nouveau module `pib.tirages` : 60 trajectoires conjointes de tous les pays jusqu'en 2050 (`scenarios_pib_tirages.csv`), chacune rejouant une édition du WEO d'avril 1990 à octobre 2019.

- **Rééchantillonnage de Schaake.** À chaque horizon, chaque pays reçoit le rang de l'édition rejouée dans sa propre histoire, puis le quantile correspondant de sa fourchette actuelle. Un premier essai prenait directement la position du pays dans sa cellule de l'époque : le biais propre de chaque pays y entrait (Canada sans aucun tirage hors de sa fourchette, Chine avec 37 % au-dessus). Le rang corrige cela : chaque pays a désormais exactement 10 % de tirages de chaque côté.
- **Au-delà de 2031,** chaque tirage garde sa position relative dans la fourchette du pays.
- **Ce que ça change :**
  - pour tous les pays ensemble, en 2050, de 73 à 113 % de la trajectoire centrale, contre 56 à 130 % pour la somme des bornes ;
  - pour le Canada, les États-Unis, la France et le Royaume-Uni, la somme des bornes reste dans l'incertitude des tirages (2031 : 88,7 % contre 87,7 %, intervalle de 84,3 à 94,2). Les États-Unis y pèsent 60 %, et les éditions de 2005 à 2008 frappent tous ces pays ensemble.
- **Contrôle** (`scenarios_pib_tirages_controle.csv`) : part des tirages hors fourchette par pays, quantiles des agrégats avec intervalle par bootstrap des années d'édition.

200 tests ; trois mutations (position brute au lieu du rang, position non normalisée au-delà de 2031, bootstrap qui séparerait avril et octobre), rattrapées.

## 🔀 Deux Jeux de Bornes : Classe × Groupe, et Groupe Seul (30 Septembre 2026)

Avec le groupe de revenu connu à la date de l'édition, le seul groupe de revenu calibrait mieux, pondéré par le PIB, que la méthode retenue (score d'intervalle de 29,6 contre 31,9). Vérifié par sous-échantillon (`calibration.ecart_par_sous_echantillon`, `gdp_bands_realtime_subsamples.csv`) :

| Sous-échantillon | Écart pondéré (positif : groupe seul meilleur) |
|---|---|
| Tous les cas | +2,3 (0,7 à 4,1) |
| Sans la Chine ni l'Inde | +1,0 (−0,7 à 3,0) |
| Éditions 2000-2007 | +7,2 (4,2 à 10,3) |
| Éditions 2008-2019 | +0,1 (−0,3 à 0,6) |
| Pays à revenu élevé | +1,4 (−0,8 à 4,0) |

- **L'avantage tient à la Chine et à l'Inde d'avant 2008,** dont la croissance dépassait les projections. La méthode retenue penche vers le bas la fourchette des pays à forte croissance projetée. Sans pondération, les deux méthodes se valent partout.
- **Décision :** la méthode retenue est conservée ; les bornes du seul groupe de revenu sont publiées à côté (`…_groupe_seul` dans les fourchettes, `bas_groupe_seul` et `haut_groupe_seul` dans les scénarios).
- **Écart entre les deux :** 4,5 points en moyenne ; plus de 5 points pour 42 pays sur 184, surtout ceux à forte croissance projetée (Inde 2031 : −19,6 à +8,4 % au lieu de −25,0 à +4,6 %).

194 tests ; deux mutations (variante qui reprendrait les bornes retenues, borne basse branchée sur la haute), rattrapées.

## ⚖️ Groupe de Revenu Connu à la Date de l'Édition (30 Septembre 2026)

Les fourchettes regroupaient les cas passés selon le groupe de revenu **actuel** des pays. Ce classement range parmi les pays riches ceux qui le sont devenus depuis (Chili, Pologne, pays baltes, Guyana), justement parce que leur croissance a dépassé les prévisions : un biais de sélection. Nouveau module `pib.groupes_revenu` : classement historique de la Banque Mondiale (exercices FY89 à aujourd'hui), téléchargé une fois dans `data/raw/`. L'édition d'avril v connaît l'exercice v, celle d'octobre l'exercice v + 1 ; un pays sans classement à la date garde son groupe actuel.

- **Appliqué aux fourchettes de 2031, à leur calibration en temps réel et au long terme.** Les tableaux descriptifs (biais par groupe de revenu) gardent le groupe actuel.
- **À 5 ans, peu de changement :**
  - couverture en temps réel de 78,7 % au lieu de 79,0 % ;
  - score d'intervalle pondéré de 31,9 au lieu de 33,5 ;
  - coupure de 2007 : 80 % au lieu de 83 % ;
  - États-Unis : −11,3 à +5,1 % au lieu de −11,9 à +6,9 % ;
  - pondéré par le PIB, le groupe de revenu seul fait désormais mieux que la méthode retenue (29,6), écart significatif.
- **Au-delà, un changement net pour les pays riches.** Pour les pays déjà riches à la date de l'édition, le réalisé n'a presque jamais dépassé de beaucoup la trajectoire prolongée : à 10 ans, l'erreur va de −4 à +35 %, contre −11 à +35 % avec le groupe actuel.
  - Canada en 2050 : de 59 à 103 % de la trajectoire centrale, au lieu de 55 à 128 %.
  - Pays à revenu intermédiaire : les rattrapages passés gardent une large marge à la hausse (Inde : 49 à 193 %).
- **Lissage :** la loi log(1 + q) = c (h + 1)^b gardait un signe constant. Elle devient log(1 + q) = α + β (h + 1)^b, monotone, capable de changer de signe, l'exposant étant choisi sur une grille.
- **Réserve :** au-delà de 10 ans, les éditions évaluables (1999 à 2009) sont dominées par la perte de niveau de 2008-2009, qui pèse sur le haut de la fourchette des pays riches.

190 tests.

## 🔭 Fourchettes au-delà de l'Horizon du FMI (30 Septembre 2026)

Les bornes `bas` et `haut` des scénarios suivaient, après 2031, les scénarios de l'OCDE le moins et le plus favorables. Ceux-ci ne diffèrent que par le climat et la transition énergétique : l'écart ne s'élargissait guère (84 à 107 % de la trajectoire centrale en 2050 pour le Canada), alors que l'incertitude, elle, croît avec l'horizon. Nouveau module `pib.long_terme`, dans la chaîne avant `pib.scenarios`.

- **Évaluation des trajectoires prolongées :** chaque édition du WEO depuis 1999, prolongée au-delà de 5 ans, est confrontée au réalisé jusqu'à la dernière année connue (8 930 trajectoires, jusqu'à 25 ans d'horizon).
  - Prolonger la croissance de moyen terme du FMI surestime le niveau de 12 % en médiane à 10 ans, de 28 % à 20 ans.
  - « FMI puis dérive » bat la dérive seule dans 56 à 64 % des cas. Ses erreurs croissent presque linéairement : 80 % sous 30 % à 10 ans, sous 50 % à 20 ans.
- **Fourchettes :** quantiles à 10 et 90 % par groupe de revenu, lissés par une loi de puissance de l'horizon (ajustée jusqu'à 16 ans, extrapolée au-delà). La fourchette du pays en 2031 est conservée, puis élargie comme ces quantiles.
- **Canada en 2050 :** de 55 à 128 % de la trajectoire centrale, au lieu de 84 à 107 %.
- **Dérive en temps réel :** tirée des ré-estimations du FMI des années v − 11 à v − 2, connues à la date de l'édition, comme la prévision naïve de `evaluate_forecasts`.
- **Repli :** sans les fourchettes de long terme, les bornes reprennent les scénarios extrêmes de l'OCDE (colonne `bornes_long_terme` du fichier par pays).
- **Réserve :** les quantiles observés à 20 ans (6 années d'édition, toutes traversées par 2009 et 2020) sont plus étroits que la loi extrapolée ; les bornes de 2043 à 2050 sont indicatives.

187 tests ; trois mutations (dérive qui voit l'année en cours, bornes inversées, fourchette du pays oubliée), toutes rattrapées.

## ✈️ Scénarios de PIB et de Population pour le Projet Trafic (30 Septembre 2026)

Chantier 3. Le projet de prévision de long terme pour Aéroports de Montréal (méthode de Kenza) lisait notre PIB par habitant courant dans `gdp_unified_2000_2030.csv`, disparu avec le passage à l'horizon 2031. Son incertitude se résumait à une marge forfaitaire de ±20 %. Nouveau module `pib.scenarios`, dans la chaîne, et note d'utilisation `docs/scenarios_trafic.md`.

- **Export stable** `scenarios_pib_population.csv` : PIB en volume par habitant et population, par pays, de 2000 à 2050, cinq scénarios.
- **Jusqu'en 2031 :** fourchettes calculées désormais à chaque horizon (`gdp_projection_bands_by_horizon.csv`), et erreur médiane des périodes passées en crise mondiale pour un scénario de crise.
- **Au-delà :** scénarios de long terme de l'OCDE (*Perspectives économiques* n° 117, par API : PIB potentiel par habitant jusqu'en 2100, pour 49 pays et 7 régions) ; population de l'ONU (*World Population Prospects* 2024, variante médiane et intervalle à 80 %). Données en cache dans `data/raw/scenarios_long_terme/`, non versionné.
- **Canada :** PIB par habitant de 2031 de 43 059 $ à 52 261 $ autour de 48 883 $ ; population de 2050 de 42,1 à 51,5 millions autour de 46,6.
- **Source écartée :** les scénarios SSP de l'IIASA exigent une inscription et interdisent la récupération automatique.
- **Limite :** les scénarios de l'OCDE ne diffèrent que par le climat et la transition énergétique ; au-delà de 2031, l'écart entre scénarios ne s'élargit guère, alors que l'incertitude réelle continue de croître.
- **Revue de littérature :** trois références d'Aéroports de Paris, trouvées dans le dossier du projet trafic. La méthode de Kenza (Sallier, 2010, *European Transport Conference*) ; deux notes internes de prévision probabiliste, qui calibrent le PIB sur les erreurs des modèles d'ADP et non sur celles du FMI. L'une propose d'extrapoler l'écart-type de l'erreur avec l'horizon : piste pour l'après-2031.

179 tests ; six mutations du module, toutes rattrapées.

---

## 🌍 Probabilités de Récession : les Crises Mondiales à Part (30 Septembre 2026)

Le test en temps réel montrait des probabilités de récession trop basses (38 % pour 49 % observés sur 2000-2019) : apprises sur les seules fréquences passées, elles dépendaient des crises que contenait la période d'apprentissage. Correction : les crises mondiales sont traitées à part.

- **Récessions mondiales :** reculs du PIB mondial par habitant (Banque Mondiale, depuis 1961 : 1975, 1982, 1991, 2009, 2020), collectés par le pipeline dans `world_gdp_per_capita_growth.csv`. Une période de 5 ans en contient une dans 41 % des cas.
- **Probabilité d'un pays :** π × fréquence de recul dans les périodes passées en crise + (1 − π) × fréquence hors crise, dans sa cellule (classe × groupe, replis habituels). Sans période en crise pour l'estimer, la fréquence toutes périodes la remplace.
- **Éprouvé en temps réel** (seules les récessions et l'historique connus à la date de chaque édition) : compétence de 11,8 % contre 7,2 % (gain significatif), probabilité moyenne de 41 %.
- **En production,** les probabilités bougent peu (États-Unis 65 %). Les fourchettes donnent en plus les probabilités conditionnelles, pour les scénarios : 98 % pour les États-Unis si une récession mondiale survient d'ici 2031, 42 % sinon.

Le pipeline collecte désormais la croissance mondiale par habitant ; les tests la simulent pour rester hors ligne. 176 tests ; six mutations, toutes rattrapées. Une septième, où la liste des récessions voyait l'avenir, est restée sans effet : les périodes d'apprentissage finissent deux ans avant l'édition, aucune récession future ne peut y tomber. Le test porte désormais sur la probabilité de crise, où la fuite d'information compterait.

---

## 🎯 Fourchettes et Probabilités Éprouvées en Temps Réel (30 Septembre 2026)

Suite de la revue de littérature : nouveau module `pib.calibration`, dans la chaîne. Chaque édition de 2000 à 2019 reçoit des fourchettes et des probabilités de recul tirées des seules erreurs connues à sa date (éditions jusqu'à v − 7 à 5 ans). Scores propres (score d'intervalle, CRPS, Brier), méthodes comparées sur les mêmes 6 874 projections, intervalles de confiance par bootstrap en blocs d'années visées.

- **Fourchettes :** couverture de 79 % (76 à 82 %) pour une cible de 80 %, mais de 66 à 86 % selon l'édition ; 58 % tirées de l'historique du pays.
- **Ce qui a changé dans notre lecture :** le conditionnement ne se justifie que par le groupe de revenu et pondéré par le PIB. Le score d'intervalle pondéré vaut 33,5 pour la méthode retenue contre 36,0 pour une fourchette unique, écart significatif. Sans pondération, méthode retenue, classe seule et fourchette unique se valent. La revue de littérature est corrigée : l'article revendiquera des fourchettes poolées calibrées en temps réel, pas un gain du conditionnement par la croissance projetée.
- **Probabilités de récession :** compétence de 7,2 % sur une probabilité unique (4,5 à 10,2 %), due à la classe de croissance ; trop basses sur 2000-2019 (38 % pour 49 % observés).

173 tests ; cinq mutations du module, toutes rattrapées.

---

## ✈️ Trafic Aérien et PIB après 2008 (30 Septembre 2026)

Test de l'hypothèse : le retard du trafic aérien après 2008 s'explique-t-il en partie par l'écart du PIB aux projections d'avant la crise ? Option `--trafic` de `pib.cas_de_crise`.

- **Données.** La première piste, le trafic de la Banque Mondiale (données de l'OACI, par pays d'immatriculation des compagnies), a été écartée pour l'essentiel : sa série est rompue en 2010 (+15 % pour l'Union européenne, +31 % pour l'Asie de l'Est en un an, quand l'IATA donnait +5 % pour les compagnies européennes), et un premier test sur 80 pays avec cette série ne disait rien (R² de 0,02). Retenu : Eurostat (`avia_paoc`, trafic par aéroport, homogène depuis 2004) pour 30 pays européens, et la Banque Mondiale pour les seuls États-Unis, dont la série est cohérente.
- **Résultat agrégé.** En 2013, retard du trafic sur sa tendance de 2004-2007 : −35 % en Europe, −19 % aux États-Unis. L'écart du PIB à la projection d'octobre 2008, multiplié par une élasticité de 1,0 à 1,5, en explique 30 à 45 % des deux côtés.
- **Entre pays européens.** La relation entre trafic et PIB, forte avant la crise (pente 2,9, R² 0,54 en 2004-2007), disparaît après (pente 0,5, R² 0,06 en 2007-2013). Le PIB n'explique pas les différences de trafic entre pays.
- **Réserves.** La tendance de 2004-2007 inclut l'essor des compagnies à bas coûts ; l'élasticité est une hypothèse ; passagers et non passagers-kilomètres.

167 tests ; quatre mutations du volet trafic, toutes rattrapées.

---

## 🗃️ Le Réalisé aussi se Révise : Millésimes des WDI (30 Septembre 2026)

La Banque Mondiale archive chaque édition de ses World Development Indicators (source « WDI Database Archives » de son API : 142 éditions depuis avril 1989, le PIB à partir de 1994). Nouveau module `pib.millesimes_bm`, dans la chaîne : collecte des éditions manquantes dans `data/raw/wdi_archive/` (non versionné, 31 Mo ; première collecte d'une vingtaine de minutes), puis, pour chaque rapport, révisions depuis la première publication et biais du FMI selon la référence.

- **Croissance :** révision absolue médiane de 0,13 point un an après la première publication, 0,57 point à ce jour ; plus d'un point dans 35 % des cas.
- **Niveau en dollars :** révisé de plus de 10 % dans 21 % des cas en cinq ans, 38 % à ce jour, surtout à la hausse (+4,3 % en médiane) ; le niveau de raccord des projections est lui-même incertain.
- **Robustesse du biais :** à un an, +0,88 point contre la croissance publiée par la Banque Mondiale à la fin de l'année suivante, +0,86 contre la ré-estimation du FMI, +0,68 contre la série actuelle. Le biais ne tient pas à la référence propre du FMI ; une partie s'efface avec les révisions ultérieures des données.

**Corrections en cours de route.** Les éditions de 1989 à 1993, sans PIB, faussaient le type des colonnes au chargement ; elles sont écartées. Les années antérieures à la première édition archivée n'ont pas de vraie première publication (la Chine 1980 « publiée » en 1994) : elles sont exclues des révisions.

163 tests ; quatre mutations du module, toutes rattrapées.

---

## 👥 Population et PIB par Habitant (30 Septembre 2026)

Les modèles de trafic aérien raisonnent par habitant (le modèle de long terme de l'OACI relie les passagers-kilomètres par habitant au PIB par habitant). La collecte ajoute la population : `SP.POP.TOTL` à la Banque Mondiale, `LP` au FMI jusqu'à l'horizon. La population projetée est raccordée au dernier niveau observé, avec son propre facteur (`Facteur_Raccord_Population`) : les deux sources divergent de plus de 5 % pour 42 pays (Éthiopie −18 %, Yémen −55 % au FMI). Nouvelles colonnes : `Population_Millions`, `GDP_Real_Per_Capita_USD_2015` et `GDP_Real_PPP_Per_Capita_Intl_2021` dans la série ; population, PIB en volume par habitant et leurs croissances dans la synthèse ; population et PIB par habitant en volume dans le détail par pays de la page de résultats.

De 2024 à 2031, la croissance par habitant est de 2,0 % par an au Nigeria pour 4,2 % de PIB, de 6,6 % en Éthiopie pour 8,4 % ; en Chine, où la population baisse, elle dépasse celle du PIB.

À plus long terme, les projections probabilistes de l'ONU (*World Population Prospects*) serviront quand les horizons du chantier 3 dépasseront celui du FMI.

156 tests.

---

## 📚 Revue de Littérature (30 Septembre 2026)

`docs/revue_litterature.md` et `docs/references.bib` (94 références, vérifiées en ligne ; BibTeX tiré de Crossref pour les 72 qui ont un DOI). Établi : biais optimiste du WEO et son origine dans les récessions non prévues, échec à prévoir les récessions, avantage sur la prévision naïve qui s'efface avec l'horizon, fourchettes tirées des erreurs passées (y compris autour du WEO pour le G7 à court terme, Becker, Krüger et Schienle 2025), perte de niveau après 2008 (Fatás et Summers 2018). Apparemment nouveau : fourchettes de niveau à 5 ans conditionnelles pour environ 190 pays, probabilité de récession conditionnelle à la projection, propagation de l'erreur calibrée du FMI aux prévisions de trafic aérien.

**Vérification suggérée par la revue.** Hors années de recul de chaque pays, le biais de croissance disparaît presque : à un an, −0,11 point en moyenne, +0,02 pondéré par le PIB (contre +1,00 et +0,58) ; hors 2009 et 2020 seulement, il reste de +0,62. L'optimisme du FMI tient aux reculs qu'il n'annonce pas, comme l'avait conclu son Bureau indépendant d'évaluation (2014). Exclure selon le résultat étant en partie mécanique, c'est une lecture, pas une preuve.

---

## 🏦 Cas d'Étude : la Crise de 2008 (30 Septembre 2026)

Question posée : la chute du PIB de 2009 avait-elle été prévue, et le rebond qui a suivi ? Nouveau module `pib.cas_de_crise` (hors chaîne, `--annee 2009` ou `2020`), résultats consignés dans `docs/cas_crise_2008.md`.

- **La chute n'a été vue que dans l'année même.** Octobre 2008 : +3,0 % pour le monde, recul annoncé pour 7 pays (16 % du PIB mondial). Il en est survenu 89 (77 %). Avril 2009 voit la chute et l'exagère (−1,3 % contre −0,6 %).
- **Le rebond non plus.** Avril 2009 sous-estime la croissance 2010 pour 77 % des pays, de −3,0 points pondéré par le PIB ; les prévisions d'avant la crise étaient plus justes pour 2010.
- **En niveau, pas de retour sur la trajectoire.** En 2013, le PIB mondial reste 6,4 % sous le niveau projeté en octobre 2008 (économies avancées −7,4 %, Espagne −17,8 %) ; les États-Unis, le Royaume-Uni, l'Italie et l'Espagne finissent même sous la projection d'avril 2009.

**Correction en cours d'analyse.** Le premier calcul prenait pour réalisé la dernière valeur du classeur, qui ne ré-estime chaque année que deux ans après, et ordonnait les éditions alphabétiquement (avril après octobre). L'estimation actuelle vient désormais de la dernière édition archivée ; les niveaux réalisés bougent de quelques dixièmes, les conclusions tiennent.

Le lien avec la demande de trafic aérien fait l'objet d'une note dans le dossier *Transport Aérien* du Google Drive. Au niveau mondial, le trafic a rebondi plus vite que le PIB en 2010 (+7,5 % contre +5,1 %, IATA) ; les marchés restés sous leur pic d'avant la récession fin 2010, intérieurs américain et japonais, sont ceux d'économies dont le PIB a fini sous la projection d'après-choc.

150 tests ; trois mutations du cas d'étude, toutes rattrapées.

**2020, par contraste** (`docs/cas_crise_2020.md`). Chute non annoncée avant l'année (octobre 2019 : recul pour 10 pays, 1 % du PIB mondial ; survenu : 162 pays, 79 %), mais mesurée juste en avril 2020 (−3,0 % contre −3,1 %) ; rebond de 2021 prévu (−0,4 point pondéré par le PIB) ; en 2024, économies avancées revenues sur leur trajectoire d'avant la crise (+0,7 %), émergentes non (−5,4 %). Pour le trafic aérien, l'épisode ne teste pas le lien entre PIB et demande : jusqu'en 2022-2023, le trafic était limité par les restrictions de voyage, pas par le revenu. Une première conclusion en sens contraire (« le PIB n'explique qu'une faible part du retard ») a été retirée.

---

## 📉 Risque de Récession ; Révisions d'une Édition à l'Autre (30 Septembre 2026)

**Les récessions que la trajectoire ne montre pas.** Le FMI n'annonce presque jamais de recul du PIB au-delà de l'année en cours : à un an, 2,4 % de ses projections sont négatives, contre 14,2 % des croissances réalisées ; il n'avait annoncé que 10 % de ces reculs. Sur les cinq années suivant une édition, un recul était annoncé dans 3 % des cas et en est survenu un dans 45 % (48 % pondéré par le PIB, 49 % pour les vingt premières économies ; 32 % hors des périodes contenant 2009 ou 2020), la pire année à −3,4 % en médiane. L'erreur de niveau porte désormais la pire année projetée et réalisée des horizons 1 à h (`pire_croissance_*`), d'où deux synthèses (`weo_recession_by_horizon_*`, `weo_recession_risk_*`) et une nouvelle section de la page de résultats.

**Une probabilité par pays.** Chaque fourchette reçoit la probabilité d'au moins une année de recul d'ici son horizon (`probabilite_recul_pct`, 2027-2031 aujourd'hui) et la profondeur typique (`pire_annee_mediane_pct`), tirées des mêmes projections comparables : classe de croissance projetée × groupe de revenu. États-Unis et grandes économies avancées : 65 % ; Chine : 46 % ; Inde : 23 %. Prédicteurs comparés sur les éditions 2008-2019, probabilités calculées sur 1990-2007 (score de Brier) : probabilité unique 0,279 ; groupe de revenu 0,274 ; classe de croissance 0,252 ; classe × groupe 0,250 ; fréquence passée des reculs du pays 0,283 et volatilité passée 0,283, moins bonnes qu'une probabilité unique. Le niveau dépend des crises de la période (38 % des cas avant 2008, 56 % après), l'ordre des classes non.

**Ce que corrige chaque édition.** Nouveau module `pib.revisions_weo`, lancé par `produire_rapports.py` après l'évaluation. Les éditions à deux ans et plus de l'année visée ne révisent presque pas (±0,03 point) ; l'édition d'avril de l'année visée retire 0,61 point en moyenne, celle d'octobre 0,32 : le biais optimiste se résorbe dans les dernières éditions (somme des révisions −1,09 point, biais à 5 ans +0,93). Test de Nordhaus : corrélation entre révisions successives de −0,09 à +0,18, légèrement positive près de l'année visée. Sortie `weo_forecast_revisions_*`.

**Ce que change la dernière édition.** Entre les deux dernières éditions archivées (octobre 2025, avril 2026), la croissance cumulée 2024-2030 — ce que retiennent les projections raccordées — change de plus de 2 % en volume pour 52 pays sur 189, de plus de 5 % en dollars pour 64. Les révisions de l'historique (changement d'année de base des prix constants : Inde, Royaume-Uni et 12 autres ; PIB en dollars révisé de plus de 5 % : 10 pays) sont signalées : le raccord les neutralise. Premier essai contrôlé sur l'année de raccord : pour le rapport le plus récent, 2025, encore estimée par l'édition d'octobre 2025, le test signalait 31 pays, prenant des révisions de l'inflation estimée pour des changements de base. Le contrôle porte désormais sur l'année de l'ancienne édition moins deux. Sortie `weo_edition_revisions.csv`.

**Correction.** La calibration des fourchettes rangeait les économies par année visée ; or avril et octobre visent la même année au même horizon, si bien que chaque pays y comptait deux fois et que les « vingt premières économies » n'en comptaient que dix. Le rang se prend désormais par édition. Couverture des vingt premières : 94,0 % au lieu de 93,8 %, conclusion inchangée.

145 tests ; douze mutations, toutes rattrapées.

---

## ↩️ Fourchettes Corrigées ; Efficience des Prévisions (29 Septembre 2026)

**Correction.** Les fourchettes livrées plus tôt dans la journée s'appuyaient sur l'historique propre de chaque pays (dès vingt années visées), au motif qu'il décrivait mieux une grande économie que son groupe de revenu. Le test rétrospectif le dément : calculées sur les éditions 1990-2007, elles ne contenaient que 67 % des erreurs des éditions 2008-2019, pour une cible de 80 %. Le biais d'un pays ne se reproduit pas d'une période à l'autre — corrélation de 0,01 ; la Chine passe de −1,9 à +1,0 point, l'Inde de −0,5 à +1,8 —, et la dispersion à peine (0,23). Le constat mis en avant alors (« Japon, France et Italie : fourchette entièrement sous la projection ») ne tenait pas davantage.

Les fourchettes reposent désormais sur les projections comparables : même classe de croissance cumulée projetée (cinq classes de même effectif) et même groupe de revenu, repli sur la classe seule sous cent cas. Couverture rétrospective : 83 % (94 % pour les vingt premières économies, prudentes ; 78 % pour les pays à faible revenu). Variantes écartées au même test : classe seule (83 %, mais 75 % pour les pays à faible revenu), classe × taille de l'économie (81 %). Le test est refait à chaque exécution (`gdp_projection_bands_calibration.csv`), la page de résultats le cite.

**Efficience.** Ce qui justifie le conditionnement : plus le FMI annonce de croissance, plus il surestime. Pente de Mincer-Zarnowitz (réalisé sur prévu, 1 % extrême retiré de chaque côté) : 0,93 sur l'année en cours, 0,74 à un an, 0,57 à 5 ans. À 5 ans, biais médian de −0,36 point pour le quintile des prévisions les plus modestes, +1,35 pour les plus fortes ; erreur de niveau médiane de +1,7 % à +6,8 % selon la croissance cumulée projetée.

129 tests ; six mutations de la nouvelle méthode, toutes rattrapées.

---

## 🗄️ Avril et Octobre, Prévision Naïve, Croissance Mondiale ; Archive des Éditions (29 Septembre 2026)

Les projections alimentent la prévision du trafic aérien, projet distinct. Côté PIB, trois lectures complètent l'évaluation et une archive prépare la suite.

- **Avril ou octobre.** L'horizon 0 mêlait deux éditions à six mois d'écart : sur l'année en cours, octobre est sans biais (+0,01 point, erreur absolue 1,40), avril penche de +0,35 (2,01). Synthèse `weo_forecast_bias_by_season_*`.
- **Face à une prévision naïve** — la croissance moyenne des années v−5 à v−2, déjà connues du FMI à l'édition v : le FMI est plus proche du réalisé dans 74 % des cas sur l'année en cours, 56 % seulement à 5 ans, où son erreur absolue ne vaut que 18 % de moins. Sortie `weo_forecast_vs_naive_*`.
- **Croissance mondiale** : l'agrégat du FMI, jusque-là écarté, est évalué contre sa seule ré-estimation (+0,56 point à un an, +0,83 à 5 ans). Premier essai contre la Banque Mondiale abandonné : elle agrège le monde aux taux de change, non à parité de pouvoir d'achat, et sa croissance mondiale est inférieure de 0,4 point en moyenne (23 années sur 25) — le biais en aurait été gonflé d'autant. Sortie `weo_world_bias_*`.
- **Archive des éditions** : l'API ne servant que l'édition courante et la précédente, `pib.update_weo_editions` archive désormais chaque édition servie en entier (tous pays, 145 indicateurs, PIB en dollars courants compris) dans `data/raw/weo_archive/`, une fois pour toutes. Premières éditions archivées : `F2025` et `S2026`. De quoi mesurer, édition après édition, les erreurs en dollars courants que la base historique ne permet pas.

121 tests ; sept mutations, toutes rattrapées.

---

## 🎯 PIB Prévu et PIB Réalisé ; Lectures du Biais (29 Septembre 2026)

Question posée : les analyses sont-elles bien fondées ? Pour l'essentiel, oui ; mais l'évaluation des prévisions surinterprétait son chiffre phare, et ne reliait pas ses résultats aux projections que les rapports présentent.

**Le biais de croissance, relu.** « Le FMI surestime la croissance d'environ un point » est une moyenne qui compte chaque pays pour un. À un an, pondéré par le PIB de l'année visée, le biais vaut +0,58 point ; la médiane, +0,34 ; sans 2009 ni 2020, +0,62. Les erreurs d'une même année n'étant pas indépendantes, l'intervalle de confiance est désormais calculé par grappes d'années visées : +0,38 à +1,62 point, soit une erreur type six fois celle qui les supposerait indépendantes. Le biais va de +0,7 point (revenu élevé) à +1,7 (faible revenu). La synthèse par horizon porte ces lectures (`biais_pondere_pib`, `ic95_*`, `biais_hors_recessions_mondiales`), une synthèse par groupe de revenu s'y ajoute, et le graphique d'exactitude montre le biais pondéré.

**PIB prévu et PIB réalisé.** L'analyse manquante : les croissances projetées par chaque édition, enchaînées, comparées aux croissances réalisées enchaînées de même. À 5 ans, le niveau prévu dépasse le réalisé de +4,6 % en médiane (+4,4 % pondéré par le PIB), de plus de 5 % dans 49 % des cas contre 15 % en sens inverse ; de +3,6 % (revenu élevé) à +6,0 % (faible revenu). Nouvelles sorties `weo_level_*` et graphique `gdp_forecast_level_errors.png`. Mesure en volume seulement : la base historique du FMI ne contient que des taux.

**Les projections à l'aune des erreurs passées.** Les projections 2031 (édition d'avril 2026, 5 ans d'horizon) reçoivent une fourchette empirique : 10ᵉ à 90ᵉ centile des erreurs de niveau passées au même horizon, celles du pays s'il en compte sur au moins vingt années visées (169 pays), sinon de son groupe de revenu. Premier essai avec les seuls groupes : les États-Unis recevaient la marge de toutes les économies à revenu élevé (−15 à +7 %), petites économies volatiles comprises, alors que leur propre historique donne −9,7 à +5,0 %. Pour le Japon, la France et l'Italie, la fourchette est entièrement sous la projection. Sorties `gdp_projection_bands.csv` et onglet `Fourchettes_2031` du classeur.

Le groupe de revenu de la Banque Mondiale (classification courante, appliquée à toute la période) est désormais collecté par le pipeline et suit chaque pays jusque dans la synthèse, pour que l'évaluation reste hors ligne. La page de résultats gagne deux sections, dont les commentaires se déduisent des chiffres.

115 tests ; dix mutations des nouvelles analyses, toutes rattrapées.

---

## 🗂️ Réorganisation du Dépôt (29 Septembre 2026)

Les quinze fichiers de code, de notebooks, de tests et de documentation s'entassaient à la racine. Ils sont désormais rangés par nature, historique git conservé (`git mv`) :

| Avant (racine) | Après |
|---|---|
| `http_utils.py`, `fetch_*.py`, `gdp_pipeline.py`, `update_weo_editions.py`, `evaluate_forecasts.py`, `visualize_gdp.py`, `build_results_page.py` | `pib/` — paquet Python, modules lancés par `python -m pib.<module>` |
| `gdp_analysis_notebook*.ipynb`, `create_notebook*.py` | `notebooks/` |
| `test_gdp_pipeline.py` | `tests/` (`pytest.ini` : `testpaths`, `pythonpath`) |
| `documentation_gdp.tex`, `.pdf` | `docs/` |

`produire_rapports.py` reste à la racine, seul point d'entrée ; il lance les étapes comme modules du paquet, qui reste importable quel que soit le répertoire courant. Les notebooks, que Jupyter exécute désormais dans `notebooks/`, retrouvent seuls la racine du dépôt : le notebook Python remonte jusqu'au dossier qui contient `pib/`, le notebook Julia part de l'environnement activé par son noyau (`Project.toml` de la racine). Les messages d'erreur renvoient à `python produire_rapports.py` plutôt qu'à des scripts qui n'existent plus à la racine.

Le README est réordonné — démarrage rapide, organisation du dépôt, utilisation, sources, méthode, livrables, provenance, tests — et corrigé au passage (sources Banque Mondiale « de 1960 à 2024 », venv « hors du dossier Nextcloud »). La documentation LaTeX gagne une section *Organisation du Dépôt*, les deux indicateurs en volume de la Banque Mondiale, qui manquaient à la liste des sources, et un guide couvrant les deux notebooks. Les entrées plus anciennes de ce journal gardent les chemins de leur époque.

---

## 📥 Éditions du WEO depuis l'API SDMX du FMI (29 Septembre 2026)

`WEOhistorical.xlsx` ne se télécharge qu'à la main (403 pour les scripts, y compris sur le lien d'un autre dépôt consulté, `thompalec/Forecasting-IMF-World-Economic-Outlook-using-nowcasts`, qui procède lui aussi manuellement). L'API SDMX du FMI (`api.imf.org`) accepte en revanche les scripts : elle sert l'édition courante (`WEO`) et des archives (`WEO_2025_OCT_VINTAGE`), identiques au classeur (écart nul sur `S2026`, ≤ 0,0005 sur `F2025`), mêmes codes pays.

`update_weo_editions.py` ajoute les éditions absentes du classeur à `data/raw/weo_editions_api.csv` (cumulatif, versionné, classeur prioritaire), sur les horizons −2 à +5 et pour les trois onglets (`NGDP_RPCH`, `PCPIPCH`, `BCA_NGDPD`). Le flux courant n'indique pas son édition : elle est déduite de la plus récente archive et vérifiée par l'horizon servi (édition + 5), faute de quoi le script s'arrête. `produire_rapports.py` le lance à chaque exécution (`--sans-editions-api` pour s'en passer).

Aujourd'hui, le classeur contient déjà les deux éditions servies : rien n'est ajouté. Vérifié en simulant le cas d'octobre — classeur privé de `S2026` : l'API la rétablit, et l'évaluation est identique à celle du classeur complet (78 490 projections, valeurs à 5·10⁻⁷ près, synthèse par horizon identique).

102 tests ; dix mutations de l'horizon et des éditions, toutes rattrapées.

---

## 🔭 Horizon de Prévision Automatique (29 Septembre 2026)

L'API DataMapper renvoie à chaque appel toutes les années de l'édition du WEO — jusqu'en 2031 pour celle d'avril 2026 —, mais le pipeline coupait à `--fcst-end 2030`. Sans cette option, l'horizon est désormais celui de l'édition : la dernière année dont le PIB projeté couvre plus de la moitié des pays. Il avancera d'un an à chaque édition de printemps. 2031 couvre les mêmes 188 pays que 2030 : aucun pays ne perd son rang (183 dans le rapport de référence, 180 dans le plus récent).

Les noms suivent : `gdp_unified_2000_2031.csv`, `CAGR_Prevision_2024_2031_Pct`, `Rank_2031_Forecast`… Les titres et libellés des deux notebooks, qui portaient encore 2030 ou 2024 en dur, suivent désormais les bornes du run ; au passage, `analyze_country` du notebook Python plantait sur un pays sans rang (`int(NaN)`) et affichait des milliards en « M$ ».

---

## 📅 Deux Rapports : Référence et Plus Récent (29 Septembre 2026)

La Banque Mondiale publie 2025 pour 186 pays, mais pas encore pour les Émirats arabes unis (27ᵉ économie), les Bahamas et Aruba. `--end-year 2025` les privait de rang ; `--end-year 2024`, défaut jusque-là, ignorait les données publiées.

Sans `--end-year`, le pipeline choisit désormais la dernière année observée d'après les données et produit jusqu'à deux rapports :

- **Référence** (`data/`, `outputs/`) : parmi les cinq dernières années observées, la plus récente dont les pays sans rang pèsent moins de 0,1 % du PIB des pays classables — 2024, 183 pays classés. Seuil en PIB et non en nombre de pays : un maximum strict aurait retenu 2023 pour le seul Saint-Marin (0,002 % du PIB).
- **Plus récent** (`plus_recent/`) : la dernière année publiée — 2025, 180 pays. N'existe que s'il diffère de la référence ; supprimé dès qu'il devient sans objet, pour ne pas laisser un rapport périmé en place.

Le choix est consigné dans le bloc `rapport` de chaque `extraction_metadata.json`, et chaque page de résultats renvoie vers l'autre rapport. `produire_rapports.py` enchaîne la chaîne complète pour chacun. Vérifié : le rapport de référence est identique, octet pour octet, à celui du code précédent avec `--end-year 2024`, évaluation comprise.

91 tests ; six mutations du mécanisme (seuil ignoré, règle en nombre de pays, rapport périmé conservé, valeurs précoces prises pour une année, frontière de prévision non déplacée, rapports intervertis), toutes rattrapées.

---

## 🔧 Correctifs du 29 Septembre 2026

Une revue du dépôt, menée en exécutant le pipeline sur les données réelles, a mis au jour trois défauts du même type que ceux du 12 août — des valeurs fausses, sans aucune erreur — et plusieurs fragilités.

1. **Écarts de rang calculés sur des ensembles différents.** Chaque rang était calculé sur les pays renseignés dans sa propre colonne. Taïwan, absent de la Banque Mondiale, entrait 22ᵉ au classement 2030 ; le Pakistan, sans projection FMI au-delà de 2025, en sortait. `Rank_Change` était faussé pour 140 pays sur 183 (Belgique −4 au lieu de −3, Iran −16 au lieu de −15), `Ecart_Rang_Nominal_PPA` pour 130 sur 195. Tous les rangs portent désormais sur un même panel : les 183 pays renseignés aux deux dates et sur les deux bases.

2. **Kosovo compté deux fois.** Le FMI code le Kosovo `UVK` (API) ou `KOS` (base historique), la Banque Mondiale `XKX` ; de même `WBG` / `PSE` pour la Cisjordanie et Gaza. La jointure sur le code produisait deux entités. Ces codes sont convertis à la lecture.

3. **Raccord incomplet.** Le facteur du nominal était appliqué à la PPA courante, et le PIB par habitant n'était pas raccordé. D'où des marches à la jonction : PPA du Burundi −46 % en 2025 (le FMI projette +6,9 %), PIB par habitant +121 %. Chaque série a désormais son propre facteur (`Facteur_Raccord_PPA`, `Facteur_Raccord_Par_Habitant`) et ses valeurs FMI en regard.

4. **Évaluation hors croissance du PIB.** La référence Banque Mondiale était toujours la croissance du PIB, y compris pour `--indicateur pcpi_pch` : l'inflation projetée était comparée à la croissance observée. Elle est réservée à `ngdp_rpch`. Pour l'inflation, les moyennes (biais de 900 à 1 900 points, à cause des projections d'hyperinflation du Venezuela) sont doublées de médianes, et le script avertit quand les moyennes sont dominées par des valeurs extrêmes.

5. **Échecs silencieux.** Un indicateur injoignable était signalé puis ignoré, une liste de pays manquante laissait les agrégats (Banque Mondiale : liste de repli incomplète ; FMI : aucun repli) entrer dans les classements, et les scripts sortaient avec le code 0 en cas d'échec. Les requêtes passent par `http_utils.get_json` (trois tentatives), un échec final interrompt le traitement avec un code non nul, et les réponses paginées de la Banque Mondiale sont lues en entier.

6. **Bornes et fichiers.** Une prévision ne commençant pas l'année suivant l'historique laissait le chaînage franchir une année absente : ces bornes sont refusées, et le chaînage s'interrompt sur tout trou. Les scripts en aval choisissaient la série unifiée la plus récemment modifiée (ou la dernière par ordre alphabétique pour les notebooks et les tests) : ils lisent désormais celle que désigne `extraction_metadata.json` (d'où `JSON` dans `Project.toml`). L'onglet Excel des séries et le titre du graphique d'exactitude suivent les données ; les conclusions de la page de résultats sont déduites des chiffres au lieu d'être rédigées d'avance.

7. **Ménage.** Le dossier `forecasts/` (ancien script d'extraction, redondant avec `evaluate_forecasts.py`) est supprimé ; ce journal remplace `SESSION_STATE.md`, dont les sections d'arborescence et de reprise, périmées, doublaient le README. Badge du README pointé vers `fbastin/pib-mondial`.

85 tests (76 unitaires, 9 sur les fichiers produits). Treize mutations, une par défaut corrigé, sont toutes rattrapées. Résultats de l'évaluation quasi inchangés (69 345 projections, 196 pays avec le Kosovo et la Cisjordanie et Gaza).

---

## 🔧 Correctifs du 12 Août 2026

Deux défauts faussaient l'ensemble des livrables analytiques ; les données et visuels ont été régénérés après correction.

1. **Agrégats comptés comme des pays.** `WB_AGGREGATES` était défini mais jamais appliqué, et le filtre `len(country_code) == 3` ne rejetait ni `WLD` ni `OED`. Le classement mondial plaçait *World*, *OECD members* et *IDA & IBRD total* devant les États-Unis (12ᵉ) et la Chine (16ᵉ) ; les graphiques « Top 10 » traçaient donc surtout des agrégats. Le drapeau `is_aggregate` est désormais construit depuis les endpoints de métadonnées des deux API (78 agrégats / 217 pays côté Banque Mondiale, 241 pays côté FMI).

2. **Pays scindés en deux séries.** Les payloads d'indicateurs FMI ne contiennent pas de bloc `countries` : `parse_imf_data` retombait sur le code brut (`USA` au lieu de `United States`). Le pivot sur `(code, nom)` produisait alors deux lignes par pays — l'une sans prévision, l'autre sans historique — d'où un **PIB 2030, un CAGR prévisionnel et un rang 2030 vides pour toutes les grandes économies**, et des séries dédoublées dans le dashboard. Les libellés proviennent maintenant de `/api/v1/countries` et la jointure se fait sur le seul code ISO.

3. **Fichiers intermédiaires absents.** `gdp_pipeline.py` n'écrivait ni le JSON brut FMI ni les CSV par source, pourtant documentés. Il les enregistre désormais.

**Environnement** : venv à `~/.venvs/gdp` (hors dossier Nextcloud). Le `python3` système du WSL n'a aucune des dépendances.

---

## 🎯 Évaluation des Prévisions d'Époque (12 Août 2026)

Source apportée par l'utilisateur : la **WEO Historical Forecasts Database** du FMI (`data/raw/WEOhistorical.xlsx`), qui consolide toutes les éditions depuis 1990 — bien meilleure que l'approche envisagée initialement (lire une centaine de fichiers d'éditions séparés). Le lecteur de millésimes individuels a donc été supprimé et remplacé.

- **Structure** : 73 éditions (S/F 1990-2026), 201 entités, années visées 1988-2031, horizons **−2 à +5**. L'horizon se déduit de l'écart entre l'année visée et l'édition ; les valeurs d'horizon négatif sont des ré-estimations du passé et non des prévisions.
- **Deux références de comparaison** calculées côte à côte plutôt qu'arbitrées : la ré-estimation du FMI un an après (référence retenue — juger une prévision sur des révisions ultérieures la pénaliserait pour une information hors de sa portée) et la série observée de la Banque Mondiale.
- **Résultat** sur 69 169 projections et 194 pays : biais de **+0,18 point sur l'année en cours**, puis **+1,0 point dès l'horizon 1**, stable jusqu'à 5 ans, tandis que l'erreur absolue moyenne passe de 1,70 à 3,04 points. Par année visée : +7,3 points d'erreur médiane pour 2020, +3,8 pour 2009, rebond 2021 sous-estimé. La conclusion tient avec les deux références.
- Le classeur contient aussi `pcpi_pch` (inflation) et `bca_gdp_bp6` (balance courante), accessibles par `--indicateur`.

Nouveau visuel `gdp_forecast_accuracy.png`, section dédiée dans la page de résultats, provenance dans `data/raw/LISEZ-MOI-WEOhistorical.md`. 61 tests, dont 12 sur cette base ; les cinq mutations correspondantes sont rattrapées — dont une qui ne l'était pas au premier essai (le choix de la référence à un an n'était pas distinguable faute de ré-estimation à deux ans dans l'échantillon ; la fixture a été complétée).

**Note** : `forecasts/` contient encore le script d'extraction d'origine, son CSV intermédiaire et un venv. Le classeur source en a été déplacé vers `data/raw/` ; le reste est superflu et peut être supprimé — je ne l'ai pas fait, le venv étant votre environnement de travail. *(Dossier supprimé le 29 septembre 2026.)*

---

## 🔗 Recouvrement des Sources, Raccord, Évaluation (12 Août 2026)

Les deux jeux couvraient des périodes disjointes par construction : `fetch_forecast_gdp.py` filtrait les données FMI sur le seul horizon de prévision, alors que le WEO couvre **1980-2031**. Quarante-cinq ans étaient téléchargés puis jetés à chaque exécution.

1. **Recouvrement** : les estimations FMI des années observées sont conservées (`GDP_Nominal_FMI_Billions_USD`, `Ecart_Sources_Pct`). La Banque Mondiale reste la référence sur ces années — les valeurs FMI comparent, ne substituent pas.

2. **Raccord** (`splice_forecast_levels`) : les deux sources concordent au centième de pourcent pour la plupart des pays (écart médian 0,03 % en 2024) mais divergent pour une quinzaine. Juxtaposer l'observation de l'une et la projection de l'autre fabriquait une croissance inexistante — **16 pays sautaient de plus de 5 points**, le Soudan changeant de signe (−20 % affiché au lieu de +36 % projeté), le Burundi affichant +128 % au lieu de +43 %. Les niveaux projetés sont rebasés sur le dernier niveau observé, ce qui conserve la dynamique du FMI. Après raccord, la croissance livrée à la jonction reproduit exactement celle du FMI pour les 188 pays comparables (écart maximal 0,000000 point).

3. **Évaluation des prévisions** (`evaluate_forecasts.py`) — *approche remplacée le jour même par la WEO Historical Forecasts Database (voir plus haut) ; `data/raw/vintages/` n'existe plus* : l'API ne servant que le millésime courant, la qualité des prévisions ne peut s'apprécier qu'avec les éditions d'époque. Le site du FMI répond 403 aux scripts ; les fichiers se déposent à la main dans `data/raw/vintages/` (voir le `LISEZ-MOI.md`). Le lecteur s'appuie sur `Estimates Start After`, seule colonne distinguant projection et estimation, et refuse tout fichier qui en manque.

Nouveau visuel : `gdp_source_discrepancy_2024.png` (écart de mesure et marche évitée). 57 tests désormais, dont 11 sur le recouvrement, le raccord et la lecture des millésimes ; les cinq mutations correspondantes sont toutes rattrapées.

**Limite assumée** : le lecteur de millésimes est validé contre un fichier synthétique reproduisant le format réel (tabulé sous `.xls`, UTF-16, milliers séparés, `n/a`, pied de page), pas contre un téléchargement authentique — inaccessible depuis cet environnement.

---

## 📄 Page de Résultats Pilotée par les Données (12 Août 2026)

`build_results_page.py` génère `outputs/resultats_gdp.html` : tableaux lus dans `data/processed/`, graphiques inlinés en base64 depuis `outputs/`, faits saillants du texte recalculés à chaque build.

Motif : la première version de cette page portait ses chiffres en dur, dans un script hors du projet. Elle aurait affiché d'anciennes valeurs dès le run suivant, sans le signaler — le défaut même que le pipeline s'attache à éliminer. Deux garde-fous ajoutés au passage : les intitulés de colonnes sont reconstruits depuis les bornes du run (erreur explicite s'ils ne correspondent pas aux données), et les pays cités dans les commentaires sont tirés des lignes réellement affichées, pour qu'aucun texte ne mentionne un pays absent du tableau qu'il accompagne.

Un graphique manquant produit un avertissement et l'omission de sa section, sans faire échouer la construction.

---

## 🔧 Paramétrage, Provenance, Ménage (12 Août 2026)

1. **Le paramétrage des années était en trompe-l'œil.** Le README documentait `--start-year 1995`, mais les années de référence étaient figées en aval : nom du fichier unifié, colonnes de synthèse (`GDP_2024_*`, `CAGR_..._2000_2024_Pct`), frontière historique/prévision et bornes d'axe des graphiques. Conséquence : `--end-year 2023` ou `--fcst-end 2028` vidait **toute** la synthèse — colonnes introuvables, donc PIB, CAGR et rangs `NaN`, sans erreur. Même mode de défaillance silencieuse que les bugs précédents.

   Corrigé de bout en bout : `reference_years()` dérive les années des bornes, les noms de colonnes les portent, `visualize_gdp.py` les redétecte via `detect_years()`, et les deux notebooks reconstruisent les noms de colonnes au chargement (`C_CAGR_H`, `C_RANK_PPA`…). Ajout de `--data-dir` / `--output-dir` aux deux CLI.

   Vérifié : un run `1995-2023 / 2024-2028` produit `gdp_unified_1995_2028.csv`, des colonnes remplies (204/217 pour le PIB 2023), des graphiques avec frontière 2023 et axe 1995-2028 ; le notebook Python s'exécute dessus sans erreur. Le run par défaut produit exactement les mêmes noms de colonnes et valeurs qu'avant.

2. **Provenance** : chaque exécution écrit `data/extraction_metadata.json` — date d'extraction, bornes, indicateurs, volumes, couverture par colonne, et surtout le `lastupdated` de l'API Banque Mondiale (millésime réel des séries, ici 2026-07-13). Le FMI n'expose pas le millésime de son WEO ; c'est signalé explicitement dans le fichier.

3. **Ménage** : `jupyter` et `nbconvert` ajoutés à `requirements.txt` (le README demandait d'ouvrir les notebooks sans les lister). Les auxiliaires LaTeX (`.aux`, `.log`, `.out`, `.toc`) sont sortis du dossier synchronisé — compilation vers `build/`, seul le PDF reste à la racine. `__pycache__` supprimé.

4. **Tests des invariants** (`test_gdp_pipeline.py`, 38 tests, sans réseau) : les propriétés que les défauts rencontrés violaient sans lever d'erreur — agrégats hors classement, un libellé par code ISO, chaînage dont la croissance implicite égale le taux FMI, interruption sur année manquante, colonnes suivant les bornes du run, rangs cohérents avec leurs niveaux, CAGR `NaN` si non calculable. Les tests marqués `donnees` contrôlent les CSV produits et se sautent en leur absence.

   **Validés par mutation** : chacun des six défauts a été réintroduit dans une copie du code pour vérifier que la suite échoue bien. Les six sont rattrapés — un test qui ne tombe jamais ne garde rien.

---

## 💱 Volet PIB en Volume (12 Août 2026)

Les CAGR du projet étaient calculés sur le PIB **nominal en USD courants**, qui mélange croissance réelle, inflation et change. Un volet en volume a été ajouté.

- **Collecte** : deux indicateurs Banque Mondiale supplémentaires — `NY.GDP.MKTP.KD` (prix constants 2015) et `NY.GDP.MKTP.PP.KD` (PPA constants 2021).
- **Prévisions** : le FMI ne publie qu'un taux (`NGDP_RPCH`), pas un niveau. `extend_real_series()` chaîne donc les niveaux 2025-2030 à partir du dernier point observé ; une année manquante interrompt le chaînage au lieu d'extrapoler. 2 219 valeurs reconstituées.
- **Synthèse** : colonnes `GDP_Reel_*`, `CAGR_Reel_*` et `Ecart_Nominal_Reel_2000_2024_Pts` (nominal − réel, en points).
- **Visuels** : `gdp_nominal_vs_real_cagr_top15.png` (segments reliant les deux mesures) et `gdp_nominal_vs_real_trajectories.png` (deux panneaux).
- **Notebooks** : nouvelle section 7 dans les deux versions, `analyze_country` affiche désormais les deux lectures.

Résultats saillants sur 2000-2024 : Japon −0,77 % nominal / +0,65 % en volume (le seul écart négatif du Top 15, dû au yen), Russie 9,3 % / 3,1 %, Chine 12,0 % / 8,1 %, États-Unis 4,5 % / 2,1 %. Couverture : 199 pays sur 216 en volume pour 2024, 183 pour 2030.

### Volet niveaux : parité de pouvoir d'achat

La correction du change sur la croissance ne rend pas les **niveaux** comparables — le volume reste converti au taux de l'année de base. Les niveaux et rangs s'appuient donc aussi sur `GDP_Real_PPP_Billions_Intl` ($ internationaux constants 2021) : colonnes `GDP_PPA_*`, `Rank_PPA_2024` / `Rank_PPA_2030`, `Ecart_Rang_Nominal_PPA_2024`.

Le classement 2024 se réordonne : Chine 1ʳᵉ (devant les États-Unis), Inde 3ᵉ (au lieu de 5ᵉ), Russie 4ᵉ (10ᵉ), Indonésie 8ᵉ (16ᵉ), Turquie 12ᵉ (17ᵉ) ; Canada −6 rangs, Royaume-Uni −4, Allemagne et Italie −3. Visualisé par `gdp_ranking_nominal_vs_ppp_2024.png`.

Aucune base n'est « la bonne » : le taux de marché mesure le poids financier international, la PPA le volume de production disponible localement.

---

## 🔷 Version Julia du Notebook (12 Août 2026)

`gdp_analysis_notebook_julia.ipynb` transpose le notebook Python à l'identique (mêmes 7 sections, mêmes données) :

| Étape | Python | Julia |
|---|---|---|
| Données | pandas | CSV.jl + DataFrames.jl |
| Graphiques statiques | matplotlib / seaborn | Plots.jl, backend GR |
| Graphique interactif | Plotly Express | Plots.jl, backend plotly (PlotlyBase.jl) |

- Environnement décrit par `Project.toml` (`Pkg.activate(".")` puis `Pkg.instantiate()`), noyau IJulia lancé avec `--project=@.` — d'où la nécessité de démarrer Jupyter depuis le dossier du projet.
- Générateur : `create_notebook_julia.py`, calqué sur `create_notebook.py`.
- La collecte reste côté Python : le notebook Julia lit `data/processed/`, il n'appelle aucune API.

**PlotlyKaleido.jl a également été écarté.** Ajouté un temps pour supprimer un avertissement de Plots et permettre l'export statique des figures plotly, il lance un sous-processus Chromium qui, lorsqu'il ne démarre pas (machine chargée), fait **échouer la cellule** au lieu de dégrader silencieusement. Mauvais compromis pour un avertissement cosmétique : l'avertissement est désormais assumé et documenté dans le notebook. Conséquence : la figure interactive ne produit plus de PNG, seulement le rendu HTML/JSON plotly.

**PlotlyJS.jl a été écarté après essai.** Son affichage transite par WebIO, dont les messages corrompent la signature HMAC du noyau IJulia : la cellule interactive interrompait la connexion (`ValueError: Invalid Signature`) et bloquait toute la suite du notebook. Le backend `plotly()` de Plots.jl, adossé à PlotlyBase.jl, donne le même graphique interactif sans WebIO ni Blink — le noyau reste stable de bout en bout. Le notebook bascule donc `plotly()` en section 4 puis revient à `gr()` pour les sections 5 et 6.

Autres points d'adaptation : les `missing` sont convertis en `NaN` (helper `tonum`) car Plots ne les accepte pas ; la heatmap est construite comme une matrice pays × années avec annotations posées une à une, `sns.heatmap` n'ayant pas d'équivalent direct.

**Piège Plots à connaître** : avec `orientation = :h`, Plots déduit les bornes de l'axe vertical des **valeurs** des barres, pas de leurs positions. Tant que les deux grandeurs ont le même ordre (CAGR 0–12 contre positions 1–15) le graphique paraît correct par coïncidence ; dès qu'elles divergent (PIB en milliers de milliards contre positions 1–12), l'axe s'écrase et toutes les barres se superposent sur une ligne — sans qu'aucune erreur ne soit levée. Les deux graphiques à barres horizontales fixent donc `ylims = (0.4, nrow + 0.6)` explicitement.
