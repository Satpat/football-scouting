# Player development

## In short

- **Watchlist:** Give scouts up to 20 players per association to follow in 2027 and show why each made the list.
- **Breakouts:** Show who earned regular senior minutes from 2024 to 2026.
- **Past results:** Show how many breakouts the watchlist would have found and which players it missed.

## Approaches

Reporting confirmed progress alone would be simpler, but scouts would have to find next season’s candidates themselves. Pairing both views with a historical test lets scouts judge how useful the list is. The thresholds and ranking below are proposals.

## Who qualifies

Use the DRIBL competition records for Football SA’s National Premier League and State Leagues 1 and 2. Assess the South Australian Amateur Soccer League (SAASL) separately. Sum appearances and minutes across teams by player ID within each association and season. Include finals and flag estimated minutes. A player can qualify in both associations. Show competition and grade changes.

In the previous season, require at least 450 combined U18 and reserve minutes and fewer than 180 senior minutes. A breakout requires at least 450 senior minutes across at least five appearances the following season. Count players who return to senior football under the same rule. This measures playing time and makes no claim about talent, age or first career appearances.

## Ranking and historical results

Rank all eligible players per association before looking at the following season. Include players who later leave the dataset. Try two simple orders: senior minutes followed by development minutes (U18 and reserves combined), and senior appearances followed by development starts. Sort descending and break ties by player ID. Compare each with ranking by development minutes alone. Use the same list size for each, up to 20.

Choose the order that found the most breakouts across the 2024 and 2025 outcomes for each association. Prefer the baseline on ties, then the first alternative. Label those years as rule selection. Freeze that choice before evaluating 2026. We already know the aggregate 2026 Football SA count of 80, so describe this as a retrospective test. Use only the preceding season’s records for every ranking. With the rule fixed, verify that removing all later seasons leaves each list unchanged. The December 2026 extract may include historical corrections and identity changes. We cannot reconstruct what was visible on each closing date.

Use the site's existing duplicate exclusions and exact DRIBL IDs. Keep missing minutes or starts distinct from zero. Exclude incomplete inputs from the affected ranking and disclose the count. Treat missing outcome minutes or no record in any grade of the same association as unknown. Flag partial coverage in the results.

Report confirmed breakouts among the selected players, all eligible breakouts missed and the baseline result. Keep selected players with no following season record visible as unknown and include them in the list size. Show how many had no record. Apply the frozen order to 2026 for the 2027 watchlist. Never show a probability or infer a registration.

## Checks from the 2026 soccer analytics review

- [Tom Mannings](https://tommannings.substack.com/p/i-tried-to-predict-footballs-next) found a simple forecast beat more complex alternatives in his study. Compare our list with the same number of players ranked solely by senior minutes, breaking ties by ID. Show both benchmark results even if they beat the chosen rule. Keep this check separate from rule selection.
- [Alex Marin Felices](https://thexgfootballclub.substack.com/p/ti-040-which-player-stats-are-most) discusses how well performance carries across seasons. Check our results locally. In Past results, split the eligible pool by whether the player had a senior appearance in the source season. For each group show how many confirmed breakouts the list found out of all known breakouts. Suppress ratios with no denominator. This exposes whether the ranking overlooks players waiting for a debut.
- [Antoine Maratray](https://antoinemaratray.com/2026/08/20/lessons-from-building-a-data-scouting-app/) describes how changing comparison groups affects trends. Plot actual minutes on a common scale and identify league changes. Leave team strength and cross-league ratings out until local evidence supports them.

## Scouting views

Add Development to the existing site. Default to the 2027 watchlist for Football SA. Keep the view, association and target season in the URL. Satya chose the playing-time chart in `docs/design/comparison.svg`. Give each view one main chart and make exact values available in a list. Use the team and grade with most minutes in the source year for the watchlist and most senior minutes in the outcome year for breakouts. Break ties by team ID. Past results shows selected and missed players with observed minutes. Link to the outcome profile when available and otherwise the source year. Start lists with ten rows and offer Show more.

Use the existing profile comparison for season trends. Show senior minutes and the split between grades, with separate associations. Mark estimated minutes and leave gaps for missing seasons. Follow the project interface rules on shared components and their sibling views. Test keyboard use, refresh, a 14-inch laptop and narrow screens.

## Source limits

Check historical Sofascore coverage for the seven competitions in `extract_sofascore.js`. The public NPL pages show ratings for 2023 to 2025. Match coverage and expected goals remain unverified. Record coverage by competition and year with source links. Require a unique match by competition, local date and teams, then a unique player on that side by verified ID or exact normalised name. Show the sample size. Keep unavailable values blank. Exclude enrichment from eligibility and ranking.

Keep the existing site defaults and source files intact. Reuse the static build. Leave file layout, chart placement and automated test structure to the implementer. This work excludes transfer predictions, registration collection and publication.
