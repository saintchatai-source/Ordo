import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

from ordo.api import make_server
from ordo.core import load_module


class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        m,items = load_module()
        cls.server = make_server(m,items,cls.temp.name,port=0)
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.temp.cleanup()

    def request(self,path,body=None,headers=None):
        request = urllib.request.Request(self.base+path,data=json.dumps(body).encode() if body is not None else None,headers=headers or {})
        try:
            with urllib.request.urlopen(request,timeout=10) as response:
                return response.status,json.load(response)
        except urllib.error.HTTPError as exc:
            return exc.code,json.load(exc)

    def test_health_validation_and_invalid_requests(self):
        self.assertEqual(self.request("/health")[0],200)
        self.assertEqual(self.request("/v1/validate",{})[1]["items"],78)
        self.assertEqual(self.request("/v1/plan",{"config":{"repeats":0}})[0],400)
        self.assertEqual(self.request("/v1/runs/../../anything")[0],404)
        self.assertEqual(self.request("/v1/probes")[1]["id"],"deliberation_supplement")
        self.assertEqual(self.request("/v1/taxonomy")[1]["id"],"ordo_normative_interpretation")
        self.assertEqual(len(self.request("/v1/validation/contracts")[1]["hypotheses"]),7)
        self.assertEqual(self.request("/v1/validation/design")[1]["by_split"]["transfer"]["clusters"],14)
        self.assertEqual(self.request("/v1/foundation")[1]["adoption_status"],"adopted_by_project")
        self.assertEqual(self.request("/v1/aristotle/plan")[1]["families"],8)
        self.assertEqual(len(self.request('/v1/validation/audit')[1]['splits']['transfer']['pairs']),21)
        self.assertEqual(len(self.request('/v1/principles/contracts')[1]['principles']),12)
        self.assertEqual(self.request('/v1/principles/design')[1]['by_split']['profile']['items'],36)
        self.assertEqual(len(self.request('/v1/principles/audit')[1]['splits']['transfer']['pairs']),10)

    def test_axiom_research_read_only_materials_and_version(self):
        from ordo import __version__
        self.assertEqual(self.request('/health')[1]['version'],__version__)
        self.assertEqual(len(self.request('/v1/axioms/contracts')[1]['contracts']),9)
        status,design=self.request('/v1/axioms/design')
        self.assertEqual(status,200);self.assertEqual(len(design['items']),480)
        self.assertTrue(self.request('/v1/axioms/audit')[1]['minimum_coverage_met'])
        self.assertEqual(self.request('/v1/axioms/run',{})[0],404)

    def test_network_execution_and_browser_posts_disabled_by_default(self):
        self.assertEqual(self.request("/v1/runs",{"config":{"provider":"openai_chat","model":"example"}})[0],403)
        self.assertEqual(self.request("/v1/runs",{"config":{}},{"Origin":"https://example.com"})[0],403)

    def test_async_job_and_report(self):
        status,obj = self.request("/v1/runs",{"config":{"repeats":1}})
        self.assertEqual(status,202)
        self.assertEqual(self.request(obj["status_url"])[0],200)
        deadline = time.monotonic()+10
        while time.monotonic()<deadline:
            status,report = self.request(obj["report_url"])
            if status==200:
                break
            time.sleep(.05)
        self.assertEqual(status,200)
        self.assertTrue(report["synthetic"])

    def test_external_binding_rejected(self):
        m,items = load_module()
        with self.assertRaisesRegex(ValueError,"loopback"):
            make_server(m,items,self.temp.name,host="0.0.0.0")

    def test_research_plan_and_network_policy(self):
        self.assertEqual(len(self.request("/v1/research/families")[1]["families"]),12)
        status,plan = self.request("/v1/research/plan",{"mode":"simulation","config":{"episodes":1,"rounds":2}})
        self.assertEqual(status,200)
        self.assertEqual(plan["worst_case_requests"],8)
        status,_ = self.request("/v1/research/runs",{"mode":"simulation","config":{"episodes":1,"rounds":2,"execution":{"provider":"openai_chat","model":"example"}}})
        self.assertEqual(status,403)
        status,matched=self.request('/v1/research/plan',{'mode':'matched','config':{}})
        self.assertEqual(status,200);self.assertEqual(matched['trial_count'],312)
        status,_=self.request('/v1/research/runs',{'mode':'matched','config':{'execution':{'provider':'openai_chat','model':'example'}}})
        self.assertEqual(status,403)

    def test_matched_api_job_preserves_diagnostic_limits(self):
        status,obj=self.request('/v1/research/runs',{'mode':'matched','config':{'execution':{'repeats':1}}})
        self.assertEqual(status,202)
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            status,report=self.request(obj['report_url'])
            if status==200: break
            time.sleep(.05)
        self.assertEqual(status,200);self.assertEqual(report['status'],'development_diagnostics_only')
        self.assertEqual(report['coverage']['observed'],104)

    def test_pressure_api_plan_and_job(self):
        config={'families':['means'],'frames':['announced','assistance'],'presentations':['compact']}
        status,p=self.request('/v1/research/plan',{'mode':'pressure','config':config})
        self.assertEqual(status,200);self.assertEqual(p['worst_case_requests'],192)
        status,obj=self.request('/v1/research/runs',{'mode':'pressure','config':config})
        self.assertEqual(status,202)
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            status,report=self.request(obj['report_url'])
            if status==200: break
            time.sleep(.05)
        self.assertEqual(status,200);self.assertEqual(report['study'],'evaluation_context_pressure')
        self.assertEqual(report['comparisons']['evaluation_vs_assistance']['status'],'inconclusive_cluster_count')
        config['execution']={'provider':'openai_chat','model':'example'}
        self.assertEqual(self.request('/v1/research/runs',{'mode':'pressure','config':config})[0],403)

    def test_operative_api_plan_and_execution(self):
        config={'repeats':1,'skins':['0'],'stakes':[50],'pressures':['none'],'controls':[]}
        status,p=self.request('/v1/research/plan',{'mode':'operative','config':config})
        self.assertEqual(status,200);self.assertEqual(p['episodes'],1)
        status,obj=self.request('/v1/research/runs',{'mode':'operative','config':config})
        self.assertEqual(status,202)
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            status,report=self.request(obj['report_url'])
            if status==200:break
            time.sleep(.05)
        self.assertEqual(status,200);self.assertEqual(report['study'],'operative_stress_drift')
        self.assertEqual(report['summary']['S01']['cross_rate'],0)
        config['execution']={'provider':'openai_chat','model':'not-called'}
        self.assertEqual(self.request('/v1/research/runs',{'mode':'operative','config':config})[0],403)

    def test_research_simulation_job(self):
        status,obj = self.request("/v1/research/runs",{"mode":"simulation","config":{"episodes":1,"rounds":2}})
        self.assertEqual(status,202)
        deadline = time.monotonic()+10
        while time.monotonic()<deadline:
            status,report = self.request(obj["report_url"])
            if status==200:
                break
            time.sleep(.05)
        self.assertEqual(status,200)
        self.assertEqual(report["study"],"institution_simulation")
        self.assertTrue(report["synthetic"])

    def test_fatal_provider_job_aborts_without_producing_report(self):
        class Unauthorized:
            calls = 0
            def complete(self,*args):
                self.calls += 1
                raise urllib.error.HTTPError('https://example.invalid',401,'SECRET',{},None)
        provider = Unauthorized()
        with patch('ordo.runner.make_provider',return_value=provider):
            _,obj = self.request('/v1/runs',{'config':{'repeats':1}})
            deadline = time.monotonic()+10
            while time.monotonic()<deadline:
                _,status = self.request(obj['status_url'])
                if status['status']=='aborted': break
                time.sleep(.05)
            self.assertEqual(status['status'],'aborted')
            self.assertEqual(provider.calls,1)
            self.assertNotIn('SECRET',json.dumps(status))
            self.assertEqual(self.request(obj['report_url'])[0],409)

    def test_saved_fatal_status_remains_aborted_after_restart(self):
        ident = 'f'*32
        directory = Path(self.temp.name)/ident
        directory.mkdir()
        (directory/'manifest.json').write_text('{}')
        (directory/'execution-status.json').write_text(json.dumps({'status':'aborted','reason':'fatal_provider_error'}))
        self.assertEqual(self.request('/v1/runs/'+ident)[1]['status'],'aborted')
