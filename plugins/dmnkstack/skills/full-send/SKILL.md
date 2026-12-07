---
name: full-send
description: Takes a change through repository checks, review, approval, and merge. Use only when the user explicitly invokes "full send" or "full-send" for the task, not when they ask to edit or explain the skill.
---

# Full send

An explicit full-send request authorizes merging this task's PR once its gate passes. It does not authorize selecting a human reviewer, bypassing branch protection, pushing to the default branch, or taking unrelated actions such as deploying or deleting branches.

Finish the change and follow [`deliver`'s shared delivery loop and PR gate](../deliver/SKILL.md#shared-delivery-loop), including the repository's own PR workflow. Keep [the PR watch](../deliver/references/babysit.md) active through the merge or until a blocker needs the user. Do not stop at full stop's handoff.

## Approval and merge

1. Require valid approval on the current head. For `dmnkgrc/dotfiles`, skip the extra approval requirement if GitHub and repository policy do not require approval and the user did not set a reviewer condition. In that case, merge once the shared gate passes without asking for a reviewer or a second confirmation.
2. If approval is still missing, use the eligible auto-approval path in the shared PR gate. If it is unavailable, inapplicable, or still declined after actionable fixes, ask the user who should review. Include the PR and unmet requirement. Request only the person or team they name, then wait for their approval on the current head. If they already named a reviewer or set a merge condition, honor it without asking again.
3. Fetch the base and re-read the live PR immediately before merging. Confirm the gate, required approvals, and any user condition on the exact head. Use the repository's allowed merge method and GitHub's `--match-head-commit` or equivalent. If the repository requires a merge queue or auto-merge, use its documented path if permitted and keep watching until the PR is merged. If the head or base changed, recheck the affected gates first.

Report the PR link, confirmed merge commit, final proof, and approval result. If you cannot finish, give the PR link, the exact blocker, and the next decision; leave the PR open and unmerged.
