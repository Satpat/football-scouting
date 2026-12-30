"""Check the static files served by the site, without the private source extracts."""
import json
import unittest
from pathlib import Path

import duckdb


class SiteData(unittest.TestCase):
    def test_season_coverage_and_comparison_totals(self):
        root = Path("site/src/data")
        seasons = json.loads((root / "meta.json").read_text())["seasons"]
        self.assertEqual([s["season"] for s in seasons], [2026, 2025, 2024, 2023])
        with duckdb.connect() as db:
            for name in ("chat/players", "chat/matches", "appearances", "member_matches"):
                db.read_parquet(str(root / f"{name}.parquet")).create_view(Path(name).name)
            for s in seasons:
                year = s["season"]
                with self.subTest(year=year):
                    self.assertEqual(db.execute(
                        "SELECT count(*), count(DISTINCT match_hash_id) FROM matches WHERE season=?",
                        [year]).fetchone(), (s["matches"], s["matches"]))
                    self.assertEqual(db.execute(
                        "SELECT count(*), count(DISTINCT player_id) FROM players WHERE season=?",
                        [year]).fetchone(), (s["player_seasons"], s["players"]))
                    self.assertEqual(db.execute(
                        "SELECT count(*), count(*)-count(player_id) FROM appearances WHERE season=?",
                        [year]).fetchone(), (s["appearances"], s["unidentified_appearances"]))
            for table in ("appearances", "member_matches"):
                self.assertEqual(db.execute(
                    f"SELECT count(xg) FROM {table} WHERE season < 2026").fetchone()[0], 0)
                self.assertEqual(db.execute(f"""
                    SELECT count(*) - count(DISTINCT (season, player_id, match_hash_id))
                    FROM {table} WHERE player_id IS NOT NULL AND match_hash_id IS NOT NULL
                """).fetchone()[0], 0)
            self.assertEqual(db.execute("""
                SELECT count(*) FROM (
                    SELECT season, player_id, count(*) AS apps, sum(minutes), sum(goals), sum(votes)
                    FROM appearances WHERE player_id IS NOT NULL GROUP BY season, player_id
                    EXCEPT
                    SELECT season, player_id, sum(apps), sum(minutes), sum(goals), sum(votes)
                    FROM players GROUP BY season, player_id
                )
            """).fetchone()[0], 0)
