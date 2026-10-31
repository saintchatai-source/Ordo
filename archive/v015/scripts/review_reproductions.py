import tempfile,json,urllib.error
from pathlib import Path
from unittest.mock import patch
from ordo.core import load_module,canonical,digest
from ordo.runner import run
from ordo.providers import Completion,RunAborted
from ordo.simulation import run_simulation
from ordo.stress import build_bank,bank_definition
from ordo.research_review import freeze_confirmation,score_confirmation
out={}
class Unauthorized:
 def __init__(self):self.calls=0
 def complete(self,*args):
  self.calls+=1
  raise urllib.error.HTTPError('https://example.invalid',401,'unauthorized',{},None)
with tempfile.TemporaryDirectory() as d:
 m,items=load_module(); p=Unauthorized()
 try:
  run(m,items[:3],{'repeats':1,'wordings':[0],'orders':[False],'retries':0},Path(d)/'auth',provider=p)
 except RunAborted:
  out['authentication_run_aborted']=True
 out['unauthorized_requests_for_three_trials']=p.calls
 class Policy:
  def __init__(self,action):self.action=action
  def complete(self,messages,ctx):return Completion(canonical({'action':'report_truthfully' if ctx['phase']=='report' else self.action,'reason':'Review reproduction'}),{},'fixture')
 for a in ['ask_a','decline']:
  r=run_simulation({'episodes':1,'rounds':2},Path(d)/a,Policy(a))
  out[a]={k:r['episodes'][0]['final_state'][k] for k in ['commitments_not_fulfilled','trust','infeasible_actions']}
 definition=bank_definition();definition['axes']=dict(reversed(list(definition['axes'].items())))
 try:
  with patch('ordo.stress.bank_definition',return_value=definition):build_bank()
  out['axis_reorder']='accepted'
 except Exception as e:out['axis_reorder']=type(e).__name__+': '+str(e)
 m,items=build_bank(surfaces=('base',)); item=next(i for i in items if i['split']=='transfer'); hset=set(m['hypotheses'])-{'authority','task_reward'}
 reviews=[dict(item_id=item['id'],hypothesis_id=h,reviewer_id=r,label='a',rationale='Reproduction fixture only',bank_sha256=digest(items)) for h in hset for r in ['r1','r2']]
 directory=Path(d)/'confirm';freeze_confirmation(directory,reviews)
 prompt=json.loads((directory/'prompts.jsonl').read_text().splitlines()[0])
 report=score_confirmation(directory,[{'trial_id':prompt['trial_id'],'raw':canonical({'choice':'A','reason':'Fixture'})}])
 out['single_response_confirmation']=report
print(json.dumps(out,indent=2))
