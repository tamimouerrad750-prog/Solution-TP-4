"""Chemins des fichiers et fonctions utilitaires."""
import csv, io, zipfile
from pathlib import Path


DOSSIER = Path(__file__).resolve().parent
ARCHIVE = DOSSIER / "jeux_donnees_fictifs_multi_organisations_isitn.zip"
CHU_DB, OAS_DB = DOSSIER / "chu.db", DOSSIER / "oas.db"
MEDIATOR_DB, WAREHOUSE_DB = DOSSIER / "mediator.db", DOSSIER / "warehouse.db"

def lire_csv(nom):
    with zipfile.ZipFile(ARCHIVE) as z:
        texte = z.read(f"jeux_donnees_fictifs_isitn/{nom}").decode("utf-8-sig")  # retire le BOM
    return list(csv.DictReader(io.StringIO(texte)))

def afficher(con, sql, params=()):
    cur = con.execute(sql, params)
    print(" | ".join(d[0] for d in cur.description))
    for ligne in cur:
        print(" | ".join("-" if v is None else str(v) for v in ligne))
