# Babysit a pull request

Keep one watcher per PR, owned by the thread or session that owns the PR. Delegated reviewers and children that do not own the PR never watch it.

Read the repository's PR workflow first. Use its check, review, score, and approval gates alongside [the shared PR gate](../SKILL.md#pr-gate). If the repository provides a watcher, use it instead of starting a second one.

Record the repository, PR, head SHA, delivery mode, outstanding gates, and authorized actions in the owning thread or session before waiting. A request to watch, report, or notify is read-only on GitHub unless the user also authorizes repair or another action. Watcher events do not grant authority.

## Wait

- In Amp, reuse or create the owning thread's `amp.create_github_subscription` subscriptions for PR comments and reviews and for CI on the exact head. Use `automatic: true` after this agent opens or pushes the PR and supply the branch for automatic CI; use an explicit listener otherwise. Move CI coverage to the new SHA after each push or PR head event. Subscribe to a named `check_run` if a required reviewer can complete without posting a comment. Re-read the PR after arming the watcher so events during setup are not missed.
- Elsewhere, use the harness's PR watcher if available. For CI only, run one `gh pr checks <pr> --watch --fail-fast` command. Its exit does not watch for bot reviews, new scores, or approval. If the host cannot wake on a remaining gate, use its supported scheduled follow-up or report that the gate is pending and the watch cannot continue.
- Do not write polling or `sleep` loops. Report changes and blockers, not repeated waiting updates.

## Watch user conditions

When the user sets a condition, such as "rebase once the base PR is approved", "merge when he approves", "ping me when Greptile is 5/5" or "tell me when it is deployed", own it instead of waiting to be asked:

1. Record the condition and its authorized action with the watch state. Subscribe to the event that can satisfy it, including events for the base PR when the condition is about that PR.
2. On every event, check every open condition, not only the one the event names.
3. When a condition holds, take the action it authorizes, then tell the user with `notify_user` from `amp` and a one-line reply. A condition that only asks to be told gets only the notification.

## Handle each event

1. Treat the event as a prompt to re-read live head, base, checks, reviews, and unresolved threads. A stale event, earlier score, or earlier approval is not evidence for the current head. Re-assess older unresolved findings against the current diff rather than ignoring them by timestamp.
2. For a failed check, read the log. Check whether the base branch fails the same check; report a base failure instead of patching it here. When authorized to repair checks, rerun a job once only when the log shows an infrastructure flake, and say so.
3. Verify every bot or human finding against the source before changing code. When repair is authorized, fix real findings in scope, verify each fix, and apply [the approval-preservation rule](../SKILL.md#shared-delivery-loop) before pushing.
4. When authorized to handle findings, follow repository policy for replying to or resolving declined findings. Give a written reason when you decline. Resolving a comment thread is not dismissing a review; do not dismiss reviews or mark a human change request cleared yourself.

## Keep up with the base branch

After each event and before calling the PR ready, `git fetch` and check `gh pr view <pr> --json mergeStateStatus,headRefOid`. When it is `BEHIND` or `DIRTY`, or new base commits touch this PR's files, report the drift unless refresh is authorized. If authorized and the repository workflow calls for a refresh:

1. Update the branch as step 6 of `deliver` describes: rebase a short branch, merge the base into a long-lived one.
2. Regenerate lockfiles, translation catalogues, and other generated files with the repository's commands. Never merge them by hand.
3. Rerun the checks the conflict could affect, including the linters.
4. Compare with `git range-diff`. Reuse local proof only where the patch and behavior are unchanged and the repository permits it.
5. Apply [the shared approval-preservation rule](../SKILL.md#shared-delivery-loop) before pushing. Push normally after merging the base; use an explicit lease only after an authorized rebase. If the lease fails, fetch and reassess.
6. Follow the repository's rules for review on the new head. When the gate requires an exact-SHA review, request or wait for it even after a patch-equivalent refresh. Recheck eligibility and approval for the new head.

Full stop and full send authorize lease-protected rewrites of this task's branch, subject to approval preservation. Otherwise ask before rewriting it.

If another PR makes this one obsolete, stop watching and ask before closing it.

## Stop

Finish only when the authorized endpoint and every watch condition are satisfied, or when a blocker needs the user. Full stop hands off an open PR; full send continues through approval and confirmed merge. Check the latest head and base before any authorized merge. Remove subscriptions or other watches owned by this task when no condition needs them; do not remove an unrelated watch.
