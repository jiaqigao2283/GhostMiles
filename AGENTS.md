# GhostMiles working instructions

## Preserve the project

- Keep the native JavaScript/SVG architecture, research datasets, SQL, Python calculations and established editorial design unless the user explicitly requests a change.
- Preserve all local files. `.gitignore` exclusions mean local-only, not permission to delete.
- The authorized GitHub destination is **Jackeygaogao/GhostMiles**, a **private** repository. Do not make it public, enable GitHub Pages, deploy, or upload ignored local material without explicit authorization.

## Future updates: test, commit, push

The user has authorized automatic commits and pushes for future agent-made project updates after successful testing. This is an agent workflow, not an unattended background file watcher.

1. Review the complete diff and select only files belonging to the task. Never commit credentials, `.env` files, local machine configuration, caches, raw ZIPs, generated browser reports or unrelated user changes.
2. Run `python3 scripts/check_upload.py` after staging, plus relevant checks. For application/data changes run `.venv/bin/python -B -m unittest discover -s tests -q` and `node tests/analysis_charts.cjs`. For UI/interaction changes run `pnpm run test:browser`; for filter changes also run the full range tests in Chromium, Firefox and WebKit as documented in `docs/LOCAL_VERIFICATION.md`.
3. Run `git diff --check`. Do not bypass failed tests or report unrun tests as passed.
4. Confirm the remote points to `Jackeygaogao/GhostMiles`, remains private, and the authenticated account has write access. Commit with a concise descriptive message, then push the current authorized branch to its configured upstream. Never force-push or push all historical branches/tags automatically.
5. Verify the remote branch SHA matches the committed result. Report the commit and test outcome. If authentication, testing or pushing fails, finish unaffected work and report the exact remaining blocker.

Keep local-only data and prior Git history intact. Store credentials through normal GitHub authentication; never write tokens into repository files or remote URLs.
