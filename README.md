# Healthcare Readmission Analytics

**If a hospital can follow up on only one in five discharges, how many 30-day returns could it reach?**

In this historical diabetes cohort, the highest-scoring 20% of discharges accounted for about **39% of recorded returns**. The seven-page Power BI report explores that trade-off, from the patients behind the rates to the assumptions that determine whether follow-up could pay for itself.

[Open the Power BI file](dashboard/Healthcare_Readmission_Final.pbix) · [View all seven pages as a PDF](docs/dashboard.pdf) · [Explore the notebooks](notebooks/) · [Data and attribution](data/README.md)

![Clinical Drivers dashboard showing return rates by prior hospital use and discharge setting](docs/screenshots/04-clinical-drivers.png)

## What stood out

| Measure | Result |
| --- | ---: |
| Eligible inpatient stays | 99,340 |
| Unique patients | 69,987 |
| Returns within 30 days | 11,314 |
| Return rate across all stays | 11.4% |
| Rate using one encounter per patient | 9.0% |
| Mean length of stay | 4.38 days |

**The highest rate and the largest number of returns occurred in different groups.** Among stays with at least four prior inpatient visits, 1,111 of 3,543 led to a return (31.4%). With no prior visits, the rate was only 8.6%, yet that group contributed 5,690 returns, just over half of the total. A rule based only on frequent admissions would miss most returns. In the prior-admissions by discharge heatmap, some cells are small (for example 40 and 42 stays for left against advice with three and four or more prior admissions), so their rates are unstable.

**Discharge setting matters for interpreting the rates.** Rehabilitation transfers had a 27.7% return rate (552 of 1,992), compared with 9.3% after discharge home (5,602 of 60,232). Different patient needs and illness severity may account for part of the gap.

**Medication changes need context.** Returns followed 14.2% of stays where insulin was lowered versus 11.4% with a steady dose. The report groups four or more diabetes drugs together because only five stays involved six drugs. These associations cannot show that changing a dose caused a return.

## Dashboard gallery

Open an image for the full 1920 × 1080 view. In Power BI Desktop, use **Ctrl + click** on a sidebar icon or Home tile. The Insights sliders control the scenario cards and summary. The sensitivity matrix holds the targeting share and readmission cost fixed.

| 01 · Home | 02 · Overview |
| --- | --- |
| [![Home and cohort totals](docs/screenshots/01-home.png)](docs/screenshots/01-home.png) | [![Return timing and length of stay](docs/screenshots/02-overview.png)](docs/screenshots/02-overview.png) |
| **03 · Patients** | **04 · Clinical Drivers** |
| [![Age, gender, recorded race and payer](docs/screenshots/03-patients.png)](docs/screenshots/03-patients.png) | [![Prior admissions and discharge destination](docs/screenshots/04-clinical-drivers.png)](docs/screenshots/04-clinical-drivers.png) |
| **05 · Medications** | **06 · Risk Model** |
| [![Insulin, medication changes and drug counts](docs/screenshots/05-medications.png)](docs/screenshots/05-medications.png) | [![Model discrimination and calibration](docs/screenshots/06-risk-model.png)](docs/screenshots/06-risk-model.png) |

### 07 · Insights

![Interactive follow-up assumptions, net benefit and sensitivity matrix](docs/screenshots/07-insights.png)

## How much follow-up is worthwhile?

The cost notebook models one follow-up per flagged stay. At **$15,000 per readmission**, **$500 per follow-up** and **25% assumed effectiveness**, the estimated net benefit peaks at 30% coverage among the four options tested.

| Highest-scoring share | Stays flagged | Returns reached | Share of returns | Estimated net benefit |
| ---: | ---: | ---: | ---: | ---: |
| 10% | 9,934 | 2,694 | 23.8% | $5.14M |
| 20% | 19,868 | 4,411 | 39.0% | $6.61M |
| 30% | 29,802 | 5,760 | 50.9% | $6.70M |
| 40% | 39,736 | 6,967* | 61.6% | $6.26M |

\*Scores tie near each cutoff, so the exact count can vary by a couple of returns with sort order (a stable sort gives 6,965 and $6.25M).

Expanding coverage from 20% to 30% requires 9,934 extra follow-ups for only **$91,750** in additional modeled benefit. A pilot could measure whether that extra workload is sustainable. At 20% coverage, the break-even effectiveness is **15.01%**. The dataset contains no observed follow-up costs or effectiveness. These estimates span the full cohort and do not represent annual savings.

## Analysis and validation

1. [Audit and cleaning](notebooks/01_data_audit_and_cleaning.ipynb) starts with 101,766 encounters, removes 2,423 death or hospice discharges and three records with invalid gender, and defines a return using the source label `<30`.
2. [Exploratory analysis](notebooks/02_exploratory_analysis.ipynb) compares subgroup rates and ranks categorical associations using Cramér’s V. The first-encounter check uses the lowest eligible encounter ID for each patient.
3. [Power BI preparation](notebooks/03_powerbi_data_preparation.ipynb) creates the encounter fact table and dimensions used for consistent grouping and sorting.
4. [Risk modeling](notebooks/04_readmission_risk_model.ipynb) compares logistic regression with histogram gradient boosting. Five patient-grouped folds keep every patient within one validation fold. Out-of-fold gradient boosting achieved **ROC AUC 0.670** and **average precision 0.223** against an 11.4% event rate. The highest-scoring fifth had 22.2% precision and 1.95× lift.
5. [Cost scenarios](notebooks/05_cost_impact_and_insights.ipynb) estimate net benefit as returns reached × assumed effectiveness × cost per return, less flagged stays × follow-up cost.

The full-precision model deciles include **4,409** returns in the top fifth. The cost notebook sorts exported scores rounded to four decimals, which changes membership at tied cutoffs and gives **4,411**. Both round to 39.0% capture. Gradient boosting is not bit-for-bit reproducible across machines: re-runs with the pinned packages moved capture between 38.6% and 39.2% and ROC AUC between 0.670 and 0.671, so treat the headline as about 39%. The dashboard uses one saved snapshot of the exports. [Validation notes](docs/validation.md) describe the checks and limitations. Confidence intervals and chi-square tests treat each stay as independent although stays come from 69,987 patients, so they are somewhat optimistic.

## Run locally

**View the report immediately.** Extract the ZIP first. Open [the populated PBIX](dashboard/Healthcare_Readmission_Final.pbix) in Power BI Desktop, or read [the PDF](docs/dashboard.pdf) on any platform. The PBIX includes the data snapshot. Use the steps below for a fresh local data connection.

**Rebuild from source.** The complete project ZIP includes the CSVs. For a Git clone, follow [the input instructions](data/README.md) first. From the project root, run these commands in PowerShell with Python 3.13 installed.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/reproduce.py
```

The runner executes the five notebooks in order, checks the 18 exports and writes a local editable project. Open `build/powerbi/Care.pbip`, choose **Home → Refresh**, then save as a PBIX. If you already have the CSV exports, run `python scripts/prepare_powerbi.py` in the activated environment to create just the local project. Rename an existing generated project before rebuilding to preserve any edits.

| Folder | Contents |
| --- | --- |
| [dashboard](dashboard/) | Populated Power BI report |
| [docs](docs/) | PDF, screenshots and validation notes |
| [notebooks](notebooks/) | Five source notebooks; notebooks 01 to 03 include saved outputs |
| [powerbi](powerbi/) | Report definitions, icons, DAX and semantic model template. The setup script resolves the CSV paths. |
| [scripts](scripts/) | Rebuild, validation and Power BI setup |
| [data](data/) and `powerbi_data/` | Source instructions, local inputs, cleaned cohort and model exports |

## Source and scope

Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This project filters and groups the source records, derives features and predictions, and visualizes results.

The cohort covers historical US inpatient care. The model uses information available by discharge and has no external or prospective validation here. Its intended use is retrospective analysis and scenario exploration.
