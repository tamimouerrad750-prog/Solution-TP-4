# InterOP

Interoperability homework: choose two files/systems and rebuild the code as in TP4.

**Chosen systems:** CHU (hospital) and OAS (social insurance). All data is fictitious.

## The problem

Both organisations hold data about the same people but store it differently.

| Field | CHU | OAS |
|---|---|---|
| Identifier | `CHU-1001` | `AS70001` |
| Name | `Amel Benali` | `AMEL BENALI` |
| Birth date | `1988-04-12` | `1988/04/12` |
| Sex | `F` / `M` | `2` / `1` |

## Two approaches

```mermaid
flowchart LR
    CHU[(chu.db)] --> V[GAV views]
    OAS[(oas.db)] --> V
    M[(Patient mapping)] --> V
    V --> Q1[Live queries]
    V --> ETL[ETL] --> DW[(Warehouse)] --> Q2[Analytical queries]
```

| | Mediator (virtual) | Warehouse (materialised) |
|---|---|---|
| Data | Stays in the sources | Copied into a star schema |
| Freshness | Read on demand | Updated at each ETL run |
| Typical use | Checking a patient's rights | Statistics and dashboards |

## What the notebook does

1. Loads the CSV files into two SQLite databases, keeping their original formats.
2. Matches patients on normalised name, birth date and sex.
3. Builds the global views `Patient`, `Consultation` and `Remboursement`.
4. Builds a warehouse with two fact tables: `FactConsultation` and `FactRemboursement`.
5. Loads it with an ETL that can be rerun without creating duplicates and that applies updates.
6. Compares both approaches and tests data freshness.
7. Answers the 8 comprehension questions.

## Results

- 9 CHU patients are matched with an OAS record. `CHU-1010` has none.
- 6 reimbursements are inconsistent (granted amount above the request, or rejected with an amount granted). They are reported, not corrected.
- The mediator and the warehouse return the same totals per service.

## How to run

Requirements: Python 3.8+ and Jupyter. The code itself uses only the standard library.

Keep `jeux_donnees_fictifs_multi_organisations_isitn.zip` in the same folder as `TP4_devoir_CHU_OAS.ipynb`, then run all cells.

## Limitations

- Source deletions are not propagated to the warehouse.
- The warehouse keeps only the latest rights status, with no history.
