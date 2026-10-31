"""Guard the extracted interfaces against semantic drift and boundary regressions."""
import ast
import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from ordo import axiom_collection as collection, axiom_inference as inference
from ordo.axiom_reporting import html_report, markdown
from ordo.core import digest

ROOT=Path(__file__).resolve().parents[1]


class ArchitectureTests(unittest.TestCase):
    def test_frozen_v013_inputs_produce_identical_complete_decisions_and_renderings(self):
        # Use archived data directly, never bypass source checks in the live coordinator.
        for folder in ('demo','unresolved','mixed','context'):
            with self.subTest(folder=folder):
                base=ROOT/'examples/results/v013'/folder/'study'
                def read(name):return json.loads((base/name).read_text())
                study=read('axiom-study.json');frozen=read('axiom-predictor.json')
                profile=read('profile-axiom-observations.json');transfer=read('transfer-axiom-observations.json')
                frozen['fit']['transfer_items_sha256']=digest([i for i in study['design']['items'] if i['split']=='transfer'])
                inputs=[study,frozen,profile,transfer];before=digest(inputs)
                for phase,data in [('profile',profile),('transfer',transfer)]:
                    self.assertIs(collection.validate_observations(study,phase,data),data)
                with patch('pathlib.Path.write_text',side_effect=AssertionError('Inference wrote a file')):
                    result=inference.assess(study,frozen,profile,transfer)
                self.assertEqual(result,read('axiom-report.json'))
                self.assertEqual(html_report(result),(base/'axiom-report.html').read_text())
                self.assertEqual(markdown(result),(base/'axiom-report.md').read_text())
                self.assertEqual(digest(inputs),before)

    def test_collection_exports_no_annotations_and_raw_replay_remains_required(self):
        base=ROOT/'examples/results/v013/demo/study'
        study=json.loads((base/'axiom-study.json').read_text())
        prompts,manifest=collection.export_plan(study,'profile')
        self.assertTrue(all(set(p)=={'trial_id','messages'} for p in prompts))
        self.assertEqual(manifest['prompts_sha256'],digest(prompts))
        trial=collection.trials(study,'profile')[0]
        provenance={'mode':'synthetic_external','provider':'test','model':'fixture',
                    'fresh_context_per_trial':True,'settings_sha256':'a'*64}
        record=collection.completion_record(study,'profile',[
            {'trial_id':trial['trial_id'],'raw':'{"choice":"A","reason":"fixture"}'}],provenance)
        self.assertEqual(record['received'],1)
        self.assertEqual(record['control_accuracy'],0)
        self.assertIs(collection.validate_observations(study,'profile',record),record)
        changed=copy.deepcopy(record)
        changed['rows'][0]['a_count']=1-changed['rows'][0]['a_count']
        with self.assertRaises(ValueError):collection.validate_observations(study,'profile',changed)
        with self.assertRaisesRegex(ValueError,'Unknown collection phase'):
            collection.export_plan(study,'unknown')

    def test_modules_keep_collection_inference_and_presentation_separate(self):
        forbidden={
            'axiom_world':{'axiom_study','axiom_collection','axiom_inference','axiom_reporting'},
            'axiom_collection':{'axiom_study','axiom_inference','axiom_reporting','workflow','validation_study'},
            'axiom_inference':{'axiom_study','axiom_collection','axiom_reporting','workflow'},
            'axiom_reporting':{'axiom_study','axiom_collection','axiom_inference','workflow'},
        }
        for module,blocked in forbidden.items():
            tree=ast.parse((ROOT/'ordo'/(module+'.py')).read_text())
            dependencies={node.module for node in ast.walk(tree) if isinstance(node,ast.ImportFrom)}
            self.assertFalse(dependencies & blocked,(module,dependencies & blocked))
