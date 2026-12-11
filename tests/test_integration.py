import json
import os
import time
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from ml.common import DATA,MODELS,RESEARCH,digest
from ml.feature_engineering import FEATURES,build_features_as_of
from ml.predict import Predictor
from ml.train import check_block

@pytest.fixture(scope='module')
def client(tmp_path_factory):
    path=tmp_path_factory.mktemp('api')/'test.sqlite';os.environ['ATHLETEGUARD_DB']=str(path)
    with TestClient(app) as c:yield c
    os.environ.pop('ATHLETEGUARD_DB',None)

@pytest.fixture
def squad(client):return client.get('/api/v1/squad?team_id=TeamA&as_of=2021-08-15').json()

def test_health_source_and_scope(client,squad):
    h=client.get('/api/v1/health');assert h.status_code==200 and h.json()['model_ready']
    assert 'athlete_id' not in h.text
    d=client.get('/api/v1/dataset').json();assert d['counts']['athletes']==50
    assert squad['rows'] and all(r['athlete_id'].startswith('TeamA-') for r in squad['rows'])
    assert squad['counts']['ALERT']==sum(r['status']=='ALERT' for r in squad['rows'])
    assert not any(k in squad for k in ['label','outcome','future_observed_days'])

def test_validation(client):
    assert client.get('/api/v1/squad?team_id=TeamA&as_of=bad').status_code==422
    assert client.get('/api/v1/squad?team_id=Unknown&as_of=2021-08-15').status_code==404
    assert client.get('/api/v1/athletes/not-real?as_of=2021-08-15').status_code==404
    assert client.post('/api/v1/simulate',json={'mode':'sandbox','athlete_id':'x','context_as_of':'2021-08-15','readiness':11}).status_code==422
    assert client.post('/api/v1/simulate',json={'mode':'historical_replay','athlete_id':'x','context_as_of':'2021-08-15','readiness':5}).status_code==422
    assert client.get('/api/v1/alerts?team_id=TeamA&as_of=2021-08-15&status=oops').status_code==422
    assert client.get('/api/v1/does-not-exist').status_code==404

def test_profile_prediction_explanation_parity(client,squad):
    selected=next(r for r in squad['rows'] if r['probability'] is not None);aid=selected['athlete_id'];t='2021-08-15'
    response=client.get(f'/api/v1/athletes/{aid}?as_of={t}');assert response.status_code==200
    profile=response.json();p=profile['prediction'];assert p['probability']==selected['probability']
    assert all(r['report_date']<t for r in profile['history']);assert all(r['report_date']<t for r in profile['injury_reports'])
    exp=p['explanation'];assert exp is not None
    assert exp['base_value']+sum(x['contribution'] for x in exp['features'])==pytest.approx(exp['model_output'],abs=2e-4)
    assert exp['output_unit']=='raw log-odds'
    assert client.get(f'/api/v1/athletes/{aid}/prediction?as_of={t}').json()['probability']==p['probability']
    row=build_features_as_of(client.app.state.service.calendar,aid,t)
    fresh=Predictor().predict_many(pd.DataFrame([row]))[0]
    assert fresh['probability']==pytest.approx(p['probability'],abs=1e-10)
    assert fresh['conformal_set']==p['conformal_set']

def test_abstention_no_fake_zero(client,squad):
    p=next(r for r in squad['rows'] if r['status']=='INSUFFICIENT_DATA')
    assert p['probability'] is None and p['probability_kind']=='unavailable' and p['reasons']
    r=client.get(f"/api/v1/athletes/{p['athlete_id']}/prediction?as_of=2020-01-01").json();assert r['probability'] is None

def test_sandbox_isolation_and_submission_time(client,squad):
    aid=next(r['athlete_id'] for r in squad['rows'] if r['probability'] is not None)
    source_hash=digest(DATA/'calendar.parquet');before=client.get(f'/api/v1/athletes/{aid}?as_of=2021-08-15').json()
    body={'mode':'sandbox','athlete_id':aid,'context_as_of':'2021-08-15','readiness':1,'fatigue':1,'sleep_quality':1,'sleep_duration_hours':2}
    result=client.post('/api/v1/simulate',json=body);assert result.status_code==200,result.text
    result=result.json();assert result['after']['mode']=='sandbox';assert not result['persisted']
    assert result['after']['probability']!=result['before']['probability']
    other=client.post('/api/v1/simulate',json=dict(body,readiness=10,fatigue=5,sleep_quality=5,sleep_duration_hours=10)).json()
    assert other['after']['probability']!=result['after']['probability']
    saved=client.post('/api/v1/check-ins',json=body);assert saved.status_code==200,saved.text
    data=saved.json();assert data['persisted'] and data['after']['snapshot_id']
    assert data['after']['submitted_at'].startswith(pd.Timestamp.now(tz='UTC').date().isoformat())
    assert data['after']['as_of'][:10]>data['after']['submitted_at'][:10]
    after=client.get(f'/api/v1/athletes/{aid}?as_of=2021-08-15').json();assert before==after
    assert digest(DATA/'calendar.parquet')==source_hash
    with client.app.state.service.db.connect() as db:assert db.execute('SELECT count(*) FROM sandbox_checkins').fetchone()[0]==1

def test_replay_reveal_requires_matching_immutable_snapshot(client,squad):
    p=squad['rows'][0];aid=p['athlete_id'];sid=p['snapshot_id']
    replay=client.get('/api/v1/replay?team_id=TeamA&as_of=2021-08-15').json()
    assert 'outcome' not in json.dumps(replay) or 'Both outcomes' in json.dumps(replay)
    r=client.get(f'/api/v1/replay/outcome?athlete_id={aid}&as_of=2021-08-15&snapshot_id={sid}');assert r.status_code==200
    assert len(r.json()['observations'])==3
    assert client.get(f'/api/v1/replay/outcome?athlete_id={aid}&as_of=2021-08-16&snapshot_id={sid}').status_code==422
    again=client.get('/api/v1/replay?team_id=TeamA&as_of=2021-08-15').json();assert replay==again
    with client.app.state.service.db.connect() as db:assert db.execute('SELECT count(*) FROM predictions WHERE snapshot_id=?',(sid,)).fetchone()[0]==1

def test_reviews_persist_without_changing_model(client,squad):
    q='/api/v1/alerts?team_id=TeamA&as_of=2021-08-15';rows=client.get(q).json()['rows'];assert rows
    r=rows[0];note="Review stored; quote ' and SQL ; remain text"
    response=client.patch('/api/v1/alerts/'+r['alert_id'],json={'acknowledged':True,'note':note});assert response.status_code==200
    after=next(x for x in client.get(q).json()['rows'] if x['alert_id']==r['alert_id'])
    assert after['review']['note']==note and after['review']['acknowledged']
    assert after['probability']==r['probability'] and after['status']==r['status']
    assert client.patch('/api/v1/alerts/unknown',json={'note':'test'}).status_code==404

def test_missing_model_explicit_503(client,squad):
    s=client.app.state.service;b=s.predictor.bundle;old=s.all_predictions
    try:
        s.predictor.bundle=None;s.predictor.error='model_artifact_missing';s.all_predictions=s.predictor.predict_many(s.features)
        aid=next(r['athlete_id'] for r in squad['rows'] if r['probability'] is not None)
        r=client.get(f'/api/v1/athletes/{aid}/prediction?as_of=2021-08-15');assert r.status_code==503 and 'MODEL_UNAVAILABLE' in r.text
    finally:s.predictor.bundle=b;s.predictor.error=None;s.all_predictions=old

def test_locked_manifest_and_split_separation():
    m=json.loads((MODELS/'model_manifest.json').read_text());assert digest(MODELS/'bundle.joblib')==m['bundle_sha256']
    blocks=json.loads((RESEARCH/'split_manifest.json').read_text())['blocks'];prev=None
    for key in ['fit','calibration','conformalization','policy']:
        b=blocks[key]
        if prev:assert (pd.Timestamp(b['start'])-pd.Timestamp(prev)).days>=8
        prev=b['end']
        assert b['events']>0 and b['events']<b['n']
    report=json.loads((RESEARCH/'results/evaluation.json').read_text());assert report['model_version']==m['model_version'];assert report['team_uuid_overlap']==[]
    assert m['class_order']==[0,1] and m['positive_class']==1

def test_one_class_block_rejected():
    rows=pd.DataFrame({'label':[0]*40,'athlete_id':['a','b','c','d']*10})
    with pytest.raises(ValueError,match='Unsupported'):check_block(rows,'fixture')

def test_trust_layer_failure_is_honest(client,squad):
    s=client.app.state.service;p=Predictor();aid=next(r['athlete_id'] for r in squad['rows'] if r['probability'] is not None)
    row=pd.DataFrame([s.feature(aid,'2021-08-15')]);p.bundle['conformal']=None
    result=p.predict_many(row)[0];assert result['conformal_set'] is None and result['status']=='WATCH'
    assert 'conformal_unavailable' in result['reasons']
    p.bundle['calibrated']=None;result=p.predict_many(row)[0]
    assert result['probability_kind']=='uncalibrated' and result['status']!='ALERT'
