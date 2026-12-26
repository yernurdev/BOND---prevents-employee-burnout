# Source code

One folder per component from [`docs/architecture.md`](../docs/architecture.md). Each folder is a separate module with its own dependencies.

| Folder | Component | Language | Owner |
| :--- | :--- | :--- | :--- |
| [`agent/`](agent/) | Desktop agent | Python 3.11+ | Yernur |
| [`dashboard/`](dashboard/) | Web dashboard | TypeScript, React | Yernur |
| [`backend/`](backend/) | Backend: one service with the packages `gateway`, `telemetry`, `tasks` | Go | Baktiyar |
| [`ml/`](ml/) | ML Service | Python 3.11+ | Baktiyar |

`core/` is empty: no component of the architecture uses it.

Outside `src/`: `.proto` contracts are in [`proto/`](../proto/), settings in [`config/`](../config/). Unit tests stay next to the code of their module. Tests that use more than one component go to [`tests/`](../tests/).

Components do not import code from each other. They share only the contracts.
