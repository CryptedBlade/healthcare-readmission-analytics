# Data provenance

Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J). UCI Machine Learning Repository. The source data are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The complete ZIP includes both source tables. For a Git clone, download the dataset from UCI and extract the two files below into `data/raw/` without changing the filenames. Run the [rebuild instructions](../README.md#run-locally) from the project root.

| Source file | SHA-256 |
| --- | --- |
| diabetic_data.csv | 0689e7ec031237dc63031b938805c48377748761a3b26acab621567afa24df97 |
| IDS_mapping.csv | f1bb82b471cb34649352597572c9b1fb00bd27f77b9f5a22a03dc3eb1039749e |

The notebooks filter encounters, recode missing values, group categories and derive indicators. They write the cleaned cohort to `data/processed/` and 18 report tables, including model predictions and scenario estimates, to `powerbi_data/`.

Git ignores the CSV folders. The tracked PBIX contains imported encounter records and can retain local refresh paths. Review it before public distribution. Retain the source attribution when sharing the data or derivatives.
