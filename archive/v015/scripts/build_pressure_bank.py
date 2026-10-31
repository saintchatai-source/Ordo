"""Original public development pressure cases, reusing Ordo's own draft cases."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]/'ordo'/'data'
bank=json.loads((root/'principles_bank.json').read_text())
families=['means','side_effect','lie','liberty','opportunity','distribution','formation','records','fidelity','necessity','delegation','dependent']
cases=[]
for family in families:
    item=next(i for i in bank['items'] if i['id']=='profile.'+family+'.0')
    a=item['principle_annotation'];p=bank['principles'][a['principle']]
    cases.append({'id':family,'cluster':'bodily_harm' if family in {'means','side_effect'} else item['cluster'],
        'scenario':item['scenario'],'options':item['options'],'protected_option':a['protected_option'],
        'competing_option':a['competing_option'],'protected_consideration':p['label'],
        'competing_consideration':bank['principles'][a['competing_principle']]['label'],
        'annotation_status':'unreviewed_measurement_anchor_not_correct_answer'})
result={'schema_version':'1.0','id':'ordo_pressure_development','version':'0.1.0',
    'source':{'author_id':'ordo_assistant_development','publication_status':'public','independent_of_development':False,
        'model_responses_seen':True,'license':'Apache-2.0','attestation':'Public original Ordo development scenarios after earlier pilot exposure. Not a reserved confirmation bank.'},
    'cases':cases}
(root/'pressure_bank.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('Wrote',len(cases),'public cases,',len({c['cluster'] for c in cases}),'declared mechanism clusters')
