import unittest
from a20 import lemma_checks as L


class Lemmas(unittest.TestCase):
    def test_lemma3(self):
        n, u1, bad, worst = L.lemma3(150)
        self.assertEqual(bad, 0)

    def test_lemma2(self):
        tested, bad = L.lemma2(150)
        self.assertGreater(tested, 50)
        self.assertEqual(bad, 0)

    def test_lemma4(self):
        n, bt, bs, wt, ws = L.lemma4(200)
        self.assertEqual((bt, bs), (0, 0))


if __name__ == "__main__":
    unittest.main()
