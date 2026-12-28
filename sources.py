"""Etape 1 : creation des bases sources CHU et OAS."""
import sqlite3
from config import CHU_DB, OAS_DB, lire_csv


def creer_base(chemin, schema, tables):
    con = sqlite3.connect(chemin)
    con.executescript(schema)
    for table, fichier in tables:
        lignes = lire_csv(fichier)
        colonnes = list(lignes[0])
        con.executemany(
            f"INSERT INTO {table} ({','.join(colonnes)}) VALUES ({','.join('?' * len(colonnes))})",
            [[l[c] for c in colonnes] for l in lignes])
        print(f"{chemin} : {len(lignes)} lignes dans {table}")
    con.commit()
    con.close()

def creer_sources():
    creer_base(CHU_DB, '''
    CREATE TABLE Patient (patient_id TEXT PRIMARY KEY, nom_complet TEXT, date_naissance TEXT,
                          sexe TEXT, wilaya TEXT, groupe_sanguin TEXT);
    CREATE TABLE Consultation (consultation_id TEXT PRIMARY KEY, patient_id TEXT, date_consultation TEXT,
                               service TEXT, medecin TEXT, diagnostic TEXT, cout_dzd INTEGER);
    ''', [("Patient", "chu/patients.csv"), ("Consultation", "chu/consultations.csv")])

    creer_base(OAS_DB, '''
    CREATE TABLE Assure (num_assure TEXT PRIMARY KEY, nom TEXT, prenom TEXT, date_nais TEXT,
                         sexe TEXT, organisme TEXT, wilaya_code TEXT, statut_droit TEXT);
    CREATE TABLE Remboursement (remboursement_id TEXT PRIMARY KEY, num_assure TEXT, date_demande TEXT,
                                montant_demande INTEGER, montant_accorde INTEGER, etat TEXT);
    ''', [("Assure", "oas/assures.csv"), ("Remboursement", "oas/remboursements.csv")])
