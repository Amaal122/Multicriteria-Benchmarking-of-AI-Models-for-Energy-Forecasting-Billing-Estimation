import unittest
from decimal import Decimal

from tarification_steg import calculate_published_bill, expected_period_counts, time_period


class PublishedTariffTests(unittest.TestCase):
    def test_three_period_schedule_observes_winter_and_summer_boundaries(self):
        self.assertEqual(time_period("2025-01-15T06:29:00"), "nuit")
        self.assertEqual(time_period("2025-01-15T06:30:00"), "jour")
        self.assertEqual(time_period("2025-01-15T17:30:00"), "pointe_soir")
        self.assertEqual(time_period("2025-01-15T21:30:00"), "nuit")
        self.assertEqual(time_period("2025-07-15T19:00:00"), "pointe_soir")
        self.assertEqual(time_period("2025-07-15T23:00:00"), "nuit")

    def test_monthly_period_counts_cover_every_quarter_hour(self):
        counts = expected_period_counts(2025, 2)

        self.assertEqual(sum(counts.values()), 28 * 96)
        self.assertEqual(set(counts), {"jour", "pointe_soir", "nuit"})

    def test_published_uniform_and_time_of_use_bill_components(self):
        uniform = calculate_published_bill({"total": 100}, "uniforme")
        hourly = calculate_published_bill(
            {"jour": 10, "pointe_soir": 10, "nuit": 10}, "postes_horaires"
        )

        self.assertEqual(uniform["energy_charge_tnd"], Decimal("29.100"))
        self.assertEqual(uniform["power_charge_tnd"], Decimal("3000.000"))
        self.assertEqual(uniform["total_tnd"], Decimal("3605.129"))
        self.assertEqual(hourly["energy_charge_tnd"], Decimal("8.890"))
        self.assertEqual(hourly["period_charges_tnd"]["pointe_soir"], Decimal("3.770"))
        self.assertEqual(hourly["total_tnd"], Decimal("7864.729"))

    def test_invalid_tariff_and_negative_energy_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_published_bill({"jour": 1}, "unknown")
        with self.assertRaises(ValueError):
            calculate_published_bill({"jour": -1}, "postes_horaires")


if __name__ == "__main__":
    unittest.main()
