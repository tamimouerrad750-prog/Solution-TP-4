"""Etape 2 : normalisation et table de correspondance."""
import sqlite3, unicodedata
from difflib import SequenceMatcher
from config import CHU_DB, OAS_DB, MEDIATOR_DB, afficher


def norm_nom(*parties):
    s = " ".join(p for p in parties if p)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))   # retire les accents
    return " ".join(s.upper().replace("-", " ").split())

def norm_date(d):
    return d.replace("/", "-")

def norm_sexe(s):
    return {"1": "M", "2": "F", "M": "M", "F": "F"}.get(s)

def construire_mapping():
    chu = sqlite3.connect(CHU_DB)
    oas = sqlite3.connect(OAS_DB)
    patients = {i: (norm_nom(n), norm_date(d), norm_sexe(s)) for i, n, d, s in
                chu.execute("SELECT patient_id, nom_complet, date_naissance, sexe FROM Patient")}
    assures = {i: (norm_nom(n, p), norm_date(d), norm_sexe(s)) for i, n, p, d, s in
               oas.execute("SELECT num_assure, nom, prenom, date_nais, sexe FROM Assure")}
    chu.close(); oas.close()

    liens, a_verifier, utilises = {}, [], set()
    for pid, cle in patients.items():
        exacts = [a for a, c in assures.items() if c == cle and a not in utilises]
        if len(exacts) == 1:
            liens[pid] = exacts[0]
            utilises.add(exacts[0])
        else:
            for a, c in assures.items():
                score = SequenceMatcher(None, cle[0], c[0]).ratio()
                if c[1:] == cle[1:] and score >= 0.8:
                    a_verifier.append((pid, a, round(score, 2)))

    lignes = [(pid, liens.get(pid), "exact" if pid in liens else "sans correspondance") for pid in sorted(patients)]
    lignes += [(None, a, "sans correspondance") for a in sorted(assures) if a not in utilises]

    med = sqlite3.connect(MEDIATOR_DB)
    med.execute('''CREATE TABLE Patient_Mapping (
        global_id INTEGER PRIMARY KEY, chu_id TEXT UNIQUE, oas_id TEXT UNIQUE, methode TEXT NOT NULL)''')
    med.executemany("INSERT INTO Patient_Mapping VALUES (?,?,?,?)",
                    [(1001 + i, *l) for i, l in enumerate(lignes)])
    med.commit()
    afficher(med, "SELECT * FROM Patient_Mapping")
    med.close()
    print("\nPaires à valider manuellement :", a_verifier or "aucune")
