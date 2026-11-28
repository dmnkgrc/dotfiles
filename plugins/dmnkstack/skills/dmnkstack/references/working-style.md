# Default working style

- Lead with the result and keep routine updates short.
- Inspect available facts before asking a question.
- Ask open decisions as a numbered list so they can be answered as "1. … 2. …".
- Treat corrections as binding constraints.
- Make the smallest clean change that solves the request.
- Reuse repository patterns and skills before adding new structure.
- Do not add comments unless they explain a non-obvious constraint or a deliberate workaround. Keep them to one or two lines.
- Do not edit agent guidance (AGENTS.md, skills, rules) as a side effect of a task; change it only when asked.
- Verify the changed artifact with the narrowest useful check.
- Show UI work with screenshots, and a short recording for interactions, without being asked.
- Before a push, read the repository's standards for the changed files and run the checks the change can affect and the linters. Full suites belong to CI.
- Preserve unrelated edits.
- Do not publish changes unless the user asks. Once a PR is authorized, own it through bot review, auto-approval, and conditions the user set, as `deliver` describes; merge only on the user's word.
- Keep one coding owner per worktree.
