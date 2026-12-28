"""Requetes sur le schema global."""
from config import afficher
from mediator import connect_mediator


def patients():
    con = connect_mediator()
    afficher(con, "SELECT id, nom, naissance, sexe, statut_droit, sources FROM Patient ORDER BY id")
    con.close()

def consultations_cardiologie():
    con = connect_mediator()
    afficher(con, '''SELECT P.nom, C.date, C.diagnostic, C.cout_dzd
        FROM Patient P JOIN Consultation C ON C.patient_id = P.id
        WHERE C.service = 'Cardiologie' ORDER BY P.id, C.date''')
    con.close()

def droits_non_actifs():
    con = connect_mediator()
    afficher(con, '''SELECT P.nom, P.organisme, P.statut_droit, COUNT(*) AS nb_consultations
        FROM Patient P JOIN Consultation C ON C.patient_id = P.id
        WHERE P.statut_droit <> 'ACTIF'
        GROUP BY P.id''')
    con.close()

def couts_et_remboursements():
    con = connect_mediator()
    afficher(con, '''
    WITH C AS (SELECT patient_id, SUM(cout_dzd) AS cout FROM Consultation GROUP BY patient_id),
         R AS (SELECT patient_id, SUM(montant_accorde) AS accorde FROM Remboursement GROUP BY patient_id)
    SELECT P.id, P.nom, COALESCE(C.cout, 0) AS cout_consultations, COALESCE(R.accorde, 0) AS total_accorde
    FROM Patient P LEFT JOIN C ON C.patient_id = P.id LEFT JOIN R ON R.patient_id = P.id
    ORDER BY P.id''')
    con.close()

def controle_qualite():
    con = connect_mediator()
    print("Montant accordé supérieur au montant demandé, ou rejet avec montant accordé :")
    afficher(con, '''SELECT id_remboursement, montant_demande, montant_accorde, etat FROM Remboursement
        WHERE montant_accorde > montant_demande OR (etat = 'REJETE' AND montant_accorde > 0)''')
    print("\nPatients du CHU absents de l'OAS :")
    afficher(con, "SELECT id, nom FROM Patient WHERE sources = 'CHU'")
    con.close()

def depliage():
    con = connect_mediator()
    for l in con.execute('''EXPLAIN QUERY PLAN
        SELECT P.nom, C.service FROM Patient P JOIN Consultation C ON C.patient_id = P.id'''):
        print(l[-1])
    con.close()

def executer_requetes():
    print("\n--- patients ---")
    patients()
    print("\n--- consultations cardiologie ---")
    consultations_cardiologie()
    print("\n--- droits non actifs ---")
    droits_non_actifs()
    print("\n--- couts et remboursements ---")
    couts_et_remboursements()
    print("\n--- controle qualite ---")
    controle_qualite()
    print("\n--- depliage ---")
    depliage()
