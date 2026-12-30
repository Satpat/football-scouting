#!/usr/bin/env python3
"""
Merge the chunked browser dumps (from extract_browser.js `__v2.dump(...)`) into one raw JSON.

    python merge_dumps.py <dump files...> [-o output/dribl_raw_2026_v2.json]

Each input is either the raw JSON string the dump() call returned, or the Claude tool-result
wrapper ([{type:"text", text:"<json string>"}] with trailing metadata). Parts are detected
from the `part` field: meta | mc | members | all.
"""
import argparse
import json
import re
from tempfile import NamedTemporaryFile
from pathlib import Path


def unwrap(path: Path) -> dict:
    dec = json.JSONDecoder()
    data = path.read_text()
    while not isinstance(data, dict) or ("part" not in data and "fixtures" not in data):
        if isinstance(data, str):
            data, _ = dec.raw_decode(data.lstrip())
        elif isinstance(data, list):
            data = data[0]
        elif isinstance(data, dict) and "text" in data:
            data = data["text"]
        else:
            raise ValueError(f"cannot unwrap {path}")
    return data


def validate(data, raw_path, profiles):
    if profiles:
        raw = json.loads(raw_path.read_text())
        if "run" in data and any(raw[k] != data[k] for k in ("run", "tenant", "season")):
            raise ValueError("Profile run differs from saved matches")
        ids = {p["user_hash_id"] for team in raw["members"].values() for p in team
               if p.get("role_slug") == "player" and p.get("user_hash_id")}
        for key in ("profiles", "careers", "member_matches"):
            if not ids or ids != data[key].keys() or any(v is None for v in data[key].values()):
                raise ValueError(f"{key} does not cover the lineup players")
        return
    matches = {f["match_hash_id"] for f in data["fixtures"]}
    for key in ("match_hash_id", "hash_id"):
        ids = {f.get(key) for f in data["fixtures"]}
        if not ids or not all(ids) or len(ids) != len(data["fixtures"]):
            raise ValueError(f"Missing or duplicate {key}")
    if matches != data["mc"].keys() or not all(data["mc"].values()):
        raise ValueError("Match centres differ from fixtures")
    if {f"{mid}:{side}" for mid in matches for side in ("home", "away")} != data["members"].keys():
        raise ValueError("Lineups differ from fixtures")
    if any(not isinstance(team, list) for team in data["members"].values()):
        raise ValueError("Invalid lineup")
    if not data["leagues"] or {lg["league_id"] for lg in data["leagues"]} != data["ladders"].keys():
        raise ValueError("Ladders differ from leagues")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("-o", "--out", type=Path)
    args = ap.parse_args()

    merged = {"leagues": [], "fixtures": [], "mc": {}, "members": {}, "ladders": {},
              "profiles": {}, "careers": {}, "member_matches": {}, "errors": []}
    slices = {}
    for i, f in enumerate(args.files):
        d = unwrap(f)
        part = d.get("part", "all")
        for k in ("run", "tenant", "season"):
            if i and d.get(k) != merged.get(k):
                raise ValueError(f"{f.name}: inconsistent {k}")
        if "run" in d:
            if not re.fullmatch(r"(?:FSA_202[3-6]|SAASL_(?:WINTER_2023|202[4-6]))", d["run"] or ""):
                raise ValueError("Unknown run")
            if not d.get("tenant") or not d.get("season"):
                raise ValueError("Missing tenant or season")
        if "slice" in d or "of" in d:
            count, seen = slices.setdefault(part, (d["of"], set()))
            if count != d["of"] or not 0 <= d["slice"] < count or d["slice"] in seen:
                raise ValueError(f"Invalid {part} slice")
            seen.add(d["slice"])
        for k in ("extracted_at", "run", "tenant", "season"):
            if k in d:
                merged[k] = d[k]
        for k in ("leagues", "fixtures", "errors"):
            if d.get(k):
                merged[k] = d[k] if k != "errors" else merged[k] + d[k]
        for k in ("mc", "members", "ladders", "profiles", "careers", "member_matches"):
            if d.get(k):
                if "run" in d and merged[k].keys() & d[k].keys():
                    raise ValueError(f"Duplicate {k} records")
                merged[k].update(d[k])
        print(f"{f.name}: part={part} " + ", ".join(f"{k}={len(d[k])}" for k in ("leagues", "fixtures", "mc", "members", "ladders", "profiles", "careers", "member_matches") if k in d))

    if any(len(seen) != count for count, seen in slices.values()):
        raise ValueError("Missing slices")
    profiles = any(merged[k] for k in ("profiles", "careers", "member_matches"))
    if profiles and any(merged[k] for k in ("fixtures", "leagues", "mc", "members", "ladders")):
        raise ValueError("Merge profiles separately")
    if "run" in merged:
        root = Path("output") / merged["run"]
        validate(merged, root / "raw.json", profiles)
        target = root / ("profiles.json" if profiles else "raw.json")
        if args.out and args.out != target:
            raise ValueError(f"Tagged dumps must use {target}")
        args.out = target
    else:
        raw_path = Path("output/dribl_raw_2026_v2.json")
        if profiles and (not args.out or args.out.resolve() == raw_path.resolve()):
            raise ValueError("Specify a separate output file for legacy profiles")
        validate(merged, raw_path, profiles)
        args.out = args.out or raw_path
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=args.out.parent, delete=False) as fh:
        tmp = Path(fh.name)
        try:
            json.dump(merged, fh)
            fh.close()
            tmp.replace(args.out)
        finally:
            tmp.unlink(missing_ok=True)
    print(f"merged -> {args.out}: fixtures={len(merged['fixtures'])} mc={len(merged['mc'])} members={len(merged['members'])} "
          f"ladders={len(merged['ladders'])} profiles={len(merged['profiles'])} careers={len(merged['careers'])} "
          f"member_matches={len(merged['member_matches'])} errors={len(merged['errors'])} ({args.out.stat().st_size/1e6:.1f} MB)")
    if not merged["fixtures"]:
        return
    missing_mc = [f["match_hash_id"] for f in merged["fixtures"] if f["match_hash_id"] not in merged["mc"]]
    missing_mem = [f["match_hash_id"] for f in merged["fixtures"] for s in ("home", "away") if f"{f['match_hash_id']}:{s}" not in merged["members"]]
    print(f"fixtures missing matchcentre: {len(missing_mc)}, missing lineups: {len(missing_mem)}")


if __name__ == "__main__":
    main()
