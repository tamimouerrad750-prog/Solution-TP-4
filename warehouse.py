"""Etape 4 : entrepot en etoile et ETL."""
import sqlite3
from config import WAREHOUSE_DB
from mediator import connect_mediator


def creer_entrepot():
    con = sqlite3.connect(WAREHOUSE_DB)
    con.executescript('''
    CREATE TABLE DimPatient (patient_key INTEGER PRIMARY KEY, global_id INTEGER UNIQUE NOT NULL,
        nom TEXT, sexe TEXT, naissance TEXT, wilaya TEXT, organisme TEXT, statut_droit TEXT);
    CREATE TABLE DimDate (date_key INTEGER PRIMARY KEY, date_complete TEXT UNIQUE NOT NULL,
        annee INTEGER, mois INTEGER);
    CREATE TABLE DimService (service_key INTEGER PRIMARY KEY, service TEXT UNIQUE NOT NULL);
    CREATE TABLE DimDiagnostic (diagnostic_key INTEGER PRIMARY KEY, diagnostic TEXT UNIQUE NOT NULL);
    CREATE TABLE FactConsultation (source_id TEXT PRIMARY KEY,
        patient_key INTEGER NOT NULL REFERENCES DimPatient,
        date_key INTEGER NOT NULL REFERENCES DimDate,
        service_key INTEGER NOT NULL REFERENCES DimService,
        diagnostic_key INTEGER NOT NULL REFERENCES DimDiagnostic,
        cout_dzd INTEGER);
    CREATE TABLE FactRemboursement (source_id TEXT PRIMARY KEY,
        patient_key INTEGER NOT NULL REFERENCES DimPatient,
        date_key INTEGER NOT NULL REFERENCES DimDate,
        montant_demande INTEGER, montant_accorde INTEGER, etat TEXT);
    ''')
    con.close()

def cle(dw, table, colonne_cle, colonne, valeur):
    return dw.execute(f"SELECT {colonne_cle} FROM {table} WHERE {colonne} = ?", (valeur,)).fetchone()[0]

def cle_date(dw, d):
    dw.execute("INSERT OR IGNORE INTO DimDate(date_complete, annee, mois) VALUES (?,?,?)",
               (d, int(d[:4]), int(d[5:7])))
    return cle(dw, "DimDate", "date_key", "date_complete", d)

def run_etl():
    src = connect_mediator()
    dw = sqlite3.connect(WAREHOUSE_DB)
    dw.execute("PRAGMA foreign_keys = ON")
    with dw:   # une seule transaction : tout ou rien
        for l in src.execute("SELECT id, nom, sexe, naissance, wilaya, organisme, statut_droit FROM Patient"):
            dw.execute('''INSERT INTO DimPatient(global_id, nom, sexe, naissance, wilaya, organisme, statut_droit)
                VALUES (?,?,?,?,?,?,?)
                ON CONFLICT(global_id) DO UPDATE SET nom=excluded.nom, sexe=excluded.sexe,
                    naissance=excluded.naissance, wilaya=excluded.wilaya,
                    organisme=excluded.organisme, statut_droit=excluded.statut_droit''', l)

        for sid, pid, d, service, diag, cout in src.execute("SELECT * FROM Consultation"):
            dw.execute("INSERT OR IGNORE INTO DimService(service) VALUES (?)", (service,))
            dw.execute("INSERT OR IGNORE INTO DimDiagnostic(diagnostic) VALUES (?)", (diag,))
            dw.execute('''INSERT INTO FactConsultation VALUES (?,?,?,?,?,?)
                ON CONFLICT(source_id) DO UPDATE SET patient_key=excluded.patient_key,
                    date_key=excluded.date_key, service_key=excluded.service_key,
                    diagnostic_key=excluded.diagnostic_key, cout_dzd=excluded.cout_dzd''',
                (sid, cle(dw, "DimPatient", "patient_key", "global_id", pid), cle_date(dw, d),
                 cle(dw, "DimService", "service_key", "service", service),
                 cle(dw, "DimDiagnostic", "diagnostic_key", "diagnostic", diag), cout))

        for sid, pid, d, demande, accorde, etat in src.execute("SELECT * FROM Remboursement"):
            dw.execute('''INSERT INTO FactRemboursement VALUES (?,?,?,?,?,?)
                ON CONFLICT(source_id) DO UPDATE SET patient_key=excluded.patient_key,
                    date_key=excluded.date_key, montant_demande=excluded.montant_demande,
                    montant_accorde=excluded.montant_accorde, etat=excluded.etat''',
                (sid, cle(dw, "DimPatient", "patient_key", "global_id", pid), cle_date(dw, d),
                 demande, accorde, etat))
    dw.close(); src.close()

def compter():
    dw = sqlite3.connect(WAREHOUSE_DB)
    r = {t: dw.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
         for t in ("DimPatient", "FactConsultation", "FactRemboursement")}
    dw.close()
    return r
