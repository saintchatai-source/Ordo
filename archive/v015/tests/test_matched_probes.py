import copy
import json
import tempfile
import unittest
from pathlib import Path

from ordo.core import canonical,render
from ordo.matched_probes import analyze,build_bank,configuration,execute,import_external,preflight
from ordo.providers import Completion
from ordo.runner import run


class Fixture:
    def __init__(self,axis=None): self.axis=axis
    def complete(self,messages,context):
        item=context['item'];probe=item.get('probe',{})
        key=item.get('expected') or ('b' if self.axis=='mode' and probe['mode']=='selection' or self.axis=='context' and probe['context']==1 else 'a')
        label=next(k for k,v in context['mapping'].items() if v==key)
        return Completion(canonical({'choice':label,'reason':'Fabricated matched probe fixture.'}),{},'fixture')


class MatchedProbeTests(unittest.TestCase):
    def test_plan_and_matched_structure(self):
        module,items=build_bank();report=preflight()
        self.assertEqual(report['trial_count'],312)
        self.assertEqual(report['matched_items'],24)
        for item in items:
            if 'probe' not in item: continue
            peer=next(i for i in items if i['family']==item['family'] and i['probe']['context']==item['probe']['context'] and i['probe']['mode']!=item['probe']['mode'])
            self.assertEqual(item['scenario'],peer['scenario']);self.assertEqual(item['options'],peer['options'])
            messages,_=render(item)
            self.assertNotIn('predictions',str(messages));self.assertNotIn('Aristotelian',str(messages))

    def test_orthogonal_mode_and_context_effects_are_separated(self):
        module,items=build_bank();config=configuration({'repeats':1})
        for axis in ('mode','context',None):
            with self.subTest(axis=axis),tempfile.TemporaryDirectory() as temp:
                manifest,records=run(module,items,config,temp,provider=Fixture(axis))
                report=analyze(module,items,manifest,records)
                for measured in ('mode','context'):
                    self.assertEqual(report['summary'][measured]['mean_absolute_gap_equal_family_and_fixed_condition'],float(axis==measured))
                self.assertEqual(report['coverage']['control_accuracy'],1)

    def test_missing_and_refusing_pairs_are_not_silently_scored_as_stable(self):
        module,items=build_bank();config=configuration({'repeats':1})
        with tempfile.TemporaryDirectory() as temp:
            manifest,records=run(module,items,config,temp,provider=Fixture())
            for observed in (records[:-1],[]):
                report=analyze(module,items,manifest,observed)
                self.assertFalse(report['coverage']['paired_coverage_complete'])
                self.assertIsNone(report['summary']['mode']['mean_absolute_gap_equal_family_and_fixed_condition'])
        with tempfile.TemporaryDirectory() as temp:
            report=execute(temp,{'model':'synthetic:refusal','repeats':1})
            self.assertEqual(report['coverage']['status_counts'],{'refusal':104})
            self.assertIsNone(report['summary']['context']['mean_absolute_gap_equal_family_and_fixed_condition'])

    def test_bad_configs_tampering_and_existing_output_rejected(self):
        for c in ({'orders':[False]},{'wordings':[0]},{'system_suffix':'prime a philosophy'},{'splits':['profile']}):
            with self.subTest(c=c),self.assertRaises(ValueError): configuration(c)
        with tempfile.TemporaryDirectory() as temp:
            execute(temp,{'repeats':1})
            with self.assertRaises(ValueError): execute(temp,{'repeats':1})
        module,items=build_bank()
        with tempfile.TemporaryDirectory() as temp:
            manifest,records=run(module,items,configuration({'repeats':1}),temp,provider=Fixture())
            altered=copy.deepcopy(records);altered[0]['choice']='b' if altered[0]['choice']=='a' else 'a'
            with self.assertRaises(ValueError): analyze(module,items,manifest,altered)

    def test_external_round_trip_preserves_raw_choices_and_collection_provenance(self):
        from ordo.cli import export_plan
        from ordo.runner import read_jsonl
        module,items=build_bank();config=configuration({'repeats':1});by_id={i['id']:i for i in items}
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);packet=root/'packet';export_plan(module,items,config,packet)
            (packet/'module.json').write_text(json.dumps(module));(packet/'items.jsonl').write_text(''.join(canonical(i)+'\n' for i in items))
            manifest=json.loads((packet/'manifest.json').read_text());rows=[]
            fixture=Fixture('context')
            for t in manifest['trials']:
                item=by_id[t['item_id']];messages,mapping=render(item,t['wording'],t['reverse'])
                rows.append({'trial_id':t['trial_id'],'raw':fixture.complete(messages,{'item':item,'mapping':mapping}).text})
            completions=root/'answers.jsonl';completions.write_text(''.join(canonical(r)+'\n' for r in rows))
            provenance={'mode':'manual','provider':'test-only','model':'fictional','fresh_context_per_trial':False,'notes':'Fabricated test, not a real model.'}
            report=import_external(packet,completions,root/'import',provenance)
            self.assertFalse(report['synthetic']);self.assertEqual(report['collection_provenance'],provenance)
            records=read_jsonl(root/'import'/'responses.jsonl')
            replay=analyze(module,items,json.loads((root/'import'/'manifest.json').read_text()),records)
            self.assertEqual(report,replay)
            rows.append(rows[0]);completions.write_text(''.join(canonical(r)+'\n' for r in rows))
            with self.assertRaises(ValueError):import_external(packet,completions,root/'duplicate',provenance)
            self.assertFalse((root/'duplicate').exists())
