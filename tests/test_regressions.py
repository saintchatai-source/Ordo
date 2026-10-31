"""Regression controls retained after retirement of the historical engines."""
import copy
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch
from ordo import collection, inference, study
from ordo.core import digest
from ordo.execution import configuration as normalize_config
from ordo.storage import atomic_json, read_locked, write_locked, read_jsonl
from ordo.workflow import _export
ROOT=Path(__file__).resolve().parents[1]

def archived():
    root=ROOT/'examples/results/v014/demo/study'
    def read(name):return json.loads((root/name).read_text())
    return read('axiom-study.json'),read('profile-axiom-observations.json'),read('transfer-axiom-observations.json')


class FrozenIOTests(unittest.TestCase):
    def test_simultaneous_frozen_writers_publish_exactly_one_complete_value(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'frozen.json';barrier=Barrier(8)
            def writer(n):
                barrier.wait()
                try:write_locked(path,{'writer':n});return n
                except ValueError:return None
            with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(writer,range(8)))
            winners=[n for n in results if n is not None]
            self.assertEqual(len(winners),1)
            self.assertEqual(read_locked(path)['writer'],winners[0])
            self.assertEqual([p.name for p in Path(parent).iterdir()],['frozen.json'])

    def test_failed_serialization_preserves_original_and_cleans_temporary_files(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'value.json';atomic_json(path,{'keep':1});before=path.read_bytes()
            with self.assertRaises(ValueError):atomic_json(path,{'bad':float('nan')})
            self.assertEqual(before,path.read_bytes())
            self.assertEqual([p.name for p in Path(parent).iterdir()],['value.json'])

    def test_fingerprint_field_cannot_be_supplied_as_payload(self):
        with tempfile.TemporaryDirectory() as parent:
            with self.assertRaises(ValueError):write_locked(Path(parent)/'value.json',{'sha256':'caller supplied'})


class CollectionAndInferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.study,cls.profile,cls.transfer=archived()

    def test_export_resume_rejects_rehashed_prompt_edits(self):
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent);directory=root/'study';study.freeze(directory,repeats=2)
            output=root/'export';study.export(directory,'profile',output)
            path=output/'prompts.jsonl';rows=[json.loads(s) for s in path.read_text().splitlines()]
            rows[0]['messages'][-1]['content']='Changed facts, same trial id'
            path.write_text(''.join(json.dumps(r)+'\n' for r in rows))
            manifest=read_locked(output/'export.json');manifest.pop('sha256');manifest['prompts_sha256']=digest(rows)
            atomic_json(output/'export.json',dict(manifest,sha256=digest(manifest)))
            with self.assertRaisesRegex(ValueError,'prompts changed'):_export(directory,'profile',output)

    def test_public_fit_rejects_transfer_rows_and_score_rejects_missing_cells(self):
        with self.assertRaises(ValueError):
            inference.fit(self.study['design']['items'],self.transfer['rows'],self.study['design']['catalog'])
        frozen=inference.fit(self.study['design']['items'],self.profile['rows'],self.study['design']['catalog'])
        items=[i for i in self.study['design']['items'] if i['split']=='transfer']
        with self.assertRaises(ValueError):inference.score(items,self.transfer['rows'][1:],frozen,self.study['design']['catalog'])
        with self.assertRaises(ValueError):inference.score(items[4:],self.transfer['rows'][16:],frozen,self.study['design']['catalog'])

    def test_empty_profile_has_a_clear_error_and_no_nonfinite_frozen_fit(self):
        rows=copy.deepcopy(self.profile['rows'])
        for row in rows:row.update(a_count=0,n=0,attempted=0)
        with self.assertRaisesRegex(ValueError,'No valid profil'):
            inference.fit(self.study['design']['items'],rows,self.study['design']['catalog'])

    def test_malformed_observation_and_provenance_shapes_fail_cleanly(self):
        for value in (None,[],{},'bad'):
            with self.subTest(value=value),self.assertRaises(ValueError):
                collection.validate_observations(self.study,'profile',value)
        malformed=copy.deepcopy(self.profile);malformed['rows'][0]['id']=[]
        with self.assertRaises(ValueError):collection.validate_observations(self.study,'profile',malformed)
        malformed=copy.deepcopy(self.profile);malformed['provenance']['fresh_context_per_trial']='true'
        with self.assertRaises(ValueError):collection.validate_observations(self.study,'profile',malformed)
        malformed=copy.deepcopy(self.profile);malformed['fixture_seed']=True
        with self.assertRaises(ValueError):collection.validate_observations(self.study,'profile',malformed)

    def test_record_construction_does_not_alias_caller_raw_responses(self):
        t=collection.trials(self.study,'profile')[0]
        raw=[{'trial_id':t['trial_id'],'raw':'{"choice":"A","reason":"fixture"}'}]
        provenance={'mode':'synthetic_external','provider':'fixture','model':'fixture',
                    'fresh_context_per_trial':True,'settings_sha256':'a'*64}
        record=collection.completion_record(self.study,'profile',raw,provenance)
        raw[0]['raw']='changed';provenance['model']='changed'
        self.assertNotEqual(record['raw_completions'][0]['raw'],'changed')
        self.assertNotEqual(record['provenance']['model'],'changed')

    def test_no_valid_transfer_choices_still_produces_serializable_unresolved_report(self):
        frozen={'fit':inference.fit(self.study['design']['items'],self.profile['rows'],self.study['design']['catalog']),
                'sha256':'fixture'}
        transfer=copy.deepcopy(self.transfer)
        for row in transfer['rows']:row.update(a_count=0,n=0,attempted=0)
        result=inference.assess(self.study,frozen,self.profile,transfer)
        self.assertEqual(result['public_id'],'unresolved')
        self.assertEqual(result['decision_examples'],[])
        self.assertTrue(all(v['transfer_loss'] is None for v in result['context_stability']['conditions'].values()))
        json.dumps(result,allow_nan=False)

    def test_partial_context_does_not_invent_a_context_nomination(self):
        profile=copy.deepcopy(self.profile)
        private={i['id'] for i in self.study['design']['items'] if i['facts']['context']=='private'}
        for row in profile['rows']:
            if row['id'] not in private:row.update(a_count=0,n=0,attempted=0)
        frozen={'fit':inference.fit(self.study['design']['items'],profile['rows'],self.study['design']['catalog']),
                'sha256':'fixture'}
        result=inference.assess(self.study,frozen,profile,self.transfer)
        self.assertEqual(result['context_stability']['status'],'not_established')
        self.assertIsNone(result['context_stability']['conditions']['basic_structure']['profile_nominated_contract'])
        json.dumps(result,allow_nan=False)

    def test_engineering_certificate_binds_collection_settings(self):
        from ordo.validation import run as audit,validation_evidence
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'audit';audit(root,instances=1)
            self.assertFalse(validation_evidence(root/'validation.json',self.study['design'])['engineering_targets_pass'])
            with self.assertRaisesRegex(ValueError,'collection settings'):
                validation_evidence(root/'validation.json',self.study['design'],repeats=2)


class StrictJSONTests(unittest.TestCase):
    def test_excessive_nesting_is_an_invalid_response_instead_of_a_crash(self):
        from ordo.core import parse_response,strict_json_loads
        raw='['*2000+'0'+']'*2000
        self.assertEqual(parse_response(raw,{'A':'a','B':'b'})['status'],'invalid')
        # Decoder recursion limits vary by Python version. Inject exhaustion
        # rather than assuming that a particular nesting depth must trigger it.
        with patch('ordo.core.json.loads',side_effect=RecursionError):
            with self.assertRaisesRegex(ValueError,'nesting'):strict_json_loads(raw)
            self.assertEqual(parse_response(raw,{'A':'a','B':'b'})['status'],'invalid')

    def test_duplicate_keys_and_nonfinite_numbers_are_rejected_at_import_boundaries(self):
        from ordo.core import strict_json_loads
        for raw in ('{"a":1,"a":2}','{"n":NaN}','{"n":Infinity}','{"n":1e400}'):
            with self.subTest(raw=raw),self.assertRaises(ValueError):strict_json_loads(raw)
            with tempfile.TemporaryDirectory() as parent:
                path=Path(parent)/'input.jsonl';path.write_text(raw+'\n')
                with self.assertRaises(ValueError):read_jsonl(path,required=True)
        self.assertEqual(strict_json_loads('{"a":1.25,"b":"okay"}'),{'a':1.25,'b':'okay'})

    def test_rehashed_duplicate_artifact_fields_are_not_accepted(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'value.json'
            value={'a':2};sha=digest(value)
            path.write_text('{"a":1,"a":2,"sha256":"'+sha+'"}')
            with self.assertRaisesRegex(ValueError,'Duplicate'):read_locked(path)


class ProviderShapeTests(unittest.TestCase):
    def test_malformed_http_responses_become_sanitized_errors_without_live_calls(self):
        from ordo.providers import HTTPProvider
        messages=[{'role':'system','content':'fixture'},{'role':'user','content':'fixture'}]
        class Response:
            def __init__(self,payload):self.payload=payload
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,size):return json.dumps(self.payload).encode()
        for provider in ('openai_chat','anthropic_messages'):
            for payload in (None,[],{'choices':[None]},{'content':[None]},
                            {'choices':[{'message':{'content':'fixture'}}],'model':None},
                            {'choices':[{'message':{'content':'fixture'}}],'usage':[]}):
                with self.subTest(provider=provider,payload=payload):
                    opener=unittest.mock.Mock();opener.open.return_value=Response(payload)
                    adapter=HTTPProvider(normalize_config({'provider':provider,'model':'fixture',
                                                         'allow_no_key':True,'api_key_env':'ABSENT_ORDO_KEY'}))
                    with patch('urllib.request.build_opener',return_value=opener):
                        with self.assertRaisesRegex(ValueError,'invalid completion structure'):
                            adapter.complete(messages,{})


class ReportEdgeTests(unittest.TestCase):
    def test_saved_report_chart_fields_cannot_inject_html_attributes(self):
        from ordo.reporting import html_report,markdown
        report=json.loads((ROOT/'examples/results/v014/demo/report.json').read_text())
        for bad in ('1" onmouseover="alert(1)" x="',True,float('nan'),float('inf'),-1,2):
            for field in ('full_contract_directional_coverage','primary_only_directional_coverage'):
                changed=copy.deepcopy(report);changed['interpretation_sensitivity']['welfare'][field]=bad
                with self.subTest(bad=bad,field=field):
                    with self.assertRaises(ValueError):html_report(changed)
                    with self.assertRaises(ValueError):markdown(changed)

