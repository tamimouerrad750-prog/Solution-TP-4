"""Point d'entree : execute tout le TP dans l'ordre."""
from config import CHU_DB, OAS_DB, MEDIATOR_DB, WAREHOUSE_DB
from sources import creer_sources
from matching import construire_mapping
from queries import executer_requetes
from warehouse import creer_entrepot, run_etl, compter
from analytics import analyser
from experiments import comparer, tester_fraicheur


def main():
    for base in (CHU_DB, OAS_DB, MEDIATOR_DB, WAREHOUSE_DB):
        base.unlink(missing_ok=True)      # on repart de bases propres

    creer_sources()
    construire_mapping()
    executer_requetes()

    creer_entrepot()
    run_etl()
    premier = compter()
    run_etl()
    assert compter() == premier           # relancer ne cree pas de doublons
    print(premier)

    analyser()
    comparer()
    tester_fraicheur()


if __name__ == "__main__":
    main()
