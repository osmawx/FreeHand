# Architecture

- `src/freehand/runtime/` owns the agent loop, providers and transcript handling.
- `src/freehand/` owns the CLI, sessions and interactive interfaces; `web/` contains browser assets.
- `desktop/` is the Electron shell, not the agent runtime.
- `tests/` contains scripted provider and interface tests; `dev/` owns fork workflow tooling.

See the [contributing guide](../CONTRIBUTING.md#layout) and [security model](security.md).
