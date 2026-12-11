import hashlib
import json
import os
from contextlib import asynccontextmanager
from datetime import date,datetime,timezone
from pathlib import Path
import uuid
import numpy as np
import pandas as pd
from fastapi import FastAPI,HTTPException,Query,Request
from fastapi.responses import JSONResponse,FileResponse
from fastapi.staticfiles import StaticFiles
from backend.database import now
from backend.schemas import SandboxInput,ReviewInput,Prediction
from backend.services.state import State
from ml.common import ROOT,RESEARCH,clean
from ml.feature_engineering import build_features_as_of,FEATURES

@asynccontextmanager
async def lifespan(app):
    app.state.service=State(Path(os.environ.get('ATHLETEGUARD_DB',str(ROOT/'data/athleteguard.sqlite'))))
    yield

app=FastAPI(title='AthleteGuard AI',version='0.1.0',lifespan=lifespan)

@app.exception_handler(HTTPException)
async def domain_error(request,exc):
    return JSONResponse(status_code=exc.status_code,content={'error':exc.detail})

def state(request):return request.app.state.service
def require_data(s):
    if s.calendar is None:raise HTTPException(503,{'code':'DATASET_UNAVAILABLE','recovery':'Run python -m ml.data_loader --download, then restart.'})
def require_athlete(s,aid):
    require_data(s)
    if aid not in set(s.calendar.athlete_id):raise HTTPException(404,{'code':'ATHLETE_NOT_FOUND'})
def require_team(s,team):
    require_data(s)
    if team not in s.manifest['teams']:raise HTTPException(404,{'code':'TEAM_NOT_FOUND'})
def require_model(p):
    if p['status']=='MODEL_UNAVAILABLE':raise HTTPException(503,{'code':'MODEL_UNAVAILABLE','reasons':p['reasons'],'recovery':'Run offline training or restore matching trusted model artifacts and dependency versions.'})

@app.get('/api/v1/health')
def health(request:Request):
    s=state(request)
    return {'app_version':'0.1.0','dataset_ready':s.calendar is not None,'model_ready':s.predictor.bundle is not None,'model_version':s.predictor.manifest['model_version'] if s.predictor.manifest else None,'model_error':s.predictor.error,'mode':'local_research_prototype'}

@app.get('/api/v1/dataset')
def dataset(request:Request):
    s=state(request);require_data(s)
    return dict(s.manifest,dictionary=(RESEARCH/'data_dictionary.md').read_text(),protocol=(RESEARCH/'endpoint_protocol.md').read_text(),injury_model={'enabled':False,'reason':'Arbitrary injury reporting frequency prevents defensible negative ascertainment.'},default_as_of='2021-08-15')

@app.get('/api/v1/squad')
def squad(request:Request,as_of:date,team_id:str='TeamA'):
    s=state(request);require_team(s,team_id);return s.squad(team_id,as_of)

@app.get('/api/v1/athletes/{athlete_id}')
def athlete(request:Request,athlete_id:str,as_of:date):
    s=state(request);require_athlete(s,athlete_id);t=pd.Timestamp(as_of)
    c=s.calendar[(s.calendar.athlete_id==athlete_id)&(s.calendar.report_date<t)&(s.calendar.report_date>=t-pd.Timedelta(days=60))].copy()
    fields=['report_date','readiness','fatigue','fatigue_burden','sleep_quality','sleep_duration_hours','soreness','stress','mood','load','session_count'];history=c[fields].copy();history.report_date=history.report_date.dt.strftime('%Y-%m-%d')
    injuries=s.injuries[(s.injuries.athlete_id==athlete_id)&(s.injuries.report_date<t)].copy();injuries.report_date=injuries.report_date.dt.strftime('%Y-%m-%d')
    prediction=s.prediction(athlete_id,as_of,True)
    prior=[dict(as_of=p['as_of'][:10],probability=p['probability'],status=p['status']) for p in s.all_predictions if p['athlete_id']==athlete_id and t-pd.Timedelta(days=28)<=pd.Timestamp(p['as_of'])<=t]
    return clean({'athlete_id':athlete_id,'team_id':athlete_id.split('-')[0],'as_of':str(as_of),'mode':'historical_replay','history':history.to_dict('records'),'injury_reports':injuries.to_dict('records'),'prediction':prediction,'risk_history':prior,'baseline':s.feature(athlete_id,as_of).readiness_mean_28d,'secondary_endpoint':{'available':False,'reason':'Self-reported injury negatives and onsets cannot be reliably ascertained.'}})

@app.get('/api/v1/athletes/{athlete_id}/prediction',response_model=Prediction)
def prediction(request:Request,athlete_id:str,as_of:date):
    s=state(request);require_athlete(s,athlete_id);p=s.prediction(athlete_id,as_of,True);require_model(p);return p

def sandbox(s,payload,persist):
    require_athlete(s,payload.athlete_id)
    t=pd.Timestamp(payload.context_as_of);aid=payload.athlete_id
    history=s.calendar[(s.calendar.athlete_id==aid)&(s.calendar.report_date<t)&(s.calendar.report_date.dt.year==t.year)].copy()
    before=s.prediction(aid,payload.context_as_of,True)
    submitted=datetime.now(timezone.utc);virtual_cutoff=t
    values={'readiness':payload.readiness,'fatigue_burden':6-payload.fatigue if payload.fatigue is not None else np.nan,'fatigue':payload.fatigue,'sleep_quality':payload.sleep_quality,'sleep_duration_hours':payload.sleep_duration_hours}
    if persist:
        # Check-ins are timestamped now. Shift copied historical context to today;
        # new observation is available before next morning, never backdated into history.
        today=pd.Timestamp(submitted.date());shift=today-t
        history['report_date']+=shift;history['available_at']+=shift
        history['season']=history.report_date.dt.year
        virtual_cutoff=today+pd.Timedelta(days=1)
        row={c:np.nan for c in history.columns};row.update(values,athlete_id=aid,team_id=aid.split('-')[0],report_date=today,available_at=pd.Timestamp(submitted.replace(tzinfo=None)),season=today.year)
        history=pd.concat([history,pd.DataFrame([row])],ignore_index=True)
    else:
        # Explicit hypothetical edit of a copied previous-day report, not a submitted historical record.
        day=t-pd.Timedelta(days=1)
        if history.report_date.eq(day).any():
            for field,value in values.items():
                if value is not None and pd.notna(value):history.loc[history.report_date.eq(day),field]=value
        else:
            row={c:np.nan for c in history.columns};row.update(values,athlete_id=aid,team_id=aid.split('-')[0],report_date=day,available_at=t,season=day.year)
            history=pd.concat([history,pd.DataFrame([row])],ignore_index=True)
    row=build_features_as_of(history,aid,virtual_cutoff)
    after=s.predictor.predict_many(pd.DataFrame([row]),mode='sandbox',with_explanations=True)[0];require_model(after)
    after['context_as_of']=str(payload.context_as_of);after['submitted_at']=submitted.isoformat();after['sandbox_kind']='current_checkin_with_shifted_context' if persist else 'historical_what_if'
    after['out_of_distribution_features']=[]
    if s.predictor.bundle:
        for col,(lo,hi) in s.predictor.bundle['feature_ranges'].items():
            if pd.notna(row[col]) and (pd.notna(lo) and row[col]<lo or pd.notna(hi) and row[col]>hi):after['out_of_distribution_features'].append(col)
    after['limitations']=after['limitations']+['Copied historical context; model sensitivity only. Changes do not establish intervention effects or future outcomes.']
    if persist:
        after=s.db.snapshot(after,hashlib.sha256(json.dumps(clean(row[FEATURES].to_dict()),sort_keys=True).encode()).hexdigest())
        with s.db.connect() as db:db.execute('INSERT INTO sandbox_checkins VALUES (?,?,?,?)',(str(uuid.uuid4()),now(),payload.model_dump_json(),after['snapshot_id']))
    return clean({'before':before,'after':after,'persisted':persist,'context_as_of':str(payload.context_as_of),'historical_records_changed':False,'note':'Current submission uses a shifted copy of history and next-morning cutoff.' if persist else 'What-if replaces the previous day in an ephemeral copy. Source records are untouched.'})

@app.post('/api/v1/simulate')
def simulate(request:Request,payload:SandboxInput):return sandbox(state(request),payload,False)

@app.post('/api/v1/check-ins')
def checkin(request:Request,payload:SandboxInput):return sandbox(state(request),payload,True)

@app.get('/api/v1/alerts')
def alerts(request:Request,as_of:date,team_id:str='TeamA',status:str|None=None):
    s=state(request);require_team(s,team_id)
    if status and status not in ['ALERT','WATCH','INSUFFICIENT_DATA','ROUTINE']:raise HTTPException(422,{'code':'INVALID_STATUS'})
    rows=[]
    for p in s.squad(team_id,as_of)['rows']:
        if p['status'] not in ['ALERT','WATCH']:continue
        if status and p['status']!=status:continue
        aid=s.episode_ids.get((p['athlete_id'],str(as_of)),p['snapshot_id'])
        with s.db.connect() as db:db.execute('INSERT OR IGNORE INTO alerts VALUES (?,?,?,?,?)',(aid,p['athlete_id'],str(as_of),p['status'],p['model_version']))
        rows.append(dict(p,alert_id=aid,review=s.db.review(aid)))
    return {'rows':rows,'mode':'historical_replay','as_of':str(as_of),'team_id':team_id,'note':'Watch reviews are separate from strict Alert episodes.'}

@app.patch('/api/v1/alerts/{alert_id}')
def review(request:Request,alert_id:str,payload:ReviewInput):
    s=state(request)
    with s.db.connect() as db:
        if not db.execute('SELECT id FROM alerts WHERE id=?',(alert_id,)).fetchone():raise HTTPException(404,{'code':'ALERT_NOT_FOUND'})
        db.execute('INSERT INTO alert_reviews VALUES (?,?,?,?) ON CONFLICT(alert_id) DO UPDATE SET acknowledged=excluded.acknowledged,note=excluded.note,updated_at=excluded.updated_at',(alert_id,int(payload.acknowledged),payload.note,now()))
    return s.db.review(alert_id)

@app.get('/api/v1/replay')
def replay(request:Request,as_of:date,team_id:str='TeamA'):
    s=state(request);require_team(s,team_id);return s.squad(team_id,as_of)

@app.get('/api/v1/replay/outcome')
def outcome(request:Request,athlete_id:str,as_of:date,snapshot_id:str):
    s=state(request);require_athlete(s,athlete_id)
    with s.db.connect() as db:row=db.execute('SELECT * FROM predictions WHERE snapshot_id=?',(snapshot_id,)).fetchone()
    if not row or row['athlete_id']!=athlete_id or row['as_of'][:10]!=str(as_of) or row['mode']!='historical_replay':raise HTTPException(422,{'code':'SNAPSHOT_MISMATCH'})
    # Explicit reveal-only offline label path. Never passed back to Predictor.
    from ml.endpoints import build_labels
    f=pd.DataFrame([s.feature(athlete_id,as_of)]);label=build_labels(s.calendar,f).iloc[0].label
    t=pd.Timestamp(as_of);c=s.calendar[s.calendar.athlete_id.eq(athlete_id)].set_index('report_date');future=[]
    for k in [1,2,3]:
        day=t+pd.Timedelta(days=k);value=c.loc[day,'readiness'] if day in c.index else None
        future.append({'date':day.date().isoformat(),'readiness':clean(value)})
    return {'snapshot_id':snapshot_id,'as_of':str(as_of),'outcome':None if pd.isna(label) else bool(label),'observations':future,'anchor_threshold':clean(f.iloc[0].readiness_mean_28d-f.iloc[0].readiness_std_28d),'lead_time_days':next((k+1 for k,x in enumerate(future) if x['readiness'] is not None and x['readiness']<=f.iloc[0].readiness_mean_28d-f.iloc[0].readiness_std_28d),None),'note':'Observed follow-up; unknown is not a negative. Lead time is cutoff to first observed threshold crossing, not clinical onset.'}

@app.get('/api/v1/metrics')
def metrics(request:Request,cohort:str|None=None):
    path=RESEARCH/'results/evaluation.json'
    if not path.exists():return {'available':False,'reason':'Offline evaluation has not been run','pending':['held_out_evaluation']}
    report=json.loads(path.read_text())
    if cohort:
        if cohort not in report['cohorts']:raise HTTPException(404,{'code':'COHORT_NOT_FOUND'})
        report['cohorts']={cohort:report['cohorts'][cohort]}
    report['development']=json.loads((RESEARCH/'results/development.json').read_text())
    stress=RESEARCH/'results/missingness_stress.json'
    report['missingness_stress']=json.loads(stress.read_text()) if stress.exists() else None
    return report

DIST=ROOT/'frontend/dist'
if (DIST/'assets').exists():app.mount('/assets',StaticFiles(directory=DIST/'assets'),name='assets')

@app.get('/{path:path}',include_in_schema=False)
def frontend(path:str):
    if path.startswith('api/'):raise HTTPException(404,{'code':'ENDPOINT_NOT_FOUND'})
    if (DIST/'index.html').exists():return FileResponse(DIST/'index.html')
    return JSONResponse(status_code=503,content={'error':'Frontend not built. Run npm ci and npm run build in frontend.'})
