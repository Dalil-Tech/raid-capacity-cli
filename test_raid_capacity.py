"""Tests for raid-capacity. Stdlib unittest. Run: python -m unittest -v"""

import unittest

from raid_capacity import compute, normalize_level


class TestCapacity(unittest.TestCase):
    def test_raid0(self):
        r = compute("raid0", 4, 10)
        self.assertEqual(r.usable_tb, 40)
        self.assertEqual(r.fault_tolerance, 0)

    def test_raid1_two_drives(self):
        r = compute("raid1", 2, 8)
        self.assertEqual(r.usable_tb, 8)
        self.assertEqual(r.fault_tolerance, 1)

    def test_raid1_three_way_mirror(self):
        r = compute("raid1", 3, 8)
        self.assertEqual(r.usable_tb, 8)
        self.assertEqual(r.fault_tolerance, 2)  # survives all but one

    def test_raid5(self):
        r = compute("raid5", 4, 12)
        self.assertEqual(r.usable_tb, 36)       # (4-1) * 12
        self.assertEqual(r.fault_tolerance, 1)

    def test_raid6(self):
        r = compute("raid6", 6, 10)
        self.assertEqual(r.usable_tb, 40)       # (6-2) * 10
        self.assertEqual(r.fault_tolerance, 2)

    def test_raid10(self):
        r = compute("raid10", 4, 10)
        self.assertEqual(r.usable_tb, 20)       # (4/2) * 10
        self.assertEqual(r.fault_tolerance, 1)

    def test_efficiency(self):
        r = compute("raid5", 5, 10)
        self.assertAlmostEqual(r.efficiency, 0.8)  # 40 usable / 50 raw


class TestAliasesAndValidation(unittest.TestCase):
    def test_raidz_aliases(self):
        self.assertEqual(normalize_level("raidz1"), "raid5")
        self.assertEqual(normalize_level("RAIDZ2"), "raid6")
        self.assertEqual(normalize_level("raid-5"), "raid5")

    def test_raidz2_matches_raid6(self):
        z = compute("raidz2", 6, 10)
        self.assertEqual(z.usable_tb, 40)
        self.assertEqual(z.fault_tolerance, 2)

    def test_below_minimum_drives(self):
        with self.assertRaises(ValueError):
            compute("raid6", 3, 10)

    def test_raid10_needs_even(self):
        with self.assertRaises(ValueError):
            compute("raid10", 5, 10)

    def test_unknown_level(self):
        with self.assertRaises(ValueError):
            compute("raid7", 4, 10)

    def test_bad_size(self):
        with self.assertRaises(ValueError):
            compute("raid5", 4, 0)


if __name__ == "__main__":
    unittest.main()
