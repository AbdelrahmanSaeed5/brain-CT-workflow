# Working together

1. Pick a backlog item and agree the input, output and completion criteria.
2. Create a short-lived branch; Codex work uses `codex/` prefixes.
3. Keep changes small and open a draft pull request while work is incomplete.
4. Include the problem, behavior changed, checks run and remaining limitations.
5. Request a teammate review before merging. Imaging geometry, patient links,
   permissions and experiment splits require particular attention.
6. Update the relevant documentation and decision record in the same change.

The repository owner will configure collaborators and branch rules after remote setup.
No collaborators have been invited by this starter package.

AI coding tools may help implementation. The responsible member must explain and
verify the code. Record third-party code/model sources and preserve license notices.
Never give tools private patient data, passwords or access tokens.

Run the documentation check from the repository root:

```sh
python scripts/check_docs.py
```

This validates local document links. It does not validate medical claims, external
URLs, the Word layout, software functionality or model accuracy.
