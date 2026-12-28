"""Requetes decisionnelles sur l'entrepot."""
import sqlite3
from config import WAREHOUSE_DB, afficher


def analyser():
    con = sqlite3.connect(WAREHOUSE_DB)
    print("Activité et coût par service")
    afficher(con, '''SELECT S.service, COUNT(*) AS nb, SUM(F.cout_dzd) AS cout_total
        FROM FactConsultation F JOIN DimService S USING (service_key)
        GROUP BY S.service ORDER BY cout_total DESC''')
    print("\nConsultations par mois")
    afficher(con, '''SELECT D.annee, D.mois, COUNT(*) AS nb, SUM(F.cout_dzd) AS cout_total
        FROM FactConsultation F JOIN DimDate D USING (date_key) GROUP BY D.annee, D.mois''')
    print("\nRemboursements par organisme et état")
    afficher(con, '''SELECT P.organisme, F.etat, COUNT(*) AS nb,
        SUM(F.montant_demande) AS demande, SUM(F.montant_accorde) AS accorde
        FROM FactRemboursement F JOIN DimPatient P USING (patient_key)
        GROUP BY P.organisme, F.etat''')
    con.close()
