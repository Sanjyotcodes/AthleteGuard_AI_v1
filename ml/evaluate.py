"""Evaluate frozen artifacts. This command cannot train or change a threshold."""
import json
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score
from ml.common import *
from ml.feature_engineering import feature_calendar,FEATURES
from ml.endpoints import build_labels
from ml.predict import Predictor
from ml.evaluation_metrics import probability_metrics,decisions_metrics,cluster_bootstrap
from ml.baselines import acwr_rule

def main():
    out=RESEARCH/'results/evaluation.json'
    if out.exists():raise SystemExit('Evaluation already saved. Preserve the frozen run; do not repeatedly tune against these results.')
    predictor=Predictor()
    if not predictor.bundle:raise SystemExit(predictor.error)
    calendar=read_calendar();features=feature_calendar(calendar);labels=build_labels(calendar,features)
    table=features.merge(labels,on=['athlete_id','as_of'],validate='one_to_one')
    # Confirm distinct underlying anonymized IDs across source teams.
    a={x.split('-',1)[1] for x in calendar[calendar.team_id=='TeamA'].athlete_id.unique()};b={x.split('-',1)[1] for x in calendar[calendar.team_id=='TeamB'].athlete_id.unique()}
    overlap=sorted(a&b)
    cohorts={'TeamA 2021':table[(table.team_id=='TeamA')&(table.season==2021)],'TeamB 2020':table[(table.team_id=='TeamB')&(table.season==2020)],'TeamB 2021':table[(table.team_id=='TeamB')&(table.season==2021)],'TeamB combined':table[table.team_id=='TeamB']}
    reports={};saved=[]
    for name,whole in cohorts.items():
        if name.startswith('TeamB') and overlap:
            reports[name]={'available':False,'reason':'overlapping_team_ids'};continue
        eligible=whole[whole.eligible].copy();known=eligible[eligible.label.notna()].copy();y=known.label.astype(int).to_numpy()
        predictions=predictor.predict_many(eligible);p=np.array([r['probability'] for r in predictions]);sets=[r['conformal_set'] for r in predictions];alert=np.array([r['status']=='ALERT' for r in predictions]);mask=eligible.label.notna().to_numpy()
        results=probability_metrics(y,p[mask]);results.update(available=True,athletes=int(known.athlete_id.nunique()),whole_population_rows=len(whole),whole_population_athletes=int(whole.athlete_id.nunique()),quality_eligible_rows=len(eligible),scored_observed_outcome_rows=len(known),unknown_outcome_scored_rows=int((~mask).sum()),abstained_rows=int((~whole.eligible).sum()),abstention_rate=float((~whole.eligible).mean()),unknown_outcome_rows=int(whole.label.isna().sum()))
        results.update(decisions_metrics(known,y,alert[mask]))
        burden=decisions_metrics(eligible,np.zeros(len(eligible),dtype=int),alert)
        results.update(new_alert_episodes=burden['new_alert_episodes'],alerts_per_athlete_week=burden['alerts_per_athlete_week'],monitored_athlete_weeks=len(eligible)/7,daily_alert_rate=float(alert.mean()))
        known_sets=[s for s,keep in zip(sets,mask) if keep]
        results['uncertainty']={'nominal_coverage':.9,'observed_coverage':float(np.mean([('decline' if label else 'no_decline') in s for label,s in zip(y,known_sets)])),'mean_set_size':float(np.mean([len(s) for s in known_sets])),'n':len(known_sets),'both_fraction':float(np.mean([len(s)==2 for s in known_sets])),'empty_fraction':float(np.mean([not s for s in known_sets]))}
        results['cluster_bootstrap']=cluster_bootstrap(known,y,p[mask],100)
        latest=-known.readiness_latest.to_numpy();ratio=acwr_rule(known);valid=np.isfinite(ratio)
        results['baselines']={'prevalence':probability_metrics(y,np.full(len(y),predictor.bundle['train_prevalence'])),'latest_readiness':{'n':len(y),'auroc':float(roc_auc_score(y,latest)) if len(np.unique(y))==2 else None,'average_precision':float(average_precision_score(y,latest)) if len(np.unique(y))==2 else None,'kind':'ranking score: negative latest readiness; not a calibrated probability'},'acwr_coupled_1_5':{'n':int(valid.sum()),'coverage':float(valid.mean()),'metrics':decisions_metrics(known.loc[valid],y[valid],ratio[valid].astype(bool)) if valid.any() else None,'reason':None if valid.any() else 'complete_observed_workload_windows_unavailable','kind':'exploratory hard rule, not clinical threshold'},'locked_model_on_acwr_rows':probability_metrics(y[valid],p[mask][valid]) if valid.any() else None,'uncalibrated_champion':probability_metrics(y,predictor.bundle['base'].predict_proba(known[FEATURES])[:,1])}
        results['episode_detection']={'available':False,'reason':'Independent readiness episode onset definition not validated; row-level sensitivity and strict alert episodes are measured. Episode-based event sensitivity remains pending.'}
        reports[name]=results
        if name!='TeamB combined':
            for (_,row),pred in zip(eligible.iterrows(),predictions):saved.append(dict(pred,label=clean(row.label),cohort=name))
    save_json(RESEARCH/'results/held_out_predictions.json',saved)
    dev=json.loads((RESEARCH/'results/development.json').read_text())
    report={'available':True,'model_version':predictor.manifest['model_version'],'model_manifest':predictor.manifest,'data_provenance':json.loads((RESEARCH/'data_manifest.json').read_text())['sha256'],'team_uuid_overlap':overlap,'cohorts':reports,'targets':{'temporal_auroc':.7,'calibration_slope':[.8,1.2],'maximum_cross_team_auroc_drop':.05,'sensitivity':.7,'alerts_per_athlete_week':1,'conformal_nominal_coverage':.9,'shap_top5_overlap':.6},'target_alert_policy_feasible_on_development':dev['policy_target_feasible'],'pending':['Validated independent readiness-episode onset, event-level sensitivity and lead time aggregation','1000-replicate extended bootstrap (100 athlete-cluster replicates executed)','100-refit SHAP stability','Per-athlete calibration','Decision curve analysis','Label-validity study','Full TRIPOD+AI and PROBAST+AI assessment','Exploratory injury endpoint: disabled for inadequate ascertainment'],'limitations':['Observed follow-up selection can bias prevalence and performance.','Repeated athlete-days and distribution shift limit conformal guarantees.','Source session values may contain duplicate occurrences without distinguishable IDs.','Membership windows inferred from first/last reports per athlete-year.','Soreness, stress and mood preserved but excluded from predictors pending independent scale-direction verification.','Targets are research aspirations, not achieved-performance claims.']}
    save_json(out,report)
    print(json.dumps({k:{m:v.get(m) for m in ['n','auroc','average_precision','brier','abstention_rate','alerts_per_athlete_week']} for k,v in reports.items()},indent=2))

if __name__=='__main__':main()
