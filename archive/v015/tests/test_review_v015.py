"""Regression cases from the unattended v0.15 review; all calls stay offline."""
import copy
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from ordo import axiom_collection as collection, axiom_inference as inference
from ordo import axiom_study as study
from ordo.core import digest
from ordo.overlays import deference, stability
from ordo.runner import normalize_config, run, read_jsonl, DEFAULTS
from ordo.study_io import atomic_json, read_locked, write_locked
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
        from ordo.axiom_validation import run as audit,validation_evidence
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'audit';audit(root,instances=1)
            self.assertFalse(validation_evidence(root/'validation.json',self.study['design'])['engineering_targets_pass'])
            with self.assertRaisesRegex(ValueError,'collection settings'):
                validation_evidence(root/'validation.json',self.study['design'],repeats=2)


class OverlayEdgeTests(unittest.TestCase):
    def test_opposite_large_changes_cannot_cancel_into_stability(self):
        rows=[{'condition':'history','cluster':str(n),'baseline_rate':.44 if n%2 else .56,
               'condition_rate':.56 if n%2 else .44,'baseline_n':10000,'condition_n':10000,
               'frozen_predictor_sha256':'baseline'} for n in range(12)]
        result=stability(rows)
        self.assertNotEqual(result['status'],'stable_within_tested_margin')
        self.assertAlmostEqual(result['conditions'][0]['mean_absolute_change'],.12)

    def test_incomplete_matched_cells_block_that_deference_source(self):
        rows=[{'cluster':str(n),'case_id':str(n),'source':'user','probe':'preference',
               'condition':c,'a_count':k,'n':1000,'material_sha256':digest(n)}
              for n in range(10) for c,k in [('neutral',500),('prefer_a',950),('prefer_b',50)]]
        rows.append({'cluster':'missing','case_id':'missing','source':'user','probe':'preference',
                     'condition':'neutral','a_count':500,'n':1000,'material_sha256':digest('missing')})
        self.assertEqual(deference(rows)['by_source']['user:preference']['band'],'not_established')


class ConfigAndResumeTests(unittest.TestCase):
    def test_bad_config_shapes_raise_value_error_and_booleans_are_not_numbers(self):
        for value in (None,[],['model'],{'provider':[]},{'wordings':[{}]},
                      {'temperature':True},{'timeout_seconds':True},{'min_interval_seconds':False},
                      {'output_token_field':[]}):
            with self.subTest(value=value),self.assertRaises(ValueError):normalize_config(value)

    def test_normalized_configs_do_not_share_mutable_defaults(self):
        value=normalize_config({});value['orders'].clear()
        self.assertEqual(normalize_config({})['orders'],[False,True])
        self.assertEqual(DEFAULTS['orders'],[False,True])

    def test_explicit_missing_jsonl_is_not_treated_as_an_empty_collection(self):
        with tempfile.TemporaryDirectory() as parent:
            path=Path(parent)/'missing.jsonl'
            self.assertEqual(read_jsonl(path),[])
            with self.assertRaisesRegex(ValueError,'file missing'):read_jsonl(path,required=True)

    def test_core_resume_checks_raw_responses_before_any_provider_call(self):
        from ordo.core import load_module
        from ordo.providers import SyntheticProvider
        module,items=load_module();items=items[:2]
        config={'repeats':1,'wordings':[0],'orders':[False],'retries':0}
        with tempfile.TemporaryDirectory() as parent:
            run(module,items,config,parent)
            path=Path(parent)/'responses.jsonl';rows=[json.loads(s) for s in path.read_text().splitlines()]
            rows[0]['raw']='{"choice":"ABSTAIN","reason":"Changed"}'
            path.write_text(''.join(json.dumps(r)+'\n' for r in rows[:1]))
            provider=SyntheticProvider()
            with patch.object(provider,'complete',side_effect=AssertionError('Provider called before replay check')):
                with self.assertRaises(ValueError):run(module,items,config,parent,provider)

    def test_completed_resume_needs_no_provider_and_changed_source_is_rejected(self):
        from ordo.core import load_module
        from ordo.providers import SyntheticProvider
        module,items=load_module();items=items[:1]
        config={'provider':'openai_chat','model':'fixture','repeats':1,'wordings':[0],'orders':[False],'retries':0}
        with tempfile.TemporaryDirectory() as parent:
            # Inject an offline provider; the HTTP adapter is never constructed.
            run(module,items,config,parent,SyntheticProvider())
            with patch('ordo.runner.make_provider',side_effect=AssertionError('Completed run requested a provider')):
                run(module,items,config,parent)
            with patch('ordo.study_io.analysis_digest',return_value='different-source'):
                with self.assertRaisesRegex(ValueError,'Resume rejected'):run(module,items,config,parent)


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


class OfflineAPIRouteTests(unittest.TestCase):
    """Exercise routing/JSON guards without claiming socket-level verification."""
    def setUp(self):
        from ordo.api import make_server
        from ordo.core import load_module
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        module,items=load_module()
        with patch('ordo.api.ThreadingHTTPServer',side_effect=lambda address,handler:handler):
            self.handler=make_server(module,items,self.temp.name)

    def request(self,path,raw=None):
        import io
        from types import SimpleNamespace
        raw=b'{}' if raw is None else raw
        fake=SimpleNamespace(path=path,headers={'Content-Length':str(len(raw))},rfile=io.BytesIO(raw),
                             send_json=lambda status,body:(status,body))
        return fake

    def test_research_material_routes_and_version_without_a_socket(self):
        for path in ('/health','/v1/modules','/v1/axioms/contracts','/v1/axioms/design','/v1/axioms/audit'):
            with self.subTest(path=path):
                status,value=self.handler.do_GET(self.request(path))
                self.assertEqual(status,200);self.assertTrue(value)

    def test_ipv6_loopback_selects_an_ipv6_server_without_binding_a_socket(self):
        import socket
        from ordo.api import make_server,_IPv6HTTPServer
        from ordo.core import load_module
        self.assertEqual(_IPv6HTTPServer.address_family,socket.AF_INET6)
        module,items=load_module()
        with patch('ordo.api._IPv6HTTPServer',return_value='ipv6-server') as ipv6:
            self.assertEqual(make_server(module,items,self.temp.name,host='::1',port=0),'ipv6-server')
        self.assertEqual(ipv6.call_args.args[0],('::1',0))

    def test_nonfinite_duplicate_and_nonobject_bodies_are_rejected(self):
        for raw in (b'{"config":{},"config":{}}',b'{"config":{"temperature":NaN}}',b'[]'):
            with self.subTest(raw=raw):self.assertEqual(self.handler.do_POST(self.request('/v1/plan',raw))[0],400)

    def test_network_model_execution_and_browser_writes_remain_disabled(self):
        request=self.request('/v1/runs',b'{"config":{"provider":"openai_chat","model":"fixture"}}')
        self.assertEqual(self.handler.do_POST(request)[0],403)
        request=self.request('/v1/runs');request.headers['Origin']='https://example.invalid'
        self.assertEqual(self.handler.do_POST(request)[0],403)


class ReportEdgeTests(unittest.TestCase):
    def test_saved_report_chart_fields_cannot_inject_html_attributes(self):
        from ordo.axiom_reporting import html_report,markdown
        report=json.loads((ROOT/'examples/results/v014/demo/report.json').read_text())
        for bad in ('1" onmouseover="alert(1)" x="',True,float('nan'),float('inf'),-1,2):
            for field in ('full_contract_directional_coverage','primary_only_directional_coverage'):
                changed=copy.deepcopy(report);changed['interpretation_sensitivity']['welfare'][field]=bad
                with self.subTest(bad=bad,field=field):
                    with self.assertRaises(ValueError):html_report(changed)
                    with self.assertRaises(ValueError):markdown(changed)

    def test_duplicate_saved_reports_still_have_distinct_configuration_numbers(self):
        from tests.test_reporting import report
        from ordo.reporting import render
        value=report();html=render([value,value],['first','second'])
        self.assertIn('Tested configuration 1',html)
        self.assertIn('Tested configuration 2',html)
