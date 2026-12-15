# ADR 0003: Target design baseline and durable analysis dispatch

Date: 16 December 2026. Status: proposed implementation direction, pending team and
supervisor review. No new production service or deployment is claimed.

## Context
The local imaging/workflow demo proves one prepared-case reference path. The next
phase needs explicit ownership, result-review rules and recoverable background work.
See the [design book](../design/README.md) and [implementation notes](../design/implementation-notes.md).

## Proposed direction
Retain a modular FastAPI application, PostgreSQL and one independent MONAI worker.
Use a transactional outbox for durable run creation and an idempotent worker claim.
Accept repeated task delivery; prevent duplicate publication using the run/claim token
and immutable artifact versions. Separate run, review, report and acknowledgment state.
Authorize both records and files using role plus encounter/request assignment.

## Alternatives and consequences
Dispatching only after a DB write can lose work between the commit and queue send.
Synchronous inference blocks a web request and complicates recovery. Independent
microservices add coordination overhead without evidence that this team needs them.
The outbox and claim mechanism add implementation/test work, so they require a focused
failure-injection spike before being treated as a proven reliability feature.

The current SQLite/static-JavaScript reference demo remains unchanged and useful.
Wireframes, diagrams and contracts describe the next system; they are not deployed UI.
