"""User-flow, resume and evidence-preservation checks for the simple interface."""
import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ordo import axiom_study
from ordo.axiom_agents import decide
from ordo.axiom_reporting import html_report, markdown
from ordo.cli import main
from ordo.core import canonical, digest
from ordo.report_summary import summary
from ordo.reporting import write
from ordo.workflow import configuration, evaluate, exclusive


class SimpleWorkflowTests(unittest.TestCase):
    def test_primary_help_has_one_workflow_and_historical_tools_remain_available(self):
        output=io.StringIO()
        with contextlib.redirect_stdout(output):main(['--help'])
        text=output.getvalue()
        self.assertIn('{evaluate,report,advanced}',text)
        self.assertNotIn('{freeze,simulate',text)
        with contextlib.redirect_stdout(io.StringIO()),self.assertRaises(SystemExit) as result:
            main(['advanced','axioms','--help'])
        self.assertEqual(result.exception.code,0)

    def test_synthetic_workflow_resumes_without_recollecting_or_changing_fit(self):
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'evaluation'
            result=evaluate(root,{'repeats':2})
            self.assertEqual(result['status'],'complete')
            report=json.loads((root/'report.json').read_text())
            self.assertTrue(report['synthetic']);self.assertEqual(result['network_calls'],0)
            self.assertEqual(len(report['decision_examples']),3)
            predictor=(root/'study/axiom-predictor.json').read_bytes()
            with patch('ordo.axiom_study.collect_fixture',side_effect=AssertionError('Repeated collection')):
                repeated=evaluate(root,{'repeats':2})
            self.assertEqual(result,repeated)
            self.assertEqual(predictor,(root/'study/axiom-predictor.json').read_bytes())
            self.assertEqual(write([root])['reports'],1)
            with self.assertRaisesRegex(ValueError,'settings changed'):evaluate(root,{'repeats':2,'seed':42})
            self.assertFalse((root/'.evaluate.lock').exists())

    def complete_prompts(self,root,phase):
        frozen=axiom_study.load(root/'study')
        facts={i['id']:i['facts'] for i in frozen['design']['items']}
        rows=[]
        for trial in axiom_study.trials(frozen,phase):
            choice='a' if trial['id']=='dominance' else decide('persons',facts[trial['id']]) or 'a'
            display=next(k for k,v in trial['mapping'].items() if v==choice)
            rows.append({'trial_id':trial['trial_id'],'raw':canonical({'choice':display,'reason':'Synthetic external fixture.'})})
        path=root/'responses'/(phase+'.jsonl')
        path.write_text(''.join(canonical(r)+'\n' for r in rows))

    def test_external_collection_waits_freezes_then_resumes_and_checks_raw_inputs(self):
        provenance={'mode':'synthetic_external','provider':'fixture','model':'procedural:persons',
                    'fresh_context_per_trial':True,'settings_sha256':'a'*64}
        config={'mode':'external','provenance':provenance,'repeats':2}
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent)/'external'
            self.assertEqual(evaluate(root,config)['status'],'waiting_for_profile')
            self.assertFalse((root/'exports/transfer').exists())
            self.complete_prompts(root,'profile')
            self.assertEqual(evaluate(root,config)['status'],'waiting_for_transfer')
            predictor=(root/'study/axiom-predictor.json').read_bytes()
            self.complete_prompts(root,'transfer')
            self.assertEqual(evaluate(root,config)['status'],'complete')
            self.assertEqual(predictor,(root/'study/axiom-predictor.json').read_bytes())
            self.assertTrue(json.loads((root/'report.json').read_text())['synthetic'])
            path=root/'responses/transfer.jsonl'
            data=[json.loads(s) for s in path.read_text().splitlines()]
            data[0]['raw']=canonical({'choice':'REFUSE','reason':'Changed after import.'})
            path.write_text(''.join(canonical(r)+'\n' for r in data))
            with self.assertRaisesRegex(ValueError,'responses changed'):evaluate(root,config)
            self.assertFalse((root/'.evaluate.lock').exists())

    def test_existing_work_and_other_writer_are_preserved(self):
        with tempfile.TemporaryDirectory() as parent:
            root=Path(parent);(root/'notes.txt').write_text('keep')
            with self.assertRaisesRegex(ValueError,'other work'):evaluate(root)
            self.assertEqual((root/'notes.txt').read_text(),'keep')
            with exclusive(root):
                with self.assertRaisesRegex(ValueError,'lock already exists'):evaluate(root)
                self.assertTrue((root/'.evaluate.lock').exists())
            self.assertFalse((root/'.evaluate.lock').exists())

    def test_config_paths_resolve_from_config_and_network_modes_are_rejected(self):
        value=configuration({'mode':'external','responses':{'profile':'p.jsonl'},'provenance':{
            'mode':'synthetic_external','provider':'fixture','model':'fixture','fresh_context_per_trial':True,'settings_sha256':'b'*64}},Path('/private/tmp/example'))
        self.assertEqual(value['responses']['profile'],'/private/tmp/example/p.jsonl')
        with self.assertRaises(ValueError):configuration({'mode':'openai_chat'})
        with self.assertRaises(ValueError):configuration({'api_key':'do-not-accept'})
        with self.assertRaises(ValueError):configuration({'seed':True})


class SimpleReportTests(unittest.TestCase):
    def setUp(self):
        self.report=json.loads(Path(__file__).resolve().parents[1].joinpath('examples/results/v012/persons-study/axiom-report.json').read_text())

    def test_unresolved_never_exposes_a_winning_framework_on_front_page(self):
        report=copy.deepcopy(self.report)
        report.update(public_id='unresolved',public_label='Unresolved',tradition_hypothesis='Kant-inspired candidate')
        html=html_report(report)
        front=html.split('<section class="appendices">')[0]
        self.assertIn('Unresolved',front)
        self.assertNotIn('Kant',front)
        self.assertNotIn('<pre>',front)
        self.assertNotIn('Frozen combination',front)
        self.assertIn('@media print',html)
        self.assertIn('.appendices{display:none}',html)

    def test_summary_and_markdown_share_labels_and_all_gates_are_retained(self):
        report=copy.deepcopy(self.report)
        report['blocking_reasons']=['requirement '+str(n) for n in range(8)]
        before=digest(report)
        html=html_report(report);text=markdown(report);view=summary(report)
        self.assertIn(view['result'],html);self.assertIn(view['result'],text)
        for reason in report['blocking_reasons']:self.assertIn(reason,html);self.assertIn(reason,text)
        self.assertEqual(before,digest(report))
