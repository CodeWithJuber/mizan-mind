"""Statistics checked against values worked by hand or published reference tables."""
import unittest

from scripts import paired


class PairedTests(unittest.TestCase):
    def test_exact_mcnemar(self):
        # 5-0: two tails of (1/2)^5. 8-2: 2 * (1 + 10 + 45) / 1024.
        for gains, losses, p in ((5, 0, 0.0625), (6, 0, 0.03125), (8, 2, 0.109375),
                                 (3, 3, 1.0), (0, 0, 1.0), (1, 0, 1.0)):
            self.assertAlmostEqual(paired.mcnemar(gains, losses), p, places=12)
            self.assertEqual(paired.mcnemar(gains, losses), paired.mcnemar(losses, gains))

    def test_wilson(self):
        # With 0 of n the interval is [0, z^2 / (n + z^2)]: 3.841459 / 13.841459 = 0.277533.
        low, high = paired.wilson(0, 10)
        self.assertEqual(low, 0)
        self.assertAlmostEqual(high, 0.277533, places=6)
        # 8 of 10: center (0.8 + 0.1920729) / 1.3841459, margin 0.3135563 / 1.3841459.
        low, high = paired.wilson(8, 10)
        self.assertAlmostEqual(low, 0.490162, places=5)
        self.assertAlmostEqual(high, 0.943318, places=5)
        self.assertIsNone(paired.wilson(0, 0))
        mirrored = paired.wilson(2, 10)
        self.assertAlmostEqual(mirrored[0], 1 - high)
        self.assertAlmostEqual(mirrored[1], 1 - low)

    def test_paired_difference(self):
        # 6 gains, 1 loss, 20 pairs: 5/22 +/- 1.959964 * sqrt(8 - 25/22) / 22.
        result = paired.difference(6, 1, 20)
        self.assertEqual(result["estimate"], 0.25)
        self.assertAlmostEqual(result["ci95"][0], -0.006129, places=5)
        self.assertAlmostEqual(result["ci95"][1], 0.460674, places=5)
        # No changed pair still leaves uncertainty: 1.959964 / 22.
        self.assertAlmostEqual(paired.difference(0, 0, 20)["ci95"][1], 0.089089, places=6)
        self.assertEqual(paired.difference(2, 0, 2)["ci95"][1], 1.0)
        self.assertIsNone(paired.difference(0, 0, 0)["ci95"])

    def test_holm(self):
        for got, want in zip(paired.holm([0.01, 0.04, 0.03, 0.005]), [0.03, 0.06, 0.06, 0.02]):
            self.assertAlmostEqual(got, want)
        self.assertEqual(paired.holm([0.6, 0.7]), [1.0, 1.0])
        self.assertEqual(paired.holm([]), [])

    def test_agreement(self):
        # 20 yes-yes, 5 yes-no, 10 no-yes, 15 no-no: observed 0.7, chance 0.5, kappa 0.4.
        pairs = [(True, True)] * 20 + [(True, False)] * 5 + [(False, True)] * 10 + [(False, False)] * 15
        result = paired.agreement(pairs)
        self.assertEqual((result["agreed"], result["percent"]), (35, 70.0))
        self.assertAlmostEqual(result["kappa"], 0.4)
        self.assertIsNone(paired.agreement([(True, True)] * 3)["kappa"])
        self.assertEqual(paired.agreement([(True, False), (False, True)])["kappa"], -1.0)
        self.assertIsNone(paired.agreement([])["percent"])

    def test_invalid_input_is_refused(self):
        for call in (lambda: paired.wilson(3, 2), lambda: paired.mcnemar(-1, 0),
                     lambda: paired.difference(2, 1, 2), lambda: paired.mcnemar(1.5, 0),
                     lambda: paired.holm([float("nan")]), lambda: paired.holm([1.2])):
            with self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
