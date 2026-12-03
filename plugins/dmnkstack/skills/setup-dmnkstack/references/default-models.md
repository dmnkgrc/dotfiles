# Default models

Copy the complete map below into `models.md`. Lists are ordered candidate pools, not automatic panels. Efforts are starting points; Dmnkstack's routing policy chooses difficulty and escalation separately. Preserve custom roles with a `custom/` prefix and an explicit fallback. Exhausted chains stop rather than falling back to the current model.

The Claude Code aliases are `claude-opus-5-5` and `claude-sonnet-5-5`. Pi uses `opus-5.5@300k`, `claude-sonnet-5-5@300k`, and `grok-4.7@256k`; Pi exposes no thinking control for Sonnet 5.5, so prefer Claude Code for it. Anthropic models use Pi only while Cursor included API usage remains (`planUsage.apiPercentUsed` below 100). When `CONDUCTOR_WORKSPACE_ID` is set, OpenAI models (Sol, Luna, Astra) use Conductor's `codex` agent and its matching catalog model id. Outside Conductor they use Pi only. Grok always uses Pi, never `--agent cursor`. Never start the Codex CLI directly. Auto or Composer remaining does not count. Gemini 4 Neon holds a third-vendor seat in the panel pools only. Amp launches it as `google-vertex/gemini-4-neon`; elsewhere it resolves only when a Pi provider's catalog lists `gemini-4-neon`, and panels fill from the other seats.

```md
feature, refactoring: opus-5.5 @ medium
UI: opus-5.5 @ medium, gpt-6-astra @ medium
bug-fix: opus-5.5 @ medium, gpt-6-astra @ medium
perf-issue, hillclimb: opus-5.5 @ high
general implementation: gpt-6.1-sol @ medium, sonnet-5.5 @ medium
fast mechanical work: gpt-6-luna @ low
judgment: opus-5.5 @ high, gpt-6-astra @ high
prose: gpt-6-luna @ low, sonnet-5.5 @ medium
hardest tasks: opus-5.5 @ high

how explorer: opus-5.5 @ medium
how explainer: opus-5.5 @ medium
how critics: opus-5.5 @ high, gpt-6-astra @ high, gpt-6.1-sol @ high, gemini-4-neon @ high
why investigators: opus-5.5 @ medium
why synthesizer: opus-5.5 @ medium

reflect tooling: gpt-6.1-sol @ high
reflect judgment, divergent, synthesizer: gpt-6.1-sol @ high

arena runners: opus-5.5 @ high, gpt-6-astra @ high, gpt-6.1-sol @ high, gemini-4-neon @ high
arena cross-judge pool: opus-5.5 @ high, gpt-6-astra @ high, gpt-6.1-sol @ high, gemini-4-neon @ high
swarm workers: gpt-6.1-sol @ high
architect runners: gpt-6-astra @ high, opus-5.5 @ high, gpt-6.1-sol @ high, gemini-4-neon @ high
interrogate reviewers: opus-5.5 @ high, gpt-6-astra @ high, gpt-6.1-sol @ high, gemini-4-neon @ high

fallback feature, refactoring, perf-issue, hillclimb: gpt-6-astra @ high, gpt-6.1-sol @ high, grok-4.7 @ high
fallback UI: gpt-6.1-sol @ medium, grok-4.7 @ medium
fallback bug-fix: gpt-6.1-sol @ medium, grok-4.7 @ medium
fallback general implementation, swarm workers: opus-5.5 @ medium, grok-4.7 @ high, gpt-6-luna @ high
fallback fast mechanical work: gpt-6.1-sol @ low, grok-4.7 @ low, opus-5.5 @ low
fallback judgment: gpt-6.1-sol @ high, grok-4.7 @ high
fallback prose: gpt-6.1-sol @ medium, gpt-6-astra @ high
fallback hardest tasks: gpt-6-astra @ high, gpt-6.1-sol @ high
fallback how explorer, how explainer, why investigators, why synthesizer: gpt-6.1-sol @ high, gpt-6-astra @ high, grok-4.7 @ high
fallback reflect tooling, reflect judgment, divergent, synthesizer: opus-5.5 @ high, grok-4.7 @ high
fallback how critics, arena runners, arena cross-judge pool, architect runners, interrogate reviewers: grok-4.7 @ high, gpt-6-luna @ high
```

These defaults match the live map in `.config/dmnkstack/models.md`. Change assignments after comparable recorded outcomes or a direct user instruction.
