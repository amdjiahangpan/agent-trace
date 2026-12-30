import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "script"))
from radar import parse_scores, period  # noqa: E402


class PeriodTest(unittest.TestCase):
    def test_week_is_the_last_full_one_on_any_day(self):
        expected = ("2026-W52", date(2026, 12, 21), date(2026, 12, 27))
        self.assertEqual(period("week", date(2026, 12, 28)), expected)  # 周一
        self.assertEqual(period("week", date(2026, 12, 31)), expected)  # 周中补做
        self.assertEqual(period("week", date(2027, 1, 3)), expected)  # 周日，本周还没结束

    def test_week_across_new_year_uses_iso_year(self):
        self.assertEqual(period("week", date(2027, 1, 4)), ("2026-W53", date(2026, 12, 28), date(2027, 1, 3)))

    def test_month_is_the_previous_one(self):
        self.assertEqual(period("month", date(2027, 1, 1)), ("2026-12", date(2026, 12, 1), date(2026, 12, 31)))
        self.assertEqual(period("month", date(2028, 3, 15)), ("2028-02", date(2028, 2, 1), date(2028, 2, 29)))


class ParseScoresTest(unittest.TestCase):
    def test_columns_groups_and_preset(self):
        scores = parse_scores("1 | 8.5 | 理由\n2 | 5 | 后续 | 1\n3,4 | 2\n", 5, preset={5})
        self.assertEqual(scores[1], {"score": 8.5, "reason": "理由", "duplicate": None})
        self.assertEqual(scores[2]["duplicate"], 1)
        self.assertEqual(scores[4]["score"], 2)
        self.assertNotIn(5, scores)

    def test_rejects_bad_input(self):
        for text, message in [
            ("1 | 8", "没打分：2"),
            ("1,2 | 11", "超出"),
            ("1,1 | 3", "重复打分"),
            ("1,2,3 | 3", "不存在"),
            ("1 | 3 | x | 1\n2 | 3", "重复序号"),
            ("1 八分", "格式"),
        ]:
            with self.subTest(text), self.assertRaisesRegex(SystemExit, message):
                parse_scores(text, 2)


if __name__ == "__main__":
    unittest.main()
