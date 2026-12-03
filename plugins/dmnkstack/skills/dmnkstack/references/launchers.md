# Launchers

Select the model first. Read `${XDG_CONFIG_HOME:-$HOME/.config}/dmnkstack/launchers.toml`, then choose an executor that can run the model.

Reuse the current session only when its actual model matches the selection, or the documented phase-retention rule applies. An executor supporting a model does not mean the current session is running it. Resolve `fallback ROLE` targets in order; stop when none satisfy the task. Never fall back to an unnamed current model. When `CONDUCTOR_WORKSPACE_ID` is set, OpenAI models launch through Conductor's `codex` agent, using a model listed for that agent. Outside Conductor, OpenAI models launch only through Pi. Grok always launches only through Pi. Do not start the Codex CLI or Cursor CLI. Do not maintain separate Pi model routes.

## Conductor

Use Conductor when `CONDUCTOR_WORKSPACE_ID` is set. Load `delegate` and use a new session in the current workspace whenever another agent or model is selected. Do not use Herdr inside Conductor.

Check `CONDUCTOR_IS_LOCAL` before assuming the host has macOS applications or local-only tools. If it is absent, use actual host evidence and explicit user context instead of treating the workspace as cloud. Check the installed model catalog with:

```sh
conductor --json model
```

Session creation also requires Conductor authentication. On a local Mac, check `conductor auth status` and use `conductor auth login` to store the token in the macOS Keychain. In other environments, use a workspace token or `CONDUCTOR_API_KEY`. Never store the credential in Dmnkstack config or a committed prompt.

Create a session in the current workspace with the resolved agent, model, effort, and a complete task prompt:

```sh
conductor --json session create \
  --workspace "$CONDUCTOR_WORKSPACE_ID" \
  --agent <claude|codex> \
  --model <model> \
  --effort <effort> \
  --name <short-name> \
  --message-file <prompt-file>
```

`--model` is the executor alias from `launchers.toml`. Sol, Luna, and Astra use `--agent codex` and the matching Conductor catalog model id. Sol is `gpt-6.1-sol`. Grok uses Pi (`grok-4.7@256k`), never `--agent cursor`. If Conductor does not list the selected OpenAI model for `codex`, use the role fallback chain or stop; do not substitute Pi inside Conductor.

The parent owns the whole round trip:

1. Give the child a complete contract with scope, repository instructions, selected project skills, write authority, and expected evidence.
2. Read and retain the session ID returned by `session create`.
3. Wait for the completion artifact with `delegate`'s `scripts/wait_child.py`, following [the delivery contract](delivery.md). An idle session can still own background work. Send new evidence to the running child with `conductor --json message create --session <session-id> --message-file <file>` rather than relaunching it.
4. Fetch the transcript with `conductor --json session message <session-id> --limit 100`, following pagination when required.
5. Extract the child's final `RESULT`, `EVIDENCE`, `CHANGES`, `GAPS`, and `NEXT` sections.
6. Verify claimed artifacts and evidence, then report the useful result in the parent session with the agent, model, and session ID.

Parent collection is the default; user-requested callbacks follow [the delivery contract](delivery.md). The parent verifies and reports each task/revision/event once. Preserve the child session for inspection.

If local Keychain auth is absent or `session create` reports a missing credential, stop and report that prerequisite without retrying or switching managers.

Do not create a new workspace for a read-only specialist. One delegated writer may use the current workspace while the parent stops editing. Use separate workspaces only for independent writers.

## Amp

Use Amp when `AMP_THREAD_ID` is set and Conductor is not active. Amp threads replace Herdr panes and Conductor sessions; do not start Pi, Claude, or Herdr behind them.

- One writer on the current task: stay in the current thread, even when the routed model differs. Say the routed model in one line ("Routed: <model> for <route>; this thread runs <current>. Switch models in Amp if you want it.") and continue. Never start a thread only to change model; a second thread splits the conversation and makes the user relay decisions between them.
- Bounded read-only help on the current task (a reviewer, a search, a panel member): use the harness's subagent tool. It sees only its prompt, so give it the full contract. A subagent runs on the current thread's model, so it fills only a panel seat on that model.
- A panel seat on another model: start a read-only thread with `create_thread`, `model` set to the seat's Amp model (`opus-5.5` → `anthropic/claude-opus-5-5`, `sonnet-5.5` → `anthropic/claude-sonnet-5-5`, `gpt-6-astra` → `openai/gpt-6-astra`, `gpt-6.1-sol` → `openai/gpt-6.1-sol`, `gpt-6-luna` → `openai/gpt-6-luna`, `grok-4.7` → `xai/grok-4.7`, `gemini-4-neon` → `google-vertex/gemini-4-neon`), and `effort` set to the seat's effort. Give it the full contract, tell it not to edit, and ask it to report back with `send_thread_message`. If Amp rejects the model, drop the seat and report the reduced coverage.
- An independently owned task, such as one ticket, one PR, or a parallel slice, or a thread the user asks for: start a thread with `create_thread`. Pick the agent mode or external agent that runs the selected model (`external-agent:claude-code` with `model:` and `effort:` features for Claude models, the matching mode for GPT, Grok, and others). Each orb thread gets its own checkout, so independent writers do not need extra worktrees, and they do not see the parent's uncommitted work.
- Put `routed by parent: <route>, <model>, <effort>` in the first prompt so the child skips routing. Put the delivery contract in it too, including the parent's thread ID and the instruction to report back with `send_thread_message`. Do not also wait on a thread asked to reply.
- Send new evidence or decisions to a running child with `send_thread_message` instead of starting a replacement. Use `wait_for_threads` only when the parent cannot continue without the result, and read the outcome before treating an idle thread as done.
- Archive child threads the user no longer needs only when the user asks.

In an orb, the Amp plugin seeds `models.md` from the `setup-dmnkstack` defaults when it is missing. `route.py` treats every configured model as launchable through Amp, with unknown usage, so routing does not need Claude, Pi, or Conductor in the orb.

## Herdr on the current host

Use Herdr when `HERDR_ENV=1` and neither Conductor nor Amp is active. This includes native agent panes inside VMs, regardless of which terminal hosts the laptop client. Before controlling panes, run `herdr --skill` and follow the installed instructions because its CLI is the authority.

Inside a VM, launch children with that VM's `herdr` CLI and inherited session/socket context. Discover executables on the VM, not the laptop. A Pi model is present when its id is in that VM's `~/.pi/agent/settings.json`. Do not run `pi --list-models`, `pi` auth checks, or provider login to decide presence. Do not substitute a hidden subagent runner, background agent process, laptop terminal or new SSH connection for a requested Herdr child. Missing prerequisites require an explicit fallback from the model routes or a reported blocker, not a silent change of host or runner.

### Choose a pane or tab by task relationship

- Closely related work, such as reviewing the current diff or investigating the same failure: create a sibling pane in the current tab. Inspect layout first; split wide panes right and tall or narrow panes down.
- Independent deliverable, longer parallel investigation or separate task stream: create a new tab in the current workspace. Label it with the task.
- A second concurrent writer: use a separate worktree before choosing its pane or tab. A new terminal does not isolate files. Do not create another VM or server session just to separate tasks.

Preserve the current directory unless the user assigned another location. Keep focus unchanged. Inspect the installed command help before creation:

```sh
herdr pane layout --pane "$HERDR_PANE_ID"
herdr pane split --current --direction right --cwd "$PWD" --no-focus
```

For an independent task, use a tab instead of that split:

```sh
herdr tab create --workspace "$HERDR_WORKSPACE_ID" --cwd "$PWD" --label <task-label> --no-focus
```

Read the returned pane ID from `.result.pane.pane_id` for a split or `.result.root_pane.pane_id` for a new tab. Then start the selected agent in that new pane:

```sh
herdr agent start <name> --kind <kind> --pane <returned-pane-id> -- <native-agent-args>
herdr agent prompt <name> <task> --wait --timeout 120000
herdr agent read <name> --source recent-unwrapped --lines 120
```

Do not launch a child in the parent's pane or type into an existing agent. Discover IDs from the same server; IDs and agent names can collide across VMs. Selecting another machine in the laptop sidebar does not change the caller's domain.

The parent collects the child's artifact and output, verifies the evidence and reports the result. A stalled wait is not proof that the prompt was never delivered; inspect the agent before retrying. For shared app/browser validation, name one stack and browser owner. Other agents must not race service restarts or close that owner's browser.

Native model arguments:

- Pi: `--provider <catalog-provider> --model <model> --thinking <effort>`. Preserve the provider from discovery; do not assume every model uses OpenAI Codex.
- Claude: `--model <model> --effort <effort>`

Rewrite the logical name from `models.md` through `[aliases.<name>.<executor>]` in `launchers.toml` before those flags. Pi for `grok-4.7` is `grok-4.7@256k`. `claude` for `fable-5.1` is `fable`. Missing key: pass the logical name. Current-session reuse matches the logical name or that executor's alias.

Drop Pi for an Anthropic model unless discovery reports remaining Cursor included API usage (`api_remaining`, from `planUsage.apiPercentUsed` below 100). Auto or Composer remaining does not count. Solo `fable-5.1` uses Claude `fable`. Solo `opus-5.5` uses Claude `claude-opus-5-5` and Pi `opus-5.5@300k`. Solo `sonnet-5.5` uses Claude `claude-sonnet-5-5` and Pi `claude-sonnet-5-5@300k`; Pi has no thinking control for it, so prefer Claude. If usage cannot be read, treat Pi as catalog-compatible only.

Use a Herdr worktree for a second writer. Do not close panes, tabs, workspaces, or sessions that Dmnkstack did not create.

## No manager

If neither environment is active, reuse the current session only when it runs the selected model or an explicit role fallback. Otherwise stop and report the missing executor. Disclose every substitution, and never let the author's session replace an independent reviewer. Do not launch a terminal manager behind the user's back.
