# Routing

## Optional TypeSafe routing

Run `scripts/route.py` for every Dmnkstack task from whatever shell is current (bash, zsh, or fish). It loads `TYPESAFE_API_KEY` from the process env, then `${XDG_CONFIG_HOME:-$HOME/.config}/dmnkstack/typesafe.env` when present, then a login shell (fish, bash, zsh); never print the expanded key. When a key is configured, TypeSafe Jev selects only the semantic task route, matching installed skill, and best model from the deterministically eligible configured candidates. The router may rerank close skill candidates using their detailed installed instructions. It sends the task, conversation routing context, and installed skill metadata to TypeSafe, but its structured output and logs must not retain that content.

If no key is configured, the script returns `status: local` with zero TypeSafe calls and exits successfully before skill discovery or provider queries. The current agent selects the route from the table below and the skill from installed frontmatter, then applies the same difficulty, model-pool, effort, availability, and quota rules. State that routing was local. Do not request a key or stop solely because TypeSafe is unconfigured. A local handoff is not a completed model selection or proof of availability.

TypeSafe never decides conversation correction precedence, authority, commits, pushes, external actions, completion claims, difficulty, effort, model availability, or quota eligibility. Those remain deterministic. Explicitly invoked and mandatory skills still take precedence over semantic suggestions. With a configured key, a TypeSafe or API failure is a stop condition and must be reported as such; never claim a local fallback was TypeSafe-routed. Inside Amp (`AMP_THREAD_ID` set), a router error or availability error never blocks the thread: continue in the current thread on its current model, say in one line that routing was skipped and why, and keep every authority rule. A brief that says "routed by parent: <route>, <model>, <effort>" skips routing entirely.

The model profiles are:

Profiles follow vendor model cards and independent benchmarks (Artificial Analysis, Terminal-Bench 4.0, CursorBench 4.0, FrontierCode, Code Arena WebDev) as of September 2026:

- Opus 5.5: UI implementation inside an existing design system, feature implementation, behavior-preserving refactors and performance work, root-cause debugging, code review, large migrations, repository exploration, and the hardest long-horizon coding and terminal tasks.
- Sonnet 5.5: well-scoped terminal and shell work (CLI tools, scripts, build and environment commands) and polished long-form prose. Not for ordinary bounded code changes Sol handles more cheaply, routine descriptions Luna handles, or open-ended, consequential, or the hardest long-horizon work. It shares Anthropic quota with Opus, so it is no fallback for it.
- GPT-6 Astra: frontend and web UI, computer use, judgment on ambiguous scope and architecture tradeoffs, and very large inputs. Slow to first token.
- GPT-6.1 Sol: cost-efficient bounded implementation, high-volume agent loops, and swarm slices.
- GPT-6 Luna: deterministic mechanical edits with a known check and routine pull request descriptions assembled from verified facts.
- Grok 4.7: low-cost fallback for bounded coding when frontier models are unavailable.
- Gemini 4 Neon: a third vendor's independent read in review, design, and arena panels and cross-judging. It sits only in panel pools and never leads: `route.py` picks the first seat from the other models, and Gemini fills a later one. Amp always launches it; elsewhere it needs a Pi provider whose catalog lists it.

## Precedence

Apply constraints in this order:

1. Current user request and explicit corrections
2. Scoped repository instructions
3. Mandatory skill triggers
4. The most specific matching project skill
5. Dmnkstack working style and playbook defaults

Project skills own domain rules. Dmnkstack owns task classification, model choice, agent coordination, proof, and the user's delivery preferences. Refer to repository rules instead of copying them.

## Conversation state

- New task: discard task-specific assumptions from the previous task, then route again.
- Continuation: preserve accepted constraints and current evidence.
- Correction: restate the changed constraint in plain language, discard conflicting assumptions, and continue from the earliest affected step.
- Pause: record only the facts required to resume.
- Resume: verify the repository and branch before trusting saved state.

## Task routes

| Signal | Route | Operational skill | Default model role |
| --- | --- | --- | --- |
| Explain mechanics, trace, or ownership | investigation | `how` | how explorer and how explainer |
| Recover motivation or history | investigation | `why` | why investigators and why synthesizer |
| Learn a subsystem deeply | investigation | `teach` | how and why roles |
| Diagnose or fix a failure | bug-fix | `debug` | bug-fix |
| Triage a Jam or captured bug report | bug-fix | `jam-triage` | bug-fix |
| Investigate logs, traces, metrics, runs, or workflows | investigation | `observe` | bug-fix, perf-issue, or why roles |
| Prove a completion claim | verification | `verify` | bug-fix or fast mechanical work |
| Vet a measured speedup, regression, latency, or eval result | verification | `benchmark-checklist` | perf-issue, hillclimb |
| Generate or audit a project verification skill | verification | `create-verification-skill` or `maintain-verification-skill` | feature or general implementation |
| Write the failing regression first | bug-fix | `tdd` | bug-fix |
| Stop agents repeating a corrected mistake in a repository | design | `correct` | judgment |
| Assess hidden downstream risk | review | `blast-radius` | judgment |
| Settle types, interfaces, or ownership | design | `architect` | architect runners |
| Implement a Figma or visual specification | UI | `design-handoff` | UI |
| Build new behavior | feature | Dmnkstack playbook | feature or general implementation |
| Restructure without changing behavior | refactoring | Dmnkstack playbook | refactoring |
| Change layout, interaction, or visual polish | UI | project UI skill or Dmnkstack playbook | UI |
| Repair lint, types, tests, or CI | check-repair | `debug` | bug-fix or fast mechanical work |
| Review a diff or pull request | review | Dmnkstack review playbook; `interrogate` for adversarial review | interrogate reviewers |
| Fix local tools, config, or environment | environment | `debug` | bug-fix |
| Compare independent solutions | arena | `arena` | arena runners |
| Split independent slices | swarm | `swarm` | swarm workers |
| Design a workflow for unusual work | custom | `figure-it-out` | hardest tasks |
| Resume prior work | resume | `recall` | how explorer and how explainer |
| Keep an audit trail | state | `show-me-your-work` | current |
| Run work through another model or agent | delegation | `delegate` | selected task role |
| Publish an authorized change | delivery | `deliver` | current |
| Watch a PR, fix its checks and findings, or keep it current with the base | delivery | `deliver` babysit | current |
| "Full stop": take a change to a PR ready to merge | delivery | `deliver` full stop | current |
| Explicit "full send": finish delivery and merge this PR once its gate passes | delivery | `full-send` plus `deliver` | current |
| Split several tickets or PRs into owned threads | delegation | `delegate` one thread per ticket | selected task role |

Use the narrow role when several match. A small mechanical edit does not need a feature model. An unknown failure stays in diagnosis until evidence identifies a change.

## Difficulty and effort

Choose the role from scope and uncertainty, not just the task label:

- Mechanical: deterministic edits with a known check, such as formatting or a proven rename. Use `fast mechanical work` at its configured low effort.
- Bounded: clear acceptance criteria, established patterns, and a local verification path. Use `general implementation`, including small features, refactors, and fixes whose cause is already proven.
- Uncertain: an unknown cause, competing designs, or changes across ownership boundaries. Use the task's specialist role at its configured starting effort.
- Consequential: security, money, concurrency, durable state, or hard-to-reverse migrations. Keep the specialist model and use high effort. Never trade away validation or independent review to save cost.

Separate model choice from effort. Start at the configured effort; raise it one supported level when a hypothesis fails or verification exposes a reasoning gap. Escalation never goes to `max`: `high` is the ceiling for consequential work and the target when a role would otherwise need `max`. Do not escalate for a missing dependency, credential, or other environment prerequisite. After two failed reasoning attempts at the same problem, select the next capable model from the role's fallback chain and carry forward the evidence. If none is available, report the blocker. Do not loop through the chain indefinitely.

## Phase routing

Reassess after diagnosis, design, and implementation. A proven cause with a bounded fix can move from `bug-fix` to `general implementation`; running a known check can use `fast mechanical work`. Failing checks return to diagnosis rather than repeated mechanical retries.

A phase change does not require a new agent. Keep small tasks in one session when transferring context would cost more than the remaining work. Record that retention instead of claiming the preferred model ran. Independent review always uses a fresh read-only agent, never the author's own session.

## Candidate pools and fallback

On an exe.dev VM, Pi model presence comes from `~/.pi/agent/settings.json`. Do not run a Pi auth check there. Before selecting a model in either mode, collect and normalize live provider usage. Grok on Pi uses DashboardService Auto usage; Pi-hosted Anthropic models use its API usage. Claude uses the CLI `/usage` structured-output path. When `CONDUCTOR_WORKSPACE_ID` is set, OpenAI models launch through Conductor's `codex` agent only if its catalog lists the selected model. Outside Conductor they launch only through Pi. Never start or query the Codex CLI directly. Preserve explicit launcher and catalog availability checks. Unknown usage does not mean exhausted.

Preserve the configured pool order. Remove unavailable and exhausted primary candidates, then rank the healthy primary pool using TypeSafe when configured or local judgment otherwise. If no healthy primary remains, do the same for the fallback pool. Retain scarce primary or fallback candidates only when no healthy candidate exists in either pool. A candidate with unknown usage remains eligible rather than being falsely marked exhausted. Report normalized usage and any scarcity substitution without prompts, repository content, credentials, or raw provider output.

Lists in `models.md` are candidate pools. TypeSafe or the current agent ranks eligible models within the active pool using the capability profiles above; file order is not a semantic ranking. For ordinary review, use one fresh reviewer. For consequential work or a material disputed finding, add a second reviewer from a different vendor than the first when available, so Claude, OpenAI, and Gemini each hold at most one seat until the panel needs more. Explicit multi-model review uses at least two models. Reserve all four for an explicit full-panel request or an unresolved consequential disagreement. Apply the same sizing to `how critics` and design comparisons; an explicit arena still needs at least two attempts.

Try the primary pool, then the `fallback ROLE` pool. Check the model, effort, executor, provider when required, manager, and authentication before launch. Never interpret `current` as a model fallback. Reuse the current session only if its actual model meets the selection or the phase-retention rule applies.

Fallback must preserve authority, required tools, and independence. Exclude the author's session from review and its model from cross-model review. Deduplicate models after substitution; duplicate fallbacks do not count as independent models. Stop and report reduced coverage if the requested panel cannot be filled. Disclose the requested target, actual model/executor/effort, and reason for any substitution. Missing Conductor authentication remains a stop condition, not permission to switch managers.

## Execution shape

Use a single agent by default. Briefly state the role, difficulty, actual model/effort, and any substitution before execution. At task completion, append model-route evidence using `reflect-dmnkstack/references/evidence.md`, including failed or blocked attempts. Do not change model defaults automatically. Use several agents only when their work is independent or read-only. A panel returns opinions to the parent and does not edit. If several implementations are useful, give each a separate worktree.

Every delegated prompt must contain the task, scope, active constraints, selected project skills, whether edits are allowed, and the expected evidence. Use `delegate` to create the child session, collect its result, and report it back. Do not give a child more authority than the parent has.
