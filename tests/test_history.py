import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import pandas as pd

import build_scouting as scouting
import build_site_data as site


class History(unittest.TestCase):
    def test_cross_side_conflicts(self):
        p = dict(role_slug="player", user_hash_id="p", playing=True)
        members = {"m:home":[p], "m:away":[p.copy()]}
        self.assertEqual(site.clean_lineups(members), 1)
        self.assertEqual(members, {"m:home":[], "m:away":[]})

    def test_empty_histories_have_the_export_schema(self):
        for histories in ({}, {"p":[]}):
            frame = site.member_match_frame(histories, set(), {}, {})
            self.assertTrue(frame.empty)
            self.assertEqual(list(frame.columns), site.MEMBER_MATCH_COLS)

    def test_unknown_tracking_metrics_stay_missing(self):
        apps = pd.DataFrame(dict(has_sofascore=[False,True], xg=[0.,0.], goals=[1,1]))
        site.mask_tracking(apps)
        self.assertTrue(pd.isna(apps.xg.iloc[0]))
        self.assertEqual(apps.xg.iloc[1], 0)
        self.assertEqual(apps.goals.sum(), 2)

    def test_conflicting_appearances_are_excluded_without_guessing(self):
        rows = [{"user_hash_id":"p","role_slug":"player","playing":v} for v in [True,True,False]]
        rows += [{"user_hash_id":"q","role_slug":"player","playing":v} for v in [False,True]]
        rows += [{"user_hash_id":None,"role_slug":"player","playing":True}]*2
        kept, conflicts = site.unique_entries(rows, "user_hash_id", "playing")
        self.assertEqual(conflicts, 1)
        self.assertEqual(len(kept),3)
        self.assertTrue(all(r["playing"] for r in kept))
    def test_complete_files_supersede_reviewed_partials(self):
        with TemporaryDirectory() as directory:
            root = Path(directory) / "FSA_2025"
            root.mkdir()
            (root / "profiles.partial.json").write_text("{}")
            self.assertEqual(site.source_path(root, "profiles").name, "profiles.partial.json")
            (root / "profiles.json").write_text("{}")
            self.assertEqual(site.source_path(root, "profiles").name, "profiles.json")
            self.assertEqual(site.source_path(root, "raw").name, "raw.json")

    def test_team_in_two_regular_leagues_keeps_separate_records(self):
        matches = pd.DataFrame({"league_id":["a","b"], "home_team_id":["t","t"], "away_team_id":["u","v"]})
        ladders = pd.DataFrame({"league_id":["a","b","c"], "team_id":["t","t","u"], "is_finals":[False]*3})
        scouting.scope_shared_teams(matches, ladders)
        self.assertEqual(matches.home_team_id.tolist(), ["t:a","t:b"])
        self.assertEqual(ladders.team_id.tolist(), ["t:a","t:b","u"])

    def test_sponsor_changes(self):
        for n in (1, 2):
            self.assertEqual(scouting.division_of(f"State League {n}"), f"SL{n}")

    def test_year_and_source_are_checked(self):
        raw = dict(run="FSA_2023", tenant="a", season="s", members={}, mc={}, fixtures=[])
        for bad in (dict(run="FSA_2024"), dict(tenant="b"), dict(season="t")):
            with self.assertRaises(ValueError):
                site.check_source("FSA_2023", raw, {**raw, **bad})

    def test_history_keeps_both_associations_without_repeating_careers(self):
        career = {"season_name": "2023", "played": 2}
        profiles = dict(profiles={}, careers={"p":[career, {"season_name":"2024"}]},
                        member_matches={"p":[{"match_hash_id":"m"}]})
        amateur = dict(profiles={}, careers={"p":[{"season_name":"Winter 2023"}]},
                       member_matches={"p":[{"match_hash_id":"n"}]})
        _, careers, matches = site.combine_profiles(2023, [profiles, amateur])
        self.assertEqual([c["season_name"] for c in careers["p"]], ["2023", "Winter 2023"])
        self.assertEqual(len(matches["p"]), 2)
