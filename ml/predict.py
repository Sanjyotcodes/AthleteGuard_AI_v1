import json
from importlib.metadata import version
import joblib
import numpy as np
import pandas as pd
import xgboost
from ml.common import MODELS, DATA, RESEARCH, ROOT, digest, clean
from ml.feature_engineering import FEATURES,quality
from ml.uncertainty import class_sets,status
from ml.explain import explain

LIMITATIONS=['Decision-support research prototype; not a diagnosis, medical clearance or prescription.','Readiness is self-reported. Temporal/athlete dependence can invalidate nominal conformal coverage.','Routine monitoring does not establish that an athlete is healthy or safe.']

class Predictor:
    def __init__(self):
        self.bundle=None;self.manifest=None;self.error='model_artifact_missing'
        path=MODELS/'model_manifest.json'
        if not path.exists():return
        try:
            m=json.loads(path.read_text())
            if digest(MODELS/'bundle.joblib')!=m['bundle_sha256']:raise ValueError('model_hash_mismatch')
            if m['features']!=FEATURES or m['class_order']!=[0,1]:raise ValueError('feature_schema_mismatch')
            for package,expected in m['versions'].items():
                actual=xgboost.__version__ if package=='xgboost' else version(package)
                if actual!=expected:raise ValueError(f'dependency_version_mismatch:{package}')
            for path,key in [(DATA/'calendar.parquet','data_sha256'),(RESEARCH/'endpoint_protocol.md','protocol_sha256'),(ROOT/'configs/football.yaml','config_sha256'),(RESEARCH/'split_manifest.json','split_sha256')]:
                if digest(path)!=m[key]:raise ValueError(f'locked_input_mismatch:{key}')
            # Only fixed trusted-local artifact path, never accepted through HTTP.
            self.bundle=joblib.load(MODELS/'bundle.joblib');self.manifest=m;self.error=None
        except Exception as exc:self.error=str(exc)

    def predict_many(self,rows,mode='historical_replay',with_explanations=False):
        results=[];eligible=[]
        for _,row in rows.iterrows():
            q,reasons=quality(row)
            out={'athlete_id':row.athlete_id,'as_of':pd.Timestamp(row.as_of).isoformat(),'mode':mode,'endpoint':'readiness_decline_3d','model_version':self.manifest['model_version'] if self.manifest else None,'probability':None,'probability_kind':'unavailable','conformal_set':None,'nominal_coverage':self.manifest['nominal_coverage'] if self.manifest else None,'status':'INSUFFICIENT_DATA','quality':q,'reasons':reasons,'explanation':None,'limitations':LIMITATIONS,'thresholds':self.manifest['thresholds'] if self.manifest else None}
            if not reasons:
                if self.bundle:eligible.append(len(results))
                else:out.update(status='MODEL_UNAVAILABLE',reasons=[self.error])
            results.append(out)
        if eligible:
            x=rows.iloc[eligible][FEATURES];b=self.bundle
            is_calibrated=b.get('calibrated') is not None
            estimator=b['calibrated'] if is_calibrated else b['base']
            p=estimator.predict_proba(x)[:,1]
            try:sets=class_sets(b['conformal'],x) if is_calibrated and b.get('conformal') is not None else None
            except Exception:sets=None
            for n,i in enumerate(eligible):
                labels=[label for label,include in zip(['no_decline','decline'],sets[n]) if include] if sets is not None else None
                out=results[i];out.update(probability=float(p[n]),probability_kind='calibrated' if is_calibrated else 'uncalibrated',conformal_set=labels,status=status(float(p[n]),labels,True,is_calibrated,**b['thresholds']))
                if labels is None:out['reasons'].append('conformal_unavailable')
                elif len(labels)!=1:out['reasons'].append('ambiguous_conformal_set' if labels else 'empty_conformal_set')
                if not is_calibrated:out['reasons'].append('calibration_unavailable')
                if with_explanations:
                    try:out['explanation']=explain(b['base'],b['explainer'],x.iloc[[n]])
                    except Exception:out['reasons'].append('explanation_unavailable')
        return clean(results)
