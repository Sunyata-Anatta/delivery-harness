# Project Upload and Artifact Registry

> This file is the project-wide lookup index resolved by the overlay pointer (default `.delivery/resources.md`), registering `.delivery/uploads/`, `.delivery/artifacts/` (retained deliverables and task entries), and reusable project documents or materials.
> Before claiming any original file, document, or prior artifact is missing or asking the user to upload or re-provide it, **read this index first** and check the corresponding slots and declared project paths. Whenever a new upload is received or an artifact is created, register or update its row in the same batch with a concrete **brief summary / contents description** (never a bare filename alone). Never store secret values or raw sensitive payloads here; this file is not a second active state and is not blindly loaded at ordinary startup.

## Registry

| ID | Kind | Path | Brief summary / contents | Source and coverage | Digest / size | Retention and status |
|---|---|---|---|---|---|---|
| {{RESOURCE_ID}} | {{RESOURCE_KIND}} | `{{RESOURCE_PATH}}` | {{BRIEF_CONTENT_SUMMARY}} | {{SOURCE_AND_COVERAGE}} | {{SHA256_AND_SIZE}} | {{RETENTION_AND_STATUS}} |

Field conventions:
- Kind: `upload-original` (uploaded original input), `artifact-retained` (long-term retained artifact), `artifact-task` (task artifact directory or task README), `project-doc` (reusable project document or formal fixture).
- Brief summary / contents: state what the file or artifact contains, its key fields/topics/scope, and its purpose; never copy only a bare filename or leave empty.
- Digest / size: for a single file, record SHA-256 (at least a 12-character prefix or full digest) and byte size; for a task directory, record file count and its manifest entry.
- Retention and status: `active` (current), `retained` (long-term retention), `tmp` (temporary/rebuildable with cleanup condition), `superseded-by <ID>`, or `retired` (retired or cleaned under authority).

## Rebuild and verification notes

When `.delivery/resources.md` is missing or out of sync with `.delivery/uploads/` or `.delivery/artifacts/`:
1. Inventory `.delivery/uploads/`, `.delivery/artifacts/`, and overlay-declared project document/evidence directories read-only (inspect filenames, headers, manifests, and checksums without dumping sensitive payloads into context).
2. Rebuild missing rows with accurate brief content summaries; archive retired historical rows before replacement when the index grows large, preserving every active original and retained pointer.
3. Run `preflight.py` check `q` to verify zero unregistered uploads, zero unregistered artifacts, zero missing summaries, zero broken local paths, and zero secret hits.
