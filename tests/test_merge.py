import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "merge_dumps.py"
HEADER = dict(run="FSA_2026", tenant="t", season="s")
RAW = dict(HEADER, part="all", fixtures=[{"match_hash_id":"m","hash_id":"f"}],
           leagues=[{"league_id":"l"}], ladders={"l":[]}, mc={"m":{"id":"m"}},
           members={"m:home":[{"role_slug":"player","user_hash_id":"p"}], "m:away":[]})
PROFILES = dict(HEADER, part="profiles", profiles={"p":{"age":20}})


class Merge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.raw = self.root / "output/FSA_2026/raw.json"

    def merge(self, *parts):
        files = []
        for i, data in enumerate(parts):
            path = self.root / f"{i}.json"
            path.write_text(json.dumps(data))
            files.append(path)
        return subprocess.run([sys.executable, SCRIPT, *files], cwd=self.root, capture_output=True)

    def test_mixed_and_incomplete_inputs_preserve_previous_output(self):
        self.raw.parent.mkdir(parents=True)
        self.raw.write_text("previous")
        for change in [dict(run="FSA_2024"), dict(tenant="other"), dict(season="other"),
                       dict(run=None), dict(slice=0, of=2)]:
            with self.subTest(change=change):
                self.assertNotEqual(self.merge(RAW, dict(HEADER, part="members", **change)).returncode, 0)
        for change in [dict(fixtures=RAW["fixtures"]*2), dict(mc={}), dict(members={}),
                       dict(ladders={}), dict(fixtures=[]), dict(slice=0, of=2)]:
            with self.subTest(change=change):
                self.assertNotEqual(self.merge(dict(RAW, **change)).returncode, 0)
        self.assertEqual(self.raw.read_text(), "previous")

    def test_profile_keys_must_match_the_lineups(self):
        self.assertEqual(self.merge(RAW).returncode, 0)
        self.assertTrue(self.raw.exists())
        self.assertEqual(json.loads(self.raw.read_text())["run"], "FSA_2026")
        self.assertNotEqual(self.merge(PROFILES).returncode, 0)
        careers = dict(HEADER, part="careers", careers={"p":[]})
        matches = dict(HEADER, part="matches", member_matches={"p":[]})
        self.assertNotEqual(self.merge(dict(PROFILES,profiles={"q":{}}),careers,matches).returncode,0)
        self.assertEqual(self.merge(PROFILES,careers,matches).returncode,0)
        self.assertTrue(self.raw.with_name("profiles.json").exists())

    def test_legacy_destination(self):
        part = RAW.copy()
        del part["run"]
        self.assertEqual(self.merge(part).returncode,0)
        self.assertTrue((self.root/"output/dribl_raw_2026_v2.json").exists())
        self.assertNotEqual(self.merge(dict(part, mc={})).returncode,0)

    def test_invalid_lineup_and_duplicate_fixture(self):
        self.assertNotEqual(self.merge(dict(RAW, members={"m:home":[], "m:away":None})).returncode,0)
        duplicate = dict(RAW, fixtures=RAW["fixtures"]+[{"match_hash_id":"n","hash_id":"f"}],
                         mc={"m":{"id":"m"},"n":{"id":"n"}},
                         members={**RAW["members"],"n:home":[],"n:away":[]})
        self.assertNotEqual(self.merge(duplicate).returncode,0)
