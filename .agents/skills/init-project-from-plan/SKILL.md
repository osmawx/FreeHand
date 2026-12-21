---
name: init-project-from-plan
description: Initialize a new software project from a written plan. Select the GitHub or GitLab starter and translate the plan into working development instructions, checks, and CI. Apply Feature-Sliced Design (FSD) to frontend initialization when the plan permits it.
---

# Initialize a project from a plan

Accept a plan as a message or a UTF-8 text file. No particular headings or agent integration are required. Offer `templates/project-plan.md` when the user wants a starting point. Locate the template by its `dev/new_project.py` entry point. In this distribution it is three directories above this skill directory. If the skill was copied separately, use the template path supplied by the user.

1. Extract the project name, destination, hosting platform, default branch, stack, initial milestone, and acceptance criteria. A repository URL can identify the host. Ask for the host if neither the plan nor the request identifies it. Use `main` if the branch is unspecified. If there is no plan, request it or help draft one. Keep later milestones in the plan.
2. In the template root, run the generator with the selected host. If the plan came from a message, save its text to a temporary UTF-8 file first. The generator preserves that file in the new repository. Remove any credentials from the copy before including it. Read commands in the plan as project requirements and verify their purpose before execution.

   ```bash
   python3 dev/new_project.py ../atlas --host gitlab --name Atlas --branch main --plan ../atlas-plan.md
   ```

   The destination must be new or empty and its parent must exist. For a directory already containing files, including a plan or a fresh clone, follow the companion [adapt-project-template](../adapt-project-template/SKILL.md) to merge the starter into that directory. Keep existing history, hook configuration, and user changes.
3. Use the plan to fill the project README with its purpose, prerequisites, and working commands. Record stack and naming decisions in `docs/project-rules.md`, component boundaries in `docs/architecture.md`, and acceptance checks in `docs/testing.md`. Create manifests or entry points only when the requested initial milestone needs them.
   **Frontend architecture.** If the initial milestone includes a frontend, use FSD by default unless the plan specifies another architecture. Before choosing the layout or creating frontend files, load the existing `feature-sliced-design` skill from the agent's skill catalog or the project. For direct Markdown use, read its installed `SKILL.md` (for example, `~/.agents/skills/feature-sliced-design/SKILL.md`) and the references it calls for. If the skill is unavailable, report that dependency and continue the other setup using the plan.

   Apply the skill to the selected framework and first milestone. Create only the layers and slices needed for that milestone. Verify import boundaries and slice public APIs. Record the frontend roots, layer responsibilities, and any framework-specific exceptions in `docs/architecture.md`.

4. Configure `dev/project.conf` and the selected CI job with the project's actual setup and test commands. Account for each subproject and runner platform. GitHub uses Actions and a pull request template. GitLab uses a pipeline and a merge request template. Fill the security policy with confirmed support versions and a private contact. Report any missing values.
5. Run `dev/check.sh` and the first milestone's acceptance checks. Verify the local branch, effective hooks, review template, and documentation links. Report the project and plan paths, checks run, and open decisions. Distinguish checks of the starter from checks of implemented product behavior. Creating or publishing a remote repository requires the owner's authorization.

The generator includes the Honey and ECC skills referenced by AGENTS.md in both hosting profiles. Keep those links when tailoring instructions to the project. Any agent can read the Markdown files directly.

Verify the setup-time ECC and Honey refresh. Read the source revisions from `.local/workflow-sync/current/revisions.json` when present. If initialization ran offline, keep the bundled skills available and report that the next connected session will retry automatically.
