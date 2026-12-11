"""Offline development only. No held-out outcome labels enter this command."""
import json
import platform
import subprocess
from importlib.metadata import version
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from ml.common import *
from ml.feature_engineering import feature_calendar, FEATURES, POPULATION_FEATURES
from ml.endpoints import build_labels
from ml.evaluation_metrics import probability_metrics, decisions_metrics
from ml.calibrate import calibrate
from ml.uncertainty import conformalize,class_sets
from ml.explain import make_explainer,explain

def pipeline(name):
    model=LogisticRegression(C=.1,max_iter=2000,random_state=42) if name=='logistic' else XGBClassifier(n_estimators=100,max_depth=2,learning_rate=.04,subsample=.9,colsample_bytree=.9,reg_lambda=5,n_jobs=2,random_state=42,eval_metric='logloss',device='cpu')
    return Pipeline([('impute',SimpleImputer(strategy='median',add_indicator=True,keep_empty_features=True)),('scale',StandardScaler()),('model',model)])

def check_block(rows,name):
    if len(rows)<30 or rows.label.nunique()!=2 or rows.athlete_id.nunique()<3:raise ValueError(f'Unsupported {name} block; model remains unavailable')

def git_commit():
    try:return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True,stderr=subprocess.DEVNULL).strip()
    except (FileNotFoundError,subprocess.CalledProcessError):return None

def main():
    if (MODELS/'model_manifest.json').exists():raise SystemExit('Locked model exists. Archive/remove models/trained explicitly before a new version; do not tune against held-out results.')
    calendar=read_calendar();dev=calendar[(calendar.team_id=='TeamA')&(calendar.season==2020)]
    features=feature_calendar(dev);labels=build_labels(dev,features)
    all_dev=features.merge(labels,on=['athlete_id','as_of'],validate='one_to_one')
    d=all_dev[all_dev.eligible&all_dev.label.notna()].copy();d.label=d.label.astype(int)
    comparisons=[];folds=[('2020-06-23','2020-07-01','2020-07-31'),('2020-07-24','2020-08-01','2020-08-31')]
    for family in ['logistic','xgboost']:
        for scope,cols in [('population',POPULATION_FEATURES),('personalized',FEATURES)]:
            results=[]
            for end,start,stop in folds:
                fit=d[d.as_of<=end];val=d[d.as_of.between(start,stop)];check_block(fit,'fit');check_block(val,'validation')
                m=pipeline(family).fit(fit[cols],fit.label);p=m.predict_proba(val[cols])[:,1]
                result=probability_metrics(val.label,p);result.update(fit_end=end,validation_start=start,validation_end=stop,n_athletes=int(val.athlete_id.nunique()));results.append(result)
            comparisons.append({'model':family,'features':scope,'mean_auroc':float(np.mean([x['auroc'] for x in results])),'mean_ap':float(np.mean([x['average_precision'] for x in results])),'mean_brier':float(np.mean([x['brier'] for x in results])),'folds':results})
    candidates=[x for x in comparisons if x['features']=='personalized'];best=max(candidates,key=lambda x:(x['mean_auroc'],x['mean_ap'],-x['mean_brier']))
    lr=next(x for x in candidates if x['model']=='logistic')
    if lr['mean_auroc']>=best['mean_auroc']-.01:best=lr
    fit=d[d.as_of<='2020-08-24'];cal=d[d.as_of.between('2020-09-01','2020-09-23')];conf=d[d.as_of.between('2020-10-01','2020-10-23')];policy=d[d.as_of.between('2020-11-01','2020-12-31')]
    for n,b in [('fit',fit),('calibration',cal),('conformalization',conf),('policy',policy)]:check_block(b,n)
    base=pipeline(best['model']).fit(fit[FEATURES],fit.label)
    calibrated=calibrate(base,cal[FEATURES],cal.label)
    conformal=conformalize(calibrated,conf[FEATURES],conf.label)
    # Policy burden uses all quality-eligible policy days, even if follow-up label unknown.
    policy_all=all_dev[all_dev.eligible&all_dev.as_of.between('2020-11-01','2020-12-31')]
    p=calibrated.predict_proba(policy_all[FEATURES])[:,1];sets=class_sets(conformal,policy_all[FEATURES]);known=policy_all.label.notna().to_numpy();singleton=sets[:,1]&~sets[:,0]
    options=[]
    for threshold in np.linspace(.1,.95,86):
        alert=(p>=threshold)&singleton
        measured=decisions_metrics(policy_all.loc[known],policy_all.loc[known,'label'],alert[known])
        burden=decisions_metrics(policy_all,np.zeros(len(policy_all),dtype=int),alert)
        measured['alerts_per_athlete_week']=burden['alerts_per_athlete_week'];measured['new_alert_episodes']=burden['new_alert_episodes'];measured['threshold']=float(threshold);options.append(measured)
    feasible=[x for x in options if (x['sensitivity'] or 0)>=.7 and x['alerts_per_athlete_week']<=1]
    if feasible:chosen=max(feasible,key=lambda x:(x['precision'] or 0,x['threshold']))
    else:chosen=max([x for x in options if x['alerts_per_athlete_week']<=1] or options,key=lambda x:(x['sensitivity'] or 0,x['precision'] or 0,x['threshold']))
    background=fit[FEATURES].sample(min(100,len(fit)),random_state=42)
    explainer=make_explainer(base,background);explanation=explain(base,explainer,cal[FEATURES].iloc[[0]])
    # Additional athlete-disjoint development check, sorted IDs selected before test access.
    ids=sorted(fit.athlete_id.unique());held=set(ids[::4]);gf=fit[~fit.athlete_id.isin(held)];gv=d[d.athlete_id.isin(held)&d.as_of.between('2020-07-01','2020-08-31')]
    gm=pipeline(best['model']).fit(gf[FEATURES],gf.label);group_check=probability_metrics(gv.label,gm.predict_proba(gv[FEATURES])[:,1]);group_check['note']='Athlete-disjoint development diagnostic; not used for tuning. Fit through Aug 24; not a separate temporal test.'
    MODELS.mkdir(parents=True,exist_ok=True)
    bundle={'base':base,'calibrated':calibrated,'conformal':conformal,'explainer':explainer,'features':FEATURES,'background':background,'train_prevalence':float(fit.label.mean()),'thresholds':{'alert':chosen['threshold'],'watch':chosen['threshold']/2},'feature_ranges':{c:[float(fit[c].min()),float(fit[c].max())] for c in FEATURES}}
    joblib.dump(bundle,MODELS/'bundle.joblib')
    blocks={n:{'n':len(b),'athletes':int(b.athlete_id.nunique()),'events':int(b.label.sum()),'start':b.as_of.min().date().isoformat(),'end':b.as_of.max().date().isoformat()} for n,b in [('fit',fit),('calibration',cal),('conformalization',conf),('policy',policy)]}
    save_json(RESEARCH/'split_manifest.json',{'folds':folds,'blocks':blocks,'purge_days':7,'held_out':['TeamA 2021','TeamB 2020','TeamB 2021'],'athlete_group_check':group_check})
    manifest={'model_version':'ag-v1-'+digest(MODELS/'bundle.joblib')[:12],'champion':best['model'],'positive_class':1,'class_order':[0,1],'features':FEATURES,'schema_hash':hashlib.sha256(json.dumps(FEATURES).encode()).hexdigest(),'bundle_sha256':digest(MODELS/'bundle.joblib'),'data_sha256':digest(DATA/'calendar.parquet'),'protocol_sha256':digest(RESEARCH/'endpoint_protocol.md'),'config_sha256':digest(ROOT/'configs/football.yaml'),'split_sha256':digest(RESEARCH/'split_manifest.json'),'versions':{p:(__import__('xgboost').__version__ if p=='xgboost' else version(p)) for p in ['numpy','pandas','scikit-learn','xgboost','shap','mapie','joblib']},'python':platform.python_version(),'thresholds':bundle['thresholds'],'nominal_coverage':.9,'calibrated':True,'git_commit':git_commit(),'locked_before_test_evaluation':True,'training_background_only':True,'quality_gate':{'baseline_min':14,'reporting_min_7d':5,'max_age_days':2,'nonzero_baseline_sd':True},'baseline_prevalence':bundle['train_prevalence']}
    save_json(MODELS/'model_manifest.json',manifest)
    save_json(RESEARCH/'results/development.json',{'comparisons':comparisons,'champion':best,'blocks':blocks,'athlete_group_check':group_check,'policy':chosen,'policy_target_feasible':bool(feasible),'policy_tradeoffs':options,'shap_reconstruction_error':explanation['reconstruction_error'],'targets':{'sensitivity':.7,'alerts_per_athlete_week':1},'calibration_comparison':{'raw':probability_metrics(policy.label,base.predict_proba(policy[FEATURES])[:,1]),'calibrated':probability_metrics(policy.label,calibrated.predict_proba(policy[FEATURES])[:,1])}})
    print(json.dumps({'champion':best['model'],'model_version':manifest['model_version'],'development_auroc':best['mean_auroc'],'blocks':blocks,'policy_target_feasible':bool(feasible),'thresholds':bundle['thresholds']},indent=2))

if __name__=='__main__':main()
