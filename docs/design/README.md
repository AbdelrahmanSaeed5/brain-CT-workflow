# System design v0.1

**Proposed implementation design, 16 December 2026.** These designs extend the
documentation baseline. They do not claim that the target architecture, security,
inference worker or wireframe screens are implemented.

Open [the interactive local design book](index.html), [the vector PDF](System_Design_2026-12-16.pdf)
or [the GitHub design atlas](atlas.md). The HTML embeds every diagram and works offline.
The current runnable reference-imaging demo remains separate.

| View | Purpose |
|---|---|
| 01 System context | Actors, boundaries and the research-data origin |
| 02 Container architecture | Browser, API, authoritative database, outbox, queue and worker |
| 03 Clinical workflow | Doctor-to-radiology handoff and manual-report alternative |
| 04 Imaging pipeline | MSD channel adapter, prediction export, geometry and reference isolation |
| 05 Clinical entity model | Patient, encounter, request, study and simulated source association |
| 06 Analysis entity model | Runs, immutable output versions, artifacts, review and report links |
| 07 Analysis sequence | Commit before dispatch; polling; safe duplicate delivery |
| 08 State transitions | Separate run, review and report lifecycles |
| 09 Access and recovery | Proposed permissions, private deployment and recovery controls |
| 10 Doctor wireframe | Encounter, MRI request and approved-report workspace |
| 11 Radiology wireframe | Multiplanar viewer, provenance and exact-output review |
| 12 Report wireframe | Reviewer-authored draft, approval and rejected-result exclusion |

The visual entity models show core ownership links, not every foreign-key edge.
Field meanings, secondary records and transaction rules are in the
[implementation notes](implementation-notes.md). Refer to the
[requirement traceability table](traceability.md) for implementation and verification gates.
The [expanded database ERD](database-erd.md) adds the secondary dispatch, assignment,
attempt and acknowledgment records. Colors aid navigation: green services, blue records,
white actors, amber review actions and red failure/exclusion paths; labels remain authoritative.

## Edit and reproduce

`design-spec.json` is the editable layout/content source. Each view has an editable
SVG and a Mermaid source under `diagrams/`. SVG preserves the curated positions;
Mermaid exports the structure and may lay it out differently. Wireframe Mermaid
exports list the screen components; SVG/HTML/PDF preserve their screen arrangement.
The access matrix is preserved in SVG/JSON/PDF; its Mermaid view lists the policy
components. The validation snapshot records hashes of the reviewed specification,
book and diagram sources so that later revisions can be distinguished from this review.

From the repository root:

```sh
python -m pip install -r docs/design/requirements.txt
python scripts/build_designs.py --check
python scripts/build_designs.py
```

The generator uses standard vector shapes and embedded PDF text, with no diagramming
service or runtime CDN. Its structural checks cover unique IDs, known connector
endpoints, canvas bounds and orthogonal routing. Visual and domain review are still required.

The recorded [validation results](validation.json) include offline browser interaction
checks, 12-page visual inspection, and syntax checks of all 13 Mermaid sources with
Mermaid 11.12.0. Optional developer checks, from the repository root with Playwright
and Microsoft Edge installed: `node tests/design-book.cjs` and
`node tests/mermaid-syntax.cjs`. The syntax check downloads a pinned parser for testing;
the delivered book itself makes no external requests.

## Decisions and limitations

Keep a modular FastAPI application and one separate inference worker. Do not split
patient, report and study records across independent microservices. Use PostgreSQL
as the record of truth and protected files for image bytes. The database outbox is
a proposed reliability mechanism; it has not been built or load-tested.

The initial deployment targets one clinic/radiology scenario. Multitenancy, PACS/DICOM,
pharmacy and patient accounts are deferred. No hospital integration, GPU compatibility,
clinical assessment or successful production authorization is claimed by these diagrams.

Implementation sources checked on 16 December 2026: the
[MONAI candidate bundle](https://github.com/Project-MONAI/model-zoo/blob/dev/models/brats_mri_segmentation/docs/README.md),
[bundle postprocessing configuration](https://github.com/Project-MONAI/model-zoo/blob/dev/models/brats_mri_segmentation/configs/inference.json),
[Celery platform guidance](https://docs.celeryq.dev/en/stable/faq.html#windows), and
[OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).
Pin actual model/runtime versions and review their separate licenses before implementation.
