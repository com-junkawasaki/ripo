"""One test per checked row of docs/PHYSICS.md: test_<row>_..."""
import unittest
from math import isclose, log

from physics_models import (K_B, chain, entropy, erase_bound, excess_work, feedback_bound, fisher_length,
                            leak, marginal, mutual, plug_in_bias, shared_drift)


class PhysicsModels(unittest.TestCase):
    def test_L1_the_bound_belongs_to_a_random_bit(self):
        self.assertTrue(isclose(erase_bound(log(2), 300), 2.871e-21, rel_tol=1e-3))
        self.assertEqual(erase_bound(entropy({0: 1.0}), 300), 0.0)
        self.assertLess(erase_bound(entropy({0: .9, 1: .1}), 300), erase_bound(log(2), 300))

    def test_L2_the_feedback_bound_uses_nats(self):
        one_bit = feedback_bound(log(2), 300)
        self.assertTrue(isclose(one_bit, K_B * 300 * log(2)))
        self.assertGreater(feedback_bound(1.0, 300), one_bit)  # reading 1 bit as 1 nat overstates by 44%

    def test_D1_a_reading_of_the_body_has_no_extra_information(self):
        joint = chain(.1, .2)
        self.assertLess(mutual(joint, (0,), (2,)), mutual(joint, (0,), (1,)))

    def test_D2_a_direct_path_to_the_sensor_breaks_the_bound(self):
        joint = leak()
        self.assertAlmostEqual(mutual(joint, (0,), (1,)), 0.0)
        self.assertAlmostEqual(mutual(joint, (0,), (2,)), log(2))

    def test_D3_an_estimate_from_few_samples_is_not_a_lower_bound(self):
        small = [plug_in_bias(50, 5, seed) for seed in range(20)]
        large = [plug_in_bias(20000, 5, seed) for seed in range(5)]
        self.assertGreater(min(small), 0.05)   # true value: 0
        self.assertLess(max(large), 0.002)

    def test_D4_readings_can_agree_without_the_body(self):
        joint = shared_drift()
        self.assertAlmostEqual(mutual(joint, (1,), (2,)), log(2))
        self.assertAlmostEqual(mutual(joint, (0,), (1, 2)), 0.0)

    def test_C1_equal_marginals_do_not_fix_the_correlation(self):
        linked, free = {(0, 0): .5, (1, 1): .5}, {(a, b): .25 for a in (0, 1) for b in (0, 1)}
        for i in (0, 1):
            self.assertEqual(marginal(linked, (i,)), marginal(free, (i,)))
        self.assertAlmostEqual(mutual(linked, (0,), (1,)), log(2))
        self.assertAlmostEqual(mutual(free, (0,), (1,)), 0.0)

    def test_F1_one_fisher_length_two_dissipations(self):
        path = [i / 100 for i in range(101)]
        fast, slow = (excess_work(path, 1.0, tau, 300) for tau in (.001, .01))
        self.assertTrue(isclose(slow / fast, 10))
        # With one relaxation time the bound W >= kT tau L^2 / duration holds.
        bound = K_B * 300 * .001 * fisher_length(path) ** 2 / 1.0
        self.assertGreaterEqual(fast, bound * (1 - 1e-12))
        self.assertLess(fast / bound, 1.01)

    def test_F2_slower_driving_costs_less_on_the_same_path(self):
        path = [i / 100 for i in range(101)]
        self.assertTrue(isclose(excess_work(path, 1.0, .001, 300) / excess_work(path, 10.0, .001, 300), 10))


if __name__ == '__main__':
    unittest.main()
