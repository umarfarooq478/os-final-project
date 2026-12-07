"""Task B1: Contract and stricter_than(). Acceptance check from ../../plan.md."""
import unittest

from a20.contract import (Contract, UndefinedSatisfaction, harder_formula, min_met_in_window,
                          satisfies, stricter_than, stricter_than_bruteforce,
                          stricter_than_bruteforce_full, window_miss_counts)
from tests import reference_person1 as ref


class ContractBasics(unittest.TestCase):
    def test_validation(self):
        for a, k in [(-1, 4), (4, 4), (5, 4), (0, 0)]:
            with self.assertRaises(ValueError):
                Contract(a, k)
        self.assertEqual(Contract(1, 4).n, 3)

    def test_satisfies(self):
        # the explainer's picture: MXMMXMMM satisfies (2,4); and does not satisfy (1,4)
        self.assertTrue(satisfies("MXMMXMMM", Contract(2, 4)))
        self.assertFalse(satisfies("MXMMXMMM", Contract(1, 4)))
        self.assertEqual(window_miss_counts("MXMMXMMM", 4), [1, 2, 1, 1, 1])

    def test_short_sequence_is_undefined(self):
        with self.assertRaises(UndefinedSatisfaction):
            satisfies("MXX", Contract(1, 4))
        self.assertTrue(satisfies("MXXM", Contract(2, 4)))

    def test_bad_outcome_characters(self):
        with self.assertRaises(ValueError):
            satisfies("MXA", Contract(1, 3))


class StricterVectors(unittest.TestCase):
    """Plan section 2, 'Stricter test vectors'."""
    def test_vectors(self):
        c = Contract
        cases = [
            (c(1, 4), c(2, 4), True),
            (c(1, 4), c(2, 8), True),
            (c(2, 4), c(1, 4), False),
            (c(2, 8), c(1, 4), False),
            (c(1, 3), c(2, 7), False),   # incomparable, direction 1
            (c(2, 7), c(1, 3), False),   # incomparable, direction 2
            (c(1, 4), c(1, 4), True),    # reflexive
            (c(0, 5), c(3, 5), True),
        ]
        for new, old, expected in cases:
            with self.subTest(new=str(new), old=str(old)):
                self.assertEqual(stricter_than(new, old), expected)
                self.assertEqual(stricter_than_bruteforce(new, old), expected)

    def test_reflexive_for_all_contracts(self):
        for k in range(1, 11):
            for a in range(k):
                self.assertTrue(stricter_than(Contract(a, k), Contract(a, k)))


class FormulaChecks(unittest.TestCase):
    def test_formula_vs_min_met_in_window_and_reference(self):
        """(a) formula vs min_met_in_window over m<=8, q<=14; expect 5,236 cases, 0 mismatches.
        Also our min_met_in_window must equal Fakhiha's min_ones on every (n, m, q)."""
        cases = mismatches = ref_mismatches = 0
        for m in range(1, 9):
            for n in range(0, m + 1):
                for q in range(1, 15):
                    mo = min_met_in_window(n, m, q)
                    if mo != ref.min_ones(n, m, q):
                        ref_mismatches += 1
                    for p in range(0, q + 1):
                        cases += 1
                        if (p <= mo) != harder_formula(n, m, p, q):
                            mismatches += 1
                        if harder_formula(n, m, p, q) != ref.formula(n, m, p, q):
                            mismatches += 1
        print(f"\n[B1 check a] formula vs min_met_in_window: cases={cases} mismatches={mismatches}; "
              f"min_met_in_window vs Fakhiha's min_ones mismatches={ref_mismatches}")
        self.assertEqual(cases, 5236)
        self.assertEqual(mismatches, 0)
        self.assertEqual(ref_mismatches, 0)

    def test_formula_vs_word_bruteforce(self):
        """(b) formula vs our own brute force, new.k <= 6, old.k <= 10: expect 0 mismatches."""
        cases = mismatches = 0
        for kn in range(1, 7):
            for an in range(kn):
                for ko in range(1, 11):
                    for ao in range(ko):
                        new, old = Contract(an, kn), Contract(ao, ko)
                        cases += 1
                        if stricter_than(new, old) != stricter_than_bruteforce(new, old):
                            mismatches += 1
        print(f"\n[B1 check b] formula vs word brute force: cases={cases} mismatches={mismatches}")
        self.assertEqual(mismatches, 0)

    def test_reduction_vs_full_enumeration(self):
        """(c) tests the reduction used by stricter_than_bruteforce against enumeration of ALL
        sequences of length L = old.k + 2*new.k, for contracts with k <= 4 (finite-length evidence)."""
        cases = mismatches = 0
        for kn in range(1, 5):
            for an in range(kn):
                for ko in range(1, 5):
                    for ao in range(ko):
                        new, old = Contract(an, kn), Contract(ao, ko)
                        L = ko + 2 * kn
                        cases += 1
                        if stricter_than_bruteforce(new, old) != stricter_than_bruteforce_full(new, old, L):
                            mismatches += 1
                        if stricter_than(new, old) != stricter_than_bruteforce_full(new, old, L):
                            mismatches += 1
        print(f"\n[B1 check c] reduction vs full enumeration: cases={cases} mismatches={mismatches}")
        self.assertEqual(mismatches, 0)


if __name__ == "__main__":
    unittest.main()
