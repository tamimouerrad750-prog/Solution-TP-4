"""Etape 3 : mediateur GAV (vues globales)."""
import sqlite3
from config import CHU_DB, OAS_DB, MEDIATOR_DB
from matching import norm_nom, norm_date, norm_sexe


def connect_mediator():
    con = sqlite3.connect(MEDIATOR_DB)
    con.create_function("norm_nom", -1, norm_nom, deterministic=True)
    con.create_function("norm_date", 1, norm_date, deterministic=True)
    con.create_function("norm_sexe", 1, norm_sexe, deterministic=True)
    con.execute("ATTACH DATABASE ? AS CHU", (str(CHU_DB),))
    con.execute("ATTACH DATABASE ? AS OAS", (str(OAS_DB),))
    con.executescript('''
    CREATE TEMP VIEW Patient AS
    SELECT M.global_id AS id, norm_nom(P.nom_complet) AS nom, P.date_naissance AS naissance,
           P.sexe, P.wilaya, P.groupe_sanguin, A.organisme, A.statut_droit,
           CASE WHEN A.num_assure IS NULL THEN 'CHU' ELSE 'CHU+OAS' END AS sources
    FROM CHU.Patient P
    JOIN main.Patient_Mapping M ON M.chu_id = P.patient_id
    LEFT JOIN OAS.Assure A ON A.num_assure = M.oas_id
    UNION ALL
    SELECT M.global_id, norm_nom(A.nom, A.prenom), norm_date(A.date_nais),
           norm_sexe(A.sexe), NULL, NULL, A.organisme, A.statut_droit, 'OAS'
    FROM OAS.Assure A
    JOIN main.Patient_Mapping M ON M.oas_id = A.num_assure
    WHERE M.chu_id IS NULL;

    CREATE TEMP VIEW Consultation AS
    SELECT C.consultation_id AS id_consultation, M.global_id AS patient_id,
           C.date_consultation AS date, C.service, C.diagnostic, C.cout_dzd
    FROM CHU.Consultation C
    JOIN main.Patient_Mapping M ON M.chu_id = C.patient_id;

    CREATE TEMP VIEW Remboursement AS
    SELECT R.remboursement_id AS id_remboursement, M.global_id AS patient_id,
           R.date_demande AS date, R.montant_demande, R.montant_accorde, R.etat
    FROM OAS.Remboursement R
    JOIN main.Patient_Mapping M ON M.oas_id = R.num_assure;
    ''')
    return con
