from __future__ import annotations

import unittest

from smart_display.calendar_layout import (
    GERMAN_WEEKDAYS_LONG,
    apply_day_labels,
    compute_day_label,
)
from smart_display.models import CalendarDaySection, CalendarEventItem


def _section(section_date: str, *titles: str) -> CalendarDaySection:
    items = [
        CalendarEventItem(
            title=title,
            starts_at=f"{section_date}T09:00:00+02:00",
            ends_at=f"{section_date}T10:00:00+02:00",
            time_label="09:00–10:00",
        )
        for title in titles
    ]
    return CalendarDaySection(day_key="generic", section_date=section_date, items=items)


class ComputeDayLabelTest(unittest.TestCase):
    def test_today(self) -> None:
        # 2026-04-08 is a Wednesday
        self.assertEqual(
            compute_day_label("2026-04-08", "2026-04-08"), "Heute · Mittwoch"
        )

    def test_tomorrow(self) -> None:
        # 2026-04-09 is a Thursday
        self.assertEqual(
            compute_day_label("2026-04-09", "2026-04-08"), "Morgen · Donnerstag"
        )

    def test_day_after_tomorrow(self) -> None:
        # 2026-04-10 is a Friday
        self.assertEqual(
            compute_day_label("2026-04-10", "2026-04-08"), "Übermorgen · Freitag"
        )

    def test_further_future_uses_weekday_and_date(self) -> None:
        # 2026-04-13 is a Monday. #42: seven days of agenda — the date makes
        # the weekday unambiguous.
        self.assertEqual(compute_day_label("2026-04-13", "2026-04-08"), "Montag · 13. Apr.")
        self.assertEqual(compute_day_label("2026-12-11", "2026-12-08"), "Freitag · 11. Dez.")
        self.assertEqual(compute_day_label("2027-01-04", "2026-12-30"), "Montag · 4. Jän.")

    def test_past_date_uses_weekday_for_stale_offline_state(self) -> None:
        # 2026-04-07 is a Tuesday — stale data kept after a power-cycle should
        # not suddenly become "Heute" because the client clock moved on.
        self.assertEqual(compute_day_label("2026-04-07", "2026-04-08"), "Dienstag · 7. Apr.")

    def test_invalid_iso_returns_empty_string(self) -> None:
        self.assertEqual(compute_day_label("nonsense", "2026-04-08"), "")
        self.assertEqual(compute_day_label("2026-04-08", ""), "")

    def test_weekday_list_is_complete(self) -> None:
        self.assertEqual(len(GERMAN_WEEKDAYS_LONG), 7)
        self.assertEqual(GERMAN_WEEKDAYS_LONG[0], "Montag")
        self.assertEqual(GERMAN_WEEKDAYS_LONG[6], "Sonntag")


class ApplyDayLabelsAcrossMidnightTest(unittest.TestCase):
    def test_labels_shift_when_today_rolls_over(self) -> None:
        # Backend-emitted sections for the next three days, stable ISO dates.
        sections = [
            _section("2026-04-08", "Standup"),
            _section("2026-04-09", "Abgabe"),
            _section("2026-04-10", "Lieferung"),
        ]

        before = [label for _section_ignored, label in apply_day_labels(sections, "2026-04-08")]
        self.assertEqual(
            before,
            ["Heute · Mittwoch", "Morgen · Donnerstag", "Übermorgen · Freitag"],
        )

        # Simulate the client waking past midnight without a fresh /api/state poll.
        after = [label for _section_ignored, label in apply_day_labels(sections, "2026-04-09")]
        self.assertEqual(
            after,
            ["Mittwoch · 8. Apr.", "Heute · Donnerstag", "Morgen · Freitag"],
        )

    def test_offline_stale_events_keep_weekday_label(self) -> None:
        # App has been offline for two days; the cached sections are stale but
        # should still render with weekday names rather than ever being
        # mislabeled as "Heute".
        sections = [
            _section("2026-04-08", "Staler Eintrag"),
        ]
        labels = [label for _section_ignored, label in apply_day_labels(sections, "2026-04-10")]
        self.assertEqual(labels, ["Mittwoch · 8. Apr."])


if __name__ == "__main__":
    unittest.main()
