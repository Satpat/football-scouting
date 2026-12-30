## Scouting requirements, 31 December 2026

See `docs/superpowers/specs/2026-12-31-player-development-design.md` for the proposed rules. Satya invited ambitious ideas. The thresholds are design choices, not club selection rules.

Satya chose confirmed breakouts and a watchlist with backtesting. Keep forecasts separate from observed outcomes. The aggregate 2026 Football SA outcome count was inspected before design.

## Interface requirements

- Use plain customer language, one term per concept, one label per input and one occurrence of each fact. Remove unnecessary copy. Put secondary details in accessible tooltips. Only error codes warrant input sublabels. Name the action on each button. Avoid slogans, cute headings, contrast formulas, eyebrow labels, all caps, padded numbering and separators between words.
- Remove low-value counts, timestamps, KPI tiles and share bars. Minimise borders, never nest them or add accent borders. Use badges only for important exceptions and colour only for meaning. No glows, gradients, pulsing dots, decorative icons or IconSparkles. Hide irrelevant sections. Only show empty states with a useful action to add data.
- Use the shared container and available width. Keep controls aligned, equally sized and next to their content. Group by proximity. Give each view one dominant element above the fold on a 14-inch laptop. Check narrow widths. Reserve space for loading, hover and selection. Keep font weight stable.
- Make rows clickable with a visible cue and keyboard access. Summarise first and use “Show more”. Use one matching skeleton without empty flashes. Use one filled primary action per view. Never nest modals. Store tabs and filters in the URL.
- Reuse components across sibling pages. Prefer identifiable logos. Use body type for menus and options. Reserve monospace for literal machine text and existing button and badge themes. Use straight chart lines and square marks. Show isolated points.
- For large redesigns, study Mobbin or an alternative. Draw three structurally different options in a design tool. Critique and simplify before showing them. Wait for a choice before coding. Remove obsolete code when removing UI.

## Scouting roadmap to revisit

After player development trends, breakout detection and the historical Sofascore coverage check:

- Track club, grade and competition changes. Separate observed moves from confirmed transfers. Check 2027 squad registrations when available.
- Compare players side by side across years, clubs and leagues. Identify consistent three-year improvement and players who maintained performance after moving up.
- Recommend recruits for specific team weaknesses. Include SAASL candidates for State League and reserves ready for senior opportunities.
- Extend historical Sofascore extraction wherever match and player identities can be verified.
