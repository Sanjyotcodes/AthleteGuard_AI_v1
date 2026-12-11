import hashlib
import json
import pandas as pd
from ml.common import DATA,RESEARCH,clean,digest
from ml.feature_engineering import feature_calendar,build_features_as_of,FEATURES
from ml.predict import Predictor
from backend.database import Database

class State:
    def __init__(self,db_path):
        self.db=Database(db_path);self.predictor=Predictor();self.calendar=None;self.manifest=None;self.cache={}
        if not (DATA/'calendar.parquet').exists():return
        self.calendar=pd.read_parquet(DATA/'calendar.parquet');self.injuries=pd.read_parquet(DATA/'injuries.parquet')
        self.manifest=json.loads((RESEARCH/'data_manifest.json').read_text())
        self.db.import_data(self.calendar,pd.read_parquet(DATA/'wellness.parquet'),pd.read_parquet(DATA/'sessions.parquet'),self.injuries,digest(DATA/'calendar.parquet'))
        self.features=feature_calendar(self.calendar)
        self.membership=self.calendar.groupby(['athlete_id','team_id','season']).report_date.agg(['min','max']).reset_index()
        # No outcome labels are loaded into the serving process.
        self.all_predictions=self.predictor.predict_many(self.features)
        self.lookup={(r['athlete_id'],r['as_of'][:10]):i for i,r in enumerate(self.all_predictions)}
        self.episode_ids={};last={}
        for p in self.all_predictions:
            if p['status'] not in ['ALERT','WATCH']:continue
            aid=p['athlete_id'];day=pd.Timestamp(p['as_of']);key=(aid,p['status']);previous=last.get(key)
            start=previous[1] if previous and (day-previous[0]).days==1 else day.date().isoformat()
            last[key]=(day,start)
            self.episode_ids[(aid,day.date().isoformat())]=hashlib.sha256(f"{aid}|{p['status']}|{start}|{p['model_version']}".encode()).hexdigest()[:24]
    def feature(self,aid,t):
        idx=self.lookup.get((aid,str(t)))
        return self.features.iloc[idx] if idx is not None else build_features_as_of(self.calendar,aid,t)
    def prediction(self,aid,t,explain=False):
        row=self.feature(aid,t)
        idx=self.lookup.get((aid,str(t)))
        p=self.predictor.predict_many(pd.DataFrame([row]),with_explanations=True)[0] if explain or idx is None else dict(self.all_predictions[idx])
        input_hash=hashlib.sha256(json.dumps(clean(row[FEATURES].to_dict()),sort_keys=True).encode()).hexdigest()
        return self.db.snapshot(p,input_hash)
    def roster(self,team,t):
        ts=pd.Timestamp(t);m=self.membership
        return m[(m.team_id==team)&(m.season==ts.year)&(m['min']<=ts)&(m['max']>=ts)].athlete_id.tolist()
    def squad(self,team,t):
        order={'ALERT':0,'WATCH':1,'INSUFFICIENT_DATA':2,'MODEL_UNAVAILABLE':3,'ROUTINE':4};rows=[]
        for aid in self.roster(team,t):
            p=self.prediction(aid,t);f=self.feature(aid,t)
            p.update(team_id=team,readiness_latest=clean(f.readiness_latest),readiness_baseline=clean(f.readiness_mean_28d),load_7d=clean(f.load_sum_7d))
            rows.append(p)
        rows.sort(key=lambda p:(order[p['status']],-(p['probability'] if p['probability'] is not None else -1),p['athlete_id']))
        history=self.calendar[(self.calendar.team_id==team)&(self.calendar.report_date<pd.Timestamp(t))&(self.calendar.report_date>=pd.Timestamp(t)-pd.Timedelta(days=28))]
        trend=history.groupby('report_date').agg(readiness=('readiness','mean'),reports=('readiness','count')).reset_index();trend.report_date=trend.report_date.dt.strftime('%Y-%m-%d')
        return clean({'team_id':team,'as_of':str(t),'mode':'historical_replay','cohort':'development' if team=='TeamA' and t.year==2020 else 'held_out_temporal' if team=='TeamA' else 'held_out_external','rows':rows,'counts':{s:sum(r['status']==s for r in rows) for s in order},'trend':trend.to_dict('records'),'model_version':self.predictor.manifest['model_version'] if self.predictor.manifest else None,'endpoint':'readiness_decline_3d'})
