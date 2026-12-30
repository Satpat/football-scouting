import unittest
import build_development as d
from build_scouting import grade_of


def row(pid, year, minutes, grade="RES", division="SL1", team="a"):
    return dict(player_id=pid, player_name=pid, season=year, team_id=team, club=team,
                grade=grade, division=division, minutes=minutes, apps=5, starts=4, minutes_est_apps=1)


class Development(unittest.TestCase):
    def test_2024_division_b_teams_are_reserves(self):
        for day in ("Saturday", "Sunday"):
            for number in (2, 3, 4):
                self.assertEqual(grade_of(f"{day} Division {number} B"), "RES")
                self.assertEqual(grade_of(f"{day} Division {number} A"), "SEN")
        self.assertEqual(grade_of("Saturday Premier B"), "SEN")

    def test_boundaries(self):
        self.assertTrue(d.eligible(450, 179))
        self.assertFalse(d.eligible(450, 180))
        self.assertFalse(d.eligible(449, 0))
        self.assertTrue(d.breakout(450, 5))
        self.assertFalse(d.breakout(450, 4))
        self.assertFalse(d.breakout(449, 5))

    def test_senior_estimates_do_not_include_reserves(self):
        report = d.build([row("p", 2025, 500), row("p", 2026, 900),
                          row("p", 2026, 450, "SEN", team="b") | {"minutes_est_apps":0}])
        outcome = report["Football SA"]["2026"]["selected"][0]["outcome"]
        self.assertEqual((outcome["club"], outcome["estimates"]), ("b", 0))

    def test_two_clubs_and_separate_associations(self):
        data = d.build([row("p", 2025, 200), row("p", 2025, 250, "U18", team="b"),
                        row("p", 2025, 600, division="SAASL"), row("p", 2026, 450, "SEN")])
        f = data["Football SA"]["2026"]
        self.assertEqual(len(f["selected"]), 1)
        self.assertEqual(f["selected"][0]["development"], 450)
        self.assertEqual(f["selected"][0]["estimates"], 2)
        self.assertEqual(f["found"], 1)
        self.assertEqual(f["withoutSenior"], [1, 1])
        self.assertEqual(f["selected"][0]["history"][0]["U18"],250)
        self.assertEqual([r["year"] for r in f["selected"][0]["history"]],[2025])
        self.assertEqual(data["SAASL"]["2026"]["unknown"], 1)

    def test_future_results_do_not_change_list_or_rule(self):
        rows = [row(str(i), 2025, 600) for i in range(21)]
        first = d.build(rows)["Football SA"]["2026"]
        self.assertEqual(first["unknown"], 20)
        self.assertEqual(first["rule"], "development")
        second = d.build(rows[::-1] + [row("9", 2026, 460, "SEN")])["Football SA"]["2026"]
        self.assertEqual([r["player_id"] for r in first["selected"]],
                         [r["player_id"] for r in second["selected"]])
        self.assertEqual(second["rule"], first["rule"])
        self.assertEqual(len(second["missed"]), 1)

    def test_incomplete_source_and_unplayed_future(self):
        data = d.build([row("p", 2026, 650), row("q", 2026, 600) | {"starts":None}])
        future = data["Football SA"]["2027"]
        self.assertEqual(future["excluded"], 1)
        self.assertNotIn("found", future)
        self.assertNotIn("outcome", future["selected"][0])
