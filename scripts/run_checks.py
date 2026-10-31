"""Run the real regression suite and record source-bound counts and omissions."""
import argparse
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from ordo.core import digest
from ordo.storage import analysis_digest,atomic_json


class ReceiptResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.passed_ids=[]
    def addSuccess(self,test):
        self.passed_ids.append(test.id());super().addSuccess(test)


def test_digest():
    return digest({str(p.relative_to(ROOT)):p.read_text() for p in sorted((ROOT/'tests').glob('test_*.py'))})


def run(output):
    source=analysis_digest();tests_sha=test_digest()
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    result=unittest.TextTestRunner(verbosity=1,resultclass=ReceiptResult).run(suite)
    unchanged=source==analysis_digest() and tests_sha==test_digest()
    receipt={'analysis_sha256':source,'test_files_sha256':tests_sha,'source_and_tests_unchanged':unchanged,
             'tests_run':result.testsRun,'tests_passed':len(result.passed_ids),'passed_case_ids_sha256':digest(result.passed_ids),
             'tests_failed':len(result.failures),'tests_errors':len(result.errors),'tests_skipped':len(result.skipped),
             'tests_expected_failures':len(result.expectedFailures),'tests_unexpected_successes':len(result.unexpectedSuccesses),
             'skipped':[{'id':test.id(),'reason':reason} for test,reason in result.skipped],
             'failed_ids':[t.id() for t,_ in result.failures+result.errors],
             'status':'failed' if not result.wasSuccessful() or not unchanged else 'passed_with_omissions' if result.skipped or result.expectedFailures else 'passed',
             'network_model_calls':0}
    atomic_json(output,receipt)
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True)
    args=parser.parse_args();value=run(args.output)
    print('\nTest receipt:',args.output)
    if value['status']=='failed':sys.exit(1)
