# ADR 0002: Verified MSD cohort and a local feasibility demonstrator

Date: 16 December 2026. Status: adopted for the documentation milestone.

## Context
The earlier BraTS 2023 access route was not available to the team. A one-month
documentation milestone needs reproducible imaging evidence before model research.

## Decision
Use the verified public MSD Task01 BrainTumour cohort. Fix its channel order and
WT/TC/ET label adapter explicitly. Build one local NiiVue/FastAPI/SQLite demonstration
using a supplied reference mask, always identified as a reference annotation.
Use plain JavaScript for this narrow spike; React/TypeScript and PostgreSQL remain
the planned integrated stack. Bind the demonstrator only to localhost.

## Alternatives and consequences
Waiting for restricted access delays the imaging work. Mixing unrelated 2D JPG
classification datasets would not provide aligned 3D masks. The selected alternative
provides a coherent volumetric pipeline, but does not cover healthy-control screening,
all tumor types, clinical EHR linkage or independent validation of public checkpoints.
The demo is deliberately not an inference result or authenticated clinical application.

## Evidence
See [data contract](../data-plan.md), [demo guide](../demo-guide.md) and
[status report](../milestone-2026-12-16.md). SQLite and JavaScript are spike choices,
not an unannounced replacement of the proposed final architecture.
