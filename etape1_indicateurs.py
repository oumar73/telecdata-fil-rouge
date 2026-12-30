import csv
from collections import Counter
from pathlib import Path

DOSSIER = Path(__file__).parent


def lire_csv(nom):
    """Retourne une liste de dictionnaires : un par ligne du fichier."""
    with open(DOSSIER / "donnees" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def taux_resiliation(liste):
    """Pourcentage d'abonnés résiliés dans la liste."""
    if not liste:
        return 0
    resilies = sum(1 for a in liste if a["statut"].strip().lower() == "résilié")
    return resilies / len(liste) * 100


abonnes = lire_csv("abonnes.csv")
offres = {o["id_offre"]: o for o in lire_csv("offres.csv")}

# Un seul enregistrement par identifiant
distincts = list({a["id_abonne"]: a for a in abonnes}.values())

rapport = []

# 1. Volume
rapport.append("=== 1. Volume ===")
rapport.append(f"Lignes du fichier : {len(abonnes)}")
rapport.append(f"Abonnés distincts : {len(distincts)}")
rapport.append(f"Lignes en double  : {len(abonnes) - len(distincts)}")

# 2. Résiliation
rapport.append("\n=== 2. Résiliation ===")
rapport.append(f"Taux global : {taux_resiliation(distincts):.2f} %")

# 3. Offres
rapport.append("\n=== 3. Offres ===")
for id_offre, offre in offres.items():
    groupe = [a for a in distincts if a["id_offre"] == id_offre]
    rapport.append(
        f"{offre['nom_offre']} : {len(groupe)} abonnés, "
        f"résiliation {taux_resiliation(groupe):.2f} %"
    )

for type_offre in ("prépayé", "forfait"):
    groupe = [a for a in distincts
            if offres[a["id_offre"]]["type_offre"] == type_offre]
    rapport.append(f"Résiliation {type_offre} : {taux_resiliation(groupe):.2f} %")

# 4. Régions (libellés bruts, sur toutes les lignes du fichier)
rapport.append("\n=== 4. Régions ===")
regions = Counter(a["region"] for a in abonnes)
for region, nombre in regions.most_common():
    rapport.append(f"{region!r} : {nombre}")

# 5. Âge
manquants = 0
aberrants = 0
valides = []
for a in distincts:
    texte = a["age"].strip()
    if texte == "":
        manquants += 1
        continue
    age = float(texte)
    if age < 10 or age > 100:
        aberrants += 1
    else:
        valides.append(age)

rapport.append("\n=== 5. Âge ===")
rapport.append(f"Âges manquants : {manquants}")
rapport.append(f"Âges aberrants : {aberrants}")
if valides:
    rapport.append(f"Âge moyen (valides) : {sum(valides) / len(valides):.1f} ans")

# 6. Revenu d'abonnement
prix = [float(offres[a["id_offre"]]["prix_mensuel_gnf"])
        for a in distincts if a["statut"].strip().lower() == "actif"]

rapport.append("\n=== 6. Revenu d'abonnement ===")
if prix:
    rapport.append(f"Prix mensuel moyen (actifs) : {sum(prix) / len(prix):,.0f} GNF")

texte_rapport = "\n".join(rapport)
print(texte_rapport)

with open(DOSSIER / "rapport_etape1.txt", "w", encoding="utf-8") as f:
    f.write(texte_rapport + "\n")
