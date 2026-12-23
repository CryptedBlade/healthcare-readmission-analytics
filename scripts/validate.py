"""Check the published cohort and exported metrics against the public UCI input."""
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score

root = Path(__file__).resolve().parents[1]
def require(condition, message):
    if not condition:
        raise ValueError(message)

tables = {p.stem: pd.read_csv(p, keep_default_na=False) for p in (root / 'powerbi_data').glob('*.csv')}
require(len(tables) == 18 and all(not t.empty for t in tables.values()), "Expected 18 populated tables")
raw = pd.read_csv(root / 'data/raw/diabetic_data.csv', keep_default_na=False)
excluded = raw.discharge_disposition_id.isin([11, 13, 14, 19, 20, 21])
require(len(raw) == 101766 and excluded.sum() == 2423, "Input count or discharge exclusions changed")
eligible = raw[~excluded & raw.gender.isin(['Male', 'Female'])].sort_values('encounter_id').reset_index(drop=True)
f = tables['fact_encounters'].sort_values('encounter_id').reset_index(drop=True)
s = tables['fact_risk_scores'].sort_values('encounter_id').reset_index(drop=True)
require(len(f) == 99340 and f.patient_nbr.nunique() == 69987, "Cohort mismatch")
require(f.encounter_id.is_unique and eligible.encounter_id.equals(f.encounter_id) and s.encounter_id.equals(f.encounter_id), "Encounter keys differ")
require(eligible.patient_nbr.equals(f.patient_nbr) and (f.first_encounter == ~f.patient_nbr.duplicated()).all(), "Patient linkage mismatch")
y = f.readmitted_30
require((y == eligible.readmitted.eq('<30')).all() and y.sum() == 11314, "Target mismatch")
for name, table in tables.items():
    if name.startswith('dim_'):
        key = table.columns[0]
        fact = s if key == 'risk_band_key' else f
        require(table[key].is_unique and fact[key].isin(table[key]).all(), name)
require(s.risk_score.between(0, 1).all() and s.risk_decile.value_counts().eq(9934).all(), "Risk score coverage")
metrics = tables['model_summary'].set_index('metric').value
for metric, calc in [('Out-of-fold ROC AUC', roc_auc_score), ('Out-of-fold PR AUC', average_precision_score)]:
    require(abs(calc(y, s.risk_score) - metrics[metric]) < .001, metric)
require(y[s.risk_decile >= 9].sum() == 4409, "Full-precision decile total")
ranked = pd.read_csv(root / 'data/processed/hospital_readmissions_clean.csv', usecols=['encounter_id','readmitted_30']).merge(s, on='encounter_id', validate='one_to_one').sort_values('risk_score', ascending=False)
for row in tables['scenario_targeting'].itertuples():
    n = len(f) * row.top_share_pct // 100
    hits = ranked.iloc[:n].readmitted_30.sum()
    require(n == row.flagged_encounters and hits == row.readmissions_captured, "Targeting mismatch")
for row in tables['scenario_sensitivity'].itertuples():
    net = 4411 * row.effectiveness_pct / 100 * 15000 - 19868 * row.intervention_cost
    require(np.isclose(round(net / 1e6, 1), row.net_m), "Sensitivity mismatch")
print("Validated 18 tables, 99,340 encounters, 69,987 patients and 11,314 returns.")
