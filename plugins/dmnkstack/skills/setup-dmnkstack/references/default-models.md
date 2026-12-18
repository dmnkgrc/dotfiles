# Default models

Copy the complete map below into `models.md`. Lists are ordered candidate pools, not automatic panels. Efforts are starting points; Dmnkstack's routing policy chooses difficulty and escalation separately. Preserve custom roles with a `custom/` prefix and an explicit fallback. Exhausted chains stop rather than falling back to the current model.

The Claude Code aliases are `claude-opus-5-5` and `claude-haiku-5-5`. Pi uses `opus-5.5@300k` and `claude-haiku-5-5`. Anthropic models use Pi only while Cursor included API usage remains (`planUsage.apiPercentUsed` below 100). When `CONDUCTOR_WORKSPACE_ID` is set, OpenAI models (`gpt-6.3-astra`) use Conductor's `codex` agent and its matching catalog model id. Outside Conductor they use Pi only. Never start the Codex CLI directly. Auto or Composer remaining does not count. Gemini 4 Neon runs as a first-class model in general implementation, swarm, debugging, and three-vendor panel pools. Amp launches it as `google-vertex/gemini-4-neon`; elsewhere it resolves only when a Pi provider's catalog lists `gemini-4-neon`, and pools fall back to the other seats.

```md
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
```

These defaults match the live map in `.config/dmnkstack/models.md`. Change assignments after comparable recorded outcomes or a direct user instruction.
