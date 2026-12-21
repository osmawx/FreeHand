---
name: adapt-project-template
description: Apply the development starter to an existing project or a previously copied template. Merge project instructions, hooks, CI, review templates, and security policy with the existing workflow.
---

# Adapt a project to the starter

Identify the source template and destination. In this distribution the source is three directories above this skill directory and contains `dev/init.sh` and `dev/hooks/config.json`. If this file was installed separately, use the template path provided by the user. For a new project with a written plan, use the companion [init-project-from-plan](../init-project-from-plan/SKILL.md).

1. Read both sets of project instructions. Inspect the destination's Git status, base branch, host, CI, manifests, lockfiles, test entry points, and existing hooks. Check both the effective `core.hooksPath` and executable hooks in the Git hooks directory. Account for every component in a monorepo.
2. Compare files before copying them. Preserve existing commands, CI jobs, docs, history, and unrelated edits. Keep hook arguments, standard input, and failure status intact when chaining existing hooks. Repeating the adaptation with the same inputs should preserve local customizations. For a fresh copy of the starter use `dev/init.sh --name "<project name>"` in the destination. A request to initialize a project authorizes local setup within that scope.
3. Select the host from the request or existing repository. For GitHub, use `.github/workflows/ci.yml` and `.github/pull_request_template.md`. For GitLab, use `.gitlab-ci.yml` and `.gitlab/merge_request_templates/Default.md`. Add applicable checks to the existing pipeline. Configure the project's runner, package manager, and install commands.
4. Document the project's purpose, setup, and working commands in README. Record stack conventions in `docs/project-rules.md`, architecture and constraints in `docs/architecture.md`, and acceptance checks in `docs/testing.md`. If the user supplies a plan, preserve its content and link to it. Keep the examples appropriate to the actual languages and architecture. Validate internal links after merging documents.
5. Set `CHECK_CMD` in `dev/project.conf` when the default does not cover the whole project. Verify the private security contact and supported versions with project evidence or the owner. Leave missing facts visible instead of guessing.
6. Run `dev/check.sh` and the project's relevant acceptance checks. Exercise new hook behavior in a disposable copy. Report completed changes, validation results, and remaining setup. Obtain the owner's authorization before pushing, publishing a merge or pull request, or changing remote settings.

When merging agent instructions, include the starter’s Honey and Honey Review guidance (including the bundled Honey license) and its ECC TDD and verification skills, and the bundled migration skill from `.agents/skills/`. Include the starter's subagent delegation guidance in the destination's agent instructions. Replace earlier template-supplied Caveman skill files and references. Keep local customizations and verify that the workflow links resolve in the destination.

For an existing project, also merge `dev/ecc-sync.py`, `dev/ecc-sync.items`, the `.local/` ignore rule, and the automatic refresh calls in `dev/init.sh` and `dev/check.sh`. Preserve existing script behavior. Include the startup and snapshot selection instructions from AGENTS.md. Run the updater from the destination and verify the ECC and Honey revisions, or report an offline fallback.
