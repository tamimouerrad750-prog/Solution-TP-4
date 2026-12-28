"""Etapes 5 et 6 : comparaison et fraicheur des donnees."""
import sqlite3, time
from config import CHU_DB, OAS_DB, WAREHOUSE_DB
from mediator import connect_mediator
from warehouse import run_etl


Q_MED = '''SELECT service, COUNT(*), SUM(cout_dzd) FROM Consultation GROUP BY service ORDER BY service'''
Q_DW = '''SELECT S.service, COUNT(*), SUM(F.cout_dzd) FROM FactConsultation F
          JOIN DimService S USING (service_key) GROUP BY S.service ORDER BY S.service'''

def mesurer(con, sql, n=500):
    debut = time.perf_counter()
    for _ in range(n):
        res = con.execute(sql).fetchall()
    duree = time.perf_counter() - debut
    con.close()
    return res, duree

def comparer():
    r_med, t_med = mesurer(connect_mediator(), Q_MED)
    r_dw, t_dw = mesurer(sqlite3.connect(WAREHOUSE_DB), Q_DW)
    assert r_med == r_dw, "Résultats différents"
    print(f"Mêmes résultats. Médiateur : {t_med:.4f} s | Entrepôt : {t_dw:.4f} s (500 exécutions)")

def etat_samir():
    m, d = connect_mediator(), sqlite3.connect(WAREHOUSE_DB)
    q = "SELECT statut_droit FROM {} WHERE nom = 'SAMIR KACI'"
    print("  Médiateur :", m.execute("SELECT COUNT(*) FROM Consultation").fetchone()[0],
          "consultations, droits", m.execute(q.format("Patient")).fetchone()[0])
    print("  Entrepôt  :", d.execute("SELECT COUNT(*) FROM FactConsultation").fetchone()[0],
          "consultations, droits", d.execute(q.format("DimPatient")).fetchone()[0])
    m.close(); d.close()

def tester_fraicheur():
    with sqlite3.connect(CHU_DB) as c:
        c.execute("INSERT INTO Consultation VALUES ('CONS-0021','CHU-1005','2026-04-02','Cardiologie','Dr Amrani','HTA',3500)")
    c.close()
    with sqlite3.connect(OAS_DB) as c:
        c.execute("UPDATE Assure SET statut_droit = 'ACTIF' WHERE num_assure = 'AS70005'")
    c.close()

    print("Avant ETL"); etat_samir()
    run_etl()
    print("Après ETL"); etat_samir()
