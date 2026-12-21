## Summary

<!-- Describe the problem and the observable change for users or developers. -->

**Related issue** — <!-- Closes #123, external issue link, or N/A. -->
**Change type** — <!-- Fix, feature, refactor, performance, tests, documentation or infrastructure. -->
**Area** — <!-- Affected component, API, CLI command or build step. -->

## Compatibility

<!-- Describe breaking changes, who is affected and any migration steps. -->

## Verification

<!-- List commands and results. Describe manual checks and identify anything you could not verify. -->

- [ ] I checked the target branch and reviewed the diff.
- [ ] I verified the changed behavior and added or identified regression coverage where relevant.
- [ ] I updated the documentation for changes to public interfaces or workflows.

## AI disclosure & FreeHand checklist

- [ ] AI disclosure: <!-- write "No AI used" or "AI-assisted (personally tested and verified)" -->
- [ ] `uv run pyflakes src tests .github/scripts` prints nothing and relevant tests pass locally (full suite runs in CI)
- [ ] Left `CHANGELOG.md` untouched (maintainers update it at release time)
- [ ] No change to what the model sees (prompt, tool descriptions, status line, notes), or benchmark evidence attached
- [ ] `src/freehand/runtime/` still uses only the standard library and imports on Python 3.9

## Limitations and follow-up

<!-- Add screenshots, measurements or links to follow-up issues where useful. Remove unused prompts. -->
