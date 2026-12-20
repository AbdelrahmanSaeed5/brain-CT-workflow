# Month-one demonstration acceptance

- [ ] A clearly synthetic patient has an encounter and brain CT request.
- [ ] An authorized research study is linked to that exact request.
- [ ] The selected CT series passes the geometry and intensity contract, and an invalid input is rejected.
- [ ] A genuine pinned model produces a saved result, with provenance and runtime.
- [ ] The overlay aligns in axial, coronal and sagittal views.
- [ ] The selected tumor region's volume matches an independent measurement, with physical units documented.
- [ ] A reviewer accepts/rejects an exact result and completes a report.
- [ ] A report can explicitly exclude rejected AI output.
- [ ] The doctor sees the approved report in the same encounter.
- [ ] A rerun cannot inherit an earlier mask approval.
- [ ] Direct unauthorized access is rejected; UI role switching alone is insufficient.
- [ ] Another team member can repeat setup and the documented scenario.
- [ ] Saved runs, reference masks and student role actions are labeled accurately.

Evidence should include configurations, safe screenshots, input/output checksums,
environment details and known failures. Do not put research images or records into Git
unless their exact redistribution terms permit it and the team has reviewed that decision.
