"""Locked-model missing-report stress. Labels remain from original data."""
import json
import numpy as np
from ml.common import *
from ml.feature_engineering import feature_calendar,WELLNESS
from ml.endpoints import build_labels
from ml.predict import Predictor
from ml.evaluation_metrics import probability_metrics

def main():
    predictor=Predictor()
    if not predictor.bundle:raise SystemExit(predictor.error)
    original=read_calendar();base=feature_calendar(original);labels=build_labels(original,base)
    results=[]
    for rate in [.1,.3,.5]:
        changed=original.copy();rng=np.random.default_rng(42)
        remove=changed.readiness.notna()&(rng.random(len(changed))<rate)
        changed.loc[remove,WELLNESS]=np.nan
        features=feature_calendar(changed).merge(labels,on=['athlete_id','as_of'],validate='one_to_one')
        cohorts={'TeamA 2021':features[(features.team_id=='TeamA')&(features.season==2021)],'TeamB combined':features[features.team_id=='TeamB']}
        for name,rows in cohorts.items():
            eligible=rows[rows.eligible&rows.label.notna()];p=predictor.predict_many(eligible)
            metric=probability_metrics(eligible.label,[r['probability'] for r in p]);metric.update(scenario='random_wellness_report_removal',removal_fraction=rate,cohort=name,seed=42,whole_rows=len(rows),abstention_rate=float((~rows.eligible).mean()),removed_reports_total=int(remove.sum()),labels='Original observed labels fixed; no retraining; only feature history perturbed')
            results.append(metric)
    save_json(RESEARCH/'results/missingness_stress.json',{'model_version':predictor.manifest['model_version'],'scenarios':results,'limitations':['Random wellness missingness is not necessarily representative of real reporting failures.','Workload sessions were not removed.','No interpretation as a treatment effect.']})
    print(json.dumps([{k:r[k] for k in ['cohort','removal_fraction','n','auroc','abstention_rate']} for r in results],indent=2))

if __name__=='__main__':main()
