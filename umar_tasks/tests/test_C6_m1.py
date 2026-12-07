import unittest
from a20 import m1


class C6(unittest.TestCase):
    def test_exact_numbers(self):
        txt = m1.main()
        self.assertIn("  0 | s+0                      | 2 ", txt)
        d0 = m1.table("MXX", 1, 4)
        self.assertEqual([l.split("|")[-1].strip() for l in d0[2:5]], ["-1", "-1", "+0"])
        d2 = m1.table("MXXMM", 1, 4)
        self.assertEqual([l.split("|")[-1].strip() for l in d2[2:5]], ["+0", "+1", "+1"])
        self.assertEqual([l.split("|")[2].strip() for l in d0[2:5]], ["2", "2", "1"])
        self.assertEqual([l.split("|")[2].strip() for l in d2[2:5]], ["1", "0", "0"])
        self.assertIn("d_opt = 2, d_rob = 3", txt)
        self.assertIn("wait_k               4", txt)
        self.assertIn("reset_history        0           2", txt)


if __name__ == "__main__":
    unittest.main()
