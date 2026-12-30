import json
from pathlib import Path
import unittest
import enrich_sofascore as sofa


class Coverage(unittest.TestCase):
    def test_only_unique_matches_with_evidence(self):
        record = dict(fixtures=1, same_side_players=1, conflicting_ids=False,
                      exact_name=True, rated_appearances=3)
        self.assertTrue(sofa.verified(record))
        for change in [dict(fixtures=2), dict(same_side_players=2), dict(conflicting_ids=True),
                       dict(exact_name=False), dict(rated_appearances=0)]:
            self.assertFalse(sofa.verified(record | change))

    def test_all_competitions_documented(self):
        rows = json.loads(Path("site/src/data/coverage.json").read_text())
        self.assertEqual({int(r["path"].split("/")[-1]) for r in rows}, set(sofa.LEAGUE_MAPPING))
        self.assertEqual(sum(len(r["years"]) for r in rows), 5)
