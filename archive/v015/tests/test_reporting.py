import copy
import tempfile
import unittest
from pathlib import Path

from ordo.predictive_diagnostics import diagnose
from ordo.reporting import render,write


def report():
    return {'benchmark':'Ordo','dataset_sha256':'bank','scoring_version':'v1','analysis_code_sha256':'code','synthetic':True,
        'philosophical_foundation':{'sha256':'lens','public_statement':'Declared lens'},
        'claim_status':'pilot_only','quality_flags':['expert_review_pending'],
        'predictive_diagnostics':diagnose([{'id':'i','family':'f','cluster':'c','y':1,'predictions':{'chance':.5,'<script>alert(1)</script>':.8}}],bootstrap=0)}


class ReportingTests(unittest.TestCase):
    def test_escape_untrusted_strings_and_preserve_limits(self):
        html=render([report()],['<img src=x onerror=alert(1)>'])
        self.assertNotIn('<script>',html);self.assertNotIn('<img',html)
        self.assertIn('&lt;script&gt;',html);self.assertIn('Synthetic engineering fixture',html)
        self.assertIn('expert_review_pending',html);self.assertIn('Calibration gap',html)

    def test_incompatible_or_unverifiable_reports_not_compared(self):
        a=report();b=copy.deepcopy(a);b['dataset_sha256']='different'
        with self.assertRaises(ValueError): render([a,b],['a','b'])
        b=copy.deepcopy(a);del b['philosophical_foundation']['sha256']
        with self.assertRaises(ValueError): render([a,b],['a','b'])
        self.assertIn('Compatible data',render([a,a],['a','a']))
        with self.assertRaises(ValueError): render([{'benchmark':'other'}],['x'])

    def test_source_not_overwritten_and_nested_output_created(self):
        import json
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'report.json';source.write_text(json.dumps(report()))
            before=source.read_bytes()
            with self.assertRaises(ValueError):write([source],source)
            self.assertEqual(source.read_bytes(),before)
            output=Path(directory)/'nested'/'report.html'
            write([source],output);self.assertTrue(output.exists())
