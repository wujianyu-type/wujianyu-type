import unittest
from datetime import date, timedelta

from activity import calendar_svg


class CalendarIntegrityTests(unittest.TestCase):
    def setUp(self):
        start = date(2026, 1, 4)  # Sunday
        weeks = [
            {"contributionDays": [
                {"date": (start + timedelta(weeks=w, days=d)).isoformat(),
                 "weekday": d, "contributionCount": 0, "contributionLevel": "NONE"}
                for d in range(7)
            ]}
            for w in range(53)
        ]
        weeks[-1]["contributionDays"] = weeks[-1]["contributionDays"][:3]
        self.calendar = {"weeks": weeks, "totalContributions": 0}

    def test_partial_final_week_is_valid(self):
        self.assertIn("<svg", calendar_svg(self.calendar, False))

    def test_missing_zero_day(self):
        self.calendar["weeks"][10]["contributionDays"].pop(3)
        with self.assertRaises(ValueError):
            calendar_svg(self.calendar, False)

    def test_missing_zero_week(self):
        self.calendar["weeks"].pop(10)
        with self.assertRaises(ValueError):
            calendar_svg(self.calendar, True)
