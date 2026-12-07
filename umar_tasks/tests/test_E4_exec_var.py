import unittest
from a20.exec_var import run


class E4a(unittest.TestCase):
    def test_plain_fp_never_worse(self):
        import json, os, tempfile
        cfg = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "configs", "exec_var.json")))
        cfg.update(seed_count=1500, name="exec_var_test")
        d = tempfile.mkdtemp()
        rows, an = run(cfg, d)
        self.assertGreater(len(rows), 20)
        for r in rows:
            self.assertEqual(r["plain_future_worse"], 0)
            self.assertEqual(r["plain_future_finish_later"], 0)
            self.assertEqual(r["plain_full_worse"], 0)
            self.assertEqual(r["plain_full_finish_later"], 0)
        print(f"\n[E4a test] {len(rows)} scenarios: plain FP never worse and never later; mechanism anomalies {len(an)}")


if __name__ == "__main__":
    unittest.main()
