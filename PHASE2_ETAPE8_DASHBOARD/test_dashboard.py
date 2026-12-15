import unittest
from datetime import datetime

import dashboard


class HistoryDashboardTests(unittest.TestCase):
    def setUp(self):
        dashboard.HISTORY_CACHE = [
            (datetime(2026, 3, 1, 0, 0), 1.0, 4.0, 5.0),
            (datetime(2026, 3, 1, 0, 15), None, None, 610.0),
            (datetime(2026, 3, 1, 0, 30), 2.0, 8.0, 620.0),
            (datetime(2026, 3, 1, 0, 45), 1.5, 10.0, 15.0),
            (datetime(2026, 3, 2, 0, 0), 3.0, 12.0, 12.0),
        ]

    def tearDown(self):
        dashboard.HISTORY_CACHE = None

    def test_daily_history_aggregates_measurements_and_missing_data(self):
        result = dashboard.history("2026-03-01", "2026-03-02", "day", "energy")

        self.assertEqual(result["labels"], ["2026-03-01", "2026-03-02"])
        self.assertEqual(result["values"], [4.5, 3.0])
        self.assertEqual(result["summary"]["count"], 5)
        self.assertEqual(result["summary"]["energy_kwh"], 7.5)
        self.assertEqual(result["summary"]["average_power_kw"], 8.5)
        self.assertEqual(result["summary"]["peak_kw"], 620.0)
        self.assertEqual(result["summary"]["missing_pct"], 20.0)
        self.assertEqual(result["summary"]["max_ramp_kw_per_15min"], 2.0)
        self.assertEqual(result["summary"]["active_episodes"], 3)
        self.assertEqual(result["summary"]["longest_active_minutes"], 30)

    def test_alerts_group_consecutive_power_exceedances_and_manual_pf(self):
        result = dashboard.alerts("2026-03-01", "2026-03-02", "600", "0.90", "0.85")

        self.assertEqual(result["power_event_count"], 1)
        self.assertEqual(result["power_events"][0]["intervals"], 2)
        self.assertEqual(result["power_events"][0]["peak_kw"], 620.0)
        self.assertTrue(result["manual_power_factor_alert"])
        self.assertFalse(result["power_factor_history_available"])

    def test_invalid_date_range_and_threshold_are_rejected(self):
        with self.assertRaises(ValueError):
            dashboard.history("2026-03-02", "2026-03-01")
        with self.assertRaises(ValueError):
            dashboard.alerts(power_threshold="0")


if __name__ == "__main__":
    unittest.main()
