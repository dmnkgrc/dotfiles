# Dmnkstack model routes

# Format: role[, role]: model @ effort[, model @ effort].
# Logical names only. Executor slugs are [aliases] in launchers.toml.
# Multiple targets are a candidate pool ranked by TypeSafe when configured, otherwise locally; not an automatic fan-out.
# Efforts are starting points; routing.md defines escalation.
# fallback ROLE[, ROLE]: replacement candidate pool ranked the same way after primary eligibility fails.
# Custom roles must use the prefix custom/.

feature, refactoring: opus-5.5 @ medium, gpt-6.3-astra @ medium
UI: opus-5.5 @ medium, gpt-6.3-astra @ medium
bug-fix: opus-5.5 @ medium, gpt-6.3-astra @ medium, gemini-4-neon @ high
perf-issue, hillclimb: gpt-6.3-astra @ high, opus-5.5 @ high
general implementation: gemini-4-neon @ high, gpt-6.3-astra @ medium
fast mechanical work: haiku-5.5 @ low
judgment: gpt-6.3-astra @ high, opus-5.5 @ high
prose: haiku-5.5 @ low, opus-5.5 @ medium
hardest tasks: gpt-6.3-astra @ high, opus-5.5 @ high

how explorer: opus-5.5 @ medium, haiku-5.5 @ medium
how explainer: opus-5.5 @ medium
how critics: opus-5.5 @ high, gpt-6.3-astra @ high, gemini-4-neon @ high
why investigators: opus-5.5 @ medium
why synthesizer: opus-5.5 @ medium

reflect tooling: gemini-4-neon @ high, gpt-6.3-astra @ medium
reflect judgment, divergent, synthesizer: gpt-6.3-astra @ high, opus-5.5 @ high

arena runners: opus-5.5 @ high, gpt-6.3-astra @ high, gemini-4-neon @ high
arena cross-judge pool: opus-5.5 @ high, gpt-6.3-astra @ high, gemini-4-neon @ high
swarm workers: gemini-4-neon @ high, gpt-6.3-astra @ medium
architect runners: gpt-6.3-astra @ high, opus-5.5 @ high, gemini-4-neon @ high
interrogate reviewers: opus-5.5 @ high, gpt-6.3-astra @ high, gemini-4-neon @ high

fallback feature, refactoring, perf-issue, hillclimb, judgment, hardest tasks: gemini-4-neon @ high
fallback UI: gemini-4-neon @ medium
fallback bug-fix: haiku-5.5 @ medium
fallback general implementation, swarm workers: opus-5.5 @ medium, haiku-5.5 @ medium
fallback fast mechanical work: gemini-4-neon @ low, gpt-6.3-astra @ low
fallback prose: gpt-6.3-astra @ medium, gemini-4-neon @ medium
fallback how explorer, how explainer, why investigators, why synthesizer: gpt-6.3-astra @ medium, gemini-4-neon @ high
fallback reflect tooling: opus-5.5 @ medium
fallback reflect judgment, divergent, synthesizer: gemini-4-neon @ high
fallback how critics, arena runners, arena cross-judge pool, architect runners, interrogate reviewers: haiku-5.5 @ high
