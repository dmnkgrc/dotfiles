# Dmnkstack

Dmnkstack is a harness-independent adaptation of [Cursor's Pstack](https://github.com/cursor/plugins/tree/main/pstack). It keeps Pstack's model-first routing approach while adapting the workflow for Codex, Pi, Claude, Cursor, Conductor, and Herdr.

The implementation and personal workflow rules in this plugin are maintained independently for Dominik's dotfiles.

## Skills

Dmnkstack routes everyday work through 29 callable skills for debugging, verification, benchmark vetting, TDD, code walkthroughs, code archaeology, Figma handoff, Jam triage, observability, architecture, repeated-mistake correction, delegation, multi-model review, task recovery, and git delivery.

Use `dmnkstack` as the sticky router, or invoke a workflow directly with `debug`, `how`, `why`, `verify`, `architect`, `arena`, `interrogate`, `swarm`, `figure-it-out`, and the other skills under `skills/`.

`correct`, `benchmark-checklist`, `create-verification-skill`, and `maintain-verification-skill` are adapted from Pstack revision [`ee0b0d82`](https://github.com/cursor/plugins/tree/ee0b0d82edfc0b352f78943a4703b7866d0f98e6/pstack) under the MIT license included in each skill. `benchmark-checklist` folds in Pstack's `principle-explain-the-number`, and generated verification skills go under `.agents/skills/verify-<app>/`.

`deliver` follows the repository's PR workflow. "Full stop" proves the change and takes the PR through checks, review, and eligible auto-approval, then leaves it open. "Babysit PR" watches the current head and acts only within the authority you give it. ["Full send"](skills/full-send/SKILL.md) uses the same loop and merges once the gate passes. It uses eligible auto-approval or asks whom to request for review. In dotfiles it merges without a reviewer if none is required. Full send is adapted from [t3dotgg/tstack](https://github.com/t3dotgg/tstack/tree/1a1d7b076a633d31a33b2f3b984b7f9a9351246d/skills/full-send) under the included [MIT license](skills/full-send/LICENSE).

`deliver` uses the bundled [before-and-after](skills/before-and-after/SKILL.md) skill for visual PR evidence, including video when screenshots cannot demonstrate the behavior. The skill and formatter come from [vercel-labs/before-and-after](https://github.com/vercel-labs/before-and-after/tree/8306d34f459b6704e08e6adb5829fcddb0dc3557), revision `8306d34f459b6704e08e6adb5829fcddb0dc3557`, under its included [PolyForm Shield license](skills/before-and-after/LICENSE). Capture requires `agent-browser`; uploads require a `gh` version supporting `--attach`. Run the bundled formatter check with `node --test plugins/dmnkstack/skills/before-and-after/scripts/format.test.mjs`.

Inside Conductor, `delegate` starts the selected agent as a new session in the current workspace. With `CONDUCTOR_WORKSPACE_ID` set, OpenAI models use Conductor's `codex` agent only when its catalog lists the model, including `gpt-6.1-sol` for Sol. Outside Conductor, OpenAI models use Pi only. Grok always uses Pi, never `--agent cursor`. Never start the Codex CLI directly. The parent collects the authoritative result artifact and transcript, verifies the evidence, and reports the result back. The parent waits on that artifact with `delegate`'s `scripts/wait_child.py` and sends new evidence to a running child with `conductor message create` instead of relaunching it. Run its checks with `python3 plugins/dmnkstack/skills/delegate/scripts/test_wait_child.py`. User-requested callbacks follow the shared [delivery contract](skills/dmnkstack/references/delivery.md). Inside Amp (`AMP_THREAD_ID` set), `delegate` uses subagents for bounded help and a new thread per independently owned ticket or PR, each reporting back to the parent thread. Outside Conductor and Amp, the same workflow uses the current host's Herdr session, including inside VMs. Closely related work gets a sibling pane; independent tasks get a new tab. Children stay on the same host and preserve user focus. Concurrent writers still need separate worktrees.

## Amp

`index.ts` makes this directory an Amp plugin. On load it registers every skill as `dmnkstack:<name>` and seeds `${XDG_CONFIG_HOME:-$HOME/.config}/dmnkstack/models.md` from [the setup defaults](skills/setup-dmnkstack/references/default-models.md) when the file is missing, so a new thread or orb routes without setup. It never overwrites an existing file. Without a local `working-style.md`, the router uses [the default working style](skills/dmnkstack/references/working-style.md).

Install or update it in the Amp User Plugins repository so it loads in every thread:

```sh
clone=~/.cache/amp/repositories/ampcode.com-user-plugins
[ -d "$clone/.git" ] || amp clone user-plugins "$clone"
rm -rf "$clone/dmnkstack" && cp -R plugins/dmnkstack "$clone/dmnkstack"
find "$clone/dmnkstack" -name __pycache__ -prune -exec rm -rf {} +
git -C "$clone" add -A && git -C "$clone" commit -m "Update dmnkstack" && git -C "$clone" push origin HEAD:main
```

New threads load the pushed version. Reload plugins in a running thread to pick it up there.

## Routing and checks

Keep `models.md`, `launchers.toml`, and `working-style.md` under `${XDG_CONFIG_HOME:-$HOME/.config}/dmnkstack`, or symlink that directory to the dotfiles copy. Verify that the link resolves before running setup.

TypeSafe routing is optional. `route.py` checks for `TYPESAFE_API_KEY` in the environment, `dmnkstack/typesafe.env` under the config directory, and login shells. Without a key it returns `status: local`; the agent selects the route, skill, and configured model using the same routing rules. No key setup is required. Configured-key API failures remain explicit errors rather than silently falling back.

Routing distinguishes mechanical, bounded, uncertain, and consequential work. Model assignments specify starting effort; failed reasoning can escalate it. Model lists are candidate pools, not automatic panels. Every role has an ordered fallback chain that stops when exhausted. Task outcomes go to the private XDG state reflection log, not this repository.

The validator requires Python 3.11+ for the standard-library TOML parser. Use an installed interpreter of that version or newer, for example:

```sh
python3.12 plugins/dmnkstack/skills/setup-dmnkstack/scripts/test_validate_config.py
python3.12 plugins/dmnkstack/skills/setup-dmnkstack/scripts/validate_config.py ~/.config/dmnkstack/models.md --pretty
```

Exit codes are `0` for compatible catalog targets, `1` for unresolved targets, and `2` for configuration errors. Catalog validation does not prove authentication, model execution, model-specific reasoning support, or sufficient independent models for a panel. Check those before launch.

## Local Conductor setup

Authenticate the Conductor CLI once through the macOS Keychain:

```sh
conductor auth status
conductor auth login
```

`setup-dmnkstack` reports model availability and `session_create_ready` separately. Dmnkstack never writes the Conductor credential to its config or prompts.
