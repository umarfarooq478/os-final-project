import csv
import hashlib
import json
import os
import shutil
import tempfile
import unittest
from a20.experiments import COLUMNS, run_experiment

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class E1(unittest.TestCase):
    def test_smoke_identical_and_columns(self):
        cfg = json.load(open(os.path.join(HERE, "configs", "smoke.json")))
        d1, d2 = tempfile.mkdtemp(), tempfile.mkdtemp()
        try:
            p1, p2 = run_experiment(cfg, d1), run_experiment(cfg, d2)
            b1, b2 = open(p1, "rb").read(), open(p2, "rb").read()
            self.assertEqual(hashlib.sha256(b1).hexdigest(), hashlib.sha256(b2).hexdigest())
            self.assertTrue(os.path.exists(os.path.join(d1, "smoke.config.json")))
            self.assertEqual(json.load(open(os.path.join(d1, "smoke.config.json"))), cfg)
            rows = list(csv.DictReader(open(p1)))
            for need in ["scenario_id", "policy", "delay_d", "wait_for_idle", "hidden_violations",
                         "skipped_reason", "mode", "opt_assumption_held"]:
                self.assertIn(need, rows[0].keys())
            self.assertEqual(list(rows[0].keys()), COLUMNS)
            pols = {r["policy"] for r in rows}
            self.assertTrue({"reset_history", "wait_k", "formula_opt", "formula_rob", "oracle", "mechanism"} <= pols)
            kept = len({r["seed"] for r in rows if r["policy"] != "-"})
            print(f"\n[E1 smoke] rows {len(rows)}, scenarios kept {kept} of {cfg['seed_count']}, sha256 {hashlib.sha256(b1).hexdigest()[:12]} (identical on rerun)")
            self.assertGreater(kept, 0)
        finally:
            shutil.rmtree(d1), shutil.rmtree(d2)


if __name__ == "__main__":
    unittest.main()
