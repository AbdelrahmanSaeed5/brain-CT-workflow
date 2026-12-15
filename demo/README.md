# Local documentation demonstrator

This is an executable feasibility slice, not the final authenticated AI application.
See [setup and walkthrough](../docs/demo-guide.md), [API boundary](../docs/api-contract.md)
and [ADR 0002](../docs/decisions/0002-msd-and-local-demo.md).

It uses FastAPI, SQLite, static JavaScript/CSS and NiiVue 0.69.0. The overlay is a
supplied MSD reference annotation, not a generated AI result. Raw data remain external.
Start with `python scripts/start_demo.py --data /path/to/BRATS_087` from the repo root.
The server binds only to 127.0.0.1. Role labels simulate the handoff; there is no login.

`requirements.txt` pins direct dependencies. `requirements-lock.txt` records the tested
complete API/imaging dependency set, including developer HTTP test support.
