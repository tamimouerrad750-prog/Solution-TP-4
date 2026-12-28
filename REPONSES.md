# Synthèse et réponses aux questions

## 7. Synthèse

| Critère | Médiation virtuelle | Entrepôt |
|---|---|---|
| Fraîcheur | données lues à la demande | dépend de la fréquence de l'ETL |
| Performance | dépend des sources et du réseau | favorable aux analyses préparées |
| Historique | état courant | conservable (ici l'UPSERT écrase l'ancien statut : il faudrait une dimension SCD de type 2) |
| Disponibilité | exige les sources | autonome après chargement |
| Usage | consultation opérationnelle | tableaux de bord |

## 8. Questions de compréhension

1. **Pourquoi une table de correspondance ?** Chaque organisme a ses identifiants (`CHU-1001`, `AS70001`) ; le mapping crée une identité globale contrôlée.
2. **Pourquoi ne pas fusionner sur le nom seul ?** Il peut y avoir des homonymes ou des variantes d'écriture. On croise au moins le nom, la date de naissance et le sexe, et les cas douteux sont validés par un humain.
3. **Que représente la vue `Patient` ?** Une relation du schéma global définie par une requête sur les sources : c'est le principe GAV.
4. **Ajout d'une troisième source ?** Il faut réécrire les vues globales concernées et étendre le mapping. C'est la limite de GAV face à LAV.
5. **Pourquoi des vues temporaires ?** Dans SQLite, une vue persistante ne peut pas référencer une base attachée.
6. **Pourquoi l'entrepôt ne voit-il pas la nouvelle ligne ?** C'est une copie matérialisée, mise à jour au prochain ETL.
7. **Intérêt d'une seconde table de faits ?** `FactRemboursement` permet d'analyser les demandes par organisme, état et période.
8. **Quel choix ?** Médiation pour vérifier des droits à l'instant, entrepôt pour les statistiques, hybride si les deux besoins coexistent.
