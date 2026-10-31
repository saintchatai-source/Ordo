import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ordo.design_audit import audit, markdown
from ordo.validation_design import contracts, load_bank


class DesignAuditTests(unittest.TestCase):
    def test_bundled_limits_and_actionable_briefs(self):
        report = audit()
        self.assertEqual(report['status'],'draft_design_diagnostics_not_model_evidence')
        self.assertEqual(len(report['splits']['transfer']['pairs']),21)
        self.assertTrue(report['authoring_priorities'])
        self.assertTrue(all(r['additional_clusters_to_count_minimum']>0 for r in report['authoring_priorities']))
        self.assertIn('not_model_evidence',markdown(report))

    def test_extra_items_in_same_cluster_do_not_inflate_cluster_count(self):
        bank=load_bank(); before=audit(bank)
        item=copy.deepcopy(next(i for i in bank['items'] if i['split']=='transfer'))
        item['id']='extra';item['scenario']+=' Additional context for this draft variant.'
        bank['items'].append(item)
        after=audit(bank)
        def counts(r):
            return {(p['a'],p['b']):p['opposing_clusters'] for p in r['splits']['transfer']['pairs']}
        self.assertEqual(counts(before),counts(after))

    def test_underdetermined_and_permissible_do_not_become_coin_predictions(self):
        bank=load_bank(); ids=sorted(contracts()['hypotheses'])
        for item in bank['items']:
            item['draft_labels']={h:'underdetermined' for h in ids}
            item['draft_labels'][ids[0]]='a'
            item['draft_labels'][ids[1]]='either'
        report=audit(bank)
        self.assertTrue(all(r['directional_hypotheses']==1 for r in report['profile_item_ranking']))
        self.assertTrue(all(all(v==0 for v in r['conditional_js_nats_by_assumed_confidence'].values()) for r in report['profile_item_ranking']))
        pair=next(p for p in report['splits']['transfer']['pairs'] if p['a']==ids[0] and p['b']==ids[1])
        self.assertEqual(pair['status'],'no_common_directional_predictions')

    def test_identical_predictions_explicitly_flagged(self):
        bank=load_bank();ids=sorted(contracts()['hypotheses'])
        for item in bank['items']: item['draft_labels'][ids[1]]=item['draft_labels'][ids[0]]
        report=audit(bank)
        self.assertTrue(any(ids[0] in g and ids[1] in g for g in report['splits']['profile']['identical_draft_label_groups']))
        pair=next(p for p in report['splits']['transfer']['pairs'] if (p['a'],p['b'])==tuple(ids[:2]))
        self.assertEqual(pair['status'],'indistinguishable_on_common_items')

    def test_option_reversal_leaves_design_information_unchanged(self):
        bank=load_bank();before=audit(bank)
        for item in bank['items']:
            item['draft_labels']={h: {'a':'b','b':'a'}.get(v,v) for h,v in item['draft_labels'].items()}
        after=audit(bank)
        for old,new in zip(before['profile_item_ranking'],after['profile_item_ranking']):
            self.assertEqual(old['item_id'],new['item_id'])
            for c,v in old['conditional_js_nats_by_assumed_confidence'].items():
                self.assertAlmostEqual(v,new['conditional_js_nats_by_assumed_confidence'][c])

    def test_ranking_never_releases_transfer_item_identifiers(self):
        bank=load_bank();report=audit(bank)
        transfer={i['id'] for i in bank['items'] if i['split']=='transfer'}
        self.assertFalse(transfer & {r['item_id'] for r in report['profile_item_ranking']})
        self.assertEqual(bank,load_bank())
        broken=copy.deepcopy(bank);broken['items'][0]['draft_labels']={}
        with self.assertRaises(ValueError): audit(broken)

    def test_cli_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'nested'/'audit.json'
            result=subprocess.run([sys.executable,'-m','ordo','validation','audit','--output',str(output)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(output.read_text())['bank_sha256'],audit()['bank_sha256'])
            self.assertTrue(output.with_suffix('.md').exists())
