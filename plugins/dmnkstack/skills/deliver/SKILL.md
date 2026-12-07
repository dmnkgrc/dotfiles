---
name: deliver
description: Prepares or publishes a change through the repository's PR workflow. Use when asked to commit, push, open or update a PR, babysit-pr or watch a PR, handle checks or review findings, rebase a PR, run "full stop" or "full-stop", or hand off a branch. Full stop leaves the PR open; use full-send for an explicit full-send request.
---

# Deliver

Publish only the actions the user authorized.

1. Confirm the repository, branch, base branch, remote, and working tree.
2. Separate task changes from unrelated user edits.
3. Run the verification required by the changed artifact. Use `verify` when the completion claim needs a realistic behavior check. For pull requests, capture visual evidence as described below.
4. Review the final diff for scope, generated artifacts, secrets, attribution, comment volume, and accidental project-specific content. Remove comments that restate the code or a test name; keep only those that record a non-obvious constraint or a deliberate workaround, at one or two lines each.
5. Commit without bypassing hooks or adding an agent co-author.
6. Push the intended branch without rewriting shared history. To bring a long-lived branch up to date (many commits, or a deployed preview built from it), merge the base: a rebase replays the same conflicts at every commit that touches a generated or list file. Rebase short branches, or when the user asks.
7. Create or update the pull request against the requested base. State the behavior change and exact checks run. For visual changes, run `before-and-after` Publish in the same turn. `gh pr create` or `gh pr edit` must get `--body-file` and `--attach`. Pasting the comparison into the chat does not update the PR.
8. Watch the PR with [references/babysit.md](references/babysit.md): checks on the pushed head, review comments, and base-branch drift. Before fixing a failed check, check whether the base branch fails the same check; report a base-branch failure instead of patching it into this change.
9. Read the created remote object back and report its URL and state. For visual evidence, the fetched body must contain `https://github.com/user-attachments/assets/` URLs inside `<!-- before-and-after:start/end -->`. Open the rendered PR and confirm images load, videos play, and no local attachment paths remain.

## Visual evidence for pull requests

For changes to visible UI or user interactions, load the bundled [`before-and-after`](../before-and-after/SKILL.md) skill and finish its Publish step. Keep that workflow in the specialist skill rather than duplicating its commands here. Showing the formatted block in chat is not delivery.

- Use before/after screenshots for static visual changes. Capture the same viewport and state against the base and changed versions. For new UI, use an after-only Preview. If the baseline cannot run, label the evidence as a preview and disclose the missing comparison.
- Include a short screen recording when behavior depends on motion, timing, gestures, or a multi-step interaction that screenshots cannot demonstrate. Show the changed behavior, not just navigation to the screen. Reuse suitable evidence from verification instead of capturing it twice.
- Put evidence near the top of the PR, before implementation details. Preserve unrelated PR prose and replace only the skill's marked block when updating it. The handoff is the PR URL after the fetched body contains GitHub attachment URLs. Do not paste the block into the chat.
- Check captures for secrets and private data before uploading. Do not commit capture files unless requested.
- Record a short clip for every change to an interaction (hover, menus, dialogs, focus, drag, transitions) even when the user did not ask for one.
- Skip media for changes with no meaningful visible behavior. If capture or upload prerequisites are missing, follow the bundled skill's setup steps first. If setup or uploads still fail, report the missing evidence and blocker in the PR and handoff. Do not claim visual verification succeeded.

## Full stop

"Full stop" takes this task to an open, unmerged PR. It does not grant permission to request a human reviewer, merge, enable auto-merge, enter a merge queue, or push to the default branch. A separate explicit request can authorize those actions for this PR. [`full-send`](../full-send/SKILL.md) uses the same delivery loop with a different endpoint.

### Shared delivery loop

Full stop or full send authorizes finishing the change, proving it, committing and publishing the task branch and PR, fixing real findings and CI failures, refreshing the branch from its base, and requesting the repository's review bots and eligible auto-approval. Use the test methods needed for proof, including running the app and browser automation, within repository and harness rules. A delegation contract can grant full stop within its stated limits.

Before preparing the PR, read the repository's scoped guidance and most specific PR skill. Use it for review, verification, publication, score thresholds, retry limits, and approval rules; do not run a second parallel PR workflow. Use steps 1–9 above where the repository does not provide a workflow. Start on a task branch. If auto-merge or a queue is already active, ask how to handle it before modifying the PR unless merge is authorized and you have verified the merge gate.

Before pushing or rebasing an approved PR, verify whether repository rules would dismiss its approvals. If they would, or you cannot verify the rules, finish local work and ask before pushing; name the approval at risk. Never dismiss a review, change review protection, or bypass an approval requirement to keep delivery moving. If a rebase is needed and allowed, use an explicit `--force-with-lease=<branch>:<observed-head>` on this task's branch only.

### PR gate

Use [babysit](references/babysit.md) to keep the gate current on the latest PR head:

- Proof covers the final diff; applicable repository conventions and local verification gates pass.
- Required CI checks are green on the exact head SHA.
- Required review bots reviewed that SHA and met the required scores. Fix valid findings or record why a finding does not apply. Do not invent a score threshold for a repository that has none.
- No human review still requests changes.
- The PR is open and not a draft. It is not `BEHIND` or `DIRTY`, and no base commits that landed after the last green run touch this PR's files.

User gate for `cortea-ai/cortea` frontend changes: use `cortea-pr` and its `cortea-fe-pr` gate. Check every applicable convention against the committed diff and record the PASS/FAIL/N/A evidence before requesting Greptile on a review-ready head. Require zero unresolved convention failures or missing required verification and a completed Greptile review with 5/5 on the final head. A clean local review or green CI does not substitute for that score. Fix actionable findings within the repository's round budget; report a lower or missing score as blocked if the budget or retry limit runs out.

Once the gate passes, follow the repository's auto-approval instructions. If the current head already has the needed approvals, keep them. Otherwise, request auto-approval when eligible and wait for the result on that SHA. If it declines for a cause this patch can fix, fix it within the repository's limits and recheck the new head. If the bot is unavailable or the PR does not qualify, record why. An old bot approval or a new review request does not count as approval.

### Full stop handoff

Leave the PR open and unmerged. Report the PR link, final head, proof, check and review results, approval state, and any declined findings or remaining blockers. Call it ready to merge only if it meets the repository's approval and merge requirements; if only required approval remains, say so. Do not pick a reviewer on the user's behalf.
