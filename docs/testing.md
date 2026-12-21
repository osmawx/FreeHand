# Testing

Install Node 22 and run `uv sync --locked --extra dev`. Use `bash dev/check.sh` for the quick gate and
`bash dev/check.sh --hooks` for isolated Git hook and workflow tests.

Use the targeted commands in [AGENTS.md](../AGENTS.md) for runtime, browser and Electron changes.
See [CI](ci.md) for the broader matrix and its `CI result` gate.
