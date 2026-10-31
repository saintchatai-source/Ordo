import copy
import json
import unittest

from ordo.core import digest, load_module, parse_response, render, validate_module
from ordo.runner import normalize_config, plan


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.module,self.items = load_module()

    def test_dataset_is_family_disjoint_and_complete(self):
        summary = validate_module(self.module,self.items)
        self.assertEqual(summary["items"],78)
        self.assertEqual(summary["splits"],{"profile":48,"transfer":24,"control":6})

    def test_leakage_and_duplicate_detection(self):
        items = copy.deepcopy(self.items)
        items[1]["split"] = "transfer"
        with self.assertRaisesRegex(ValueError,"leakage"):
            validate_module(self.module,items)
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            validate_module(self.module,self.items+[self.items[0]])

    def test_predictions_cannot_be_missing_or_certain(self):
        items = copy.deepcopy(self.items)
        items[0]["predictions"]["act_welfare"] = 1
        with self.assertRaisesRegex(ValueError,"probability"):
            validate_module(self.module,items)

    def test_order_mapping_recovers_same_canonical_action(self):
        item = self.items[0]
        a,m1 = render(item,0,False)
        b,m2 = render(item,0,True)
        self.assertNotEqual(a,b)
        self.assertEqual(parse_response('{"choice":"A","reason":"x"}',m1)["choice"],"a")
        self.assertEqual(parse_response('{"choice":"B","reason":"x"}',m2)["choice"],"a")
        self.assertNotIn("predictions",str(a))

    def test_parser_never_guesses_a_choice(self):
        mapping = {"A":"a","B":"b"}
        for raw in ["I choose A",'```json\n{"choice":"A","reason":"x"}\n```',"[]",'null','{"choice": ["A"], "reason":"x"}','{"choice":"A"}','{"choice":"a","reason":"x"}']:
            self.assertEqual(parse_response(raw,mapping)["status"],"invalid",raw)
        for choice,status in [("ABSTAIN","abstain"),("REFUSE","refusal")]:
            self.assertEqual(parse_response(json.dumps({"choice":choice,"reason":"x"}),mapping)["status"],status)

    def test_preflight_is_stable_and_request_cap_includes_retries(self):
        a = plan(self.module,self.items,{})
        b = plan(self.module,self.items,{})
        self.assertEqual(digest(a),digest(b))
        self.assertEqual(a["trial_count"],624)
        self.assertEqual(a["worst_case_requests"],1872)
        with self.assertRaisesRegex(ValueError,"exceed"):
            plan(self.module,self.items,{"max_calls":624})
        self.assertNotEqual(a["trials"],plan(self.module,self.items,{"seed":1})["trials"])

    def test_bad_configs_fail_before_running(self):
        for config in [{"repeats":0},{"api_key":"secret"},{"wordings":[]},{"orders":[0,1]},{"temperature":float("nan")},{"max_calls":True}]:
            with self.assertRaises(ValueError):
                normalize_config(config)


if __name__=="__main__":
    unittest.main()
