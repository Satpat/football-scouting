"""Build season-specific watchlists and evaluate them using the next year's lineups."""
import csv
import json
from collections import defaultdict
from pathlib import Path


def eligible(development_minutes, senior_minutes):
    return development_minutes >= 450 and senior_minutes < 180


def breakout(minutes, apps):
    return minutes >= 450 and apps >= 5


RULES = {"development": ("development",), "minutes": ("senior", "development"),
         "appearances": ("seniorApps", "starts"), "senior": ("senior",)}


def rank(rows, rule, limit=20):
    return sorted(rows, key=lambda r: (*(-r[k] for k in RULES[rule]), r["player_id"]))[:limit]


def aggregate(rows):
    seniors = [r for r in rows if r["grade"] == "SEN"]
    juniors = [r for r in rows if r["grade"] != "SEN"]

    def total(group, field):
        if any(r[field] in ("", None) for r in group):
            return None
        return sum(int(r[field]) for r in group)

    def primary(group):
        return min(group, key=lambda r: (-int(r["minutes"] or 0), r["team_id"], r["grade"]))

    main = primary(rows)
    senior = primary(seniors or rows)
    return {**{k: main[k] for k in ("player_id", "player_name", "team_id", "club", "division", "grade")},
            "development": total(juniors, "minutes"), "starts": total(juniors, "starts"),
            "senior": total(seniors, "minutes"), "seniorApps": total(seniors, "apps"),
            "estimates": total(rows, "minutes_est_apps"), "seniorEstimates": total(seniors, "minutes_est_apps"),
            "seniorTeam": senior["team_id"],
            "seniorClub": senior["club"], "seniorDivision": senior["division"]}


def build(players):
    groups = defaultdict(list)
    for p in players:
        association = "SAASL" if p["division"] == "SAASL" else "Football SA"
        groups[association, int(p["season"]), p["player_id"]].append(p)
    seasons = defaultdict(dict)
    for (association, year, pid), rows in groups.items():
        seasons[association, year][pid] = aggregate(rows)

    result = {}
    for association in ("Football SA", "SAASL"):
        pools = {}
        excluded = {}
        hits = {}
        for year in range(2024, 2028):
            previous = seasons[association, year - 1].values()
            complete = [p for p in previous if all(p[k] is not None for k in
                        ("senior", "seniorApps", "development", "starts"))]
            excluded[year] = len(previous) - len(complete)
            pools[year] = [p for p in complete if eligible(p["development"], p["senior"])]
            hits[year] = {pid for pid, p in seasons[association, year].items()
                          if breakout(p["senior"] or 0, p["seniorApps"] or 0)}

        def score(year, rule):
            return sum(p["player_id"] in hits[year] for p in rank(pools[year], rule))

        # Insertion order breaks ties in favour of the simplest rule.
        winner = max(("development", "minutes", "appearances"),
                     key=lambda rule: score(2024, rule) + score(2025, rule))
        reports = result[association] = {}
        for year, pool in pools.items():
            selected = rank(pool, winner)
            report = reports[str(year)] = dict(selected=selected, rule=winner, excluded=excluded[year])
            for p in selected:
                p["history"] = []
                for prior in range(2023, year):
                    rows = groups.get((association, prior, p["player_id"]))
                    if rows and all(r["minutes"] not in ("", None) for r in rows):
                        item = dict(year=prior, SEN=0, RES=0, U18=0,
                                    leagues=sorted({r.get("league", r["division"]) for r in rows}),
                                    estimated=bool(seasons[association, prior][p["player_id"]]["estimates"]))
                        for row in rows:
                            item[row["grade"]] += int(row["minutes"])
                        p["history"].append(item)
            if year == 2027:
                continue
            picked = {p["player_id"] for p in selected}
            confirmed = [p for p in pool if p["player_id"] in hits[year]]
            missed = rank([p for p in confirmed if p["player_id"] not in picked], winner, len(pool))
            for p in selected + missed:
                outcome = seasons[association, year].get(p["player_id"])
                if outcome and None not in (outcome["senior"], outcome["seniorApps"]):
                    p["outcome"] = dict(minutes=outcome["senior"], apps=outcome["seniorApps"],
                                        team_id=outcome["seniorTeam"], club=outcome["seniorClub"],
                                        division=outcome["seniorDivision"], estimates=outcome["seniorEstimates"],
                                        confirmed=p["player_id"] in hits[year])
            report.update(missed=missed, found=len(confirmed) - len(missed),
                          unknown=sum("outcome" not in p for p in selected),
                          seniorOnly=score(year, "senior"), developmentOnly=score(year, "development"))
            for key, played in (("withSenior", True), ("withoutSenior", False)):
                ids = {p["player_id"] for p in confirmed if bool(p["seniorApps"]) == played}
                report[key] = [len(ids & picked), len(ids)]
    return result


def export(root):
    def players():
        for year in range(2023, 2027):
            folder = root if year == 2026 else root / str(year)
            with (folder / "players.csv").open(newline="", encoding="utf-8") as source:
                yield from csv.DictReader(source)
    (root / "development.json").write_text(json.dumps(build(players()), separators=(",", ":")))


if __name__ == "__main__":
    export(Path("site/src/data"))
