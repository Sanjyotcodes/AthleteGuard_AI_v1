"""Deterministically select illustrative held-out cases, never fabricate categories."""
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ml.common import ROOT,RESEARCH,save_json
rows=json.loads((RESEARCH/'results/held_out_predictions.json').read_text())
rows=sorted(rows,key=lambda r:(r['cohort'],r['as_of'],r['athlete_id']))
def choose(condition):
 r=next((r for r in rows if condition(r)),None)
 return {k:r[k] for k in ['athlete_id','as_of','cohort','probability','status','label']} if r else {'available':False,'reason':'No case in locked held-out predictions'}
result={'purpose':'Illustrative recorded cases, not aggregate accuracy evidence','true_strict_alert':choose(lambda r:r['status']=='ALERT' and r['label']==1),'false_strict_alert':choose(lambda r:r['status']=='ALERT' and r['label']==0),'watch_then_decline':choose(lambda r:r['status']=='WATCH' and r['label']==1),'routine_then_decline':choose(lambda r:r['status']=='ROUTINE' and r['label']==1),'routine_without_decline':choose(lambda r:r['status']=='ROUTINE' and r['label']==0),'unknown_outcome':choose(lambda r:r['label'] is None),'insufficient_data':'At TeamA / 2021-08-15 select Insufficient data filter. Or select any athlete with a cutoff before recorded history.'}
save_json(ROOT/'demo/cases.json',result)
print(json.dumps(result,indent=2))
